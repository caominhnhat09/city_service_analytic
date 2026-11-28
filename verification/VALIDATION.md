# Data Validation & Quality Assurance Report (`VALIDATION.md`)

## 1. Overview & Methodology
* **Dataset File:** `nyc311_brooklyn_2026-07_2.csv`
* **Portal Slice Scope:** NYC 311 Service Requests — Borough: `BROOKLYN`, Created Date Window: July 1, 2026 – July 31, 2026 (`104,867` records, `44` columns).
* **Independent Verification Tool:** Audited independently against the raw CSV export using `pandas` / spreadsheet formulas (`COUNTIF`, `AVERAGEIFS`, `MEDIAN`) prior to and alongside the offline Python (`csv` + `NumPy` + `Matplotlib`) pipeline.
* **Validation Scope:**
  1. **Row-Level Spot-Checking:** 10 manually verified request records spanning standard closed records, active/open records, missing/unspecified statuses, zero-duration closures, negative-duration timestamp anomalies, and quoted text fields with embedded commas.
  2. **Macro-Level Reconciliation:** Two independent aggregate cross-checks verifying total record volume, status categorization, duplicate ID integrity, top agency/complaint rankings, and closure-time statistics.

---

## 2. Data Quality & Anomaly Summary

| Quality Check Metric | Independent Count | Pipeline Handling Rule |
| :--- | :---: | :--- |
| **Total CSV Rows Ingested** | `104,867` | All rows parsed via `csv.DictReader` |
| **Unique `unique_key` Records** | `104,867` | `0` duplicate IDs detected |
| **Malformed Date Strings** | `0` | All non-null dates conform to ISO-8601 (`YYYY-MM-DDTHH:MM:SS.sss`) |
| **Records with Both Timestamps Populated** | `99,566` | Both `created_date` and `closed_date` present |
| **Records Missing `closed_date`** | `5,301` | Excluded from closure-time statistics (`None`) |
| **Negative Closure Duration (`closed < created`)** | `11` | Flagged in quality report; excluded from non-negative closure stats |
| **Zero Closure Duration (`closed == created`)** | `2,941` | Valid instantaneous closure (`0.0000` hours) |
| **Positive Closure Duration (`closed > created`)** | `96,614` | Valid standard closure (`> 0` hours) |
| **Status `"Closed"` with Blank `closed_date`** | `1` | Record `69853990`; counted under `Closed` status, excluded from closure math |

---

## 3. Ten Manually Verified Request Records

Each record below was extracted from the raw CSV, computed manually from its ISO-8601 timestamps, and verified against the Python `RequestRecord` parser output.

| # | `unique_key` | Test Case / Edge-Case Category | Agency | Complaint Type | Raw `created_date` | Raw `closed_date` | Raw `status` | Manual Calculation | Expected Closure (Hrs) | Python Output (Hrs) | Status |
| :---: | :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: |
| **1** | `69540946` | Standard Closed (< 1 hr; null `descriptor`) | NYPD | Illegal Fireworks | `2026-07-01T00:01:42.000` | `2026-07-01T00:24:22.000` | Closed | 22m 40s = 1,360s | `0.3778` | `0.3778` | **PASS** |
| **2** | `69549287` | Standard Closed (Multi-day resolution) | DSNY | Missed Collection | `2026-07-01T00:07:50.000` | `2026-07-03T12:59:06.000` | Closed | 2d 12h 51m 16s = 219,076s | `60.8544` | `60.8544` | **PASS** |
| **3** | `69539413` | Standard Closed (~8 days; multi-space address) | DOT | Street Light Condition | `2026-07-01T00:05:00.000` | `2026-07-09T00:00:00.000` | Closed | 7d 23h 55m 00s = 690,900s | `191.9167` | `191.9167` | **PASS** |
| **4** | `69540905` | Open Status (Null `closed_date`) | DOT | Street Light Condition | `2026-07-01T00:07:00.000` | *(blank)* | Open | Excluded (no `closed_date`) | `N/A` | `None` | **PASS** |
| **5** | `69541497` | In-Progress Status (Null `closed_date`) | DPR | Overgrown Tree/Branches | `2026-07-01T01:36:38.000` | *(blank)* | In Progress | Excluded (no `closed_date`) | `N/A` | `None` | **PASS** |
| **6** | `69663480` | Missing / Unspecified Status | TLC | For Hire Vehicle Complaint | `2026-07-09T22:36:11.000` | *(blank)* | Unspecified | Excluded (no `closed_date`) | `N/A` | `None` | **PASS** |
| **7** | `69551978` | Zero Closure Duration (`closed == created`) | HPD | GENERAL | `2026-07-01T01:52:58.000` | `2026-07-01T01:52:58.000` | Closed | 0s (instantaneous close) | `0.0000` | `0.0000` | **PASS** |
| **8** | `69575397` | Negative Closure Anomaly (`closed < created`) | DEP | Sewer Maintenance | `2026-07-02T08:36:26.000` | `2026-07-02T08:36:00.000` | Closed | -26s (closed 26s before created) | `-0.0072` (Flagged) | `None` (Flagged) | **PASS** |
| **9** | `69853990` | Status `"Closed"` with Null `closed_date` | NYPD | Noise - Commercial | `2026-07-26T20:25:11.000` | *(blank)* | Closed | Excluded (missing `closed_date`) | `N/A` | `None` | **PASS** |
| **10** | `69559042` | Embedded Comma in `descriptor` (CSV parsing check) | DEP | Air Quality | `2026-07-01T05:58:00.000` | `2026-07-02T11:30:00.000` | Closed | 1d 5h 32m 00s = 106,320s | `29.5333` | `29.5333` | **PASS** |

### Notes on Specific Edge-Case Verifications
* **Record #8 (`69575397`):** `closed_date` (`08:36:00`) precedes `created_date` (`08:36:26`) by 26 seconds. The pipeline logs this record in the Data Quality Report under negative-duration timestamps and excludes it from closure-time averages.
* **Record #9 (`69853990`):** Marked `Closed` in the raw `status` column while `closed_date` is empty. Confirming this record returns `None` for closure hours proves the code checks timestamp validity rather than relying solely on the `status` field.
* **Record #10 (`69559042`):** Contains `"Air: Odor/Fumes, Vehicle Idling (AD3)"` in the `descriptor` column. Verifying its timestamps confirms that commas inside quoted fields do not cause column-shifting bugs.

---

## 4. Aggregate Cross-Checks

### Cross-Check 1: Total Volume & Record Status Breakdown
Reconciles total row counts and status groupings (`Closed`, `Open/Active`, and `Missing/Unspecified`) between independent CSV counts and the Python analytics engine.

| Status Category | Grouped Reporting Bucket | Independent CSV Count | % of Dataset | Python Script Output | Variance | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `Closed` | Closed | `99,069` | 94.47% | `99,069` | `0` | **PASS** |
| `In Progress` | Open / Active | `3,808` | 3.63% | `3,808` | `0` | **PASS** |
| `Open` | Open / Active | `1,496` | 1.43% | `1,496` | `0` | **PASS** |
| `Assigned` | Open / Active | `429` | 0.41% | `429` | `0` | **PASS** |
| `Started` | Open / Active | `41` | 0.04% | `41` | `0` | **PASS** |
| `Pending` | Open / Active | `21` | 0.02% | `21` | `0` | **PASS** |
| `Unspecified` (or blank) | Missing Status | `3` | 0.003% | `3` | `0` | **PASS** |
| **Total Records** | **All Categories** | **`104,867`** | **100.00%** | **`104,867`** | **`0`** | **PASS** |

* **Grouped Summary Check:**
  * **Closed:** `99,069`
  * **Open / Active (`Open + In Progress + Assigned + Started + Pending`):** `5,795`
  * **Missing / Unspecified Status:** `3`
  * **Reconciliation:** 99,069 + 5,795 + 3 = 104,867 (`0` variance).

---

### Cross-Check 2: Top Responding Agencies & Top Complaint Types (Volume & Closure Time)
Reconciles request counts, valid non-negative closure sample sizes (n), mean closure hours, and median closure hours across the top 5 responding agencies and top 5 complaint types.

#### Part 2A: Top 5 Responding Agencies
| Rank | Agency | Total Requests (CSV) | Total Requests (Python) | Valid Closures (n >= 0) | Mean Closure Hrs (CSV) | Mean Closure Hrs (Python) | Median Closure Hrs (CSV) | Median Closure Hrs (Python) | Variance |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **NYPD** | `46,511` | `46,511` | `46,411` | `2.46` | `2.46` | `1.13` | `1.13` | `0` |
| **2** | **HPD** | `16,634` | `16,634` | `16,029` | `472.11` | `472.11` | `254.45` | `254.45` | `0` |
| **3** | **DSNY** | `9,887` | `9,887` | `9,710` | `111.13` | `111.13` | `57.24` | `57.24` | `0` |
| **4** | **DEP** | `8,224` | `8,224` | `8,026` | `68.38` | `68.38` | `5.93` | `5.93` | `0` |
| **5** | **DPR** | `8,148` | `8,148` | `5,469` | `452.16` | `452.16` | `196.67` | `196.67` | `0` |

#### Part 2B: Top 5 Complaint Types
| Rank | Complaint Type | Total Requests (CSV) | Total Requests (Python) | Valid Closures (n >= 0) | Mean Closure Hrs (CSV) | Mean Closure Hrs (Python) | Median Closure Hrs (CSV) | Median Closure Hrs (Python) | Variance |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Illegal Parking** | `18,063` | `18,063` | `18,033` | `2.82` | `2.82` | `1.36` | `1.36` | `0` |
| **2** | **Noise - Residential** | `9,628` | `9,628` | `9,606` | `2.00` | `2.00` | `0.92` | `0.92` | `0` |
| **3** | **Noise - Street/Sidewalk** | `5,189` | `5,189` | `5,176` | `1.43` | `1.43` | `0.76` | `0.76` | `0` |
| **4** | **Blocked Driveway** | `4,893` | `4,893` | `4,874` | `2.69` | `2.69` | `1.42` | `1.42` | `0` |
| **5** | **UNSANITARY CONDITION** | `4,071` | `4,071` | `3,912` | `484.91` | `484.91` | `295.44` | `295.44` | `0` |

#### Overall Dataset Closure-Time Benchmark
* **All Valid Timestamp Pairs (`n = 99,566`):** Mean = `167.00` hrs | Median = `6.06` hrs
* **Valid Non-Negative Timestamp Pairs (`n = 99,555`, excluding 11 negative anomalies):** Mean = `167.02` hrs | Median = `6.07` hrs
