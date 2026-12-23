# NYC 311 City Service Request Analytics: Portal / Data Setup

This folder covers the **Portal/data setup** part of project 6. It delivers the documented,
reproducible dataset and the environment for team to build on.

## Contents

| Path | Purpose |
|---|---|
| `config/dataset_config.json` | Single source of truth: dataset ID, filters, CSV path, required columns |
| `DATA_SOURCE.md` | Official source, exact filters, export facts, limitations (fill in `[]`) |
| `PORTAL_FILTER_STEPS.md` | Step-by-step export instructions |
| `scripts/build_export_url.py` | Prints the exact SoQL filter and export URL from the config |
| `scripts/verify_dataset.py` | Confirms the CSV matches the documented filters (row count, SHA-256, date range, rows outside filters) and writes the provenance manifest |
| `provenance/` | Screenshot or saved filter description and `dataset_manifest.json` |
| `data/` | The exported CSV |

## Workflow

```
# suggest connecting to an American VPN to access to the Web portal and Socrata API if necessary


python portal_data_setup/scripts/build_export_url.py        # or follow docs/PORTAL_FILTER_STEPS.md
# download the CSV into data/ and add the screenshot or filter description to provenance/
# if running this program in the future and exporting, downloading CSV; the raw data can be different. Follow the rules in the section below.


python portal_data_setup/scripts/verify_dataset.py
# copy the measured values into DATA_SOURCE.md
```


## Rules the team must follow

- Never invent, edit by hand, or replace data silently
- Any change to the slice (including exporting data in different times) means: update the config if necessary, re-export, re-verify, update `DATA_SOURCE.md` and tell team members to adjust their works if necessary.
