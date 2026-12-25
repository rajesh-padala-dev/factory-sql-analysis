# Factory Test and Support Ticket Analysis

SQL (SQLite) analysis of **synthetic** factory data: 20,000 devices, 81,775 test records, 1,143 tickets.
The data is randomly generated with problems planted on purpose. It is not from any real company.

## Run
    pip install openpyxl
    python generate_data.py   # builds factory.db
    python run_report.py      # runs queries.sql, writes report.xlsx

## Questions and results
| Query | Result | SQL used |
|---|---|---|
| Duplicate serial numbers | 77 serials | GROUP BY, HAVING |
| Skipped test stations | 237 cases | CTE, CROSS JOIN, LEFT JOIN anti-join |
| First-pass failure rate | Factory_B Network 9.33%, next highest 2.18% | ROW_NUMBER, RANK |
| Repeat failures at one station | 285 cases | JOIN, HAVING |
| Ticket SLA breaches | P1 22.0%, P2 24.1%, P3 12.8% | CASE, julianday |

## Limits
The weak spot was planted, so finding it shows the method works, not a real discovery.
SLA targets (8h, 24h, 72h) are assumptions.
