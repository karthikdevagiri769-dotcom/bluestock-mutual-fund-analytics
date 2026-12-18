"""Fetch current NAV history for the six requested AMFI scheme codes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests


ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
SCHEMES = {
    "125497": "HDFC Top 100 Direct",
    "119551": "SBI Bluechip",
    "120503": "ICICI Bluechip",
    "118632": "Nippon Large Cap",
    "119092": "Axis Bluechip",
    "120841": "Kotak Bluechip",
}
API_URL = "https://api.mfapi.in/mf/{scheme_code}"


def fetch_scheme(scheme_code: str, scheme_name: str) -> tuple[Path, dict[str, object]]:
    response = requests.get(API_URL.format(scheme_code=scheme_code), timeout=30)
    response.raise_for_status()
    payload = response.json()
    records = payload.get("data")
    if not isinstance(records, list) or not records:
        raise ValueError(f"MFAPI returned no NAV records for {scheme_code} ({scheme_name}).")

    frame = pd.DataFrame(records)
    required = {"date", "nav"}
    if not required.issubset(frame.columns):
        raise ValueError(f"Unexpected MFAPI data columns for {scheme_code}: {list(frame.columns)}")
    output = RAW_DIR / f"live_nav_{scheme_code}.csv"
    frame.to_csv(output, index=False)
    meta = payload.get("meta", {})
    actual_name = str(meta.get("scheme_name", "Unknown scheme"))
    print(f"{scheme_code} | requested label: {scheme_name} | API scheme: {actual_name} | {len(frame):,} records | {frame.iloc[0]['date']} to {frame.iloc[-1]['date']} | {output.relative_to(ROOT)}")
    expected_terms = _label_terms(scheme_name)
    actual_lower = actual_name.lower()
    if not (expected_terms and all(term in actual_lower for term in expected_terms)):
        print(f"  WARNING: the API metadata does not match the requested scheme label for code {scheme_code}.")
    if meta:
        print(f"  API metadata: {meta}")
    return output, meta


def _label_terms(label: str) -> list[str]:
    return [term.lower() for term in label.split() if len(term) > 2 and term.lower() not in {"fund", "direct"}]


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    validation_rows: list[dict[str, str]] = []
    for code, name in SCHEMES.items():
        output, meta = fetch_scheme(code, name)
        # The output CSV intentionally retains MFAPI's raw date/nav columns.
        expected_terms = _label_terms(name)
        api_name = str(meta.get("scheme_name", ""))
        validation_rows.append({
            "requested_code": code,
            "requested_label": name,
            "api_scheme_name": api_name,
            "api_fund_house": str(meta.get("fund_house", "")),
            "name_match": str(bool(expected_terms) and all(term in api_name.lower() for term in expected_terms)),
            "raw_csv": str(output.relative_to(ROOT)),
        })
    report = pd.DataFrame(validation_rows)
    report.to_csv(ROOT / "reports" / "live_nav_code_validation.csv", index=False)
    print(f"\nWrote reports/live_nav_code_validation.csv")


if __name__ == "__main__":
    main()

