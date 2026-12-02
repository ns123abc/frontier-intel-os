"""Offline unittest suite for .cursor/skills/frontier-thinking/scripts/sec_diff.py."""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT_PATH = (
    Path(__file__).resolve().parents[1]
    / ".cursor"
    / "skills"
    / "frontier-thinking"
    / "scripts"
    / "sec_diff.py"
)


def _load_sec_diff():
    spec = importlib.util.spec_from_file_location("sec_diff", SCRIPT_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["sec_diff"] = module
    spec.loader.exec_module(module)
    return module


sec_diff = _load_sec_diff()


def _write_mock_edgar(
    mock_dir: Path,
    cik: str,
    filings: list[dict[str, str]],
    documents: dict[str, str],
    company_tickers: dict[str, dict[str, object]] | None = None,
) -> None:
    cik10 = sec_diff.normalize_cik(cik)
    payload = {
        "cik": cik10,
        "name": f"Mock Issuer {cik10}",
        "filings": {
            "recent": {
                "form": [f["form"] for f in filings],
                "accessionNumber": [f["accessionNumber"] for f in filings],
                "filingDate": [f["filingDate"] for f in filings],
                "reportDate": [f.get("reportDate", f["filingDate"]) for f in filings],
                "primaryDocument": [f["primaryDocument"] for f in filings],
                "primaryDocDescription": [f.get("desc", f["form"]) for f in filings],
            }
        },
    }
    (mock_dir / f"CIK{cik10}.json").write_text(json.dumps(payload), encoding="utf-8")

    docs_dir = mock_dir / "documents"
    docs_dir.mkdir(parents=True, exist_ok=True)
    for filename, html_body in documents.items():
        (docs_dir / filename).write_text(html_body, encoding="utf-8")

    if company_tickers is not None:
        (mock_dir / "company_tickers.json").write_text(
            json.dumps(company_tickers), encoding="utf-8"
        )


class TestSecDiff(unittest.TestCase):
    def test_default_watchlist_never_fabricates_new_ciks(self) -> None:
        self.assertEqual(
            sec_diff.DEFAULT_WATCHLIST_CIKS,
            {
                "TSLA": "0001318605",
                "NVDA": "0001045810",
                "AMZN": "0001018724",
                "MSFT": "0000789019",
                "GOOGL": "0001652044",
            },
        )
        self.assertNotIn("SPCX", sec_diff.DEFAULT_WATCHLIST_CIKS)
        self.assertNotIn("ANT", sec_diff.DEFAULT_WATCHLIST_CIKS)

    def test_html_stripping_and_trigger_scoring(self) -> None:
        sample_html = """
        <html><head><style>body { color: red; }</style></head>
        <body>
          <h1>Item 1.01 Entry into a Material Definitive Agreement</h1>
          <p>The Special Committee approved a reverse triangular merger at a 3.7x exchange ratio.</p>
          <p>The structure addresses Nasdaq Rule 5640, Rule 5110(a) re-listing, and ASC 805 reverse acquisition tests.</p>
          <script>var ignored = "should not appear";</script>
          <p>HSR, CFIUS, and SAMR clearances are conditions to closing; 2-of-3 investment grade rating maintained.</p>
        </body></html>
        """
        plain = sec_diff.strip_html(sample_html)
        self.assertNotIn("should not appear", plain)
        self.assertNotIn("color: red", plain)
        self.assertIn("3.7x exchange ratio", plain)

        scored = sec_diff.score_triggers(plain)
        rule_ids = {m["rule_id"] for m in scored["matches"]}
        self.assertEqual(scored["severity"], "CRITICAL")
        self.assertGreaterEqual(scored["score"], 100)
        self.assertTrue(
            {"merger_ratio", "nasdaq_5640_5110", "asc_805", "hsr_cfius_samr", "ig_covenant"}.issubset(
                rule_ids
            )
        )

    def test_offline_diff_state_persistence_and_cli_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "mock_sec"
            mock_dir.mkdir()
            state_file = tmp_path / "state.json"

            # Run 1: Initial 8-K baseline for TSLA + dynamic ticker lookup for SPCX
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-070001",
                        "filingDate": "2026-12-01",
                        "primaryDocument": "tsla_8k_v1.htm",
                    }
                ],
                documents={
                    "0001628280-26-070001_tsla_8k_v1.htm": (
                        "<html><body><p>Routine Item 7.01 update on quarterly deliveries.</p></body></html>"
                    )
                },
                company_tickers={
                    "0": {"cik_str": 1181412, "ticker": "SPCX", "title": "Space Exploration Technologies Corp."}
                },
            )
            _write_mock_edgar(
                mock_dir,
                cik="0001181412",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-070010",
                        "filingDate": "2026-12-02",
                        "primaryDocument": "spcx_8k_v1.htm",
                    }
                ],
                documents={
                    "0001628280-26-070010_spcx_8k_v1.htm": (
                        "<html><body><p>Starbase and Grimes County Terafab updates under ERCOT review.</p>"
                        "<p>Lock-up expiry covers 797.6M Additional Release Shares.</p></body></html>"
                    )
                },
            )

            # Dry-run should NOT create state file
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = sec_diff.main(
                    [
                        "--watchlist",
                        "TSLA,SPCX,ANT",
                        "--mock-dir",
                        str(mock_dir),
                        "--state-file",
                        str(state_file),
                        "--dry-run",
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertFalse(state_file.exists())
            dry_report = json.loads(buf.getvalue())
            self.assertTrue(dry_report["dry_run"])
            self.assertEqual(dry_report["unresolved_tickers"], ["ANT"])
            self.assertEqual(dry_report["filings_processed"], 2)
            self.assertEqual(dry_report["max_severity"], "HIGH")
            self.assertTrue(dry_report["swarm_trigger_recommended"])

            # Non-dry run persists state
            buf_run1 = io.StringIO()
            with redirect_stdout(buf_run1):
                rc1 = sec_diff.main(
                    [
                        "--watchlist",
                        "TSLA,SPCX",
                        "--mock-dir",
                        str(mock_dir),
                        "--state-file",
                        str(state_file),
                        "--json",
                    ]
                )
            self.assertEqual(rc1, 0)
            self.assertTrue(state_file.exists())
            run1_report = json.loads(buf_run1.getvalue())
            self.assertEqual(run1_report["filings_processed"], 2)

            # Re-running with no new filings yields 0 processed filings
            buf_repeat = io.StringIO()
            with redirect_stdout(buf_repeat):
                rc_rep = sec_diff.main(
                    [
                        "--watchlist",
                        "TSLA,SPCX",
                        "--mock-dir",
                        str(mock_dir),
                        "--state-file",
                        str(state_file),
                        "--json",
                    ]
                )
            self.assertEqual(rc_rep, 0)
            repeat_report = json.loads(buf_repeat.getvalue())
            self.assertEqual(repeat_report["filings_processed"], 0)
            self.assertEqual(repeat_report["alerts"], [])

            # Run 2: New TSLA 8-K arrives -> verify unified diff against v1 & CRITICAL triggers
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-080002",
                        "filingDate": "2026-12-16",
                        "primaryDocument": "tsla_8k_v2.htm",
                    },
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-070001",
                        "filingDate": "2026-12-01",
                        "primaryDocument": "tsla_8k_v1.htm",
                    },
                ],
                documents={
                    "0001628280-26-080002_tsla_8k_v2.htm": (
                        "<html><body>"
                        "<p>Routine Item 7.01 update on quarterly deliveries.</p>"
                        "<p>Item 1.01 Definitive Merger Agreement at 3.7x exchange ratio.</p>"
                        "<p>Pacing closing post-June 12, 2027 clears 12-month seasoning under ASC 805 and avoids Nasdaq Rule 5640 issues.</p>"
                        "<p>Non-cancelable 90-day termination notice and Firecracker Vera Rubin Groq 3 LPX 55 ms containment milestones added.</p>"
                        "</body></html>"
                    )
                },
            )

            buf_run2 = io.StringIO()
            with redirect_stdout(buf_run2):
                rc2 = sec_diff.main(
                    [
                        "--watchlist",
                        "TSLA",
                        "--mock-dir",
                        str(mock_dir),
                        "--state-file",
                        str(state_file),
                        "--json",
                    ]
                )
            self.assertEqual(rc2, 0)
            run2_report = json.loads(buf_run2.getvalue())
            self.assertEqual(run2_report["filings_processed"], 1)
            self.assertEqual(run2_report["max_severity"], "CRITICAL")
            alert = run2_report["alerts"][0]
            self.assertEqual(alert["previous_accession"], "0001628280-26-070001")
            self.assertIn("+Item 1.01 Definitive Merger Agreement", alert["unified_diff"])
            trig_ids = {t["rule_id"] for t in alert["triggers"]}
            self.assertTrue(
                {
                    "merger_ratio",
                    "nasdaq_5640_5110",
                    "asc_805",
                    "ninety_day_clause",
                    "firecracker_rubin",
                }.issubset(trig_ids)
            )

    def test_explicit_cik_override_for_ant(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "mock_sec"
            mock_dir.mkdir()
            state_file = tmp_path / "state.json"

            _write_mock_edgar(
                mock_dir,
                cik="0002130357",
                filings=[
                    {
                        "form": "424B4",
                        "accessionNumber": "0001628280-26-074944",
                        "filingDate": "2026-11-19",
                        "primaryDocument": "anthropicpbc-424b4.htm",
                    }
                ],
                documents={
                    "0001628280-26-074944_anthropicpbc-424b4.htm": (
                        "<html><body><p>SpaceX.AI agreement includes mutual 90-day written notice after non-cancelable period.</p></body></html>"
                    )
                },
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = sec_diff.main(
                    [
                        "--watchlist",
                        "ANT",
                        "--cik",
                        "ANT=2130357",
                        "--mock-dir",
                        str(mock_dir),
                        "--state-file",
                        str(state_file),
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            report = json.loads(buf.getvalue())
            self.assertEqual(report["unresolved_tickers"], [])
            self.assertEqual(report["filings_processed"], 1)
            self.assertEqual(report["alerts"][0]["cik"], "0002130357")
            self.assertEqual(report["alerts"][0]["triggers"][0]["rule_id"], "ninety_day_clause")


if __name__ == "__main__":
    unittest.main()
