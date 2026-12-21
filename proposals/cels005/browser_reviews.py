"""Run as a module from the checkout root. Only synthetic, isolated profiles."""
from contextlib import contextmanager, closing
from datetime import date, timedelta
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect
import learner_backup as backup
from learn import connect
from .foundation import cards
from proposals.cels013 import progress as rose
from proposals.cels011.progress import history


@contextmanager
def session(browser, home, profile, *, today=False):
    process = subprocess.Popen([sys.executable, "-B", "study.py", "--profile", profile,
                                "--no-browser"], env={**os.environ, "HOME": str(home)},
                               stdout=subprocess.PIPE, text=True)
    context = browser.new_context(viewport={"width":320, "height":720}, has_touch=True)
    try:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        url = process.stdout.readline().strip()
        assert url.startswith("http://127.0.0.1:")
        page.goto(url)
        if today:
            expect(page.get_by_role("heading",level=1)).to_have_text("Today")
            yield page
            assert not errors, errors
            return
        page.get_by_role("link", name="Foundations & reviews").tap()
        expect(page.get_by_text("Saved reviews · "+profile)).to_be_visible()
        page.get_by_role("button", name="Larger text").tap()
        yield page
        assert not errors, errors
    finally:
        context.close()
        process.terminate()
        process.wait(timeout=5)


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


with TemporaryDirectory() as temp, sync_playwright() as w:
    home = Path(temp)
    folder = home / ".cels"
    browser = w.chromium.launch()
    for method in ("keyboard", "touch"):
        with session(browser, home, method, today=True) as p:
            source = backup.profile(method, folder)
            before = backup.snapshot(source)
            posts = []
            def record(req):
                if req.method == "POST":
                    posts.append(req.post_data_json)
            p.on("request", record)
            entry = p.get_by_role("link", name="Choose a General exercise", exact=True)
            assert entry.bounding_box()["height"] >= 44
            if method == "keyboard":
                p.locator(".skip").press("Enter")
                p.keyboard.press("Tab")
                expect(entry).to_be_focused()
                entry.press("Enter")
            else:
                entry.tap()
            heading = p.get_by_role("heading",level=1)
            expect(heading).to_have_text("General practice")
            expect(heading).to_be_focused()
            button(p,"L01 · Find the action").tap()
            button(p,"Show hint").tap()
            button(p,"packs").tap()
            expect(button(p,"Save General result to "+method)).to_be_visible()
            p.get_by_role("link",name="Return to study").tap()
            expect(heading).to_have_text("Today")
            expect(entry).to_be_visible()
            assert posts == [{"op":"foundation"}, {"op":"state"}], posts
            assert backup.snapshot(source) == before
            assert p.evaluate("localStorage.length===0 && sessionStorage.length===1")
    print("PASS first visit by keyboard and touch, no answer submission or profile changes")
    with session(browser, home, "keep") as p:
        button(p,"General practice · L01–L06").tap()
        button(p,"L01 · Find the action").tap()
        button(p,"packs").tap()
        button(p,"Try an unseen question").tap()
        button(p,"mends").tap()
        button(p,"Save retention to keep").tap()
        expect(p.get_by_text("Retention saved in keep",exact=False)).to_be_focused()
        p.reload()
        button(p,"General practice · L01–L06").tap()
        expect(button(p,"Retention check · Find the action")).to_have_count(0)
        button(p,"L01 · Find the action").tap()
        button(p,"packs").tap()
        button(p,"Try an unseen question").tap()
        button(p,"carries").tap()
        expect(button(p,"Save retention to keep")).to_have_count(0)
        button(p,"All General exercises").tap()
        p.once("dialog",lambda d:d.accept())
        button(p,"Delete retention · Find the action").tap()
        expect(p.get_by_text("Retention removed from keep")).to_be_visible()
    from proposals.cels011 import retention
    yesterday = date.today() - timedelta(days=1)
    with closing(connect("delayed",folder)) as db:
        retention.change(db,dict(op="retention-save", day=yesterday.isoformat(), consent=True,
                         previous=None, unit="lit-01", variant="A", outcome="independent"),yesterday)
    from proposals.cels011 import progress
    with closing(connect("scheduled",folder)) as db:
        progress.change(db,yesterday,dict(op="general-save", day=yesterday.isoformat(),
                        consent=True, previous=None, unit="lit-01", outcome="independent"))
    with session(browser, home, "scheduled", today=True) as p:
        link = p.get_by_role("link",name="General · Find the action",exact=True)
        link.press("Enter")
        expect(p.get_by_role("heading",level=1)).to_have_text("L01 · Find the action")
        expect(p.get_by_role("heading",level=1)).to_be_focused()
        button(p,"packs").tap()
        button(p,"Save General result to scheduled").tap()
        expect(p.get_by_text("Saved in scheduled",exact=False)).to_be_focused()
        p.reload()
        expect(p.get_by_text("This review is no longer",exact=False)).to_be_focused()
        expect(button(p,"packs")).to_have_count(0)
        p.get_by_role("link",name="Return to study").tap()
        p.locator('nav [data-page="1"]').tap()
        expect(p.get_by_text("General · Find the action",exact=False)).to_be_visible()
        expect(link).to_have_count(0)
    with session(browser, home, "delayed", today=True) as p:
        p.locator('nav [data-page="1"]').tap()
        link = p.get_by_role("link",name="Retention · Find the action",exact=True)
        path = link.get_attribute("href")
        before = backup.snapshot(backup.profile("delayed",folder))
        for stale in (path.replace("lit-01","lit-99"),path.replace("Retention","General"),
                      path[:-10]+"2000-01-01","/foundation#review/%ZZ"):
            origin = p.url.split("/foundation")[0].rstrip("/")
            p.goto(origin+stale)
            expect(p.get_by_text("This review is no longer",exact=False)).to_be_focused()
            expect(button(p,"carries")).to_have_count(0)
            p.get_by_role("link",name="Return to study").tap()
            p.locator('nav [data-page="1"]').tap()
        link.tap()
        expect(p.get_by_role("heading",level=1)).to_have_text("Reassessment · Find the action")
        expect(button(p,"carries")).to_be_visible()
        assert backup.snapshot(backup.profile("delayed",folder)) == before
    with session(browser, home, "delayed") as p:
        button(p,"General practice · L01–L06").tap()
        button(p,"Retention check · Find the action").tap()
        button(p,"carries").tap()
        button(p,"Save retention to delayed").tap()
        expect(p.get_by_text("Two independent answers on separate dates.",exact=False)).to_be_visible()
        expect(button(p,"Retention check · Find the action")).to_have_count(0)
    with session(browser, home, "adaptive") as p:
        button(p,"Begin check").tap()
        button(p,"Skip").tap()
        button(p,"Continue").tap()
        button(p,"Show hint").tap()
        button(p,"3").tap()
        button(p,"Explore General suggestions").tap()
        expect(button(p,"From this check · L01 · Recognise a total")).to_be_visible()
        button(p,"Choose another exercise").press("Enter")
        expect(p.locator("#panel .answers button").first).to_be_focused()
        button(p,"L02 · Describe how to add").tap()
        with closing(connect("adaptive",folder)) as db:
            assert not cards(db) and not history(db)
        p.reload()
        button(p,"General practice · L01–L06").tap()
        expect(button(p,"From this check · L01 · Recognise a total")).to_have_count(0)
    with session(browser, home, "alpha") as p:
        button(p, "Begin check").press("Enter")
        button(p, "Skip").click()
        expect(button(p, "Save review to alpha")).to_have_count(0)
        button(p, "Continue").click()
        button(p, "3").tap()
        expect(p.get_by_text("Explore Addition. Related practice: Subtraction.")).to_be_visible()
        with closing(connect("alpha", folder)) as db:
            assert not cards(db)
        button(p, "Save review to alpha").tap()
        expect(p.get_by_text("Saved in alpha", exact=False)).to_be_visible()
        p.reload()
        expect(button(p, "Remove Adding")).to_be_visible()
        expect(button(p, "Review Adding")).to_have_count(0)
    with session(browser, home, "beta") as p:
        expect(p.get_by_text("No saved reviews.", exact=False)).to_be_visible()
        expect(button(p, "Remove Adding")).to_have_count(0)
    with closing(connect("alpha", folder)) as db:
        assert cards(db)["k-addition"]["stage"] == 0
        db.execute("UPDATE foundation_cards SET due=?", (date.today().isoformat(),))
        db.commit()
    with session(browser, home, "alpha") as p:
        button(p, "Review Adding").click()
        button(p, "6").press("Space")
        button(p, "Save review to alpha").click()
        expect(p.get_by_text("Saved in alpha", exact=False)).to_be_visible()
        with closing(connect("alpha", folder)) as db:
            card = cards(db)["k-addition"]
            assert card["stage"] == 1
            assert card["due"] == (date.today()+timedelta(days=3)).isoformat()
        button(p, "Back to reviews").click()
        button(p, "Remove Adding").click()
        expect(p.get_by_text("Review removed from alpha")).to_be_visible()
        with closing(connect("alpha", folder)) as db:
            assert not cards(db)
    with session(browser, home, "alpha") as p:
        button(p,"General practice · L01–L06").tap()
        button(p,"L02 · Describe how to add").tap()
        button(p,"Add 2 to reach 10, then add all 5.").tap()
        with closing(connect("alpha", folder)) as db:
            assert not history(db)
        button(p,"Save General result to alpha").press("Enter")
        expect(p.get_by_text("Saved in alpha",exact=False)).to_be_focused()
        p.reload()
        button(p,"General practice · L01–L06").tap()
        expect(button(p,"Try this earlier step · L01 · Recognise a total")).to_be_visible()
        p.locator("#panel summary").last.press("Enter")
        expect(p.get_by_text("Correction · Split 5",exact=False)).to_be_visible()
        button(p,"L02 · Describe how to add").tap()
        button(p,"Add 2 to reach 10, then add the remaining 3.").tap()
        expect(button(p,"Save General result to alpha")).to_have_count(0)
        p.get_by_role("link",name="Return to study").tap()
        p.get_by_role("link",name="Open General progress and error book").tap()
        expect(p.get_by_text("1 of 18 checks recorded",exact=False)).to_be_visible()
        p.locator("#panel summary").first.press("Enter")
        p.once("dialog",lambda d:d.accept())
        button(p,"Remove history for Describe how to add").tap()
        expect(p.get_by_text("0 of 18 checks recorded",exact=False)).to_be_visible()
        with closing(connect("alpha",folder)) as db:
            assert not history(db)
    print("PASS General opt-in, re-open, earlier step, error book, early practice and removal")
    with session(browser, home, "alpha") as p:
        button(p,"ROSE English · U1–U8").tap()
        button(p,"U1 Retrieval").tap()
        p.get_by_label("Missing word").fill("private-fixture")
        button(p,"Check word").tap()
        with closing(connect("alpha",folder)) as db:
            assert not rose.snapshot(db,date.today())["latest"]
        with p.expect_request(lambda r: r.method=="POST" and r.url.endswith("/api")) as req:
            button(p,"Save ROSE result to alpha").press("Enter")
        assert "private-fixture" not in req.value.post_data
        expect(p.get_by_text("Saved in alpha",exact=False)).to_be_focused()
        p.reload()
        button(p,"ROSE English · U1–U8").tap()
        p.locator("#panel summary").last.press("Enter")
        expect(p.get_by_text("Correction · be",exact=False)).to_be_visible()
        button(p,"U1 Recognition").tap()
        button(p,"Asks for a state").tap()
        expect(button(p,"Save ROSE result to alpha")).to_have_count(0)
        expect(p.get_by_text("Practice only.",exact=False)).to_be_visible()
        p.get_by_role("link",name="Return to study").tap()
        p.get_by_role("link",name="Open ROSE reviews and error book").tap()
        expect(p.get_by_text("1 of 8 roots recorded",exact=False)).to_be_visible()
        p.locator("#panel summary").first.press("Enter")
        p.once("dialog", lambda d:d.accept())
        button(p,"Remove history for RV-001").tap()
        expect(p.get_by_text("0 of 8 roots recorded",exact=False)).to_be_visible()
    with session(browser,home,"beta") as p:
        button(p,"ROSE English · U1–U8").tap()
        button(p,"U1 · New root · Recognition").tap()
        button(p,"Skip").tap()
        expect(button(p,"Save ROSE result to beta")).to_have_count(0)
    print("PASS ROSE opt-in, no answer transmission, correction, cross-mode review, removal and skip")
    browser.close()
    print("PASS Chromium diagnostic, graph advice, consent, profile separation, due review and deletion")
