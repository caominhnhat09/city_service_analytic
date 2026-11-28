# Data Validation & Quality Assurance Guide (`verification/`)

This directory contains the independent Quality Assurance (QA) audit, spreadsheet cross-checks, and standalone Python verification script used to validate our NYC 311 Service Request analytics pipeline against the raw exported dataset (`nyc311_brooklyn_2026-07_2.csv`).

---

## 1. Directory Contents

* **`verify_records.py`**: Standalone Python verification script (built with Python's standard `csv` module and `NumPy`) that parses the raw CSV independently of the main application to extract the 10 spot-check records and compute aggregate cross-check totals.
* **`VALIDATION.md`**: Complete QA audit report documenting the 10 manually verified request records, data-quality anomaly counts, and the 2 aggregate cross-check reconciliation tables.
* **`verification_summary.xlsx`**: Independent Excel workbook containing the 10 manual spot-check records and aggregate reconciliation tables with spreadsheet formulas for visual inspection.
* **`README.md`**: Documentation explaining the validation workflow and how `verify_records.py` operates.

---

## 2. How `verify_records.py` Works

The verification script (`verify_records.py`) acts as an independent ground-truth check on `nyc311_brooklyn_2026-07_2.csv`. Rather than reusing classes from `src/`, it implements a self-contained, single-pass streaming reader to prevent shared logic bugs from masking errors.

### Step-by-Step Execution Flow

1. **Streaming CSV Ingestion (`csv.DictReader`)**
   * Opens the raw CSV in UTF-8 mode and iterates row by row without loading the entire 104,867-row dataset into memory at once.
   * Uses `csv.DictReader` to respect RFC-4180 quoted fields (preventing column shifts when `descriptor` or `resolution_description` fields contain embedded commas, such as `unique_key = 69559042`).

2. **Duplicate ID & Status Auditing**
   * Tracks every `unique_key` inside a Python `set` (`seen_keys`) to verify `O(1)` uniqueness across all `104,867` rows (`0` duplicates found).
   * Counts raw `status` strings using `collections.Counter`, normalizing blank strings to `"Missing"` while preserving explicit `"Unspecified"` entries (`3` records).

3. **ISO-8601 Timestamp Parsing & Anomaly Filtering (`parse_iso`)**
   * Parses `created_date` and `closed_date` strings against the strict format `%Y-%m-%dT%H:%M:%S.%f`.
   * Computes exact closure duration in hours:
     $$\text{Closure Hours} = \frac{(\text{closed\_date} - \text{created\_date}).\text{total\_seconds}()}{3600.0}$$
   * **Edge-Case Rules:**
     * If either timestamp is missing/blank (`5,301` rows, including `Closed` record `69853990`), closure duration is set to `None` and excluded from timing statistics.
     * If `diff_hrs < 0` (`11` rows where `closed_date` precedes `created_date`, such as `69575397`), the script increments `negative_closures` and excludes the anomaly from valid closure averages.
     * If `diff_hrs == 0` (`2,941` instantaneous closures, such as `69551978`), the record is retained as a valid `0.0000`-hour closure.

4. **Targeted Spot-Check Extraction (`TARGET_KEYS`)**
   * Whenever a row's `unique_key` matches one of the 10 pre-selected audit IDs (`69540946`, `69549287`, `69539413`, `69540905`, `69541497`, `69663480`, `69551978`, `69575397`, `69853990`, `69559042`), the script captures its raw fields and computed `closure_hours` (rounded to 4 decimal places) for direct comparison against manual calculations.

5. **Aggregate Cross-Check Computation (`NumPy`)**
   * Accumulates valid non-negative closure durations (`n >= 0`) per `agency` and per `complaint_type`.
   * Converts each group's list of durations into a `NumPy` `float` array to compute exact sample counts (`valid_n`), arithmetic means (`arr.mean()`), and medians (`np.median(arr)`) for the top 5 agencies and top 5 complaint types.

---

## 3. How to Run the Verification Script

1. **Prerequisites:** Python `3.11+` and `NumPy`:
   ```bash
   pip install numpy
   ```

2. **Execute from the project root:**
   *(Ensure `data/nyc311_brooklyn_2026-07_2.csv` is in place, or update the file path at the bottom of `verify_records.py`.)*
   ```bash
   python verification/verify_records.py
   ```

3. **Expected Console Output:**
   * **Section 1 (`10 MANUALLY VERIFIED RECORDS`):** Prints the parsed dictionary and computed `closure_hours` for all 10 audit `unique_key` IDs so you can verify `0` discrepancy against Section 3 of `VALIDATION.md`.
   * **Section 2 (`CROSS-CHECK 1: VOLUME & STATUS`):** Prints total rows (`104,867`), duplicate ID count (`0`), negative/zero closure counts (`11` / `2,941`), and exact counts per status category.
   * **Section 3 (`CROSS-CHECK 2A & 2B`):** Prints total volume, valid closure sample size (`valid_n`), mean closure hours, and median closure hours for the top 5 responding agencies (`NYPD`, `HPD`, `DSNY`, `DEP`, `DPR`) and top 5 complaint types (`Illegal Parking`, `Noise - Residential`, `Noise - Street/Sidewalk`, `Blocked Driveway`, `UNSANITARY CONDITION`).