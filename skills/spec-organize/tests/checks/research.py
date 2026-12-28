"""Research-only rules (SPEC-STANDARD.md, Research topics; research-standard design DSGN-A, DSGN-D, DSGN-E, DSGN-F, DSGN-G; ARD-CM, ARD-CO)."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from checks.doc_types import RESEARCH_TYPES, SOFTWARE_TYPES
from checks.frontmatter import Finding, _parse_frontmatter

_MON_LINES = ("触发", "关联", "完成标准")
_EV_ID = re.compile(r"EV-[A-Z]+(?![A-Z])")
_EV_RANGE = re.compile(r"(EV-[A-Z]+)(?:`|\]\([^)]*\))?\s*(?:到|至|to|[~–—-])\s*[`\[]?(EV-[A-Z]+)")
_EV_ROW = re.compile(r"^\|\s*(EV-[A-Z]+)\s*\|(.*)$", re.M)
_RQ_ROW = re.compile(r"^\|\s*(RQ-[A-Z]+)\s*\|", re.M)
_LOG_ROW = re.compile(r"^\|\s*(KJ-[A-Z]+)\s*\|(?!.*~~)", re.M)
_LOCATOR = re.compile(r"https?://|raw/")
_KJ_ENTRY = re.compile(r"^### (KJ-[A-Z]+)\b")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_SOURCE_LEVELS = ("原文", "转述", "百科")
_PENDING = "待确认"


def _field(body: str, label: str) -> str | None:
    """Value of a `- <label>：` line in an appendix entry; None when the line is absent."""
    m = re.search(rf"(?m)^\s*[-*]\s*(?:\*\*)?{label}(?:\*\*)?\s*[：:]\s*(.*)$", body)
    return m.group(1).strip() if m else None


def _basis_ids(basis: str, known: set[str]) -> set[str]:
    """The EV-* that a 依据 cites; a range stands for every known row between its two ends."""
    def order(ident: str) -> tuple[int, str]:
        return len(ident), ident  # EV-Z comes before EV-AA

    cited = set(_EV_ID.findall(basis))
    for low, high in _EV_RANGE.findall(basis):
        cited |= {ident for ident in known if order(low) <= order(ident) <= order(high)}
    return cited


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").replace("\\|", "\0").split("|")]


def _kj_entries(raw: str) -> dict[str, str]:
    return _h2_sections(raw, _KJ_ENTRY)


def _is_judgment_log(raw: str) -> bool:
    fm = _parse_frontmatter(raw)
    return bool(fm) and fm.get("type") == "judgment-log"


def _h2_sections(raw: str, heading: re.Pattern[str]) -> dict[str, str]:
    """`## <id> …` sections keyed by the id the heading pattern captures."""
    parts = re.split(r"(?m)^(##+ .*)$", raw)
    out: dict[str, str] = {}
    for i in range(1, len(parts), 2):
        m = heading.match(parts[i])
        if m:
            out[m.group(1)] = parts[i + 1] if i + 1 < len(parts) else ""
    return out


def _section(raw: str, title: str) -> str:
    m = re.search(rf"(?ms)^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", raw)
    return m.group(1) if m else ""


def check_monitoring_items(path: Path, text: str | None = None) -> list[Finding]:
    """Each `## MON-*` item writes 触发, 关联 and 完成标准 (DSGN-D)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm or fm.get("type") != "monitoring-plan":
        return []
    items = _h2_sections(raw, re.compile(r"^## (MON-[A-Z]+)\b"))
    return [
        Finding("research", str(path), f"{ident} needs a **{label}：** line")
        for ident, body in items.items()
        for label in _MON_LINES
        if not re.search(rf"\*\*{label}\s*[：:]\*\*", body)
    ]


def check_judgment_evidence(path: Path, text: str | None = None) -> list[Finding]:
    """Each `### KJ-*` appendix entry cites an `EV-*` or says UNKNOWN (DSGN-F)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    fm = _parse_frontmatter(raw)
    if not fm or fm.get("type") != "judgment-log":
        return []
    entries = _h2_sections(raw, re.compile(r"^### (KJ-[A-Z]+)\b"))
    return [
        Finding("research", str(path), f"{ident} cites no EV-* and does not say UNKNOWN")
        for ident, body in entries.items()
        if not _EV_ID.search(body) and "UNKNOWN" not in body
    ]


def check_judgment_confirmation(path: Path, text: str | None = None) -> list[Finding]:
    """Each `### KJ-*` entry has a `- 确认：` line; no `final` while one is 待确认 (DSGN-D, ARD-CO)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    if not _is_judgment_log(raw):
        return []
    out: list[Finding] = []
    pending = False
    for ident, body in _kj_entries(raw).items():
        value = _field(body, "确认")
        if value is None:
            out.append(Finding("research", str(path), f"{ident} needs a `- 确认：` line (who and date, or {_PENDING})"))
        elif value.startswith(_PENDING):
            pending = True
        elif not _DATE.search(value):
            out.append(Finding("research", str(path), f"{ident} 确认 names no date and is not {_PENDING}"))
    if pending and (_parse_frontmatter(raw) or {}).get("state") == "final":
        out.append(Finding("research", str(path), f"state is final while a judgment is still {_PENDING}"))
    return out


def check_prediction_lines(path: Path, text: str | None = None) -> list[Finding]:
    """A prediction entry writes `- 到期日：` as a full date and `- 什么结果算错：` (DSGN-D, ARD-CO)."""
    raw = text if text is not None else path.read_text(encoding="utf-8")
    if not _is_judgment_log(raw):
        return []
    out: list[Finding] = []
    for ident, body in _kj_entries(raw).items():
        due, wrong = _field(body, "到期日"), _field(body, "什么结果算错")
        if due is None and wrong is None:
            continue
        if due is None:
            out.append(Finding("research", str(path), f"{ident} has 什么结果算错 but no `- 到期日：` line"))
        elif not _DATE.match(due):
            out.append(Finding("research", str(path), f"{ident} 到期日 is not a full date (YYYY-MM-DD)"))
        if not wrong:
            out.append(Finding("research", str(path), f"{ident} has 到期日 but no `- 什么结果算错：` line"))
    return out


def is_research_feature(feature: Path) -> bool:
    return any((feature / t).is_dir() for t in RESEARCH_TYPES)


def _evidence_findings(feature: Path) -> list[Finding]:
    log_dir = feature / "judgment-log"
    seen: dict[str, Path] = {}
    out: list[Finding] = []
    struck: dict[str, tuple[Path, str]] = {}
    for path in sorted(log_dir.glob("evidence-*.md")):
        raw = path.read_text(encoding="utf-8")
        for m in _EV_ROW.finditer(raw):
            ident, rest = m.group(1), m.group(2)
            if ident in seen:
                out.append(Finding("research", str(path), f"{ident} appears more than once in this feature"))
            seen[ident] = path
            if not _LOCATOR.search(rest):
                out.append(Finding("research", str(path), f"{ident} has no URL or raw/ path"))
            if "~~" in rest:
                struck[ident] = (path, rest)
        out += _source_level_findings(path, raw)
    for ident, (path, rest) in struck.items():
        heirs = set(_EV_ID.findall(re.sub(r"~~.*?~~", "", rest))) - {ident}
        if not heirs & set(seen):
            out.append(Finding("research", str(path), f"{ident} is struck but names no EV-* that replaces it"))
    for path in sorted(log_dir.glob(f"{feature.name}-judgment-log*.md")):
        raw = path.read_text(encoding="utf-8")
        for ident in sorted(set(_EV_ID.findall(raw)) - set(seen)):
            out.append(Finding("research", str(path), f"{ident} is cited but is in no evidence file"))
        live = {i for i in _LOG_ROW.findall(raw)}
        for kj, body in _kj_entries(raw).items():
            for ident in sorted(_basis_ids(_field(body, "依据") or "", set(seen)) & set(struck)):
                if kj in live:
                    out.append(Finding("research", str(path), f"{kj} still cites struck evidence {ident} as basis"))
    return out


def _source_level_findings(path: Path, raw: str) -> list[Finding]:
    """Every evidence table has a 来源级别 column whose cells are 原文, 转述 or 百科 (DSGN-F, ARD-CO)."""
    out: list[Finding] = []
    col: int | None = None
    missing_reported = False
    for line in raw.splitlines():
        if not line.startswith("|"):
            col = None
            continue
        cells = _cells(line)
        if cells and cells[0] == "ID":
            col = cells.index("来源级别") if "来源级别" in cells else -1
            continue
        if not re.match(r"EV-[A-Z]+$", cells[0] if cells else ""):
            continue
        if col is None or col < 0:
            if not missing_reported:
                out.append(Finding("research", str(path), "evidence table has no 来源级别 column"))
                missing_reported = True
        elif col >= len(cells) or cells[col] not in _SOURCE_LEVELS:
            out.append(Finding("research", str(path), f"{cells[0]} 来源级别 is not one of {'、'.join(_SOURCE_LEVELS)}"))
    return out


def _monitor_texts(feature: Path) -> list[tuple[str, bool]]:
    """关联 lines of this feature's monitoring-plan, and of the parent study's when this is a sub-study."""
    out: list[tuple[str, bool]] = []
    homes = [(feature, False)]
    if feature.parent.name == "features":
        homes.append((feature.parent.parent, True))
    for home, is_parent in homes:
        for path in sorted((home / "monitoring-plan").glob("*.md")):
            for m in re.finditer(r"(?m)^(?:[-*] +)?\*\*关联\s*[：:]\*\*(.*)$", path.read_text(encoding="utf-8")):
                out.append((m.group(1), is_parent))
    return out


def _prediction_findings(feature: Path) -> list[Finding]:
    """Each prediction has a MON-* whose 关联 names it; no synthesis is final while one is 待确认 (DSGN-G, DSGN-D)."""
    out: list[Finding] = []
    links = _monitor_texts(feature)
    pending = False
    for path in sorted((feature / "judgment-log").glob(f"{feature.name}-judgment-log*.md")):
        raw = path.read_text(encoding="utf-8")
        for kj, body in _kj_entries(raw).items():
            pending = pending or (_field(body, "确认") or "").startswith(_PENDING)
            if _field(body, "到期日") is None:
                continue
            named = re.compile(rf"{kj}(?![A-Z])")
            if not any(named.search(text) and (not from_parent or feature.name in text) for text, from_parent in links):
                out.append(Finding("research", str(path), f"prediction {kj} has no MON-* whose 关联 names it"))
    if pending:
        for path in sorted((feature / "synthesis").glob(f"{feature.name}-synthesis.md")):
            if (_parse_frontmatter(path.read_text(encoding="utf-8")) or {}).get("state") == "final":
                out.append(Finding("research", str(path), f"state is final while a judgment is still {_PENDING}"))
    return out


def _overdue(feature: Path) -> list[Finding]:
    """A reminder for each prediction past its due date that no verification document names (DSGN-G)."""
    homes = [feature, feature.parent.parent] if feature.parent.name == "features" else [feature]
    checked = "\n".join(p.read_text(encoding="utf-8") for home in homes for p in sorted((home / "verification").glob("*.md")))
    out: list[Finding] = []
    for path in sorted((feature / "judgment-log").glob(f"{feature.name}-judgment-log*.md")):
        raw = path.read_text(encoding="utf-8")
        live = set(_LOG_ROW.findall(raw))
        for kj, body in _kj_entries(raw).items():
            due = _DATE.match(_field(body, "到期日") or "")
            if due and kj in live and due[0] < str(date.today()) and not re.search(rf"{kj}(?![A-Z])", checked):
                out.append(Finding("research", str(path), f"prediction {kj} was due on {due[0]} and no VER-* names it; check it and write the result in verification", "nice"))
    return out


def _question_findings(feature: Path) -> list[Finding]:
    proposal = feature / f"proposal/{feature.name}-proposal.md"
    synthesis = feature / f"synthesis/{feature.name}-synthesis.md"
    if not proposal.is_file() or not synthesis.is_file():
        return []
    asked = set(_RQ_ROW.findall(_section(proposal.read_text(encoding="utf-8"), "Research Questions")))
    answered = _section(synthesis.read_text(encoding="utf-8"), "Conclusions")
    return [
        Finding("research", str(synthesis), f"{ident} is not answered in ## Conclusions")
        for ident in sorted(asked)
        if not re.search(rf"{ident}(?![A-Z])", answered)
    ]


def check_research_feature(feature: Path) -> list[Finding]:
    """Feature-level research rules; a software feature returns nothing."""
    if not is_research_feature(feature):
        return []
    research = next(t for t in RESEARCH_TYPES if (feature / t).is_dir())
    out = [
        Finding("research", str(feature), f"feature mixes software type `{t}/` with research type `{research}/`")
        for t in SOFTWARE_TYPES
        if t != "how-to" and (feature / t).is_dir()
    ]
    return out + _evidence_findings(feature) + _question_findings(feature) + _prediction_findings(feature) + _overdue(feature)
