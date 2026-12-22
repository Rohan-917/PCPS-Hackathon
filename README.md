# DonateWise

DonateWise is a local, menu-driven charity donation and volunteer management application for PES University PCPS Level 3 Hackathon **Problem Statement 17**. It tracks donors, campaigns, volunteers, beneficiaries, donated money and goods, requests, deliveries and service hours. Staff can check stock, measure campaign progress, issue acknowledgements and export management reports.

The official requirements are on pages 40–42 of the hackathon PDF. The supplied Python course determines the implementation techniques. See the [requirements matrix](docs/REQUIREMENTS_MATRIX.md) and [syllabus mapping](docs/SYLLABUS_MAPPING.md).

## Run in Python IDLE

1. Use Python 3.11 with IDLE installed. The version used for verification was Python 3.11.9.
2. For charts and the test suite, open PowerShell in the DonateWise folder and install the pinned packages. These commands also start IDLE using the same virtual environment.

       python -m venv .venv
       .\.venv\Scripts\python.exe -m pip install -r requirements.txt
       .\.venv\Scripts\python.exe -m idlelib

3. In IDLE, open **main.py** and choose **Run → Run Module** or press **F5**. Enter choices in the IDLE Shell.
4. Choose **1. Open Database** to load the local database or **2. Exit** to quit.

The core application runs with the Python standard library. NumPy provides donation statistics when installed, Matplotlib provides charts, and Pytest runs the test suite. Once dependencies are available, the application runs offline. From a terminal, run `python main.py` with **DonateWise** as the current folder.

## Demonstration and exports

The local database in `data/` is prepopulated with 15 fictional donors, five campaigns, 10 volunteers, 10 beneficiaries, 30 monetary donations, 20 item donations, 15 requests, 15 distributions, 10 assignments, 20 service entries and five item targets. Every accepted change is saved permanently to the same CSV and JSON files.

Use **10 → 9** to create PNG charts, or **11** to view and export the seven management reports. Reports are written as a text file plus one CSV per section under `reports/exports/`. Charts are written under `reports/charts/`. Accepted donations and distributions generate acknowledgements under `reports/receipts/`. Repeating an export with the same name refreshes that output.

## Project layout

| Path | Contents |
| --- | --- |
| main.py, menus.py | Launcher and numbered console workflows |
| constants.py, models.py, validation.py, storage.py | Schemas, record operations, validation and persistence |
| donors.py through distribution.py | Charity registration and transaction rules |
| analytics.py, visualization.py, reports.py, receipts.py | Analytics, charting, reports and receipts |
| data/ | Single persistent CSV/JSON database, initially seeded with fictional records |
| reports/ | Chart, receipt and report output folders |
| tests/ | Pytest cases with isolated output in tests/work |
| docs/ | [User guide](docs/USER_GUIDE.md), [architecture](docs/ARCHITECTURE.md), [algorithms](docs/ALGORITHMS.md), [data dictionary](docs/DATA_DICTIONARY.md), traceability and [test report](docs/TEST_REPORT.md) |

## Testing

Run tests in a clean checkout of the seeded project, not a database modified during normal use. Tests keep changes in memory or in `tests/work/`. From the DonateWise project folder, run the following after installing requirements. If you created the virtual environment, use ` .\.venv\Scripts\python.exe ` wherever the examples say `python`.

```powershell
$env:MPLBACKEND = "Agg"
python -m pytest -q
python -m doctest -v validation.py
Remove-Item Env:MPLBACKEND
```

## Implementation limits

The console is intended for a single local operator. Staff share the same local menu. Payment modes are descriptive fields and receipts are application-generated charity records. CSV and JSON use ordinary validated file writes with best-effort restoration on errors. Keep backups of the complete data folder and stop the application before restoring it. Local storage and exports are plain files. Use consistent units within each stock balance and choose the correct item/unit group when comparing quantities.
