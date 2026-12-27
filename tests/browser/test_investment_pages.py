"""The investment office in a real browser: the cut, an override, an appeal, a benefit, and accessibility."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.browser
AXE = Path(os.environ.get("AXE_PATH", Path(__file__).parents[2] / "node_modules/axe-core/axe.min.js"))
CAIO, CFO, DIRECTOR, REVIEWER, BOARD, COMMERCE = ("u-group-caio", "u-group-invest", "u-group-program", "u-group-benefits",
                                                  "u-group-board", "u-como-2")
CASE = "/investment/case/CASE-210001"
PAGES = [("/investment", CAIO), ("/investment/cut", CAIO), ("/investment/pilot", REVIEWER), ("/investment/adoption", DIRECTOR),
         ("/investment/benefits", REVIEWER), ("/investment/benefits", DIRECTOR), ("/investment/decisions", CFO), (CASE, BOARD),
         ("/investment/proposal/P-06", CFO), ("/investment/mine", COMMERCE)]


def press(page, form, nth=0):
    at = page.locator(f"form[data-api$='{form}']").nth(nth)
    at.locator("[role=status]").evaluate("e => { e.textContent = '' }")  # or a second press reads the first answer
    at.locator("button[type=submit]").click()
    expect(at.locator("[role=status]")).not_to_be_empty()
    return at.locator("[role=status]").inner_text()


def tab_to(page, selector):
    for _ in range(120):
        page.keyboard.press("Tab")
        if page.evaluate("s => document.activeElement.matches(s)", selector):
            assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"
            return
    raise AssertionError(f"Tab never reached {selector}")


def cut(open_page):
    page = open_page("/investment/cut", CAIO)
    page.fill("#ceiling", "35000000")
    page.locator("form[data-api$='/scenarios'] button[type=submit]").click()
    page.wait_for_url("**/investment/cut?scenario=*")
    return page


def test_the_cut_with_the_keyboard_only(investment_site, open_page):
    page = open_page("/investment/cut", CAIO)
    tab_to(page, "#ceiling")
    page.keyboard.press("Control+a")
    page.keyboard.type("35000000")
    tab_to(page, "form[data-api$='/scenarios'] button")
    page.keyboard.press("Enter")
    page.wait_for_url("**/investment/cut?scenario=*")
    text = page.inner_text("main")
    assert "7 proposals lose their money" in text and "is number 3 on the list and still loses" in text and "$34,950,000" in text


def test_from_a_recommendation_through_an_override_to_an_appeal(investment_day, open_page):
    """The path of the walkthrough, on a day when nobody has recommended anything."""
    page = cut(open_page)
    page.fill("#reason", "Fund what fits")
    assert press(page, "/recommendations") == "Saved."
    assert open_page(CASE, CAIO).locator("form[data-api]").count() == 0
    page = open_page(CASE, CFO, expect_errors=True)
    page.select_option("#proposal", "P-06")
    page.fill("#date", "2027-04-07")
    page.fill("#because", "It is third")
    assert "It needs P-07" in press(page, "/override")
    page.select_option("#proposal", "P-07")
    page.locator("form[data-api$='/override'] button[type=submit]").click()
    expect(page.locator("form[data-api$='/override'] [role=status]")).to_have_text("Saved.")
    page = open_page(CASE, CFO)
    assert "version 2" in page.inner_text("main") and "funded first" in page.inner_text("main")
    page.fill("#yes", "Checked the new list")
    assert press(page, "/decisions/CASE-210001") == "Saved."
    page = open_page("/investment/mine", COMMERCE)
    assert "P-06" in page.inner_text("main") and "P-08" not in page.inner_text("main")
    page.fill("#text", "Look at the numbers again")
    assert press(page, "/appeal") == "Saved."
    page = open_page(CASE, BOARD)
    page.fill("#message", "The list is right")
    assert press(page, "/answer") == "Saved."
    assert "The list is right" in open_page("/investment/mine", COMMERCE).inner_text("main")


def test_the_same_benefit_twice_and_a_document(investment_site, open_page):
    page = open_page("/investment/benefits", DIRECTOR, expect_errors=True)
    for k, v in {"owner": "Somebody else", "process": "hotel staff assistant", "metric": "Hours released", "population": "hotel staff who use it"}.items():
        page.fill(f"#{k}", v)
    assert "already recorded as BEN-210001" in press(page, "/benefits")
    page = open_page("/investment/benefits", REVIEWER)
    page.select_option("#benefit", "BEN-210002")
    page.fill("#document", "INV-1001")
    page.fill("#amount", "400000")
    assert press(page, "/observations") == "Saved."
    assert "$400,000" in open_page("/investment/pilot", REVIEWER).inner_text("main")


def test_an_old_page_cannot_approve_a_newer_version(investment_day, open_page):
    page = cut(open_page)
    page.fill("#reason", "Fund what fits")
    press(page, "/recommendations")
    old = open_page(CASE, CFO, expect_errors=True)
    from meridian.stages.s21_pipeline import people
    investment_day[1].investment.override(people()["committee"], "b:1", "CASE-210001", "P-07", "fund", "Everything needs it", "2027-04-07")
    old.fill("#yes", "Looks fine")
    assert "version 2 is the latest" in press(old, "/decisions/CASE-210001")


def test_other_divisions_and_unknown_pages(investment_site, open_page):
    page = open_page("/investment", COMMERCE, expect_errors=True)
    assert "All proposals" not in page.inner_text("main")
    for path in ("/investment/proposal/P-99", "/investment/case/CASE-219999"):
        assert "There is no" in open_page(path, CAIO, expect_errors=True).inner_text("main")


@pytest.mark.parametrize("width", [375, 1280])
def test_investment_pages_at_two_widths_without_errors(investment_site, open_page, width):
    for path, user in PAGES:
        page = open_page(path, user, width)
        assert page.evaluate("document.documentElement.scrollWidth") <= width, f"{path} scrolls sideways at {width}"
        assert page.locator("h1").count() == 1, path
        wide = page.evaluate("[...document.querySelectorAll('main table')].filter(t => t.scrollWidth > "
                             "t.parentElement.clientWidth + 1).length")
        assert wide == 0, f"{path}: a table is cut off at {width}"


@pytest.mark.parametrize("dark", [False, True])
def test_investment_pages_pass_axe(investment_site, open_page, dark):
    if not AXE.exists():
        pytest.skip("axe-core is not installed; set AXE_PATH")
    for path, user in PAGES:
        page = open_page(path, user, dark=dark)
        page.evaluate(AXE.read_text(encoding="utf-8"))
        found = page.evaluate("axe.run().then(r => r.violations.map(v => v.id + ': ' + v.nodes[0].html))")
        assert found == [], f"{path}: {found}"
