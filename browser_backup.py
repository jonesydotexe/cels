"""Real Chromium, emulated mobile layouts and synthetic data only."""
from contextlib import closing
from datetime import date
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect

import learner_backup as backup
from learn import connect, plan, save, assess, PATHS
from proposals.cels005.foundation import change
from proposals.cels011 import progress, retention
from proposals.cels013 import progress as rose


def exercise(browser, home, version):
    folder = home / ".cels"
    today = date.today()
    with closing(connect("alpha", folder)) as db:
        key = plan(db, today)[0][0]
        save(db, today, {key: ("private synthetic answer", "independent", "")})
        assess(db, today, PATHS[key][3], "M3", "synthetic evidence")
        change(db, today, dict(op="foundation-save", consent=True, day=today.isoformat(),
                               skill="k-addition", status="Needs practice", previous=None))
        progress.change(db, today, dict(op="general-save", unit="rea-02", previous=None,
                                        consent=True, day=today.isoformat(), outcome="failed"))
        rose.change(db, today, dict(op="rose-save", canonical_id="RV-001", previous=None,
                                    mode="Recognition", outcome="assisted", consent=True,
                                    day=today.isoformat()))
        if version == 4:
            retention.change(db, dict(op="retention-save", unit="rea-02", previous=None,
                                             variant="A", outcome="independent", consent=True,
                                             day=today.isoformat()), today)
    source = backup.profile("alpha", folder)
    expected = backup.snapshot(source)
    dest = backup.profile("beta", folder)
    process = subprocess.Popen([sys.executable, "-B", "study.py", "--profile", "alpha",
                                "--no-browser"], env={**os.environ, "HOME":str(home)},
                               stdout=subprocess.PIPE, text=True)
    context = browser.new_context(viewport={"width":320,"height":720}, has_touch=True,
                                  is_mobile=True, device_scale_factor=2)
    try:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        url = process.stdout.readline().strip()
        assert url.startswith("http://127.0.0.1:")
        page.goto(url)
        page.get_by_role("link", name="Backup and recovery").tap()
        def ui(key):
            return page.locator("#"+key)

        def fits():
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            for item in ("preview","download"):
                assert ui(item).bounding_box()["height"] >= 44

        expect(ui("profile")).to_contain_text("alpha")
        expect(ui("download")).to_be_disabled()
        expect(page.get_by_role("heading", level=1)).to_have_text("Backup and recovery")
        fits()
        page.get_by_role("checkbox", name="I understand", exact=False).press("Space")
        with page.expect_download() as download:
            ui("download").press("Enter")
        archive = home / "export.json"
        download.value.save_as(archive)
        assert backup.load(archive) == expected
        expect(ui("allowExport")).not_to_be_checked()
        expect(ui("download")).to_be_disabled()
        page.get_by_label("New profile alias").fill("beta")
        file = page.get_by_label("Backup file")
        file.set_input_files({"name":"bad.json","mimeType":"application/json","buffer":b"{}"})
        ui("preview").tap()
        expect(page.get_by_role("alert")).to_contain_text("Validation failed")
        expect(ui("error")).to_be_focused()
        expect(ui("restore")).to_be_hidden()
        file.set_input_files(archive)
        ui("alias").fill("alpha")
        ui("preview").tap()
        expect(ui("error")).to_contain_text("already exists")
        ui("alias").fill("beta")
        ui("preview").tap()
        for label in ("Attempts: 1","Judgements: 1","Saved reviews: 1","General results: 1","ROSE results: 1",f"Valid v{version} backup", f"Retention checks: {int(version == 4)}"):
            expect(ui("summary")).to_contain_text(label)
        expect(ui("summary")).to_be_focused()
        assert "private synthetic answer" not in page.locator("body").inner_text()
        expect(ui("restore")).to_be_disabled()
        fits()
        ui("allowRestore").tap()
        ui("alias").fill("other")
        expect(ui("restore")).to_be_hidden()
        ui("preview").tap()
        expect(ui("restore")).to_be_disabled()
        ui("cancel").tap()
        expect(ui("archive")).to_be_focused()
        assert not dest.exists() and not backup.profile("other",folder).exists()
        file.set_input_files(archive)
        ui("alias").fill("beta")
        ui("preview").press("Enter")
        expect(ui("confirm")).to_be_visible()
        page.set_viewport_size({"width":720,"height":320})
        fits()
        ui("allowRestore").tap()
        ui("restore").tap()
        expect(ui("summary")).to_contain_text("Created beta. alpha remains active.")
        assert backup.snapshot(dest) == backup.snapshot(source) == expected
        page.set_viewport_size({"width":320,"height":720})
        fits()
        assert page.evaluate("localStorage.length===0 && sessionStorage.length===1")
        assert not errors, errors
        print(f"PASS v{version} mobile Chromium portrait and landscape, keyboard, touch, preview privacy, consent and recovery")
    finally:
        context.close()
        process.terminate()
        process.wait(timeout=5)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for version in (3, 4):
            with TemporaryDirectory() as tmp:
                exercise(browser, Path(tmp), version)
        browser.close()
