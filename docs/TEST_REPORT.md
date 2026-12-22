# DonateWise test report

## Environment

Verified on Windows using Python 3.11.9, Pytest 9.2.0, NumPy 2.4.6 and Matplotlib 3.11.2. Automated chart tests used the Agg backend. Tests and scripted workflows used fictional records, a dedicated test folder or a disposable project copy.

## Results

| Execution | Expected result | Actual result | Status |
| --- | --- | --- | --- |
| python -m pytest -q | Pass registration, validation, transaction, analytics, persistence and output checks | 38 passed | Pass |
| python -m doctest -v validation.py | Convert rupees and hours to exact integer hundredths, including the zero target example | 3 passed | Pass |
| Scripted console workflows | Navigate all 12 main modules, save and restart, exercise donation and delivery actions, and export reports | 7 sessions passed. Local registration reopened successfully, cancellation preserved stock, accepted delivery fulfilled the request, and seven reports and three receipts were exported in the disposable copy | Pass |
| Start Python IDLE with the launcher and select fictional practice mode | Display startup choices, load the fictional dataset and show the 12-option practice menu | Observed startup and the loaded practice menu in the Python 3.11.9 IDLE Shell | Pass |
| Read all eight chart files and visually inspect the target comparison and summary | All files contain PNG data. Each inspected chart shows readable labels and appropriate units | Eight PNG files passed signature checks. Both inspected charts displayed legibly | Pass |
| Inspect an interactive chart window in IDLE | Show a Matplotlib window from the IDLE chart menu | Computer Use was stopped after the practice menu was verified | Pending visual check |
| python -m compileall -q . | Compile all project Python files | Completed successfully | Pass |

Automated scenarios include the full set of requested donor, campaign, donation, inventory, request, distribution, volunteer, analytics and file-storage checks. Output tests also cover sample dataset counts, reports and each receipt type.

## Findings and corrections

The Windows terminal preview misrendered a decorative dash, so the console titles now use a plain hyphen. The first scripted run used outdated campaign submenu numbers. The input sequence was corrected and all seven console runs passed. The full Pytest and Doctest runs completed without failures.

## Remaining limitations

The local store assumes one running writer and uses basic file writes with best-effort recovery. Verification covered valid startup, isolated round trips, malformed records and preservation on a refused write. It did not simulate a process or operating-system crash during a write. The automated suite checks PNG exports without a display. The Matplotlib window shown by the interactive IDLE menu remains unverified.

## Single database update (2026-12-22)

The original results above describe the earlier two-mode version. The startup menu now offers only 1. Open Database and 2. Exit, and the fictional seed records are stored directly in data/.

- All 38 existing test functions passed when invoked directly in a disposable checkout with Python 3.12.16, NumPy 2.3.5 and Matplotlib 3.10.8 (Agg backend). Pytest was not installed in this verification environment, so this was a direct assertion-based run rather than a Pytest invocation.
- All three Doctest examples passed.
- Scripted launch checks confirmed that option 2 exits, invalid option 0 is rejected, and option 1 loads the seeded database. Inside the application, Save data verified the persisted files and option 0 exited.
- Storage tests use tests/work; in-memory tests do not save changes to data/. Run the suite against a clean checkout of the original seeded database.
- The graphical IDLE window was not re-tested in this environment.
