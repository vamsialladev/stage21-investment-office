"""What is particular to this explorer: the pickers, and what it says about made-up proposals and savings."""

from __future__ import annotations

from test_app import page, text  # noqa: F401


def shown(at):
    """The list of proposals, which is the only table with a reason in each row."""
    return next(d.value for d in at.dataframe if "Why" in d.value.columns)


def test_the_seven_that_lose_come_first(page):  # noqa: F811
    first = shown(page)
    assert len(first) == 7 and first["Proposal"][0].startswith("P-06") and first["Result"][0] == "blocked"


def test_other_proposals_can_be_shown(page):  # noqa: F811
    page.selectbox(key="state").set_value("funded").run()
    assert not page.exception and len(shown(page)) == 30
    page.radio(key="ceiling").set_value("before").run()
    assert not page.exception and len(shown(page)) == 37
    page.selectbox(key="state").set_value("blocked").run()
    assert not page.exception and "0 proposals." in text(page)


def test_it_says_what_is_made_up_and_what_the_rule_costs(page):  # noqa: F811
    assert "All 50 proposals" in page.info[0].value and "No saving is verified" in page.info[0].value
    assert "The rule does not look for the highest value." in text(page)
    assert "$6,414,731" in text(page).replace("\\", "") and "35.71%" in text(page)
