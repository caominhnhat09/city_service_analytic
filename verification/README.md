# City Service Request Analytics (NYC 311 — Brooklyn, July 2026)

An offline Python analytics pipeline and static reporting dashboard that ingests NYC 311 Service Request data, audits data quality, ranks complaint types and responding agencies, computes closure-time statistics, and generates visual plots and summary CSV exports.

---

## 1. Project Overview & Tech Stack
* **Dataset Slice:** NYC 311 Service Requests (`nyc311_brooklyn_2026-07_2.csv`) — Borough: `BROOKLYN`, Created Date Window: `2026-07-01` to `2026-07-31` (`104,867` records).
* **Official Source:** [NYC Open Data — 311 Service Requests](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9)
* **Environment & Dependencies:**
  * Python `3.11+` (standard library: `csv`, `datetime`, `argparse`, `collections`, `dataclasses`)
  * `NumPy` (closure-time percentiles, mean, median, and statistical aggregations)
  * `Matplotlib` (offline multi-plot dashboard and analytical charts)
* **Offline Execution:** Once the filtered CSV is downloaded from the NYC Open Data portal, the entire analysis, CLI filtering, CSV export, and chart generation run 100% offline.

---

## 2. Setup & Installation

1. **Clone the repository and navigate to the project root:**
   ```bash
   git clone <your-repo-url>
   cd city-service-request-analytics
   ```

2. **Verify Python 3.11+ and install required packages (`NumPy` and `Matplotlib`):**
   ```bash
   python --version
   pip install numpy matplotlib
   ```

3. **Place the raw dataset in `data/`:**
   Ensure `nyc311_brooklyn_2026-07_2.csv` is saved inside the `data/` directory (see `DATA_SOURCE.md` for exact portal filter reproduction steps).

---

## 3. Usage & Command-Line Interface (CLI)

### Run Full Offline Analysis (Default Dataset)
```bash
python src/main.py --input data/nyc311_brooklyn_2026-07_2.csv --outdir outputs/
```

### Filter by Specific Agency or Complaint Type
The CLI supports configurable filtering by `--agency` and/or `--complaint-type`:
```bash
# Filter by responding agency (e.g., NYPD, HPD, DSNY, DEP, DPR)
python src/main.py --input data/nyc311_brooklyn_2026-07_2.csv --agency NYPD

# Filter by complaint/problem type
python src/main.py --input data/nyc311_brooklyn_2026-07_2.csv --complaint-type "Illegal Parking"

# Combine filters
python src/main.py --input data/nyc311_brooklyn_2026-07_2.csv --agency DSNY --complaint-type "Missed Collection"
```

---

## 4. Key Functional Features & Data Rules

* **OOP Data Modeling (`models.py`):** Each CSV row is parsed into a structured `RequestRecord` object encapsulating `unique_key`, `created_date`, `closed_date`, `agency`, `complaint_type`, `status`, and `borough`, with methods to validate timestamps and compute closure duration in hours.
* **Status Categorization:** Records are explicitly partitioned into:
  * **Closed:** `99,069` records (`94.47%`)
  * **Open / Active (`Open`, `In Progress`, `Assigned`, `Started`, `Pending`):** `5,795` records (`5.53%`)
  * **Missing / Unspecified Status:** `3` records (`0.003%`)
* **Strict Closure-Time Computation:** Closure-time statistics (mean, median, min, max, IQR) are computed **only** when both `created_date` and `closed_date` parse cleanly and satisfy `closed_date >= created_date` (`n = 99,555`).
* **Data Quality & Anomaly Detection:**
  * Checks for duplicate `unique_key` IDs (`0` duplicates found).
  * Flags malformed timestamps (`0` found) and negative closure durations (`11` records where `closed_date < created_date`, e.g., `unique_key = 69575397`) in the quality report.
  * Detects status/timestamp mismatches (e.g., `unique_key = 69853990`, marked `Closed` with a blank `closed_date`).
* **Comparative Breakdowns & Visual Dashboard:** Generates at least four Matplotlib plots comparing top complaint types, agency volumes, closure-time distributions across agencies, and daily/weekly request trends across July 2026.

---

## 5. Provenance & Quality Assurance

* **`DATA_SOURCE.md`:** Documents the exact NYC Open Data Socrata/portal filter parameters (`Borough = BROOKLYN`, `Created Date between 2026-07-01T00:00:00 and 2026-07-31T23:59:59`) and provenance screenshot.
* **`verification/VALIDATION.md`:** Contains the full QA audit, including **10 manually verified request records** (covering standard closed tickets, open/in-progress tickets, `Unspecified` status, zero-second closures, negative-duration anomalies, and embedded commas in text fields) and **2 aggregate cross-checks** reconciling total volumes, status counts, and agency/complaint closure metrics against independent CSV calculations (`0` variance).
 