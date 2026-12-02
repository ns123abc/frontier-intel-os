# Frontier Intel OS — Daily 6:30 AM ET `/automate` Cron Configuration

Declarative schedule specification for the Frontier Intel OS pre-market sweep (`30 6 * * *` in `America/New_York`).

## Schedule & Trigger Policy

- **Cadence:** Daily at **6:30 AM ET** (`30 6 * * *`, `America/New_York`).
- **Step 1 — SEC EDGAR Diff (`sec_diff.py`):** Polls `TSLA`, `NVDA`, `AMZN`, `MSFT`, `GOOGL` plus any resolved/configured `SPCX` and `ANT` CIKs across `8-K`, `10-Q`, `10-K`, `S-4`, `DEFM14A`, `424B4`, `SC 13D`, `CORRESP`, and `SC TO-T`.
- **Step 2 — Catalyst Tripwire Radar:** Checks `dossiers/catalyst-calendar.md` for catalysts inside a **T-48h** window.
- **Step 3 — Conditional 6-Node Swarm:** Dispatches the `frontier-thinking` 6-node swarm **only** when `sec_diff.py` flags `HIGH` / `CRITICAL` red-alert triggers (merger ratio, Nasdaq 5640/5110(a), ASC 805, lock-up, 90-day clause, HSR/CFIUS/SAMR, 2-of-3 IG, Starbase/Terafab, Firecracker/Rubin) or a T-48h catalyst fires.
- **Step 4 — Brief + X Alert Candidate:** Emits a crisp max-3-line-per-block pre-market brief and an optional zero-escape-hatch X alert candidate.

## Activating in Cursor Cloud Automations

Cursor Cloud Automations are provisioned via `/automate` in a local agent session or at `cursor.com/automations`. Register this automation by running `/automate` and referencing `.cursor/automations/daily-frontier-brief.yml`:

```text
/automate Create a scheduled Cloud Agent automation from .cursor/automations/daily-frontier-brief.yml running daily at 6:30 AM America/New_York on branch main.
```

## Local Dry-Run Verification

```bash
export SEC_USER_AGENT="FrontierIntelOS/1.0 (your-email@example.com)"
python3 .cursor/skills/frontier-thinking/scripts/sec_diff.py --dry-run --json
```

To run the full offline unit test suite (zero network required):

```bash
python3 -m unittest discover -s tests -v
```
