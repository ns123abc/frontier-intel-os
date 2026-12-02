# Frontier Intel OS — Daily 6:30 AM ET `/automate` Cron Configuration

Declarative schedule specification for the Frontier Intel OS pre-market sweep (`30 6 * * *` in `America/New_York`).

## Schedule & Trigger Policy

- **Cadence:** Daily at **6:30 AM ET** (`30 6 * * *`, `America/New_York`).
- **Step 1 — SEC EDGAR Diff (`sec_diff.py`):** Polls `TSLA`, `NVDA`, `AMZN`, `MSFT`, `GOOGL` plus any resolved/configured `SPCX` and `ANT` CIKs across `8-K`, `10-Q`, `10-K`, `S-4`, `DEFM14A`, `424B4`, `SC 13D`, `CORRESP`, and `SC TO-T`. Reads `FRONTIER_WATCHLIST_CIKS` (`TICKER:CIK,TICKER2:CIK2` or JSON `{"SPCX":"..."}`), with `--cik` overriding env.
- **Exit Code Contract:**
  - `0` (`ok`): All watchlist tickers succeeded with `error_count == 0`, `unresolved_count == 0`, and `remaining_unseen_filings == 0`.
  - `3` (`degraded`): At least one ticker succeeded, but one or more tickers failed/stayed unresolved or `remaining_unseen_filings > 0`. Downstream alert evaluation & swarm dispatch STILL run so partial issues never hide a material filing, while `ALL CLEAR` is blocked.
  - `2` (`error`): Total outage (zero tickers succeeded) or fatal CLI/config error — halts fail-closed and emits an outage alert.
- **Step 2 — Catalyst Tripwire Radar:** Checks `dossiers/catalyst-calendar.md` for catalysts inside a **T-48h** window.
- **Step 3 — Conditional 6-Node Swarm:** Dispatches the `frontier-thinking` 6-node swarm whenever `status in ('ok', 'degraded')` AND (`sec_diff.py` flags `HIGH` / `CRITICAL` red-alert triggers OR a T-48h catalyst fires).
- **Step 4 — Brief, `ALL CLEAR` Gate & X Alert Candidate:** Emits a crisp max-3-line-per-block pre-market brief and an optional zero-escape-hatch X alert candidate. `ALL CLEAR` is emitted **only** when exit code is `0`, `status == 'ok'`, `error_count == 0`, `unresolved_count == 0`, `remaining_unseen_filings == 0`, and zero T-48h catalysts are active.

## Activating in Cursor Cloud Automations

Cursor Cloud Automations are provisioned via `/automate` in a local agent session or at `cursor.com/automations`. Register this automation by running `/automate` and referencing `.cursor/automations/daily-frontier-brief.yml`:

```text
/automate Create a scheduled Cloud Agent automation from .cursor/automations/daily-frontier-brief.yml running daily at 6:30 AM America/New_York on branch main.
```

## Local Dry-Run Verification

```bash
export SEC_USER_AGENT="FrontierIntelOS/1.0 (your-email@example.com)"
export FRONTIER_WATCHLIST_CIKS="SPCX:0001181412,ANT:0002130357"
python3 .cursor/skills/frontier-thinking/scripts/sec_diff.py --dry-run --json
```

Use `--limit-per-ticker 0` to drain an entire unseen backlog in one pass. To run the full offline unit test suite (zero network required):

```bash
python3 -m unittest discover -s tests -v
```
