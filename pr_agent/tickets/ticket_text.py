"""Cut a ticket body to the prompt limit without losing its acceptance criteria.

Long tickets often keep their acceptance criteria near the end. A plain cut drops them, and the review
then reports that the ticket has no criteria. This keeps the plain cut and appends every criteria section
that the cut would lose. Matching is a fixed set of heading titles, no model call.

Every line is parsed with string methods and anchored regexes of bounded repetition, so the run time is
linear in the ticket length.
"""

import re

# html2text writes "3. Title" as "3\. Title", so the period may carry a backslash.
_CRITERIA_TITLE_RE = re.compile(
    r"(?:\d{1,9}\\?[.)]?\s+)?(?:acceptance\s+criteri(?:a|on)|definition\s+of\s+done|done\s+when)\b",
    re.IGNORECASE,
)
_MARKDOWN_HEADING_RE = re.compile(r" {0,3}(#{1,6})\s")
_WIKI_HEADING_RE = re.compile(r"h([1-6])\.\s")
_BULLET_RE = re.compile(r"[-*+•]\s|[>|]")
_NUMBERED_RE = re.compile(r"\d{1,9}\\?[.)]\s")

# A line that is one bold span and a short "Label:" line both rank below every markdown and wiki heading, so
# each ends the other's section: a "Rollout:" line after a bold criteria heading starts a section of its own.
_LINE_HEADING_LEVEL = 7
_MAX_LABEL_LENGTH = 60


def _without_closing_hashes(title: str) -> str:
    bare = title.rstrip("#")
    if bare == title or (bare and bare[-1] not in " \t"):
        return title
    return bare.rstrip()


def _bold_title(line: str) -> str | None:
    text = line[:-1].rstrip() if line.endswith(":") else line
    for marker in ("**", "__"):
        if len(text) > 4 and text.startswith(marker) and text.endswith(marker):
            inner = text[2:-2]
            # "**Start** the **job**" is a sentence with two bold words, not a heading.
            if marker not in inner and inner.strip():
                return inner.strip()
    return None


def _label_title(line: str) -> str | None:
    if not line.endswith(":"):
        return None
    label = line[:-1].strip()
    if not label or len(label) > _MAX_LABEL_LENGTH or ":" in label:
        return None
    return label


def _heading(line: str) -> tuple[int, str] | None:
    match = _MARKDOWN_HEADING_RE.match(line)
    if match:
        title = _without_closing_hashes(line[match.end() :].strip())
        return (len(match.group(1)), title) if title else None
    stripped = line.strip()
    match = _WIKI_HEADING_RE.match(stripped)
    if match:
        title = stripped[match.end() :].strip()
        return (int(match.group(1)), title) if title else None
    # A list item, quote or table row is content, even when it ends in ":".
    if _BULLET_RE.match(stripped):
        return None
    title = _bold_title(stripped)
    if title:
        return _LINE_HEADING_LEVEL, title
    title = _label_title(stripped)
    if not title:
        return None
    # A numbered line can start a criteria section ("3. Acceptance criteria:") but is otherwise a list item.
    if _NUMBERED_RE.match(stripped) and not _is_criteria_title(title):
        return None
    return _LINE_HEADING_LEVEL, title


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
    # Kept sections never overlap, so the inner scans cover disjoint runs of headings and the loop stays linear.
    for index, (start, level, title) in enumerate(headings):
        if not _is_criteria_title(title):
            continue
        if sections and start < sections[-1][1]:
            continue
        end = len(text)
        for next_index in range(index + 1, len(headings)):
            next_start, next_level, _ = headings[next_index]
            if next_level <= level:
                end = next_start
                break
        sections.append((start, end))
    return sections


def clip_keeping_criteria(text: str, limit: int) -> str:
    """Cut text to limit characters plus "...", then append the criteria sections the cut would lose.

    Text at or under the limit, text without a criteria heading and text whose criteria end inside the
    cut come back exactly as the plain cut. The appended part is at most limit characters, "..." included.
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
    extent = " in full"
    if len(appended) > limit:
        appended = appended[: limit - 3] + "..."
        extent = f", cut to {limit} characters"
    note = f"(The ticket is longer than {limit} characters. Its acceptance criteria follow{extent}.)"
    return f"{clipped}\n\n{note}\n\n{appended}"
