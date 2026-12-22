# Data dictionary

The four masters live in UTF-8 CSV. Each named JSON dataset below is an array of records in transactions.json. Every saved field is required. A transaction ID can be left blank at the entry prompt to generate one. IDs contain 1–24 uppercase letters, digits, hyphens or underscores and start with a letter or digit. Integer input fields accept up to 14 stored digits. Money and hours allow up to two fractional digits at entry.

Support categories are Education, Food Support, Clothing, Healthcare Support and Disaster Relief. Unit values are normalized to the spellings in the tables. Typical units are books and blankets in pieces, rice in grams, and water in millilitres. Equivalent units such as grams and kilograms have separate balances.

## `donors.csv`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `donor_id` | Text | Donor identifier | Yes | Unique in donors and must exist when referenced | `D01` |
| `name` | Text | Person or organization name | Yes | Single-line text | `Cedar Community Centre` |
| `contact_number` | Text | Phone number | Yes | 7–15 digits with optional leading + and leading zeroes preserved | `0000000001` |
| `email` | Text | Donor contact email | Yes | Basic anchored address pattern | `donor01@example.org` |
| `donor_category` | Text | Donor classification | Yes | Individual, Corporate or Organization | `Individual` |

## `campaigns.csv`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `campaign_name` | Text | Public campaign name | Yes | Single-line text | `Open Books Drive` |
| `objective` | Text | Campaign goal | Yes | Single-line text | `Supply books to learning spaces` |
| `category` | Text | Campaign classification | Yes | One of the five support categories | `Education` |
| `start_date` | ISO date text | Campaign start | Yes | Valid Gregorian YYYY-MM-DD | `2026-01-01` |
| `end_date` | ISO date text | Campaign end | Yes | Valid date on or after start | `2026-12-31` |
| `target_amount` | Integer paise stored as CSV text | Monetary target | Yes | Zero or positive and zero gives an inapplicable percentage | `650000` |
| `status` | Text | Campaign workflow status | Yes | Planned, Active or Completed | `Active` |

## `volunteers.csv`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `volunteer_id` | Text | Volunteer identifier | Yes | Unique in volunteer master and existing and assigned where applicable | `V01` |
| `name` | Text | Person or organization name | Yes | Single-line text | `Cedar Community Centre` |
| `contact_number` | Text | Phone number | Yes | 7–15 digits with optional leading + and leading zeroes preserved | `0000000001` |
| `skill_category` | Text | Volunteer skill | Yes | Single-line text | `Sorting` |
| `availability` | Text | Current assignment eligibility | Yes | Available or Unavailable | `Available` |

## `beneficiaries.csv`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `beneficiary_id` | Text | Beneficiary identifier | Yes | Unique in beneficiary master and must exist when referenced | `B01` |
| `name` | Text | Person or organization name | Yes | Single-line text | `Cedar Community Centre` |
| `location` | Text | Beneficiary location | Yes | Single-line text | `Cedar Ward` |
| `contact_person` | Text | Beneficiary contact name | Yes | Single-line text | `Alia Dawn` |
| `support_category` | Text | Type of support | Yes | One of the five support categories | `Education` |

## `monetary_donations`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `donation_id` | Text | Monetary donation identifier | Yes | Unique in monetary donations and can be generated at entry | `MD01` |
| `donor_id` | Text | Donor identifier | Yes | Unique in donors and must exist when referenced | `D01` |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `amount` | Integer paise | Monetary contribution | Yes | Strictly positive | `90050` |
| `date` | ISO date text | Recorded transaction date | Yes | Valid Gregorian YYYY-MM-DD and deliveries and work have sequence rules | `2026-06-20` |
| `payment_mode` | Text | Recorded mode | Yes | Cash, UPI, Bank Transfer or Cheque | `UPI` |

## `item_donations`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `item_donation_id` | Text | Donated goods identifier | Yes | Unique in item donations and can be generated at entry | `ID01` |
| `donor_id` | Text | Donor identifier | Yes | Unique in donors and must exist when referenced | `D01` |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `item_category` | Text | Kind of goods | Yes | Lowercased single-line text and use a consistent name | `books` |
| `quantity` | Integer | Item donation quantity | Yes | Strictly positive and measured in unit | `20` |
| `unit` | Text | Measurement unit | Yes | pieces, grams, millilitres, kilograms, litres or kits | `pieces` |
| `date` | ISO date text | Recorded transaction date | Yes | Valid Gregorian YYYY-MM-DD and deliveries and work have sequence rules | `2026-06-20` |

## `beneficiary_requests`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `request_id` | Text | Beneficiary request identifier | Yes | Unique in requests and when referenced must match delivery details | `REQ02` |
| `beneficiary_id` | Text | Beneficiary identifier | Yes | Unique in beneficiary master and must exist when referenced | `B01` |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `item_category` | Text | Kind of goods | Yes | Lowercased single-line text and use a consistent name | `books` |
| `quantity_required` | Integer | Requested quantity | Yes | Strictly positive and measured in unit | `100` |
| `unit` | Text | Measurement unit | Yes | pieces, grams, millilitres, kilograms, litres or kits | `pieces` |
| `request_date` | ISO date text | When the request was made | Yes | Valid Gregorian YYYY-MM-DD | `2026-03-15` |

## `distributions`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `distribution_id` | Text | Delivery identifier | Yes | Unique in distributions and can be generated at entry | `DST01` |
| `beneficiary_id` | Text | Beneficiary identifier | Yes | Unique in beneficiary master and must exist when referenced | `B01` |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `request_id` | Text | Beneficiary request identifier | Yes | Unique in requests and when referenced must match delivery details | `REQ02` |
| `item_category` | Text | Kind of goods | Yes | Lowercased single-line text and use a consistent name | `books` |
| `quantity_distributed` | Integer | Quantity released | Yes | Positive and at most both available stock and outstanding need | `40` |
| `unit` | Text | Measurement unit | Yes | pieces, grams, millilitres, kilograms, litres or kits | `pieces` |
| `date` | ISO date text | Recorded transaction date | Yes | Valid Gregorian YYYY-MM-DD and deliveries and work have sequence rules | `2026-06-20` |
| `volunteer_id` | Text | Volunteer identifier | Yes | Unique in volunteer master and existing and assigned where applicable | `V01` |

## `volunteer_assignments`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `assignment_id` | Text | Assignment identifier | Yes | Unique in assignments and campaign/volunteer pair is unique | `ASN01` |
| `volunteer_id` | Text | Volunteer identifier | Yes | Unique in volunteer master and existing and assigned where applicable | `V01` |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `assignment_date` | ISO date text | Assignment effective date | Yes | Valid Gregorian YYYY-MM-DD | `2026-01-10` |

## `volunteer_hours`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `activity_id` | Text | Service entry identifier | Yes | Unique in volunteer hours and can be generated at entry | `ACT01` |
| `volunteer_id` | Text | Volunteer identifier | Yes | Unique in volunteer master and existing and assigned where applicable | `V01` |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `date` | ISO date text | Recorded transaction date | Yes | Valid Gregorian YYYY-MM-DD and deliveries and work have sequence rules | `2026-06-20` |
| `hours_worked` | Integer hundredths of one hour | Service time | Yes | Positive and entered to at most two decimal places | `125` |

## `campaign_item_targets`

| Field | Type | Meaning | Required | Validation | Example |
| --- | --- | --- | --- | --- | --- |
| `campaign_id` | Text | Campaign identifier | Yes | Unique in campaign master and must exist when referenced | `C01` |
| `item_category` | Text | Kind of goods | Yes | Lowercased single-line text and use a consistent name | `books` |
| `unit` | Text | Measurement unit | Yes | pieces, grams, millilitres, kilograms, litres or kits | `pieces` |
| `target_quantity` | Integer | Target for one kind of goods | Yes | Strictly positive and unique campaign/item/unit target | `160` |

## Derived values and implementation choices

- Distribution stores campaign ID, request ID and unit alongside the official fields. These links let the application validate a delivery and debit the matching stock balance and request.
- Requests store the unit so staff cannot fill an order for one measurement with another. Campaign masters store category and a monetary target in paise.
- Item targets use the combination of campaign ID, item category and unit as their identifier.
- Inventory received, distributed and available, request status, amount outstanding and target achievement are derived from records.
- Dates are retained as entered after validation. Stock reflects the order in which records were accepted. Dates support grouping and request and assignment chronology.
- CSV exports are views. The original CSV and JSON files are the authoritative records. Report and receipt display reflects the current master details for the stored IDs.
