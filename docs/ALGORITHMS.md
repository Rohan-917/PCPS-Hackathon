# Algorithms

## Master registration

**Donor registration** validates the ID, name, phone, email and category. It rejects IDs already present in the donor dictionary, stages a copy with the new record, saves the CSV and publishes the new dictionary. Volunteer and beneficiary registration follow the same steps with their own fields.

**Campaign creation** validates the five permitted categories, start and end dates, a nonnegative monetary target and status. A date check validates the calendar and compares ISO dates. Campaign updates use the existing ID and keep the reference intact. Before deleting any master record, inspect every transaction list for its ID in the corresponding reference field.

## Transactions and balances

**Donation recording** uses a supplied ID or starts at the current transaction count plus one and increments until the prefixed ID is unused. It validates the corresponding donor and campaign, normalizes fields and saves the staged ledger. Money entered as rupees is split at the decimal point and converted to integer paise. Item donations keep integer quantities and explicit units. The interface generates the receipt after saving.

**Inventory calculation** builds a dictionary keyed by campaign ID, item category and unit. Add quantities from item donations to the received and available totals. Add deliveries to the distributed total and subtract them from available stock. Filtering and reporting read these derived totals.

**Request fulfillment** sums delivery quantities with the request ID. Subtract that sum from the amount requested. Zero delivered means pending, an intermediate sum means partially fulfilled and zero remaining means fulfilled.

**Distribution** validates the proposed fields and master IDs, compares the beneficiary, campaign, item and unit with the request, and verifies an assigned volunteer. The recorded date must be on or after both the request and assignment. Check positive quantity against the stock balance and pending quantity before asking for confirmation. Save a single new delivery, recalculate balances and issue the receipt.

## Analytics

**Campaign achievement** sums paise for the selected campaign and computes received × 100 ÷ target when the target is positive. The same formula runs independently for each item category and unit. Undefined or zero targets have no achievement percentage.

**Donor ranking** groups monetary donations by donor ID. Sort the totals descending with ID as the tie-breaker. Rank item donations separately within each compatible category and unit.

**Monthly grouping** uses the first seven characters of validated transaction dates. It aggregates money and items separately. For category comparisons, add the campaign's current category to the group key. ISO month labels sort chronologically.

**Volunteer participation** counts unique assigned IDs. Service entries and delivery activity identify participants. Only logged service entries contribute to total hours. Group hours by volunteer or campaign using the stored integer hundredths.

## Loading and saving

Load the four CSV masters first. Check headers and fields, convert campaign targets to integer paise and validate IDs. Then load JSON, check all seven section lists and replay transactions in dependency order. Read assignments before service entries and deliveries, and requests and item donations before deliveries. A volunteer's current availability is applied to new assignments. Historical assignments still load after a volunteer's availability changes.

For a write, compare the on-disk text with the last loaded or saved snapshot. Stage a replacement in memory and write the relevant CSV or JSON file. Publish the staged state after writing. If the write fails after opening the file, attempt to restore the previous text and show the error. An invalid dataset is rejected before menus open. The single database uses the same validation for its initial fictional records and later saved changes.
