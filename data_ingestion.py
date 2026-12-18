"""Inspect the ten provided mutual-fund CSV datasets and report data quality."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"
DATASETS = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def _value_list(frame: pd.DataFrame, column: str) -> list[Any]:
    if column not in frame.columns:
        return []
    return sorted(frame[column].dropna().astype(str).unique().tolist())


def main() -> None:
    loaded: dict[str, pd.DataFrame] = {}
    anomalies: list[str] = []

    for filename in DATASETS:
        path = RAW_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Required dataset is missing: {path}")
        frame = pd.read_csv(path)
        loaded[filename] = frame
        print(f"\n{'=' * 88}\n{filename}")
        print(f"shape: {frame.shape}")
        print("dtypes:\n", frame.dtypes.to_string())
        print("head:\n", frame.head().to_string(index=False))

        duplicate_rows = int(frame.duplicated().sum())
        missing_cells = int(frame.isna().sum().sum())
        if duplicate_rows:
            anomalies.append(f"{filename}: {duplicate_rows:,} duplicate rows.")
        if missing_cells:
            by_column = frame.isna().sum()
            detail = ", ".join(f"{col}={int(n):,}" for col, n in by_column.items() if n)
            if filename == "04_monthly_sip_inflows.csv" and detail.startswith("yoy_growth_pct="):
                anomalies.append(f"{filename}: {missing_cells:,} missing yoy_growth_pct values; these occur before a full prior-year comparison is available ({detail}).")
            else:
                anomalies.append(f"{filename}: {missing_cells:,} missing cells ({detail}).")

    master = loaded["01_fund_master.csv"]
    nav = loaded["02_nav_history.csv"]
    print("\nUnique fund houses:", _value_list(master, "fund_house"))
    print("Unique categories:", _value_list(master, "category"))
    print("Unique sub-categories:", _value_list(master, "sub_category"))
    print("Unique risk categories:", _value_list(master, "risk_category"))
    print("Unique scheme risk grades:", _value_list(loaded["07_scheme_performance.csv"], "risk_grade"))
    code_lengths = sorted(master["amfi_code"].dropna().astype(str).str.len().unique().tolist())
    print("Observed AMFI code digit lengths in fund_master:", code_lengths)

    master_codes = set(master["amfi_code"].dropna().astype(str).str.strip())
    nav_codes = set(nav["amfi_code"].dropna().astype(str).str.strip())
    missing_codes = sorted(master_codes - nav_codes)
    extra_codes = sorted(nav_codes - master_codes)
    print(f"\nAMFI validation: {len(master_codes) - len(missing_codes)}/{len(master_codes)} fund_master codes found in nav_history")
    if missing_codes:
        anomalies.append("AMFI codes in fund_master absent from nav_history: " + ", ".join(missing_codes))
    if extra_codes:
        anomalies.append("AMFI codes in nav_history absent from fund_master: " + ", ".join(extra_codes))

    if "nav" in nav:
        invalid_nav = int((pd.to_numeric(nav["nav"], errors="coerce") <= 0).sum())
        if invalid_nav:
            anomalies.append(f"02_nav_history.csv: {invalid_nav:,} NAV values are zero or negative.")
    transactions = loaded["08_investor_transactions.csv"]
    transaction_codes = set(transactions["amfi_code"].dropna().astype(str).str.strip())
    transaction_codes_not_in_master = sorted(transaction_codes - master_codes)
    print(f"Investor transaction AMFI codes absent from fund_master: {len(transaction_codes_not_in_master)} unique codes")
    if transaction_codes_not_in_master:
        anomalies.append(
            f"08_investor_transactions.csv: {len(transaction_codes_not_in_master):,} unique AMFI codes are not in the 40-row fund_master sample; transaction joins to fund metadata will be incomplete."
        )
    if "amount_inr" in transactions:
        invalid_amounts = int((pd.to_numeric(transactions["amount_inr"], errors="coerce") <= 0).sum())
        if invalid_amounts:
            anomalies.append(f"08_investor_transactions.csv: {invalid_amounts:,} transaction amounts are zero or negative.")

    live_validation_path = REPORT_DIR / "live_nav_code_validation.csv"
    if live_validation_path.exists():
        live_validation = pd.read_csv(live_validation_path, dtype=str)
        if "name_match" in live_validation.columns:
            mismatches = live_validation[live_validation["name_match"].str.lower() != "true"]
            for _, row in mismatches.iterrows():
                anomalies.append(
                    f"MFAPI code {row['requested_code']} was labelled {row['requested_label']!r}, but API metadata identifies {row['api_scheme_name']!r} ({row['api_fund_house']}); verify before using the fetched NAV."
                )

    notes = [
        f"AMFI scheme codes are identifiers (observed digit lengths here: {', '.join(map(str, code_lengths))}). Treat them as strings for joins and do not assume the digits encode the fund house or category.",
        "The supplied investor_transactions dataset is synthetic per the accompanying project brief; use it for practice analysis, not as real customer activity.",
    ]
    report = [
        "# Day 1 Data Quality Summary",
        "",
        "## Dataset inventory",
        "",
        "| Dataset | Rows | Columns | Duplicate rows | Missing cells |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, frame in loaded.items():
        report.append(f"| `{name}` | {len(frame):,} | {len(frame.columns)} | {int(frame.duplicated().sum()):,} | {int(frame.isna().sum().sum()):,} |")
    report += ["", "## AMFI code validation", "", f"- Unique codes in fund master: {len(master_codes):,}", f"- Unique codes in NAV history: {len(nav_codes):,}", f"- Fund master codes missing from NAV history: {len(missing_codes):,}", f"- Unique transaction codes absent from fund master: {len(transaction_codes_not_in_master):,}"]
    report.append(f"- Observed AMFI code digit lengths: {', '.join(map(str, code_lengths))}")
    if missing_codes:
        report.append("- Missing codes: " + ", ".join(missing_codes))
    report += ["", "## Anomalies", ""]
    report.extend(f"- {item}" for item in anomalies) if anomalies else report.append("- No duplicate, missing-value, AMFI-code, or basic numeric anomalies detected by this pass.")
    report += ["", "## Interpretation notes", ""]
    report.extend(f"- {item}" for item in notes)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / "data_quality_summary.md"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\nAnomalies:")
    print("\n".join(f"- {item}" for item in anomalies) if anomalies else "- None detected by the configured checks.")
    print(f"\nWrote {report_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

