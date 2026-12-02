#!/usr/bin/env python3
"""Frontier Intel OS — SEC EDGAR Filing Diff & Red-Alert Monitor.

Zero-dependency Python 3 stdlib CLI that polls SEC EDGAR submissions JSON,
strips filing HTML, diffs new filings against cached snapshots, and scores
Frontier OS red-alert triggers (M&A structure, Nasdaq 5640/5110(a), ASC 805,
lock-up cliffs, 90-day compute clauses, regulatory pincers, IG covenants,
Texas permitting, and silicon/containment triggers).
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

# Established issuers with verified permanent SEC CIKs.
# Newly-listed or private entities (e.g., SPCX, ANT) are NEVER fabricated here;
# resolve them live via SEC company_tickers.json or pass explicit --cik mappings.
DEFAULT_WATCHLIST_CIKS: dict[str, str] = {
    "TSLA": "0001318605",
    "NVDA": "0001045810",
    "AMZN": "0001018724",
    "MSFT": "0000789019",
    "GOOGL": "0001652044",
}

DEFAULT_FORMS: tuple[str, ...] = (
    "8-K",
    "10-Q",
    "10-K",
    "S-4",
    "DEFM14A",
    "424B4",
    "SC 13D",
    "CORRESP",
    "SC TO-T",
)

SEC_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
SEC_ARCHIVES_URL = "https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{doc}"
SEC_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
DEFAULT_USER_AGENT = "FrontierIntelOS/1.0 (research@frontier-intel-os.local)"
DEFAULT_STATE_FILE = ".sec_diff_state.json"


@dataclass(frozen=True)
class TriggerRule:
    rule_id: str
    label: str
    weight: int
    severity: str
    patterns: tuple[str, ...]


RED_ALERT_RULES: tuple[TriggerRule, ...] = (
    TriggerRule(
        rule_id="merger_ratio",
        label="Merger Ratio / Business Combination / Special Committee",
        weight=30,
        severity="CRITICAL",
        patterns=(
            r"\bexchange\s+ratio\b",
            r"\bmerger\s+(?:agreement|ratio|consideration)\b",
            r"\bbusiness\s+combination\b",
            r"\breverse\s+triangular\s+merger\b",
            r"\bspecial\s+committee\b",
            r"\b2025\s+ceo\s+(?:performance\s+)?award\b",
            r"\bchange[\s-]+in[\s-]+control\s+forfeiture\b",
        ),
    ),
    TriggerRule(
        rule_id="nasdaq_5640_5110",
        label="Nasdaq Rule 5640 / IM-5640 / Rule 5110(a) Governance & Re-Listing",
        weight=28,
        severity="CRITICAL",
        patterns=(
            r"\bnasdaq\s+(?:listing\s+)?rule\s+5640\b",
            r"\bim-?5640\b",
            r"\brule\s+5110\s*\(a\)",
            r"\bvoting\s+rights\s+(?:policy|rule)\b",
            r"\b10[\s-]*vote\s+class\s+b\b",
            r"\bdual[\s-]+class\b",
            r"\bre-?listing\s+application\b",
        ),
    ),
    TriggerRule(
        rule_id="asc_805",
        label="ASC 805 Reverse Acquisition / S&P 500 Seasoning",
        weight=25,
        severity="CRITICAL",
        patterns=(
            r"\basc\s*805\b",
            r"\breverse\s+acquisition\b",
            r"\baccounting\s+acquirer\b",
            r"\bs&p\s*500\b",
            r"\b12[\s-]+month\s+seasoning\b",
            r"\bindex\s+(?:waiver|deletion|eligibility)\b",
        ),
    ),
    TriggerRule(
        rule_id="lock_up",
        label="IPO Lock-Up Expiry / VWAP Collar",
        weight=20,
        severity="HIGH",
        patterns=(
            r"\block[\s-]*up\b",
            r"\badditional\s+release\s+shares\b",
            r"\b180[\s-]+day\s+(?:restricted|lock[\s-]*up)\b",
            r"\bvwap\s+collar\b",
            r"\b797\.6\s*m(?:illion)?\b",
        ),
    ),
    TriggerRule(
        rule_id="ninety_day_clause",
        label="90-Day Mutual Termination / Compute Contract Cliff",
        weight=24,
        severity="CRITICAL",
        patterns=(
            r"\b(?:90|ninety)[\s-]+days?['’]?\s+(?:advance\s+)?(?:written\s+)?(?:notice|termination)\b",
            r"\bmutual\s+(?:90|ninety)[\s-]+day\b",
            r"\bnon[\s-]+cancelable\s+(?:period|term|commitment)\b",
            r"\bspacex\.ai\b",
            r"\bcustomer\s+b\b",
        ),
    ),
    TriggerRule(
        rule_id="hsr_cfius_samr",
        label="HSR / CFIUS / SAMR / MOFCOM Regulatory Pincer",
        weight=25,
        severity="CRITICAL",
        patterns=(
            r"\bhart[\s-]+scott[\s-]+rodino\b",
            r"\bhsr\s+(?:act|waiting\s+period|second\s+request)\b",
            r"\bcfius\b",
            r"\bsamr\b",
            r"\bmofcom\b",
            r"\bannouncement\s+no\.?\s*(?:58|61|62)\b",
            r"\brare[\s-]+earth\b",
            r"\bclayton\s+act\b",
            r"\bch(?:apter|\.)\s*15\s+antitrust\b",
        ),
    ),
    TriggerRule(
        rule_id="ig_covenant",
        label="2-of-3 IG Rating Trigger / Credit Facility / Apollo Lease",
        weight=22,
        severity="HIGH",
        patterns=(
            r"\b2[\s-]+of[\s-]+3\b",
            r"\binvestment\s+grade\s+rating\b",
            r"\bbaa3\b",
            r"\bspecified\s+merger\b",
            r"\bproject\s+saturn\b",
            r"\bapollo\s+(?:global|lease|finance)\b",
            r"\bcross[\s-]+default\b",
            r"\b30\s*billion\s+credit\s+facilit",
        ),
    ),
    TriggerRule(
        rule_id="starbase_terafab",
        label="Texas Permitting / Starbase / Grimes County Terafab",
        weight=18,
        severity="HIGH",
        patterns=(
            r"\bstarbase\b",
            r"\bterafab\b",
            r"\bgrimes\s+county\b",
            r"\bcolossal\s*3\b",
            r"\btceq\b",
            r"\bercot\b",
            r"\bdatacenter\s+moratorium\b",
            r"\bhinojosa\b",
            r"\bfaa\s+part\s+450\b",
            r"\bdefense\s+production\s+act\b",
        ),
    ),
    TriggerRule(
        rule_id="firecracker_rubin",
        label="Firecracker Airgap / Vera Rubin / Groq 3 LPX / Silicon Roadmap",
        weight=18,
        severity="HIGH",
        patterns=(
            r"\bfirecracker\b",
            r"\bvera\s+rubin\b",
            r"\bkyber\s+galaxy\b",
            r"\bgroq\s*3\s*lpx\b",
            r"\b55\s*ms\b",
            r"\bgroktimus\b",
            r"\bfailclosed\b",
            r"\btrainium3sr\b",
            r"\bai5\b",
        ),
    ),
)

SEVERITY_RANK: dict[str, int] = {
    "NONE": 0,
    "INFO": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


class _HTMLTextExtractor(HTMLParser):
    """Strip HTML tags cleanly while preserving block-level line breaks."""

    _BLOCK_TAGS = frozenset(
        {
            "p",
            "div",
            "tr",
            "li",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "br",
            "hr",
            "section",
            "article",
            "table",
            "blockquote",
        }
    )
    _SKIP_TAGS = frozenset({"script", "style", "noscript", "head", "svg"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in self._SKIP_TAGS:
            self._skip_depth += 1
        elif self._skip_depth == 0 and t in self._BLOCK_TAGS:
            self._chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in self._SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        elif self._skip_depth == 0 and t in self._BLOCK_TAGS:
            self._chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0 and data:
            self._chunks.append(data)

    def get_text(self) -> str:
        raw = "".join(self._chunks)
        lines = []
        for line in raw.splitlines():
            cleaned = re.sub(r"[ \t\xa0]+", " ", html.unescape(line)).strip()
            if cleaned:
                lines.append(cleaned)
        return "\n".join(lines)


def strip_html(content: str) -> str:
    """Convert SEC HTML/SGML filing content to normalized plain text."""
    if not content:
        return ""
    if "<" not in content and ">" not in content:
        return "\n".join(
            re.sub(r"[ \t\xa0]+", " ", line).strip()
            for line in content.splitlines()
            if line.strip()
        )
    parser = _HTMLTextExtractor()
    parser.feed(content)
    parser.close()
    return parser.get_text()


def normalize_cik(cik: str | int) -> str:
    """Return a zero-padded 10-digit SEC CIK string."""
    digits = re.sub(r"\D", "", str(cik))
    if not digits or len(digits) > 10:
        raise ValueError(f"Invalid CIK value: {cik!r}")
    return digits.zfill(10)


def parse_cik_overrides(raw_overrides: list[str]) -> dict[str, str]:
    """Parse CLI --cik TICKER=CIK arguments."""
    result: dict[str, str] = {}
    for item in raw_overrides:
        if "=" not in item:
            raise ValueError(f"Invalid --cik format {item!r}; expected TICKER=CIK")
        ticker, cik = item.split("=", 1)
        ticker_clean = ticker.strip().upper()
        if not ticker_clean:
            raise ValueError(f"Empty ticker in --cik {item!r}")
        result[ticker_clean] = normalize_cik(cik)
    return result


class RateLimiter:
    """Polite fixed-interval rate limiter for SEC EDGAR requests."""

    def __init__(self, min_interval_sec: float = 0.2) -> None:
        self.min_interval_sec = max(0.0, min_interval_sec)
        self._last_ts: float = 0.0

    def wait(self) -> None:
        if self.min_interval_sec <= 0:
            return
        now = time.monotonic()
        elapsed = now - self._last_ts
        if self._last_ts > 0 and elapsed < self.min_interval_sec:
            time.sleep(self.min_interval_sec - elapsed)
        self._last_ts = time.monotonic()


class EdgarClient:
    """SEC EDGAR submissions and document client with offline mock-dir support."""

    def __init__(
        self,
        user_agent: str,
        min_interval_sec: float = 0.2,
        timeout_sec: float = 20.0,
        mock_dir: Path | None = None,
    ) -> None:
        self.user_agent = user_agent.strip() or DEFAULT_USER_AGENT
        self.timeout_sec = timeout_sec
        self.mock_dir = mock_dir
        self._limiter = RateLimiter(0.0 if mock_dir else min_interval_sec)
        self._ticker_cache: dict[str, str] | None = None

    def _http_get_text(self, url: str) -> str:
        self._limiter.wait()
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept-Encoding": "identity",
                "Accept": "application/json, text/html, text/plain, */*",
            },
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            raw = resp.read()
            charset = resp.headers.get_content_charset() or "utf-8"
            return raw.decode(charset, errors="replace")

    def load_company_tickers(self) -> dict[str, str]:
        """Resolve ticker -> 10-digit CIK via SEC company_tickers.json (or mock dir)."""
        if self._ticker_cache is not None:
            return self._ticker_cache

        raw_data: Any = None
        if self.mock_dir is not None:
            mock_tickers = self.mock_dir / "company_tickers.json"
            if mock_tickers.exists():
                raw_data = json.loads(mock_tickers.read_text(encoding="utf-8"))
        else:
            raw_data = json.loads(self._http_get_text(SEC_TICKERS_URL))

        mapping: dict[str, str] = {}
        if isinstance(raw_data, dict):
            for entry in raw_data.values():
                if isinstance(entry, dict) and "ticker" in entry and "cik_str" in entry:
                    try:
                        mapping[str(entry["ticker"]).upper()] = normalize_cik(entry["cik_str"])
                    except ValueError:
                        continue
        self._ticker_cache = mapping
        return mapping

    def resolve_cik(self, ticker: str, explicit_ciks: dict[str, str]) -> str | None:
        t = ticker.upper()
        if t in explicit_ciks:
            return normalize_cik(explicit_ciks[t])
        if t in DEFAULT_WATCHLIST_CIKS:
            return DEFAULT_WATCHLIST_CIKS[t]
        try:
            live_map = self.load_company_tickers()
            return live_map.get(t)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            return None

    def fetch_submissions(self, cik: str) -> dict[str, Any]:
        cik10 = normalize_cik(cik)
        if self.mock_dir is not None:
            path = self.mock_dir / f"CIK{cik10}.json"
            if not path.exists():
                raise FileNotFoundError(f"Mock submissions JSON not found: {path}")
            return json.loads(path.read_text(encoding="utf-8"))
        url = SEC_SUBMISSIONS_URL.format(cik=cik10)
        return json.loads(self._http_get_text(url))

    def fetch_document(self, cik: str, accession_number: str, primary_document: str) -> str:
        cik10 = normalize_cik(cik)
        acc_nodash = accession_number.replace("-", "")
        if self.mock_dir is not None:
            candidates = [
                self.mock_dir / "documents" / cik10 / acc_nodash / primary_document,
                self.mock_dir / "documents" / f"{accession_number}_{primary_document}",
                self.mock_dir / "documents" / primary_document,
                self.mock_dir / f"{accession_number}_{primary_document}",
                self.mock_dir / primary_document,
            ]
            for candidate in candidates:
                if candidate.exists():
                    return candidate.read_text(encoding="utf-8", errors="replace")
            raise FileNotFoundError(
                f"Mock filing document not found for {cik10}/{accession_number}/{primary_document}"
            )
        url = SEC_ARCHIVES_URL.format(
            cik_int=int(cik10),
            acc_nodash=acc_nodash,
            doc=primary_document,
        )
        return self._http_get_text(url)


def form_matches(form_type: str, watched_forms: set[str]) -> bool:
    """Match exact form type or amendment (e.g., 8-K/A matches 8-K)."""
    ft = form_type.strip().upper()
    if ft in watched_forms:
        return True
    base = ft.split("/", 1)[0]
    return base in watched_forms


def extract_recent_filings(
    submissions: dict[str, Any],
    watched_forms: set[str],
    limit: int = 5,
) -> list[dict[str, str]]:
    """Extract matching filings from SEC submissions JSON ordered newest-first."""
    recent = submissions.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    accessions = recent.get("accessionNumber", [])
    filing_dates = recent.get("filingDate", [])
    report_dates = recent.get("reportDate", [])
    primary_docs = recent.get("primaryDocument", [])
    descriptions = recent.get("primaryDocDescription", [])

    total = min(len(forms), len(accessions), len(filing_dates), len(primary_docs))
    matched: list[dict[str, str]] = []
    for idx in range(total):
        form = str(forms[idx]).strip()
        if not form_matches(form, watched_forms):
            continue
        matched.append(
            {
                "form": form,
                "accessionNumber": str(accessions[idx]).strip(),
                "filingDate": str(filing_dates[idx]).strip(),
                "reportDate": str(report_dates[idx]).strip() if idx < len(report_dates) else "",
                "primaryDocument": str(primary_docs[idx]).strip(),
                "primaryDocDescription": (
                    str(descriptions[idx]).strip() if idx < len(descriptions) else ""
                ),
            }
        )
        if len(matched) >= limit:
            break
    return matched


def compute_unified_diff(
    old_text: str,
    new_text: str,
    from_label: str,
    to_label: str,
    context_lines: int = 2,
    max_diff_lines: int = 120,
) -> tuple[str, int, int]:
    """Compute unified diff plus added/removed line counts."""
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()
    diff_iter = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=from_label,
            tofile=to_label,
            n=context_lines,
            lineterm="",
        )
    )
    added = sum(1 for ln in diff_iter if ln.startswith("+") and not ln.startswith("+++"))
    removed = sum(1 for ln in diff_iter if ln.startswith("-") and not ln.startswith("---"))
    if len(diff_iter) > max_diff_lines:
        truncated = diff_iter[:max_diff_lines] + [
            f"... [truncated {len(diff_iter) - max_diff_lines} diff lines]"
        ]
        return "\n".join(truncated), added, removed
    return "\n".join(diff_iter), added, removed


def score_triggers(text: str) -> dict[str, Any]:
    """Score Frontier OS red-alert triggers on filing or added-diff text."""
    if not text:
        return {"score": 0, "severity": "NONE", "matches": []}

    matches: list[dict[str, Any]] = []
    total_score = 0
    highest_severity = "NONE"

    for rule in RED_ALERT_RULES:
        hit_snippets: list[str] = []
        for pattern in rule.patterns:
            for m in re.finditer(pattern, text, flags=re.IGNORECASE):
                start = max(0, m.start() - 40)
                end = min(len(text), m.end() + 40)
                snippet = re.sub(r"\s+", " ", text[start:end]).strip()
                if snippet not in hit_snippets:
                    hit_snippets.append(snippet)
                if len(hit_snippets) >= 3:
                    break
            if len(hit_snippets) >= 3:
                break

        if hit_snippets:
            total_score += rule.weight
            if SEVERITY_RANK[rule.severity] > SEVERITY_RANK[highest_severity]:
                highest_severity = rule.severity
            matches.append(
                {
                    "rule_id": rule.rule_id,
                    "label": rule.label,
                    "severity": rule.severity,
                    "weight": rule.weight,
                    "snippets": hit_snippets,
                }
            )

    if total_score >= 50:
        highest_severity = "CRITICAL"
    elif total_score >= 25 and SEVERITY_RANK[highest_severity] < SEVERITY_RANK["HIGH"]:
        highest_severity = "HIGH"
    elif total_score > 0 and highest_severity == "NONE":
        highest_severity = "MEDIUM"

    return {
        "score": total_score,
        "severity": highest_severity,
        "matches": matches,
    }


def load_state(state_path: Path) -> dict[str, Any]:
    if not state_path.exists():
        return {"version": 1, "tickers": {}}
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("tickers"), dict):
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return {"version": 1, "tickers": {}}


def save_state(state_path: Path, state: dict[str, Any]) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = state_path.with_suffix(state_path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(state_path)


@dataclass
class RunConfig:
    watchlist: list[str]
    cik_overrides: dict[str, str]
    forms: set[str]
    state_file: Path
    user_agent: str
    dry_run: bool = False
    mock_dir: Path | None = None
    limit_per_ticker: int = 3
    min_interval_sec: float = 0.2
    max_diff_lines: int = 120
    extra_errors: list[str] = field(default_factory=list)


def run_monitor(cfg: RunConfig) -> dict[str, Any]:
    """Execute one SEC EDGAR diff and trigger-scoring pass."""
    client = EdgarClient(
        user_agent=cfg.user_agent,
        min_interval_sec=cfg.min_interval_sec,
        mock_dir=cfg.mock_dir,
    )
    state = load_state(cfg.state_file)
    tickers_state: dict[str, Any] = state.setdefault("tickers", {})

    unresolved: list[str] = []
    errors: list[dict[str, str]] = []
    alerts: list[dict[str, Any]] = []
    filings_processed = 0
    max_severity = "NONE"

    for ticker in cfg.watchlist:
        ticker_u = ticker.upper()
        cik = client.resolve_cik(ticker_u, cfg.cik_overrides)
        if not cik:
            unresolved.append(ticker_u)
            continue

        try:
            submissions = client.fetch_submissions(cik)
        except Exception as exc:  # noqa: BLE001
            errors.append({"ticker": ticker_u, "cik": cik, "error": str(exc)})
            continue

        recent_filings = extract_recent_filings(
            submissions, watched_forms=cfg.forms, limit=cfg.limit_per_ticker
        )
        t_state = tickers_state.setdefault(
            ticker_u, {"cik": cik, "seen_accessions": [], "last_by_form": {}}
        )
        seen_set = set(t_state.get("seen_accessions", []))
        last_by_form: dict[str, Any] = t_state.setdefault("last_by_form", {})

        # Process oldest-to-newest among unseen filings so diffs chain cleanly
        unseen = [f for f in reversed(recent_filings) if f["accessionNumber"] not in seen_set]
        for filing in unseen:
            acc = filing["accessionNumber"]
            form = filing["form"]
            base_form = form.split("/", 1)[0].upper()
            doc = filing["primaryDocument"]

            try:
                raw_doc = client.fetch_document(cik, acc, doc)
            except Exception as exc:  # noqa: BLE001
                errors.append(
                    {"ticker": ticker_u, "cik": cik, "accession": acc, "error": str(exc)}
                )
                continue

            filings_processed += 1
            plain_text = strip_html(raw_doc)
            prev_snapshot = last_by_form.get(base_form)
            prev_text = prev_snapshot.get("text", "") if isinstance(prev_snapshot, dict) else ""
            prev_acc = (
                prev_snapshot.get("accessionNumber", "baseline")
                if isinstance(prev_snapshot, dict)
                else "baseline"
            )

            diff_text, added_lines, removed_lines = compute_unified_diff(
                prev_text,
                plain_text,
                from_label=f"{ticker_u}:{base_form}:{prev_acc}",
                to_label=f"{ticker_u}:{form}:{acc}",
                max_diff_lines=cfg.max_diff_lines,
            )

            # Score triggers primarily on newly added lines (or full text on first baseline)
            if prev_text:
                added_only = "\n".join(
                    ln[1:]
                    for ln in diff_text.splitlines()
                    if ln.startswith("+") and not ln.startswith("+++")
                )
                trigger_result = score_triggers(added_only or plain_text)
            else:
                trigger_result = score_triggers(plain_text)

            sev = trigger_result["severity"]
            if SEVERITY_RANK[sev] > SEVERITY_RANK[max_severity]:
                max_severity = sev

            filing_url = SEC_ARCHIVES_URL.format(
                cik_int=int(cik),
                acc_nodash=acc.replace("-", ""),
                doc=doc,
            )

            alerts.append(
                {
                    "ticker": ticker_u,
                    "cik": cik,
                    "form": form,
                    "accession_number": acc,
                    "filing_date": filing["filingDate"],
                    "report_date": filing["reportDate"],
                    "primary_document": doc,
                    "url": filing_url,
                    "previous_accession": prev_acc if prev_text else None,
                    "added_lines": added_lines,
                    "removed_lines": removed_lines,
                    "score": trigger_result["score"],
                    "severity": sev,
                    "triggers": trigger_result["matches"],
                    "unified_diff": diff_text,
                }
            )

            seen_set.add(acc)
            t_state["seen_accessions"] = sorted(seen_set)
            last_by_form[base_form] = {
                "accessionNumber": acc,
                "filingDate": filing["filingDate"],
                "text": plain_text[:200_000],
            }

    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    if not cfg.dry_run:
        save_state(cfg.state_file, state)

    swarm_recommended = SEVERITY_RANK[max_severity] >= SEVERITY_RANK["HIGH"]

    return {
        "as_of_utc": datetime.now(timezone.utc).isoformat(),
        "dry_run": cfg.dry_run,
        "mock_mode": cfg.mock_dir is not None,
        "watchlist": [t.upper() for t in cfg.watchlist],
        "unresolved_tickers": unresolved,
        "filings_processed": filings_processed,
        "max_severity": max_severity,
        "swarm_trigger_recommended": swarm_recommended,
        "alerts": alerts,
        "errors": errors,
    }


def format_human_report(result: dict[str, Any]) -> str:
    lines = [
        f"Frontier OS SEC Diff | UTC: {result['as_of_utc']} | Max Severity: {result['max_severity']} | Swarm Trigger: {result['swarm_trigger_recommended']}",
        f"Checked: {', '.join(result['watchlist'])} | New filings: {result['filings_processed']} | Dry-run: {result['dry_run']}",
    ]
    if result["unresolved_tickers"]:
        lines.append(
            f"Unresolved tickers (pass --cik TICKER=CIK or ensure live SEC lookup): {', '.join(result['unresolved_tickers'])}"
        )
    for alert in result["alerts"]:
        trig_ids = ", ".join(t["rule_id"] for t in alert["triggers"]) or "none"
        lines.append(
            f"- [{alert['severity']}] {alert['ticker']} {alert['form']} ({alert['filing_date']}, {alert['accession_number']}) "
            f"score={alert['score']} (+{alert['added_lines']}/-{alert['removed_lines']} lines) triggers=[{trig_ids}]"
        )
    if result["errors"]:
        for err in result["errors"]:
            lines.append(f"! ERROR {err.get('ticker', '?')}: {err.get('error', '')}")
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Frontier Intel OS — SEC EDGAR Filing Diff & Red-Alert CLI"
    )
    parser.add_argument(
        "--watchlist",
        default=",".join(DEFAULT_WATCHLIST_CIKS.keys()),
        help="Comma-separated ticker list (default: TSLA,NVDA,AMZN,MSFT,GOOGL). Add SPCX,ANT with --cik or live lookup.",
    )
    parser.add_argument(
        "--cik",
        action="append",
        default=[],
        metavar="TICKER=CIK",
        help="Explicit ticker-to-CIK mapping (repeatable, e.g. --cik SPCX=0001181412).",
    )
    parser.add_argument(
        "--forms",
        default=",".join(DEFAULT_FORMS),
        help="Comma-separated SEC form types to monitor.",
    )
    parser.add_argument(
        "--state-file",
        default=DEFAULT_STATE_FILE,
        help=f"Path to persistent JSON state cache (default: {DEFAULT_STATE_FILE}).",
    )
    parser.add_argument(
        "--user-agent",
        default=os.environ.get("SEC_USER_AGENT", DEFAULT_USER_AGENT),
        help="SEC EDGAR compliant User-Agent header (default: $SEC_USER_AGENT).",
    )
    parser.add_argument(
        "--limit-per-ticker",
        type=int,
        default=3,
        help="Max recent matching filings inspected per ticker (default: 3).",
    )
    parser.add_argument(
        "--min-interval",
        type=float,
        default=0.2,
        help="Minimum delay in seconds between live SEC HTTP calls (default: 0.2).",
    )
    parser.add_argument(
        "--mock-dir",
        default=None,
        help="Local directory containing offline mock SEC JSON and filing documents.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run diff and scoring without writing state file.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output to stdout.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        cik_overrides = parse_cik_overrides(args.cik)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    watchlist = [t.strip().upper() for t in args.watchlist.split(",") if t.strip()]
    forms = {f.strip().upper() for f in args.forms.split(",") if f.strip()}
    mock_dir = Path(args.mock_dir) if args.mock_dir else None

    cfg = RunConfig(
        watchlist=watchlist,
        cik_overrides=cik_overrides,
        forms=forms,
        state_file=Path(args.state_file),
        user_agent=args.user_agent,
        dry_run=args.dry_run,
        mock_dir=mock_dir,
        limit_per_ticker=max(1, args.limit_per_ticker),
        min_interval_sec=max(0.0, args.min_interval),
    )

    result = run_monitor(cfg)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_human_report(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
