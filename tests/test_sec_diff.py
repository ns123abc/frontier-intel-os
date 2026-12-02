"""Offline unittest suite for .cursor/skills/frontier-thinking/scripts/sec_diff.py."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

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
    recent_obj: dict[str, list[str]] = {
        "form": [f["form"] for f in filings],
        "accessionNumber": [f["accessionNumber"] for f in filings],
        "filingDate": [f["filingDate"] for f in filings],
        "reportDate": [f.get("reportDate", f["filingDate"]) for f in filings],
        "primaryDocument": [f["primaryDocument"] for f in filings],
        "primaryDocDescription": [f.get("desc", f["form"]) for f in filings],
    }
    if any("acceptanceDateTime" in f for f in filings):
        recent_obj["acceptanceDateTime"] = [f.get("acceptanceDateTime", "") for f in filings]
    payload = {
        "cik": cik10,
        "name": f"Mock Issuer {cik10}",
        "filings": {"recent": recent_obj},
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


def _run_cli(args: list[str], env_overrides: dict[str, str] | None = None) -> tuple[int, dict]:
    buf = io.StringIO()
    env = {k: v for k, v in os.environ.items() if k != "FRONTIER_WATCHLIST_CIKS"}
    if env_overrides:
        env.update(env_overrides)
    with mock.patch.dict(os.environ, env, clear=True):
        with redirect_stdout(buf):
            rc = sec_diff.main(args)
    return rc, json.loads(buf.getvalue())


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

            # Dry-run with unresolved ANT returns degraded (exit 3) and does NOT create state file
            rc, dry_report = _run_cli(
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
            self.assertEqual(rc, 3)
            self.assertEqual(dry_report["status"], "degraded")
            self.assertFalse(state_file.exists())
            self.assertTrue(dry_report["dry_run"])
            self.assertEqual(dry_report["unresolved_tickers"], ["ANT"])
            self.assertEqual(dry_report["unresolved_count"], 1)
            self.assertEqual(dry_report["filings_processed"], 2)
            self.assertEqual(dry_report["max_severity"], "HIGH")
            self.assertTrue(dry_report["swarm_trigger_recommended"])

            # Non-dry run with all resolved tickers succeeds (exit 0, status ok) and persists state
            rc1, run1_report = _run_cli(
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
            self.assertEqual(run1_report["status"], "ok")
            self.assertTrue(state_file.exists())
            self.assertEqual(run1_report["filings_processed"], 2)

            # Re-running with no new filings yields 0 processed filings and exit 0
            rc_rep, repeat_report = _run_cli(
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
            self.assertEqual(repeat_report["status"], "ok")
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

            rc2, run2_report = _run_cli(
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
            self.assertEqual(run2_report["status"], "ok")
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

    def test_fix1_truncated_diff_scores_full_added_lines_and_unchanged_filing_no_false_alert(
        self,
    ) -> None:
        """Regression for Bugbot #1: truncated display diffs still score late triggers,
        and unchanged filings against a prior baseline never fall back to plain_text."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "mock_sec"
            mock_dir.mkdir()
            state_file = tmp_path / "state.json"

            # Baseline filing v1 already contains a CRITICAL trigger
            v1_html = (
                "<html><body>"
                "<p>Baseline filing discussing Special Committee review.</p>"
                "<p>Prior disclosure noted Nasdaq Rule 5640 and ASC 805 considerations.</p>"
                "</body></html>"
            )
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-010001",
                        "filingDate": "2026-12-01",
                        "primaryDocument": "v1.htm",
                    }
                ],
                documents={"0001628280-26-010001_v1.htm": v1_html},
            )
            rc1, rep1 = _run_cli(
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
            self.assertEqual(rc1, 0)
            self.assertEqual(rep1["max_severity"], "CRITICAL")

            # Filing v2 has IDENTICAL text to v1 -> 0 added lines -> MUST score NONE (not CRITICAL!)
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-010002",
                        "filingDate": "2026-12-02",
                        "primaryDocument": "v2.htm",
                    },
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-010001",
                        "filingDate": "2026-12-01",
                        "primaryDocument": "v1.htm",
                    },
                ],
                documents={"0001628280-26-010002_v2.htm": v1_html},
            )
            rc2, rep2 = _run_cli(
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
            self.assertEqual(rep2["filings_processed"], 1)
            self.assertEqual(rep2["alerts"][0]["added_lines"], 0)
            self.assertEqual(rep2["alerts"][0]["score"], 0)
            self.assertEqual(rep2["alerts"][0]["severity"], "NONE")
            self.assertEqual(rep2["alerts"][0]["triggers"], [])
            self.assertFalse(rep2["swarm_trigger_recommended"])

            # Filing v3 adds 60 benign lines then a CRITICAL trigger at line 65; display capped at 15 lines
            benign_paragraphs = "".join(
                f"<p>Routine operational paragraph number {i}.</p>" for i in range(60)
            )
            v3_html = (
                "<html><body>"
                "<p>Baseline filing discussing Special Committee review.</p>"
                "<p>Prior disclosure noted Nasdaq Rule 5640 and ASC 805 considerations.</p>"
                f"{benign_paragraphs}"
                "<p>LATE TRIGGER: Definitive merger agreement sets 3.7x exchange ratio with HSR and CFIUS review.</p>"
                "</body></html>"
            )
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-010003",
                        "filingDate": "2026-12-03",
                        "primaryDocument": "v3.htm",
                    },
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-010002",
                        "filingDate": "2026-12-02",
                        "primaryDocument": "v2.htm",
                    },
                ],
                documents={"0001628280-26-010003_v3.htm": v3_html},
            )
            rc3, rep3 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_file),
                    "--max-diff-lines",
                    "15",
                    "--json",
                ]
            )
            self.assertEqual(rc3, 0)
            alert3 = rep3["alerts"][0]
            self.assertTrue(alert3["diff_truncated"])
            self.assertNotIn("LATE TRIGGER", alert3["unified_diff"])
            self.assertEqual(alert3["severity"], "CRITICAL")
            trig_ids = {t["rule_id"] for t in alert3["triggers"]}
            self.assertIn("merger_ratio", trig_ids)
            self.assertIn("hsr_cfius_samr", trig_ids)

    def test_fix2_filing_burst_prioritizes_newest_marks_degraded_and_never_drops(self) -> None:
        """Regression for Bugbot #2 & follow-up #2: filter seen_accessions BEFORE limit_per_ticker,
        prioritize newest unseen filings (processed chronologically within window) so a newest
        CRITICAL 8-K is never deferred, mark remaining_unseen_filings > 0 as degraded (exit 3),
        and support --limit-per-ticker 0 for unlimited draining."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "mock_sec"
            mock_dir.mkdir()
            state_file = tmp_path / "state.json"

            # 5 unseen filings newest-first (acc-05 down to acc-01), with CRITICAL alert on newest acc-05
            filings = [
                {
                    "form": "8-K",
                    "accessionNumber": f"0001628280-26-02000{i}",
                    "filingDate": f"2026-12-0{i}",
                    "primaryDocument": f"f{i}.htm",
                }
                for i in (5, 4, 3, 2, 1)
            ]
            docs = {
                f"0001628280-26-02000{i}_f{i}.htm": (
                    f"<html><body><p>Routine note {i}.</p></body></html>"
                    if i < 5
                    else "<html><body><p>Routine note 5. Definitive 3.7x exchange ratio merger agreement.</p></body></html>"
                )
                for i in (1, 2, 3, 4, 5)
            }
            _write_mock_edgar(mock_dir, cik="0001318605", filings=filings, documents=docs)

            base_args = [
                "--watchlist",
                "TSLA",
                "--mock-dir",
                str(mock_dir),
                "--state-file",
                str(state_file),
                "--limit-per-ticker",
                "2",
                "--json",
            ]

            # Run 1 selects newest 2 [05, 04], processes chronologically [04, 05] -> CRITICAL caught immediately,
            # and remaining_unseen_filings == 3 marks status degraded (exit 3, never ok/ALL CLEAR).
            rc1, r1 = _run_cli(base_args)
            self.assertEqual(rc1, 3)
            self.assertEqual(r1["status"], "degraded")
            self.assertEqual([a["accession_number"] for a in r1["alerts"]], [
                "0001628280-26-020004",
                "0001628280-26-020005",
            ])
            self.assertEqual(r1["remaining_unseen_filings"], 3)
            self.assertEqual(r1["max_severity"], "CRITICAL")
            self.assertTrue(r1["swarm_trigger_recommended"])

            # Run 2 drains next newest [03, 02] chronologically [02, 03], still degraded (1 left)
            rc2, r2 = _run_cli(base_args)
            self.assertEqual(rc2, 3)
            self.assertEqual(r2["status"], "degraded")
            self.assertEqual([a["accession_number"] for a in r2["alerts"]], [
                "0001628280-26-020002",
                "0001628280-26-020003",
            ])
            self.assertEqual(r2["remaining_unseen_filings"], 1)

            # Run 3 drains final unseen [01] -> backlog cleared -> ok (exit 0)
            rc3, r3 = _run_cli(base_args)
            self.assertEqual(rc3, 0)
            self.assertEqual(r3["status"], "ok")
            self.assertEqual([a["accession_number"] for a in r3["alerts"]], [
                "0001628280-26-020001",
            ])
            self.assertEqual(r3["remaining_unseen_filings"], 0)

            # Baseline last_by_form["8-K"] stayed pinned at newest acc-05 (not regressed to acc-01)
            saved_state = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(
                saved_state["tickers"]["TSLA"]["last_by_form"]["8-K"]["accessionNumber"],
                "0001628280-26-020005",
            )

            # Run 4: nothing left -> ok (exit 0)
            rc4, r4 = _run_cli(base_args)
            self.assertEqual(rc4, 0)
            self.assertEqual(r4["status"], "ok")
            self.assertEqual(r4["filings_processed"], 0)

            # Unlimited mode (--limit-per-ticker 0) drains all 5 in one chronological pass with exit 0
            rc_all, r_all = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(tmp_path / "state_unlimited.json"),
                    "--limit-per-ticker",
                    "0",
                    "--json",
                ]
            )
            self.assertEqual(rc_all, 0)
            self.assertEqual(r_all["status"], "ok")
            self.assertEqual(r_all["remaining_unseen_filings"], 0)
            self.assertEqual([a["accession_number"] for a in r_all["alerts"]], [
                "0001628280-26-020001",
                "0001628280-26-020002",
                "0001628280-26-020003",
                "0001628280-26-020004",
                "0001628280-26-020005",
            ])

    def test_fix3_long_baseline_no_spurious_tail_diff(self) -> None:
        """Regression for Bugbot #3: >200k-char filings persist full text by default,
        and explicit --max-snapshot-chars caps both sides symmetrically."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "mock_sec"
            mock_dir.mkdir()

            # Build >210,000-char filing with a trigger in the tail past 200,000 chars
            filler = "<p>" + ("A" * 1000) + "</p>\n"
            long_html = (
                "<html><body>"
                + (filler * 210)
                + "<p>Tail clause mentioning ASC 805 and Nasdaq Rule 5640.</p>"
                + "</body></html>"
            )

            # Case A: Default uncapped full persistence
            state_uncapped = tmp_path / "state_uncapped.json"
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "10-Q",
                        "accessionNumber": "0001628280-26-030001",
                        "filingDate": "2026-10-22",
                        "primaryDocument": "long1.htm",
                    }
                ],
                documents={"0001628280-26-030001_long1.htm": long_html},
            )
            rc1, r1 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_uncapped),
                    "--json",
                ]
            )
            self.assertEqual(rc1, 0)
            self.assertFalse(r1["alerts"][0]["truncated"])

            # Re-file identical >210k text under a new accession -> 0 spurious tail additions!
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "10-Q",
                        "accessionNumber": "0001628280-26-030002",
                        "filingDate": "2026-10-25",
                        "primaryDocument": "long2.htm",
                    },
                    {
                        "form": "10-Q",
                        "accessionNumber": "0001628280-26-030001",
                        "filingDate": "2026-10-22",
                        "primaryDocument": "long1.htm",
                    },
                ],
                documents={"0001628280-26-030002_long2.htm": long_html},
            )
            rc2, r2 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_uncapped),
                    "--json",
                ]
            )
            self.assertEqual(rc2, 0)
            self.assertEqual(r2["alerts"][0]["added_lines"], 0)
            self.assertEqual(r2["alerts"][0]["score"], 0)
            self.assertFalse(r2["alerts"][0]["truncated"])

            # Case B: Symmetric cap via --max-snapshot-chars 50000
            state_capped = tmp_path / "state_capped.json"
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "10-Q",
                        "accessionNumber": "0001628280-26-030001",
                        "filingDate": "2026-10-22",
                        "primaryDocument": "long1.htm",
                    }
                ],
                documents={"0001628280-26-030001_long1.htm": long_html},
            )
            rc3, r3 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_capped),
                    "--max-snapshot-chars",
                    "50000",
                    "--json",
                ]
            )
            self.assertEqual(rc3, 0)
            self.assertTrue(r3["alerts"][0]["truncated"])

            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "10-Q",
                        "accessionNumber": "0001628280-26-030002",
                        "filingDate": "2026-10-25",
                        "primaryDocument": "long2.htm",
                    },
                    {
                        "form": "10-Q",
                        "accessionNumber": "0001628280-26-030001",
                        "filingDate": "2026-10-22",
                        "primaryDocument": "long1.htm",
                    },
                ],
                documents={"0001628280-26-030002_long2.htm": long_html},
            )
            rc4, r4 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_capped),
                    "--max-snapshot-chars",
                    "50000",
                    "--json",
                ]
            )
            self.assertEqual(rc4, 0)
            self.assertTrue(r4["alerts"][0]["truncated"])
            self.assertEqual(r4["alerts"][0]["added_lines"], 0)
            self.assertEqual(r4["alerts"][0]["score"], 0)

    def test_fix4_distinct_exit_codes_and_degraded_surfaces_critical_alerts(self) -> None:
        """Regression for Bugbot #4 & follow-up #1: distinct exit codes (0=ok, 3=degraded, 2=error),
        and degraded scans still surface CRITICAL/HIGH alerts for swarm dispatch."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "empty_mock_sec"
            mock_dir.mkdir()
            state_file = tmp_path / "state.json"

            # 1) Total outage: 0 tickers succeed -> status=error, exit 2
            rc_err, rep_err = _run_cli(
                [
                    "--watchlist",
                    "TSLA,NVDA",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_file),
                    "--json",
                ]
            )
            self.assertEqual(rc_err, 2)
            self.assertEqual(rep_err["status"], "error")
            self.assertEqual(rep_err["tickers_succeeded"], 0)
            self.assertEqual(rep_err["error_count"], 2)

            # 2) Partial failure + unresolved ticker alongside CRITICAL TSLA filing ->
            # status=degraded, exit 3, AND CRITICAL alert + swarm_trigger_recommended=True!
            _write_mock_edgar(
                mock_dir,
                cik="0001318605",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-099001",
                        "filingDate": "2026-12-16",
                        "primaryDocument": "tsla_merger.htm",
                    }
                ],
                documents={
                    "0001628280-26-099001_tsla_merger.htm": (
                        "<html><body><p>Item 1.01 Definitive merger agreement at 3.7x exchange ratio "
                        "addressing Nasdaq Rule 5640 and ASC 805 seasoning.</p></body></html>"
                    )
                },
            )
            rc_deg, rep_deg = _run_cli(
                [
                    "--watchlist",
                    "TSLA,NVDA,ANT",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(state_file),
                    "--json",
                ]
            )
            self.assertEqual(rc_deg, 3)
            self.assertEqual(rep_deg["status"], "degraded")
            self.assertEqual(rep_deg["tickers_succeeded"], 1)
            self.assertEqual(rep_deg["error_count"], 1)
            self.assertEqual(rep_deg["unresolved_count"], 1)
            self.assertEqual(rep_deg["max_severity"], "CRITICAL")
            self.assertTrue(rep_deg["swarm_trigger_recommended"])
            self.assertEqual(len(rep_deg["alerts"]), 1)

            # 3) Clean run with only resolved healthy ticker -> status=ok, exit 0
            rc_ok, rep_ok = _run_cli(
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
            self.assertEqual(rc_ok, 0)
            self.assertEqual(rep_ok["status"], "ok")
            self.assertEqual(rep_ok["error_count"], 0)
            self.assertEqual(rep_ok["unresolved_count"], 0)
            self.assertEqual(rep_ok["remaining_unseen_filings"], 0)

    def test_fix5_env_watchlist_ciks_and_cli_override_precedence(self) -> None:
        """Regression for Bugbot #5: FRONTIER_WATCHLIST_CIKS supports TICKER:CIK and JSON,
        with --cik CLI overriding env vars."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_dir = tmp_path / "mock_sec"
            mock_dir.mkdir()

            _write_mock_edgar(
                mock_dir,
                cik="0001181412",
                filings=[
                    {
                        "form": "8-K",
                        "accessionNumber": "0001628280-26-040001",
                        "filingDate": "2026-12-01",
                        "primaryDocument": "spcx.htm",
                    }
                ],
                documents={"0001628280-26-040001_spcx.htm": "<html><body><p>Starbase update.</p></body></html>"},
            )
            _write_mock_edgar(
                mock_dir,
                cik="0002130357",
                filings=[
                    {
                        "form": "424B4",
                        "accessionNumber": "0001628280-26-074944",
                        "filingDate": "2026-11-19",
                        "primaryDocument": "ant.htm",
                    }
                ],
                documents={
                    "0001628280-26-074944_ant.htm": (
                        "<html><body><p>SpaceX.AI agreement includes mutual 90-day written notice.</p></body></html>"
                    )
                },
            )

            # 1) Colon-delimited env var format: TICKER:CIK,TICKER2:CIK2
            rc_colon, rep_colon = _run_cli(
                [
                    "--watchlist",
                    "SPCX,ANT",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(tmp_path / "state_colon.json"),
                    "--json",
                ],
                env_overrides={"FRONTIER_WATCHLIST_CIKS": "SPCX:0001181412,ANT:2130357"},
            )
            self.assertEqual(rc_colon, 0)
            self.assertEqual(rep_colon["status"], "ok")
            self.assertEqual(rep_colon["unresolved_tickers"], [])
            self.assertEqual(rep_colon["filings_processed"], 2)

            # 2) JSON object env var format
            rc_json, rep_json = _run_cli(
                [
                    "--watchlist",
                    "SPCX,ANT",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(tmp_path / "state_json.json"),
                    "--json",
                ],
                env_overrides={"FRONTIER_WATCHLIST_CIKS": '{"SPCX": "0001181412", "ANT": "0002130357"}'},
            )
            self.assertEqual(rc_json, 0)
            self.assertEqual(rep_json["status"], "ok")
            self.assertEqual(rep_json["filings_processed"], 2)

            # 3) CLI --cik overrides env var
            rc_override, rep_override = _run_cli(
                [
                    "--watchlist",
                    "ANT",
                    "--cik",
                    "ANT:2130357",
                    "--mock-dir",
                    str(mock_dir),
                    "--state-file",
                    str(tmp_path / "state_override.json"),
                    "--json",
                ],
                env_overrides={"FRONTIER_WATCHLIST_CIKS": "ANT:9999999999"},
            )
            self.assertEqual(rc_override, 0)
            self.assertEqual(rep_override["status"], "ok")
            self.assertEqual(rep_override["alerts"][0]["cik"], "0002130357")
            self.assertEqual(rep_override["alerts"][0]["triggers"][0]["rule_id"], "ninety_day_clause")

    def test_same_day_8k_snapshot_pin_uses_acceptance_datetime_and_edgar_order(self) -> None:
        """Regression: same-day 8-Ks from different filing agents (smaller accession prefix
        accepted later) must pin the later-accepted filing via acceptanceDateTime AND via
        EDGAR submissions recent-array order when acceptanceDateTime is absent."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # Case 1: acceptanceDateTime present — later-accepted 0000950170-... (< 0001628280-...)
            mock_ts = tmp_path / "mock_with_ts"
            mock_ts.mkdir()
            filings_with_ts = [
                {
                    "form": "8-K",
                    "accessionNumber": "0000950170-26-010001",
                    "filingDate": "2026-12-16",
                    "acceptanceDateTime": "2026-12-16T21:15:00.000Z",
                    "primaryDocument": "later_8k.htm",
                },
                {
                    "form": "8-K",
                    "accessionNumber": "0001628280-26-080001",
                    "filingDate": "2026-12-16",
                    "acceptanceDateTime": "2026-12-16T14:00:00.000Z",
                    "primaryDocument": "earlier_8k.htm",
                },
            ]
            docs = {
                "0001628280-26-080001_earlier_8k.htm": "<html><body><p>Morning 8-K update.</p></body></html>",
                "0000950170-26-010001_later_8k.htm": "<html><body><p>Evening 8-K merger update.</p></body></html>",
            }
            _write_mock_edgar(mock_ts, cik="0001318605", filings=filings_with_ts, documents=docs)

            # 1a) Single run (both processed chronologically: earlier then later)
            state_single = tmp_path / "state_ts_single.json"
            rc_s, rep_s = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_ts),
                    "--state-file",
                    str(state_single),
                    "--limit-per-ticker",
                    "2",
                    "--json",
                ]
            )
            self.assertEqual(rc_s, 0)
            self.assertEqual(rep_s["status"], "ok")
            pin_single = json.loads(state_single.read_text(encoding="utf-8"))["tickers"]["TSLA"][
                "last_by_form"
            ]["8-K"]
            self.assertEqual(pin_single["accessionNumber"], "0000950170-26-010001")
            self.assertEqual(pin_single["acceptance_datetime"], "2026-12-16T21:15:00.000+00:00")

            # 1b) Multi-run backfill (Run 1 processes later, Run 2 backfills earlier)
            state_split = tmp_path / "state_ts_split.json"
            rc_1, rep_1 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_ts),
                    "--state-file",
                    str(state_split),
                    "--limit-per-ticker",
                    "1",
                    "--json",
                ]
            )
            self.assertEqual(rc_1, 3)
            self.assertEqual(rep_1["alerts"][0]["accession_number"], "0000950170-26-010001")

            rc_2, rep_2 = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_ts),
                    "--state-file",
                    str(state_split),
                    "--limit-per-ticker",
                    "1",
                    "--json",
                ]
            )
            self.assertEqual(rc_2, 0)
            self.assertEqual(rep_2["alerts"][0]["accession_number"], "0001628280-26-080001")
            pin_split = json.loads(state_split.read_text(encoding="utf-8"))["tickers"]["TSLA"][
                "last_by_form"
            ]["8-K"]
            self.assertEqual(pin_split["accessionNumber"], "0000950170-26-010001")

            # Case 2: acceptanceDateTime ABSENT — tie-break via EDGAR recent array index (0 = newest)
            mock_no_ts = tmp_path / "mock_no_ts"
            mock_no_ts.mkdir()
            filings_no_ts = [
                {
                    "form": "8-K",
                    "accessionNumber": "0000950170-26-010001",
                    "filingDate": "2026-12-16",
                    "primaryDocument": "later_8k.htm",
                },
                {
                    "form": "8-K",
                    "accessionNumber": "0001628280-26-080001",
                    "filingDate": "2026-12-16",
                    "primaryDocument": "earlier_8k.htm",
                },
            ]
            _write_mock_edgar(mock_no_ts, cik="0001318605", filings=filings_no_ts, documents=docs)

            state_nots = tmp_path / "state_nots.json"
            rc_n1, _ = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_no_ts),
                    "--state-file",
                    str(state_nots),
                    "--limit-per-ticker",
                    "1",
                    "--json",
                ]
            )
            self.assertEqual(rc_n1, 3)
            rc_n2, _ = _run_cli(
                [
                    "--watchlist",
                    "TSLA",
                    "--mock-dir",
                    str(mock_no_ts),
                    "--state-file",
                    str(state_nots),
                    "--limit-per-ticker",
                    "1",
                    "--json",
                ]
            )
            self.assertEqual(rc_n2, 0)
            pin_nots = json.loads(state_nots.read_text(encoding="utf-8"))["tickers"]["TSLA"][
                "last_by_form"
            ]["8-K"]
            self.assertEqual(pin_nots["accessionNumber"], "0000950170-26-010001")

    def test_automation_yaml_exit_code_and_all_clear_contract(self) -> None:
        yaml_path = (
            Path(__file__).resolve().parents[1]
            / ".cursor"
            / "automations"
            / "daily-frontier-brief.yml"
        )
        content = yaml_path.read_text(encoding="utf-8")
        self.assertIn("allowed_exit_codes: [0, 3]", content)
        self.assertIn("status in ['ok', 'degraded']", content)
        self.assertIn("remaining_unseen_filings == 0", content)


if __name__ == "__main__":
    unittest.main()
