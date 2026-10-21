# Financial Digital Twin – Phase 2

---

## Vision
The **Financial Digital Twin** is a deterministic, in‑memory replica of a company’s financial statements that can be mutated by *what‑if* scenarios without affecting the immutable ledger. It enables CFOs, auditors, and analysts to explore strategic decisions (e.g., new capital expenditures, margin changes, financing structures) and instantly view the impact on:
- Net Income
- Total Assets, Liabilities, and Equity
- Working Capital, Current Ratio, Debt‑to‑Equity
- Cash‑flow position (operating, investing, financing)

## Core Guarantees
1. **Zero‑Mutation** – The twin never writes to `journal_entries` or `general_ledger`. All calculations are performed on a deep copy of the aggregated balances.
2. **Double‑Entry Integrity** – Every simulated transaction respects the accounting equation \(\Delta\text{Assets}=\Delta\text{Liabilities}+\Delta\text{Equity}\). Violations larger than `0.0001` abort the simulation and return a clear error.
3. **Decimal Precision** – All monetary math uses `Decimal` with `ROUND_HALF_UP` to avoid floating‑point drift.
4. **Deterministic Output** – Given identical input parameters, the twin always produces the same before/after snapshots – essential for reproducible audit evidence.

## Scenario Types (10 built‑in presets)
| # | Scenario | Typical Parameter(s) |
|---|----------|----------------------|
| 1 | Revenue Growth | `growth_percent` (e.g., `+15%`)
| 2 | Revenue Contraction | `shrink_percent`
| 3 | Cost‑of‑Goods‑Sold (COGS) Inflation | `cogs_increment`
| 4 | Operating Expense Reduction | `opex_savings`
| 5 | New Capital Expenditure (CapEx) – Cash‑Funded | `capex_amount`
| 6 | New CapEx – Debt‑Funded | `debt_amount`
| 7 | Debt Refinancing | `new_rate`, `principal_reduction`
| 8 | Equity Injection | `equity_amount`
| 9 | Working‑Capital Optimization | `inventory_reduction`, `receivables_collection`
|10| Tax Rate Adjustment | `old_rate`, `new_rate`

## API Contract (FastAPI)
- **POST `/api/v1/simulations/run`**
  ```json
  {
    "scenario_type": "revenue_growth",
    "parameters": {"growth_percent": 12.5}
  }
  ```
  Returns a JSON payload with `before` and `after` balance‑sheet and P&L snapshots, a variance breakdown, and a boolean `valid` flag.

- **GET `/api/v1/simulations`** – List stored scenario metadata (optional persistence for audit trails).  

## Front‑End Integration
The `/financial-twin` page renders:
- Two side‑by‑side cards (Before / After) with key ratios.
- A Sankey‑style flow diagram visualizing cash sources/uses.
- A downloadable PDF report (via `export_service.py`).

---

## Extending the Twin
Developers can plug new scenario classes by inheriting from `BaseSimulationScenario` in `backend/app/models/simulation.py` and exposing them through `financial_simulation_service.register_scenario()`.

---

*All code lives under `backend/app/services/financial_simulation_service.py` and is fully covered by unit tests (`backend/tests/test_simulations.py`).
