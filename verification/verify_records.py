"""
Independent verification script for NYC 311 Service Request Analytics.
Extracts the 10 spot-check records and computes the 2 aggregate cross-checks
directly from the raw CSV export using Python standard library + NumPy.
"""

import csv
from datetime import datetime
from collections import Counter
import numpy as np

DATETIME_FMT = ("%Y-%m-%dT%H:%M:%S.%f", "%m/%d/%Y %I:%M:%S %p", "%Y-%m-%dT%H:%M:%S")

TARGET_KEYS = {
    "69540946", "69549287", "69539413", "69540905", "69541497",
    "69663480", "69551978", "69575397", "69853990", "69559042",
}


def parse_iso(ts_str: str):
    if not ts_str or not ts_str.strip():
        return None
    for fmt in DATETIME_FMT:
        try:
            return datetime.strptime(ts_str.strip(), fmt)
        except ValueError:
            continue
    return None


def run_verification(csv_path: str):
    status_counts = Counter()
    agency_counts = Counter()
    complaint_counts = Counter()
    agency_hours = {}
    complaint_hours = {}
    spot_checks = {}

    total_rows = 0
    seen_keys = set()
    duplicate_keys = 0
    negative_closures = 0
    zero_closures = 0

    with open(csv_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_rows += 1
            ukey = (row.get("unique_key") or row.get("Unique Key")).strip()
            if ukey in seen_keys:
                duplicate_keys += 1
            seen_keys.add(ukey)

            status = (row.get("status") or row.get("Status") or "").strip() or "Missing"
            agency = (row.get("agency") or row.get("Agency") or "").strip()
            ctype = (row.get("complaint_type") or row.get("Problem (formerly Complaint Type)") or "").strip()

            status_counts[status] += 1
            agency_counts[agency] += 1
            complaint_counts[ctype] += 1

            c_dt = parse_iso(row.get("created_date", "") or row.get("Created Date", ""))
            cl_dt = parse_iso(row.get("closed_date", "") or row.get("Closed Date", ""))

            hrs = None
            if c_dt and cl_dt:
                diff_hrs = (cl_dt - c_dt).total_seconds() / 3600.0
                if diff_hrs < 0:
                    negative_closures += 1
                else:
                    if diff_hrs == 0:
                        zero_closures += 1
                    hrs = diff_hrs
                    agency_hours.setdefault(agency, []).append(hrs)
                    complaint_hours.setdefault(ctype, []).append(hrs)

            if ukey in TARGET_KEYS:
                spot_checks[ukey] = {
                    "unique_key": ukey,
                    "agency": agency,
                    "complaint_type": ctype,
                    "status": status,
                    "created_date": row.get("created_date", "") or row.get("Created Date", ""),
                    "closed_date": row.get("closed_date", "") or row.get("Closed Date", ""),
                    "closure_hours": round(hrs, 4) if hrs is not None else None,
                }

    print("=== 10 MANUALLY VERIFIED RECORDS ===")
    for k in [
        "69540946", "69549287", "69539413", "69540905", "69541497",
        "69663480", "69551978", "69575397", "69853990", "69559042",
    ]:
        print(spot_checks.get(k))

    print("\n=== CROSS-CHECK 1: VOLUME & STATUS ===")
    print(f"Total Rows: {total_rows} | Duplicate IDs: {duplicate_keys}")
    print(f"Negative Closures: {negative_closures} | Zero Closures: {zero_closures}")
    for st, cnt in status_counts.most_common():
        print(f"  {st}: {cnt}")

    print("\n=== CROSS-CHECK 2A: TOP 5 AGENCIES ===")
    for ag, cnt in agency_counts.most_common(5):
        arr = np.array(agency_hours.get(ag, []), dtype=float)
        print(f"  {ag}: total={cnt}, valid_n={len(arr)}, mean={arr.mean():.2f}h, median={np.median(arr):.2f}h")

    print("\n=== CROSS-CHECK 2B: TOP 5 COMPLAINT TYPES ===")
    for ct, cnt in complaint_counts.most_common(5):
        arr = np.array(complaint_hours.get(ct, []), dtype=float)
        print(f"  {ct}: total={cnt}, valid_n={len(arr)}, mean={arr.mean():.2f}h, median={np.median(arr):.2f}h")


if __name__ == "__main__":
    run_verification("portal_data_setup/data/nyc311_brooklyn_2026-07.csv")
