# Problem Statement 17 requirements matrix

The numbered requirements are from pages 40–41 of the PCPS Hackathon PDF. Page 42 describes the expected programming concepts. Each row maps to application code and executed verification.

| ID | Requirement | Implementation | Verification | Status |
| --- | --- | --- | --- | --- |
| A1 | Register donors with ID, name, contact, email and category | donors.add_donor, validation.record_values | test_donors | Complete |
| A2 | Create campaigns with ID, name, objective, dates, target and status | campaigns.add_campaign, models.Records.change_master | test_campaigns | Complete |
| A3 | Register volunteers with ID, name, contact, skill and availability | volunteers.add_volunteer | test_volunteers | Complete |
| A4 | Maintain beneficiary ID, name, location, contact person and support category | beneficiaries.add_beneficiary, models.Records.change_master | test_beneficiaries | Complete |
| A5 | Display, search, update and delete four master types | menus.masters_menu, models.search, models.Records.change_master, models.Records.delete_master | test_donors, test_beneficiaries, console smoke test | Complete |
| A6 | Classify campaigns in all five categories | constants.CATEGORIES, validation.choice | test_campaigns, test_outputs sample count | Complete |
| B1 | Record monetary donations and payment modes | donations.record_donation | test_donations | Complete |
| B2 | Record item donations with category, quantity, unit and date | donations.record_donation | test_donations, test_inventory | Complete |
| B3 | Maintain inventory and update stock after donation | inventory.stock, menus.take_donation | test_inventory | Complete |
| B4 | Record beneficiary requests | requests.add_request | test_requests | Complete |
| B5 | Record distributions with beneficiary, goods, date and volunteer | distribution.distribute, menus.delivery | test_distribution | Complete |
| B6 | Assign volunteers and record hours | volunteers.assign, volunteers.log_hours | test_volunteers | Complete |
| B7 | Measure progress against monetary and item targets | campaigns.progress, campaigns.set_item_target | test_campaigns | Complete |
| B8 | Generate donation acknowledgements and delivery receipts | receipts.receipt_text, receipts.write_receipt, menus.receipt | test_outputs.test_all_receipt_types | Complete |
| C1 | Total donations by campaign and donor category | analytics.monetary_breakdown | test_analytics.test_monetary_totals_and_rankings | Complete |
| C2 | Rank top three campaigns by donation value or compatible item quantity | analytics.campaign_rankings | test_analytics | Complete |
| C3 | Calculate campaign target achievement | campaigns.achievement, reports.percentage | test_campaigns | Complete |
| C4 | Identify highest monetary contributors | analytics.ranking, menus.donor_analytics | test_analytics.test_monetary_totals_and_rankings | Complete |
| C5 | Calculate inventory and distributed goods by category | analytics.inventory_summary, inventory.view | test_analytics, test_inventory | Complete |
| C6 | Identify beneficiaries with pending requests | requests.pending, analytics.request_summary, reports.request_rows | test_requests, test_analytics, test_outputs | Complete |
| C7 | Calculate participation and hours by campaign | volunteers.participation, menus.service_analytics | test_volunteers | Complete |
| C8 | Compare donations by month and category | analytics.trends, menus.trend_analytics | test_analytics.test_monthly_and_category_trends_and_inventory | Complete |
| D1 | Save four CSV master datasets | storage.write_master | test_storage.test_csv_json_save_and_load_after_restart | Complete |
| D2 | Save donations, requests and deliveries in JSON or CSV | storage.write_transactions | test_storage.test_csv_json_save_and_load_after_restart, test_storage.test_saved_transaction_integrity_and_duplicate_ids | Complete |
| D3 | Load existing records at startup | main.run, storage.load | test_storage, IDLE smoke test | Complete |
| D4 | Generate donor and beneficiary reports | reports.donor_report, reports.beneficiary_report | test_outputs.test_all_reports_display_and_export | Complete |
| D5 | Generate campaign, inventory, request and participation reports | reports.make_report | test_outputs.test_all_reports_display_and_export | Complete |
| D6 | Generate overall charity report | reports.overall_report | test_outputs.test_all_reports_display_and_export | Complete |
| Rule 1 | Monetary donations are positive | validation.field_value | test_donations | Enforced |
| Rule 2 | Donated goods quantities are positive | validation.field_value | test_donations | Enforced |
| Rule 3 | Distribution quantities are positive | validation.field_value | test_distribution | Enforced |
| Rule 4 | Deliveries cannot exceed available stock | distribution.validate_distribution | test_distribution | Enforced |
| Rule 5 | Donations reference valid donors | donations.record_donation | test_donations, test_storage | Enforced |
| Rule 6 | Donations reference valid campaigns | donations.record_donation | test_donations | Enforced |
| Rule 7 | Money and goods totals remain separate | inventory.stock, analytics.monetary_breakdown, campaigns.progress | test_inventory, test_campaigns, test_analytics | Enforced |

Additional checks from the pasted request cover unique IDs, exact paise, calendar dates, record dependencies, assignment availability, request caps, unit matching, single-writer persistence, sample isolation and chart exports. The [test report](TEST_REPORT.md) records the executions.
