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
# resolve them live via SEC company_tickers.json or pass explicit FRONTIER_WATCHLIST_CIKS / --cik.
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
ENV_WATCHLIST_CIKS = "FRONTIER_WATCHLIST_CIKS"

EXIT_OK = 0
EXIT_ERROR = 2
EXIT_DEGRADED = 3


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


def _split_ticker_cik_pair(item: str, source_label: str) -> tuple[str, str]:
    sep = ":" if ":" in item else ("=" if "=" in item else None)
    if sep is None:
        raise ValueError(f"Invalid {source_label} entry {item!r}; expected TICKER:CIK or TICKER=CIK")
    ticker, cik = item.split(sep, 1)
    ticker_clean = ticker.strip().upper()
    if not ticker_clean:
        raise ValueError(f"Empty ticker in {source_label} entry {item!r}")
    return ticker_clean, normalize_cik(cik)


def parse_env_watchlist_ciks(raw_value: str | None) -> dict[str, str]:
    """Parse FRONTIER_WATCHLIST_CIKS env var.

    Supports:
    - JSON object: '{"SPCX": "0001181412", "ANT": "0002130357"}'
    - Delimited pairs: 'SPCX:0001181412,ANT:0002130357' (or 'SPCX=...,ANT=...')
    """
    if not raw_value or not raw_value.strip():
        return {}

    text = raw_value.strip()
    if text.startswith("{"):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {ENV_WATCHLIST_CIKS}: {exc}") from exc
        if not isinstance(parsed, dict):
            raise ValueError(f"{ENV_WATCHLIST_CIKS} JSON must be an object mapping TICKER -> CIK")
        result: dict[str, str] = {}
        for k, v in parsed.items():
            ticker_clean = str(k).strip().upper()
            if not ticker_clean:
                raise ValueError(f"Empty ticker key in {ENV_WATCHLIST_CIKS}")
            result[ticker_clean] = normalize_cik(v)
        return result

    result = {}
    for raw_item in text.split(","):
        item = raw_item.strip()
        if not item:
            continue
        ticker, cik10 = _split_ticker_cik_pair(item, ENV_WATCHLIST_CIKS)
        result[ticker] = cik10
    return result


def parse_cik_overrides(raw_overrides: list[str]) -> dict[str, str]:
    """Parse CLI --cik TICKER=CIK or TICKER:CIK arguments."""
    result: dict[str, str] = {}
    for item in raw_overrides:
        ticker, cik10 = _split_ticker_cik_pair(item, "--cik")
        result[ticker] = cik10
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


def normalize_acceptance_datetime(raw_value: str | None) -> str:
    """Normalize SEC EDGAR acceptanceDateTime to canonical UTC ISO-8601 string."""
    if not raw_value:
        return ""
    cleaned = str(raw_value).strip()
    if not cleaned:
        return ""
    try:
        dt = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
        return dt.isoformat(timespec="milliseconds")
    except ValueError:
        return cleaned


def _is_filing_at_least_as_recent(
    filing_date: str,
    acceptance_datetime: str,
    accession_number: str,
    prev_snapshot: dict[str, Any] | None,
    recent_rank: dict[str, int],
) -> bool:
    """Return True if the candidate filing is at least as recent as prev_snapshot.

    Ranks recency by:
    1. filingDate (YYYY-MM-DD) when dates differ.
    2. Normalized UTC acceptanceDateTime when both filings have one on the same day.
    3. Exact EDGAR submissions `recent` array position (index 0 = newest) as tie-breaker
       when both accessions appear in the current submissions response.
    4. Fallback tuple `(acceptance_datetime or filing_date, filing_date, accession_number)`.
    """
    if not isinstance(prev_snapshot, dict):
        return True

    prev_date = str(prev_snapshot.get("filingDate", "")).strip()
    prev_acc = str(prev_snapshot.get("accessionNumber", "")).strip()
    prev_accept = normalize_acceptance_datetime(prev_snapshot.get("acceptance_datetime"))
    cand_accept = normalize_acceptance_datetime(acceptance_datetime)

    if filing_date != prev_date:
        return filing_date > prev_date

    if cand_accept and prev_accept and cand_accept != prev_accept:
        return cand_accept > prev_accept

    if accession_number in recent_rank and prev_acc in recent_rank:
        return recent_rank[accession_number] <= recent_rank[prev_acc]

    return (cand_accept or filing_date, filing_date, accession_number) >= (
        prev_accept or prev_date,
        prev_date,
        prev_acc,
    )


def extract_recent_filings(
    submissions: dict[str, Any],
    watched_forms: set[str],
    limit: int | None = None,
    seen_accessions: set[str] | None = None,
) -> list[dict[str, str]]:
    """Extract matching filings from SEC submissions JSON ordered newest-first.

    Filters out already-seen accessions BEFORE applying any optional limit so
    filing bursts exceeding limit_per_ticker are never permanently skipped.
    """
    recent = submissions.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    accessions = recent.get("accessionNumber", [])
    filing_dates = recent.get("filingDate", [])
    acceptance_dts = recent.get("acceptanceDateTime", [])
    report_dates = recent.get("reportDate", [])
    primary_docs = recent.get("primaryDocument", [])
    descriptions = recent.get("primaryDocDescription", [])

    total = min(len(forms), len(accessions), len(filing_dates), len(primary_docs))
    matched: list[dict[str, str]] = []
    for idx in range(total):
        form = str(forms[idx]).strip()
        if not form_matches(form, watched_forms):
            continue
        acc = str(accessions[idx]).strip()
        if seen_accessions and acc in seen_accessions:
            continue
        raw_accept = str(acceptance_dts[idx]).strip() if idx < len(acceptance_dts) else ""
        matched.append(
            {
                "form": form,
                "accessionNumber": acc,
                "filingDate": str(filing_dates[idx]).strip(),
                "acceptanceDateTime": normalize_acceptance_datetime(raw_accept),
                "reportDate": str(report_dates[idx]).strip() if idx < len(report_dates) else "",
                "primaryDocument": str(primary_docs[idx]).strip(),
                "primaryDocDescription": (
                    str(descriptions[idx]).strip() if idx < len(descriptions) else ""
                ),
            }
        )
        if limit is not None and len(matched) >= limit:
            break
    return matched


@dataclass(frozen=True)
class DiffResult:
    display_diff: str
    added_text: str
    added_lines: int
    removed_lines: int
    diff_truncated: bool


def compute_unified_diff(
    old_text: str,
    new_text: str,
    from_label: str,
    to_label: str,
    context_lines: int = 2,
    max_diff_lines: int = 120,
) -> DiffResult:
    """Compute unified diff, extracting full added lines BEFORE display truncation."""
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()
    full_diff = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=from_label,
            tofile=to_label,
            n=context_lines,
            lineterm="",
        )
    )
    added_only_lines = [
        ln[1:] for ln in full_diff if ln.startswith("+") and not ln.startswith("+++")
    ]
    removed_count = sum(
        1 for ln in full_diff if ln.startswith("-") and not ln.startswith("---")
    )
    diff_truncated = len(full_diff) > max_diff_lines
    if diff_truncated:
        display_lines = full_diff[:max_diff_lines] + [
            f"... [truncated {len(full_diff) - max_diff_lines} diff lines]"
        ]
    else:
        display_lines = full_diff

    return DiffResult(
        display_diff="\n".join(display_lines),
        added_text="\n".join(added_only_lines),
        added_lines=len(added_only_lines),
        removed_lines=removed_count,
        diff_truncated=diff_truncated,
    )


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
    max_snapshot_chars: int | None = None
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
    tickers_succeeded = 0
    remaining_unseen_total = 0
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

        t_state = tickers_state.setdefault(
            ticker_u, {"cik": cik, "seen_accessions": [], "last_by_form": {}}
        )
        seen_set = set(t_state.get("seen_accessions", []))
        last_by_form: dict[str, Any] = t_state.setdefault("last_by_form", {})

        # Track exact EDGAR submissions `recent` array position (index 0 = newest)
        # across all accessions for same-day tie-breaking when acceptanceDateTime is absent.
        raw_recent_accessions = submissions.get("filings", {}).get("recent", {}).get("accessionNumber", [])
        recent_rank: dict[str, int] = {
            str(a).strip(): idx for idx, a in enumerate(raw_recent_accessions) if str(a).strip()
        }

        # Filter out seen accessions BEFORE applying limit_per_ticker.
        # When limit_per_ticker > 0 truncates a burst, select the NEWEST unseen filings
        # (and process that window chronologically) so the newest merger 8-K is never
        # deferred behind older filings; limit_per_ticker == 0 processes all unseen filings.
        all_unseen_newest_first = extract_recent_filings(
            submissions,
            watched_forms=cfg.forms,
            limit=None,
            seen_accessions=seen_set,
        )
        if cfg.limit_per_ticker > 0:
            selected_newest_first = all_unseen_newest_first[: cfg.limit_per_ticker]
        else:
            selected_newest_first = all_unseen_newest_first
        batch = list(reversed(selected_newest_first))
        remaining_unseen_total += max(0, len(all_unseen_newest_first) - len(batch))

        ticker_had_doc_error = False
        for filing in batch:
            acc = filing["accessionNumber"]
            form = filing["form"]
            base_form = form.split("/", 1)[0].upper()
            doc = filing["primaryDocument"]

            try:
                raw_doc = client.fetch_document(cik, acc, doc)
            except Exception as exc:  # noqa: BLE001
                ticker_had_doc_error = True
                errors.append(
                    {"ticker": ticker_u, "cik": cik, "accession": acc, "error": str(exc)}
                )
                continue

            filings_processed += 1
            plain_text = strip_html(raw_doc)
            prev_snapshot = last_by_form.get(base_form)
            has_baseline = isinstance(prev_snapshot, dict) and "text" in prev_snapshot
            prev_text = str(prev_snapshot.get("text", "")) if has_baseline else ""
            prev_acc = (
                str(prev_snapshot.get("accessionNumber", "baseline"))
                if has_baseline
                else "baseline"
            )

            # Symmetric snapshot capping: default None stores & compares full normalized text.
            # If a cap is configured (or carried by a previously truncated snapshot), apply
            # the exact same cap to BOTH prev_text and plain_text so unchanged tails never diff.
            prev_cap = (
                prev_snapshot.get("max_snapshot_chars")
                if isinstance(prev_snapshot, dict) and prev_snapshot.get("truncated")
                else None
            )
            effective_caps = [
                c for c in (cfg.max_snapshot_chars, prev_cap) if isinstance(c, int) and c > 0
            ]
            compare_cap = min(effective_caps) if effective_caps else None

            if compare_cap is not None:
                prev_for_diff = prev_text[:compare_cap]
                new_for_diff = plain_text[:compare_cap]
                snapshot_truncated = len(plain_text) > compare_cap or bool(
                    isinstance(prev_snapshot, dict) and prev_snapshot.get("truncated")
                )
            else:
                prev_for_diff = prev_text
                new_for_diff = plain_text
                snapshot_truncated = False

            diff_res = compute_unified_diff(
                prev_for_diff,
                new_for_diff,
                from_label=f"{ticker_u}:{base_form}:{prev_acc}",
                to_label=f"{ticker_u}:{form}:{acc}",
                max_diff_lines=cfg.max_diff_lines,
            )

            # Score triggers strictly on full added lines when a baseline exists
            # (never fall back to plain_text when added_text is empty).
            if has_baseline:
                trigger_result = score_triggers(diff_res.added_text)
            else:
                trigger_result = score_triggers(new_for_diff)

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
                    "acceptance_datetime": filing.get("acceptanceDateTime", ""),
                    "report_date": filing["reportDate"],
                    "primary_document": doc,
                    "url": filing_url,
                    "previous_accession": prev_acc if has_baseline else None,
                    "added_lines": diff_res.added_lines,
                    "removed_lines": diff_res.removed_lines,
                    "diff_truncated": diff_res.diff_truncated,
                    "truncated": snapshot_truncated,
                    "score": trigger_result["score"],
                    "severity": sev,
                    "triggers": trigger_result["matches"],
                    "unified_diff": diff_res.display_diff,
                }
            )

            seen_set.add(acc)
            t_state["seen_accessions"] = sorted(seen_set)
            if cfg.max_snapshot_chars is not None and cfg.max_snapshot_chars > 0:
                persisted_text = plain_text[: cfg.max_snapshot_chars]
                persisted_truncated = len(plain_text) > cfg.max_snapshot_chars
            else:
                persisted_text = plain_text
                persisted_truncated = False

            if _is_filing_at_least_as_recent(
                filing_date=filing["filingDate"],
                acceptance_datetime=filing.get("acceptanceDateTime", ""),
                accession_number=acc,
                prev_snapshot=prev_snapshot if isinstance(prev_snapshot, dict) else None,
                recent_rank=recent_rank,
            ):
                last_by_form[base_form] = {
                    "accessionNumber": acc,
                    "filingDate": filing["filingDate"],
                    "acceptance_datetime": filing.get("acceptanceDateTime", ""),
                    "text": persisted_text,
                    "truncated": persisted_truncated,
                    "max_snapshot_chars": cfg.max_snapshot_chars,
                }

        if not ticker_had_doc_error:
            tickers_succeeded += 1

    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    if not cfg.dry_run:
        save_state(cfg.state_file, state)

    tickers_requested = len(cfg.watchlist)
    error_count = len(errors)
    unresolved_count = len(unresolved)

    if tickers_requested == 0 or (tickers_succeeded == 0 and (error_count > 0 or unresolved_count > 0)):
        status = "error"
    elif error_count > 0 or unresolved_count > 0 or remaining_unseen_total > 0:
        status = "degraded"
    else:
        status = "ok"

    swarm_recommended = SEVERITY_RANK[max_severity] >= SEVERITY_RANK["HIGH"]

    return {
        "status": status,
        "as_of_utc": datetime.now(timezone.utc).isoformat(),
        "dry_run": cfg.dry_run,
        "mock_mode": cfg.mock_dir is not None,
        "watchlist": [t.upper() for t in cfg.watchlist],
        "tickers_requested": tickers_requested,
        "tickers_succeeded": tickers_succeeded,
        "unresolved_tickers": unresolved,
        "unresolved_count": unresolved_count,
        "error_count": error_count,
        "filings_processed": filings_processed,
        "remaining_unseen_filings": remaining_unseen_total,
        "max_severity": max_severity,
        "swarm_trigger_recommended": swarm_recommended,
        "alerts": alerts,
        "errors": errors,
    }


def format_human_report(result: dict[str, Any]) -> str:
    lines = [
        f"Frontier OS SEC Diff | Status: {result['status'].upper()} | UTC: {result['as_of_utc']} | Max Severity: {result['max_severity']} | Swarm Trigger: {result['swarm_trigger_recommended']}",
        f"Checked: {', '.join(result['watchlist'])} ({result['tickers_succeeded']}/{result['tickers_requested']} ok) | New filings: {result['filings_processed']} | Backlog: {result['remaining_unseen_filings']} | Errors: {result['error_count']} | Unresolved: {result['unresolved_count']} | Dry-run: {result['dry_run']}",
    ]
    if result["unresolved_tickers"]:
        lines.append(
            f"Unresolved tickers (set {ENV_WATCHLIST_CIKS} or pass --cik TICKER:CIK): {', '.join(result['unresolved_tickers'])}"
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
        help="Comma-separated ticker list (default: TSLA,NVDA,AMZN,MSFT,GOOGL). Add SPCX,ANT via FRONTIER_WATCHLIST_CIKS, --cik, or live lookup.",
    )
    parser.add_argument(
        "--cik",
        action="append",
        default=[],
        metavar="TICKER:CIK",
        help="Explicit ticker-to-CIK override (repeatable, TICKER:CIK or TICKER=CIK; overrides FRONTIER_WATCHLIST_CIKS).",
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
        help="Max unseen matching filings processed per ticker per run (newest window processed chronologically; 0 = unlimited, default: 3).",
    )
    parser.add_argument(
        "--max-diff-lines",
        type=int,
        default=120,
        help="Max unified diff lines included in display output (scoring always runs on full added lines).",
    )
    parser.add_argument(
        "--max-snapshot-chars",
        type=int,
        default=None,
        help="Optional symmetric character cap applied to both baseline and new filing text before diffing (default: uncapped).",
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
        env_ciks = parse_env_watchlist_ciks(os.environ.get(ENV_WATCHLIST_CIKS))
        cli_ciks = parse_cik_overrides(args.cik)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    # CLI --cik overrides FRONTIER_WATCHLIST_CIKS env var
    cik_overrides = {**env_ciks, **cli_ciks}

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
        limit_per_ticker=max(0, args.limit_per_ticker),
        min_interval_sec=max(0.0, args.min_interval),
        max_diff_lines=max(1, args.max_diff_lines),
        max_snapshot_chars=args.max_snapshot_chars,
    )

    result = run_monitor(cfg)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_human_report(result))

    # Distinct fail-closed exit codes:
    # 0 = ok (all tickers succeeded, 0 errors, 0 unresolved, 0 remaining unseen filings)
    # 3 = degraded (partial success, unresolved ticker, or unseen filing backlog remaining)
    # 2 = error (total outage / zero tickers succeeded / fatal failure)
    if result["status"] == "ok":
        return EXIT_OK
    if result["status"] == "degraded":
        return EXIT_DEGRADED
    return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
