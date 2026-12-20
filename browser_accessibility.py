"""Automated WCAG checks on synthetic learner states, not a conformance claim."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright, expect

AXE = Path(os.environ["AXE_CORE"])
SCAN = """async () => {
 const result=await axe.run(document,{runOnly:{type:'tag',values:[
 'wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']},resultTypes:['violations','incomplete']});
 return {violations:result.violations.map(r=>[r.id,r.nodes.slice(0,3).map(n=>n.target)]),
         incomplete:result.incomplete.map(r=>[r.id,r.nodes.slice(0,6).map(n=>n.target)])};
}"""


def audit(p):
    failed = []
    incomplete = set()
    states = []

    def scan(label):
        result = p.evaluate(SCAN)
        states.append(label)
        incomplete.update(rule for rule, _ in result["incomplete"])
        if result["violations"]:
            failed.append((label, result["violations"]))
        print(label, result, flush=True)
        for width, percent in ((320, 100), (640, 200)):
            p.set_viewport_size({"width": width, "height": 800})
            p.evaluate("pct=>document.documentElement.style.fontSize=pct+'%'", percent)
            overflow = p.evaluate("""() => document.documentElement.scrollWidth-innerWidth""")
            if overflow > 0:
                failed.append((label, width, percent, "horizontal overflow", overflow))
        p.evaluate("document.documentElement.style.removeProperty('font-size')")
        p.set_viewport_size({"width": 320, "height": 800})
        # Apply user text spacing without changing the application's CSP.
        overflow = p.evaluate("""() => {
          const nodes=Array.from(document.querySelectorAll('body,body *'));
          const saved=nodes.map(n=>n.style.cssText);
          for(const n of nodes){
            n.style.setProperty('line-height','1.5','important');
            n.style.setProperty('letter-spacing','0.12em','important');
            n.style.setProperty('word-spacing','0.16em','important');
            if(n.matches('p')) n.style.setProperty('margin-bottom','2em','important');
          }
          const result=document.documentElement.scrollWidth-innerWidth;
          nodes.forEach((n,i)=>n.style.cssText=saved[i]);
          return result;
        }""")
        if overflow > 0:
            failed.append((label, "text spacing overflow", overflow))
        p.set_viewport_size({"width": 1024, "height": 800})

    def btn(name):
        return p.get_by_role("button", name=name, exact=True)

    def key(value):
        p.keyboard.press(value)

    expect(p.locator("h1")).to_have_text("Today")
    scan("today")
    assert p.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    assert p.evaluate("document.getAnimations().length===0")
    p.locator(".skip").focus()
    assert p.locator(".skip").bounding_box()["y"] >= 0
    scan("skip link focused")
    key("Enter")
    expect(p.locator("main")).to_be_focused()
    btn("Keyboard shortcuts").press("Enter")
    expect(p.get_by_role("dialog", name="Keyboard shortcuts")).to_be_visible()
    scan("shortcuts")
    expect(p.locator("#shortcuts")).to_be_focused()
    key("Space")
    key("Escape")
    expect(btn("Keyboard shortcuts")).to_be_focused()
    key("3")
    expect(p.locator("h1")).to_have_text("Today")
    key("Enter")
    key("Space")
    key("Escape")
    key("/")
    expect(p.locator("#search")).to_be_focused()
    p.locator("#search").fill("test")
    expect(p.locator("#count")).to_contain_text("activities")
    scan("browse")
    p.locator('[data-page="0"]').press("Enter")
    key("s")
    expect(p.locator("#answer")).to_be_focused()
    scan("practice")
    p.locator("#answer").fill("   ")
    key("Control+Enter")
    expect(p.get_by_role("alert")).to_be_focused()
    p.locator("#answer").fill("Synthetic response")
    p.locator("#answer").press("Control+Enter")
    expect(p.locator("#outcome")).to_be_focused()
    p.locator("#outcome").select_option("assisted")
    scan("feedback")
    p.locator("#note").fill("Synthetic support")
    p.locator("#note").press("Control+Enter")
    expect(p.locator("main")).to_contain_text("Session saved")
    key("2")
    scan("reviews")
    for number, name in [("4","progress"), ("5","errors")]:
        key(number)
        p.locator("summary").first.press("Enter")
        scan(name)
    p.get_by_role("link", name="Foundations & reviews").press("Enter")
    expect(btn("Begin check")).to_be_visible()
    btn("Larger text").press("Space")
    scan("foundation")
    btn("Begin check").press("Enter")
    btn("Show hint").press("Enter")
    scan("hint")
    btn("The box").press("Space")
    btn("Add to error book for tomorrow").press("Enter")
    expect(btn("Continue")).to_be_focused()
    p.locator("summary").press("Enter")
    scan("error book")
    btn("Save review to demo").press("Enter")
    expect(p.get_by_text("Saved in demo", exact=False)).to_be_focused()
    p.get_by_role("link", name="Return to study").press("Enter")
    p.get_by_role("link", name="Backup and recovery").press("Enter")
    expect(p.locator("#profile")).to_contain_text("demo")
    scan("backup")
    btn("Validate and preview").press("Enter")
    expect(p.get_by_role("alert")).to_be_focused()
    scan("invalid backup")
    assert p.evaluate("document.activeElement.getBoundingClientRect().top>=0")
    p.locator("#allowExport").press("Space")
    with p.expect_download() as download:
        btn("Download JSON").press("Enter")
    p.locator("#archive").set_input_files(download.value.path())
    p.locator("#alias").fill("recovered")
    btn("Validate and preview").press("Enter")
    expect(p.locator("#summary")).to_be_focused()
    scan("restore consent")
    print("Manual review needed for axe incomplete rules:", sorted(incomplete))
    assert not failed, failed
    print("PASS axe WCAG A/AA rules, keyboard, reflow, spacing and font scaling across", len(states), "states")


with TemporaryDirectory() as home, sync_playwright() as w:
    browser = w.chromium.launch()
    proc = subprocess.Popen([sys.executable, "-B", "study.py", "--profile", "demo", "--no-browser"],
                            env={**os.environ, "HOME":home}, stdout=subprocess.PIPE, text=True)
    try:
        page = browser.new_page(viewport={"width":1024,"height":800}, reduced_motion="reduce")
        page.set_default_timeout(6000)
        page.add_init_script(path=AXE)
        url = proc.stdout.readline().strip()
        assert url.startswith("http://127.0.0.1:")
        page.goto(url)
        audit(page)
    finally:
        browser.close()
        proc.terminate()
        proc.wait(timeout=5)
