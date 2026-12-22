# DonateWise architecture

The hackathon PDF (pp. 40–42) supplies the 28 official requirements. The pasted request specifies the project structure and additional features. The course PDF supplies implementation techniques.

| Layer | Modules | Responsibility |
| --- | --- | --- |
| Application | main, menus | Load a dataset, read input, display results and confirm distributions |
| Records | models, constants, validation | Keep schemas, validate fields and manage record changes |
| Business rules | donors, campaigns, volunteers, beneficiaries, donations, inventory, requests, distribution | Apply business rules and derive balances |
| Persistence | storage | Read and write CSV and JSON snapshots |
| Outputs | analytics, reports, receipts, visualization | Aggregate, display and export data |

The IDLE shell hands input to menus. Menus invoke operations and render the returned records. Business functions operate on a Records instance. Storage connects that instance to CSV and JSON. Reports and analytics read the same records and never change them.

A donation joins a donor to a campaign. A request joins a beneficiary to a campaign. A distribution matches a request, uses a volunteer assigned to the campaign, and draws against stock identified by campaign, item and unit. Hours reference a volunteer-campaign assignment. The same three-part stock key identifies item targets.

Startup verifies values and relationships before enabling menus. Each accepted operation writes one data file and then updates memory. A failed write is reported and the program attempts to restore the original text if writing opened the file. Storage assumes one writer. The single local database is initially populated with fictional demonstration records. Receipt export can be retried by record ID if its file write fails after a saved transaction.
