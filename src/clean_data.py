"""Create validated, analysis-ready Zippto Night Owl order files.

App timestamps are naive in the source. This pipeline treats them as IST as a
documented working assumption, not as confirmed source metadata. Legacy POS
timestamps are parsed as UTC and converted to Asia/Kolkata.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
TIMEZONE = "Asia/Kolkata"
CANONICAL_CITIES = {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}

CITY_MAPPING = {
    "blr": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad",
}

SOURCE_FILES = ("orders.csv", "customers.csv", "stores.csv")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_hashes() -> dict[str, str]:
    return {name: _sha256(RAW_DIR / name) for name in SOURCE_FILES}


def _map_city(values: pd.Series) -> pd.Series:
    normalized = values.astype("string").str.strip().str.casefold()
    return normalized.map(CITY_MAPPING)


def _parse_timestamps(orders: pd.DataFrame) -> pd.Series:
    source = orders["source_system"]
    raw_timestamps = orders["created_at"].astype("string").str.strip()
    app_mask = source.eq("app")
    legacy_mask = source.eq("legacy_pos")

    unknown_sources = ~(app_mask | legacy_mask)
    if unknown_sources.any():
        examples = source.loc[unknown_sources].drop_duplicates().head(5).tolist()
        raise ValueError(f"Unknown or missing source_system values: {examples}")

    app_values = raw_timestamps.where(app_mask)
    app_format_valid = app_values.isna() | app_values.str.fullmatch(
        r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", na=False
    )
    if not app_format_valid.all():
        raise ValueError("App timestamps must be naive YYYY-MM-DD HH:MM:SS values.")

    app_parsed = pd.to_datetime(
        app_values,
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce",
    ).dt.tz_localize(TIMEZONE)
    legacy_parsed = pd.to_datetime(
        raw_timestamps.where(legacy_mask),
        utc=True,
        errors="coerce",
    ).dt.tz_convert(TIMEZONE)

    standardized = pd.Series(
        pd.NaT,
        index=orders.index,
        dtype=f"datetime64[ns, {TIMEZONE}]",
    )
    standardized.loc[app_mask] = app_parsed.loc[app_mask]
    standardized.loc[legacy_mask] = legacy_parsed.loc[legacy_mask]

    invalid = standardized.isna()
    if invalid.any():
        examples = orders.loc[invalid, ["source_system", "created_at"]].head(5)
        raise ValueError(
            f"Found {int(invalid.sum()):,} missing or invalid timestamps. "
            f"Examples:\n{examples.to_string(index=False)}"
        )

    return standardized


def _validate_city_dimensions(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    stores: pd.DataFrame,
) -> pd.Series:
    customer_cities = set(customers["city"].dropna().astype(str).unique())
    store_cities = set(stores["city"].dropna().astype(str).unique())
    if customer_cities != CANONICAL_CITIES:
        raise ValueError(
            "Customer dimension city values do not match the four expected "
            f"canonical cities: {sorted(customer_cities)}"
        )
    if store_cities != CANONICAL_CITIES:
        raise ValueError(
            "Store dimension city values do not match the four expected "
            f"canonical cities: {sorted(store_cities)}"
        )

    canonical_city = _map_city(orders["city"])
    if canonical_city.isna().any():
        unknown = orders.loc[canonical_city.isna(), "city"].drop_duplicates().tolist()
        raise ValueError(f"Unmapped order city values: {unknown}")

    customer_lookup = customers.drop_duplicates("customer_id").set_index(
        "customer_id"
    )["city"]
    store_lookup = stores.drop_duplicates("store_id").set_index("store_id")["city"]
    customer_city = orders["customer_id"].map(customer_lookup)
    store_city = orders["store_id"].map(store_lookup)
    customer_city = _map_city(customer_city)
    store_city = _map_city(store_city)

    has_customer_evidence = customer_city.notna()
    has_store_evidence = store_city.notna()
    no_dimension_evidence = ~(has_customer_evidence | has_store_evidence)
    if no_dimension_evidence.any():
        examples = orders.loc[
            no_dimension_evidence, ["order_id", "customer_id", "store_id", "city"]
        ].head(5)
        raise ValueError(
            "Some orders have no linked customer/store city evidence:\n"
            f"{examples.to_string(index=False)}"
        )

    customer_conflict = has_customer_evidence & customer_city.ne(canonical_city)
    store_conflict = has_store_evidence & store_city.ne(canonical_city)
    conflicts = customer_conflict | store_conflict
    if conflicts.any():
        examples = orders.loc[
            conflicts, ["order_id", "customer_id", "store_id", "city"]
        ].head(5)
        raise ValueError(
            "Order city mapping conflicts with linked dimensions:\n"
            f"{examples.to_string(index=False)}"
        )

    return canonical_city


def _deduplicate_logical_orders(
    orders: pd.DataFrame,
    original_columns: list[str],
) -> tuple[pd.DataFrame, int]:
    if orders["order_id"].isna().any():
        raise ValueError("Cannot deduplicate orders with missing order_id values.")

    transaction_columns = [
        column
        for column in original_columns
        if column not in {"order_id", "source_system", "created_at", "city"}
    ]

    repeated_mask = orders["order_id"].duplicated(keep=False)
    repeated_orders = orders.loc[repeated_mask]
    grouped = repeated_orders.groupby("order_id", sort=False, dropna=False)
    transaction_variation = grouped[transaction_columns].nunique(dropna=False).gt(1)
    timestamp_variation = grouped["created_at_ist"].nunique(dropna=False).gt(1)
    city_variation = grouped["city"].nunique(dropna=False).gt(1)
    conflicting_ids = transaction_variation.any(axis=1) | timestamp_variation | city_variation
    if conflicting_ids.any():
        examples = conflicting_ids[conflicting_ids].index[:10].tolist()
        raise ValueError(
            "Repeated order IDs contain conflicting transaction fields, "
            f"standardized timestamps, or canonical cities: {examples}"
        )

    duplicate_groups = int(grouped.size().gt(1).sum())
    source_systems = orders.drop_duplicates("order_id").set_index("order_id")[
        "source_system"
    ].astype("string")
    repeated_source_systems = grouped["source_system"].agg(
        lambda values: "|".join(sorted(values.dropna().astype(str).unique()))
    )
    source_systems.loc[repeated_source_systems.index] = repeated_source_systems

    representatives = orders.copy()
    representatives["_source_priority"] = np.select(
        [
            representatives["source_system"].eq("app"),
            representatives["source_system"].eq("legacy_pos"),
        ],
        [0, 1],
        default=2,
    )
    representatives["_city_raw_sort"] = representatives["city_raw"].fillna("")
    representatives = representatives.sort_values(
        ["order_id", "_source_priority", "created_at", "_city_raw_sort"],
        kind="mergesort",
    )
    deduplicated = representatives.drop_duplicates("order_id", keep="first").copy()
    deduplicated["source_systems"] = deduplicated["order_id"].map(source_systems)
    deduplicated = deduplicated.drop(
        columns=["_source_priority", "_city_raw_sort"]
    ).reset_index(drop=True)

    return deduplicated, duplicate_groups


def _print_cleaning_summary(
    raw_orders: pd.DataFrame,
    all_orders: pd.DataFrame,
    delivered_orders: pd.DataFrame,
    refunds: pd.DataFrame,
    duplicate_groups: int,
    duplicate_rows_removed: int,
    raw_test_rows: int,
    excluded_test_records: int,
    missing_summary: pd.Series,
    validation_results: dict[str, bool],
) -> None:
    print("\n=== Zippto Night Owl cleaning summary ===")
    print(f"Raw row count: {len(raw_orders):,}")
    print(f"Repeated order_id groups: {duplicate_groups:,}")
    print(f"Duplicate rows removed: {duplicate_rows_removed:,}")
    print(f"Raw test-flagged rows: {raw_test_rows:,}")
    print(f"Unique non-test logical records excluded as tests: {excluded_test_records:,}")
    print(f"Final unique non-test logical records: {len(all_orders):,}")
    print(f"Delivered positive-GMV orders: {len(delivered_orders):,}")
    print(f"Deduplicated non-test refund records: {len(refunds):,}")

    print("\nCity distribution (orders_cleaned_all):")
    print(all_orders["city"].value_counts().sort_index().to_string())

    print("\nMissing values by column (orders_cleaned_all):")
    print(missing_summary[missing_summary.gt(0)].to_string() or "None")

    print("\nValidation results:")
    for check, passed in validation_results.items():
        print(f"{'PASS' if passed else 'FAIL'}: {check}")


def main() -> None:
    missing_files = [name for name in SOURCE_FILES if not (RAW_DIR / name).is_file()]
    if missing_files:
        raise FileNotFoundError(f"Required raw files are missing: {missing_files}")

    raw_hashes_before = _source_hashes()
    raw_orders = pd.read_csv(RAW_DIR / "orders.csv", low_memory=False)
    customers = pd.read_csv(RAW_DIR / "customers.csv", low_memory=False)
    stores = pd.read_csv(RAW_DIR / "stores.csv", low_memory=False)
    original_columns = list(raw_orders.columns)

    required_order_columns = {
        "order_id",
        "customer_id",
        "store_id",
        "city",
        "created_at",
        "source_system",
        "status",
        "gmv",
        "is_test",
    }
    missing_columns = required_order_columns.difference(original_columns)
    if missing_columns:
        raise ValueError(f"orders.csv is missing required columns: {sorted(missing_columns)}")

    orders = raw_orders.copy()
    orders["city_raw"] = orders["city"]
    orders["created_at_ist"] = _parse_timestamps(orders)
    orders["city"] = _validate_city_dimensions(orders, customers, stores)

    deduplicated, duplicate_groups = _deduplicate_logical_orders(
        orders,
        original_columns,
    )
    duplicate_rows_removed = len(raw_orders) - len(deduplicated)
    if duplicate_groups != 3_702:
        raise AssertionError(
            f"Expected 3,702 repeated order_id groups; found {duplicate_groups:,}."
        )

    raw_test_rows = int(raw_orders["is_test"].eq(True).sum())
    excluded_test_records = int(deduplicated["is_test"].eq(True).sum())
    non_test = deduplicated.loc[~deduplicated["is_test"].eq(True)].copy()

    refund_id_mask = non_test["order_id"].astype("string").str.endswith(
        "-R", na=False
    )
    negative_gmv_mask = non_test["gmv"].lt(0)
    if not np.array_equal(refund_id_mask.to_numpy(), negative_gmv_mask.to_numpy()):
        mismatches = non_test.loc[
            refund_id_mask.ne(negative_gmv_mask),
            ["order_id", "status", "gmv"],
        ].head(10)
        raise ValueError(
            "Refund IDs ending in -R and negative-GMV rows do not match exactly:\n"
            f"{mismatches.to_string(index=False)}"
        )

    all_orders = non_test.copy()
    refunds = all_orders.loc[refund_id_mask].copy()
    refunds["original_order_id"] = refunds["order_id"].astype("string").str[:-2]
    delivered_orders = all_orders.loc[
        all_orders["status"].eq("DELIVERED") & all_orders["gmv"].gt(0)
    ].copy()

    original_candidates = all_orders.loc[
        all_orders["gmv"].gt(0), ["order_id"]
    ].drop_duplicates()
    original_ids = set(original_candidates["order_id"].astype(str))
    missing_originals = ~refunds["original_order_id"].astype(str).isin(original_ids)
    if missing_originals.any():
        missing_ids = refunds.loc[missing_originals, "original_order_id"].head(10).tolist()
        raise ValueError(
            "Refunds do not link to positive-GMV original transactions: "
            f"{missing_ids}"
        )

    unique_cities = set(np.unique(all_orders["city"].dropna().to_numpy()))
    invalid_timestamp_count = int(all_orders["created_at_ist"].isna().sum())
    validation_results = {
        "No duplicate order_id in orders_cleaned_all": all_orders["order_id"].is_unique,
        "No duplicate order_id in delivered_orders_clean": delivered_orders[
            "order_id"
        ].is_unique,
        "No duplicate refund ID in refunds_clean": refunds["order_id"].is_unique,
        "Exactly four canonical city names": unique_cities == CANONICAL_CITIES,
        "No invalid timestamps": invalid_timestamp_count == 0,
        "Every refund links to a positive-GMV original": not missing_originals.any(),
    }
    failed_checks = [name for name, passed in validation_results.items() if not passed]
    if failed_checks:
        raise AssertionError(f"Cleaning validation failed: {failed_checks}")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    all_path = PROCESSED_DIR / "orders_cleaned_all.csv"
    delivered_path = PROCESSED_DIR / "delivered_orders_clean.csv"
    refunds_path = PROCESSED_DIR / "refunds_clean.csv"

    all_orders.to_csv(all_path, index=False)
    delivered_orders.to_csv(delivered_path, index=False)
    refunds.to_csv(refunds_path, index=False)

    raw_hashes_after = _source_hashes()
    raw_unchanged = raw_hashes_before == raw_hashes_after
    validation_results["Raw CSV files remain unchanged"] = raw_unchanged
    if not raw_unchanged:
        raise RuntimeError("Raw CSV files changed while the cleaning pipeline was running.")

    missing_summary = all_orders.isna().sum()
    _print_cleaning_summary(
        raw_orders=raw_orders,
        all_orders=all_orders,
        delivered_orders=delivered_orders,
        refunds=refunds,
        duplicate_groups=duplicate_groups,
        duplicate_rows_removed=duplicate_rows_removed,
        raw_test_rows=raw_test_rows,
        excluded_test_records=excluded_test_records,
        missing_summary=missing_summary,
        validation_results=validation_results,
    )
    print("\nSaved outputs:")
    for path in (all_path, delivered_path, refunds_path):
        print(f"- {path.relative_to(PROJECT_ROOT)} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
