"""Cut a ticket body to the prompt limit without losing its acceptance criteria.

Long tickets often keep their acceptance criteria near the end. A plain cut drops them, and the review
then reports that the ticket has no criteria. This keeps the plain cut and appends every criteria section
that the cut would lose. Matching is a fixed set of heading titles, no model call.
"""

import re

_CRITERIA_TITLE_RE = re.compile(
    r"^(?:\d+[.)]?\s+)?(?:acceptance\s+criteri(?:a|on)|definition\s+of\s+done|done\s+when)\b",
    re.IGNORECASE,
)
_MARKDOWN_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)(?:\s+#+)?\s*$")
_WIKI_HEADING_RE = re.compile(r"^\s*h([1-6])\.\s+(.+?)\s*$")
_BOLD_LINE_RE = re.compile(r"^\s*(\*\*|__)(.+?)\1\s*:?\s*$")
_LABEL_LINE_RE = re.compile(r"^\s*([^\s:][^:]{0,59}):\s*$")

# A bold-only line or a short "Label:" line ranks below every real heading.
_LABEL_LEVEL = 7


def _heading(line: str) -> tuple[int, str] | None:
    match = _MARKDOWN_HEADING_RE.match(line)
    if match:
        return len(match.group(1)), match.group(2)
    match = _WIKI_HEADING_RE.match(line)
    if match:
        return int(match.group(1)), match.group(2)
    match = _BOLD_LINE_RE.match(line)
    if match:
        return _LABEL_LEVEL, match.group(2)
    match = _LABEL_LINE_RE.match(line)
    if match:
        return _LABEL_LEVEL, match.group(1)
    return None


def _is_criteria_title(title: str) -> bool:
    return bool(_CRITERIA_TITLE_RE.match(title.strip().strip("*_:").strip()))


def _criteria_sections(text: str) -> list[tuple[int, int]]:
    """Return (start, end) offsets of every criteria section, outermost only, in text order."""
    headings: list[tuple[int, int, str]] = []
    offset = 0
    for line in text.splitlines(keepends=True):
        parsed = _heading(line)
        if parsed:
            headings.append((offset, parsed[0], parsed[1]))
        offset += len(line)

    sections: list[tuple[int, int]] = []
    for index, (start, level, title) in enumerate(headings):
        if not _is_criteria_title(title):
            continue
        if sections and start < sections[-1][1]:
            continue
        end = len(text)
        for next_start, next_level, _ in headings[index + 1 :]:
            if next_level <= level:
                end = next_start
                break
        sections.append((start, end))
    return sections


def clip_keeping_criteria(text: str, limit: int) -> str:
    """Cut text to limit characters plus "...", then append the criteria sections the cut would lose.

    Text at or under the limit, text without a criteria heading and text whose criteria end inside the
    cut come back exactly as the plain cut. The appended part is at most limit characters.
    """
    text = text or ""
    if len(text) <= limit:
        return text
    clipped = text[:limit] + "..."

    lost = [text[start:end].strip() for start, end in _criteria_sections(text) if end > limit]
    lost = [section for section in lost if section]
    if not lost:
        return clipped

    appended = "\n\n".join(lost)
    if len(appended) > limit:
        appended = appended[:limit] + "..."
    note = f"(The ticket is longer than {limit} characters. Its acceptance criteria section follows in full.)"
    return f"{clipped}\n\n{note}\n\n{appended}"
