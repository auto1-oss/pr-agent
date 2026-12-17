import time

import html2text
import pytest

from pr_agent.tickets.ticket_text import clip_keeping_criteria

LIMIT = 200
NOTE = f"(The ticket is longer than {LIMIT} characters. Its acceptance criteria follow in full.)"
CUT_NOTE = f"(The ticket is longer than {LIMIT} characters. Its acceptance criteria follow, cut to {LIMIT} characters.)"


def _filler(length: int) -> str:
    return ("Background text about the change. " * (length // 34 + 1))[:length]


def _plain_cut(text: str) -> str:
    return text[:LIMIT] + "..."


class TestClipKeepingCriteria:
    def test_short_text_is_unchanged(self):
        text = "## Acceptance criteria\n\n- works"
        assert clip_keeping_criteria(text, LIMIT) == text

    def test_text_at_the_limit_is_unchanged(self):
        text = "x" * LIMIT
        assert clip_keeping_criteria(text, LIMIT) == text

    def test_empty_text_stays_empty(self):
        assert clip_keeping_criteria("", LIMIT) == ""
        assert clip_keeping_criteria(None, LIMIT) == ""

    def test_long_text_without_criteria_gets_the_plain_cut(self):
        text = "## Context\n\n" + _filler(500) + "\n\n## Notes\n\n" + _filler(100)
        assert clip_keeping_criteria(text, LIMIT) == _plain_cut(text)

    def test_criteria_inside_the_cut_give_the_plain_cut(self):
        text = "## Acceptance criteria\n\n- first\n- second\n\n## Background\n\n" + _filler(500)
        assert clip_keeping_criteria(text, LIMIT) == _plain_cut(text)

    def test_criteria_after_the_cut_are_appended(self):
        criteria = "### Acceptance criteria\n\n- [ ] the job prints the new version\n- [ ] the old flag is gone"
        text = "## For agents\n\n" + _filler(600) + "\n\n" + criteria + "\n\n### Out of scope\n\n- the old job"

        result = clip_keeping_criteria(text, LIMIT)

        assert result == f"{_plain_cut(text)}\n\n{NOTE}\n\n{criteria}"
        assert "Out of scope" not in result[len(_plain_cut(text)) :]

    def test_criteria_running_across_the_cut_are_appended_whole(self):
        criteria = "## Acceptance criteria\n\n" + "\n".join(f"- criterion {n} holds" for n in range(8))
        text = _filler(150) + "\n\n" + criteria

        result = clip_keeping_criteria(text, LIMIT)

        assert text.index("## Acceptance criteria") < LIMIT < len(text)
        assert result == f"{_plain_cut(text)}\n\n{NOTE}\n\n{criteria}"

    def test_deeper_headings_stay_inside_the_section(self):
        criteria = "## Acceptance criteria\n\n### Backend\n\n- stores the value\n\n### Frontend\n\n- shows the value"
        text = _filler(400) + "\n\n" + criteria + "\n\n## Rollout\n\n- canary first"

        result = clip_keeping_criteria(text, LIMIT)

        assert result.endswith(criteria)

    def test_a_nested_criteria_heading_is_not_appended_twice(self):
        criteria = "## Acceptance criteria\n\n- first\n\n### Done when\n\n- second"
        text = _filler(400) + "\n\n" + criteria

        result = clip_keeping_criteria(text, LIMIT)

        assert result.count("### Done when") == 1
        assert result.endswith(criteria)

    def test_every_lost_section_is_appended_in_order(self):
        first = "## Acceptance criteria\n\n- the api returns 200"
        second = "## Definition of done\n\n- the runbook is updated"
        text = _filler(400) + "\n\n" + first + "\n\n## Notes\n\n- none\n\n" + second

        result = clip_keeping_criteria(text, LIMIT)

        assert result.endswith(f"{first}\n\n{second}")

    @pytest.mark.parametrize(
        "heading",
        [
            "# Acceptance criteria",
            "#### acceptance criterion",
            "## 3. Acceptance criteria",
            "## 3\\. Acceptance criteria",
            "3\\. Acceptance criteria:",
            "**3\\. Acceptance criteria**",
            "## Acceptance Criteria ##",
            "h3. Acceptance criteria",
            "**Acceptance criteria**",
            "**Acceptance criteria:**",
            "**Acceptance criteria** :",
            "__Definition of Done__",
            "Done when:",
            "Acceptance criteria:",
        ],
    )
    def test_heading_forms(self, heading):
        text = _filler(400) + "\n\n" + heading + "\n\n- the flag is removed\n\n# Notes\n\n- none"

        result = clip_keeping_criteria(text, LIMIT)

        assert result.endswith(heading + "\n\n- the flag is removed")

    @pytest.mark.parametrize(
        "line",
        [
            "Done when the build is green and the deploy finished.",
            "The acceptance criteria below were agreed with the team.",
            "    # Acceptance criteria",
            "#Acceptance criteria",
        ],
    )
    def test_prose_and_code_lines_are_not_headings(self, line):
        text = _filler(400) + "\n\n" + line + "\n\n- not a criterion"
        assert clip_keeping_criteria(text, LIMIT) == _plain_cut(text)

    def test_a_label_section_ends_at_the_next_label(self):
        text = _filler(400) + "\n\nAcceptance criteria:\n- one\n- two\nNotes:\n- three"

        result = clip_keeping_criteria(text, LIMIT)

        assert result.endswith("Acceptance criteria:\n- one\n- two")

    def test_appended_part_is_bounded_by_the_limit_and_the_note_says_it_was_cut(self):
        criteria = "## Acceptance criteria\n\n" + "- a very long criterion line\n" * 50
        text = _filler(400) + "\n\n" + criteria

        result = clip_keeping_criteria(text, LIMIT)

        assert NOTE not in result
        appended = result.split(CUT_NOTE + "\n\n", 1)[1]
        assert appended == criteria.strip()[: LIMIT - 3] + "..."
        assert len(appended) == LIMIT

    def test_criteria_of_exactly_the_limit_follow_in_full(self):
        criteria = "## Acceptance criteria\n\n- " + "x" * (LIMIT - 26)
        text = _filler(400) + "\n\n" + criteria

        result = clip_keeping_criteria(text, LIMIT)

        assert len(criteria) == LIMIT
        assert result == f"{_plain_cut(text)}\n\n{NOTE}\n\n{criteria}"

    @pytest.mark.parametrize(
        "item",
        ["  * the endpoint returns:", "- the endpoint returns:", "  1. the endpoint returns:", "> Note:"],
    )
    def test_a_list_item_ending_in_a_colon_stays_in_the_section(self, item):
        criteria = f"**Acceptance criteria**\n\n{item}\n  * 200 for a known id\n  * 404 for an unknown id"
        text = _filler(400) + "\n\n" + criteria + "\n\n# Notes\n\n- none"

        result = clip_keeping_criteria(text, LIMIT)

        assert result.endswith(criteria)

    def test_a_sentence_with_bold_words_stays_in_the_section(self):
        criteria = "**Acceptance criteria**\n\n**Start** the **job**\n\n- it prints the new version"
        text = _filler(400) + "\n\n" + criteria + "\n\n# Notes\n\n- none"

        result = clip_keeping_criteria(text, LIMIT)

        assert result.endswith(criteria)

    @pytest.mark.parametrize("done_heading", ["Definition of done:", "**Definition of done**"])
    def test_a_label_ends_a_bold_section_so_a_later_section_is_not_pushed_out(self, done_heading):
        criteria = "**Acceptance criteria**\n\n- the first requirement"
        rollout = "Rollout:\n\n" + "- a long rollout note that is not a requirement\n" * 20
        done = f"{done_heading}\n\n- the final requirement"
        text = _filler(400) + "\n\n" + criteria + "\n\n" + rollout + "\n" + done

        result = clip_keeping_criteria(text, LIMIT)

        assert len(rollout) > LIMIT
        assert result == f"{_plain_cut(text)}\n\n{NOTE}\n\n{criteria}\n\n{done}"

    def test_a_numbered_heading_rendered_by_html2text_is_found(self):
        html = (
            f"<p>{_filler(400)}</p><h2>3. Acceptance criteria</h2>"
            "<ul><li>the endpoint returns:</li><li>200 for a known id</li></ul>"
            "<h2>4. Rollout</h2><p>canary first</p>"
        )
        text = html2text.html2text(html).strip()

        result = clip_keeping_criteria(text, LIMIT)

        assert "## 3\\. Acceptance criteria" in text
        appended = result.split(NOTE + "\n\n", 1)[1]
        assert appended.startswith("## 3\\. Acceptance criteria")
        assert "200 for a known id" in appended
        assert "Rollout" not in appended

    def test_section_search_stays_linear_with_many_criteria_sections(self):
        text = _filler(400) + "\n\n" + "Done when:\n- x\n" * 40_000

        started = time.perf_counter()
        clip_keeping_criteria(text, LIMIT)

        assert time.perf_counter() - started < 1.0

    def test_parsing_stays_linear_on_whitespace_heavy_lines(self):
        gap = " " * 100_000
        lines = [f"# a{gap}b", f"h2. a{gap}b", f"**a{gap}b**", f"**a{gap}", f"a{gap}b:", f"1. a{gap}b:"]
        text = "## Acceptance criteria\n\n" + "\n".join(lines)

        started = time.perf_counter()
        clip_keeping_criteria(text, LIMIT)

        assert time.perf_counter() - started < 1.0
