# DonateWise user guide

## Open a session

Open **main.py** in Python IDLE and press **F5**. Choose **1. Open Database** to open the prepopulated local database or **2. Exit** to quit. Choose **0** in a submenu to return, or **0** from the main menu to finish. Most failed operations tell you which value to correct and let you choose the action again.

Enter dates as **YYYY-MM-DD**. Use letters, digits, hyphens and underscores for IDs. Staff enter master IDs when registering records. During transactions, press Enter at the ID prompt to generate an ID, or enter your own. IDs are displayed in uppercase. Enter monetary amounts as rupees, for example **250.50**. Enter positive whole quantities and choose a unit. An edit keeps each current field when you press Enter at its prompt.

## Register and maintain records

- **1 Donor management** registers donors and maintains names, phone numbers, email and category.
- **2 Campaign management** creates campaigns, sets monetary and item targets, changes campaign status and displays progress. A zero monetary target displays **Not applicable**. Item targets apply to a specific item and unit.
- **3 Volunteer management** registers volunteers and records their skill and availability.
- **4 Beneficiary management** registers individuals or organizations and records location, contact person and support category.

Use **Display all** to check IDs, **Search** for an ID or name fragment, or **Filter** to find matching categories. Use **Update** to edit fields. **Delete** asks you to confirm and only removes records with no linked transactions.

## Record donations, deliveries and service

1. Use **5 Donation management** for money or goods. Enter registered donor and campaign IDs. Choose a recorded payment mode for money, or enter item, quantity and unit for goods. The program displays the acknowledgement and saves a text copy.
2. Use **6 Inventory management** to check stock across campaigns, for one campaign, for one item category, or for depleted balances. Each row gives the total received, total distributed and available stock for its campaign, item and unit.
3. Use **7 Beneficiary requests** to record a request against a beneficiary and campaign. Review requests to see whether they are pending, partially fulfilled or fulfilled.
4. Use **9 Volunteer assignments and hours** to assign an available volunteer to the campaign. Use that menu to record service hours and list assignments or activity.
5. Use **8 Resource distribution** to enter the request, matching beneficiary and campaign, item and unit, and assigned volunteer. Review the proposed quantity and type **y** to save. The program checks stock and remaining requested quantity, then displays the new balances and issues a receipt. Use **Reprint** if you need an acknowledgement again.

For example, stock for books is tracked in pieces. Keep rice in grams and water in millilitres when following the sample data. The program keeps grams and kilograms in distinct stock rows.

## Analytics, paperwork and saving

Use **10 Campaign and donation analytics** for totals, rankings, achievement, request and inventory summaries, volunteer participation and trends. Select **Generate charts** for eight chart views. For the item chart, select a category and unit. The PNG is saved to **reports/charts**. Close the Matplotlib window to continue.

Use **11 Generate reports** to view donor history, beneficiary deliveries, campaign progress, inventory, open requests, volunteer participation or overall totals. Selected reports prompt for an ID. Enter **y** to export the displayed report as text and CSV. Receipt text files are under **reports/receipts**. Report exports are under **reports/exports**.

The database automatically writes each accepted change. **12 Save data** checks that the current files still match those saved by the session. If a file is missing, changed outside the program or invalid, read the displayed location and restore or correct the file with the program closed. A fresh installation includes the fictional demonstration records in the persistent CSV and JSON database.

## Try a short demonstration

Choose **1. Open Database** in a fresh checkout with the original seeded records. Changes made during this demonstration are saved permanently. Review **C01** in campaign progress. Open **REQ02** to see a partially fulfilled request. In **Resource distribution**, enter **B02**, **C01**, **REQ02**, **books**, **60**, **pieces**, **2026-06-20** and **V01**, leaving the distribution ID blank for automatic numbering. Confirm with **y**. The remaining request becomes zero, the stock is reduced and a receipt is generated. Try the overall report and the monthly donation chart before exiting.
