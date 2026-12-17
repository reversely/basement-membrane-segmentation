"""Run the conditional workbench in a private browser and copy of a real study."""
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from . import interplane, store
from .check_browser import serve
from .nomad_data import PROJECT


def exercise(page,root,key,batch,study,case):
    errors = []
    page.on("pageerror",lambda exc:errors.append(str(exc)))
    page.set_default_timeout(15000)
    page.set_viewport_size(dict(width=1500,height=940))
    out = os.getenv("MICROSCOPY_CAPTURES")

    def snap(name):
        page.wait_for_load_state("networkidle")
        if out:
            Path(out).mkdir(exist_ok=True,parents=True)
            page.screenshot(path=Path(out)/(name+".png"))

    def click(label):
        page.get_by_role("button",name=label,exact=True).click()

    def signature():
        return page.get_by_label("Conditional prediction",exact=True).evaluate("c=>c.toDataURL()")

    with serve(root,0) as port:
        url = f"http://127.0.0.1:{port}/?collection={key}&batch={batch}&view=prediction&study={study}&site={case}"
        page.goto(url)
        page.locator(".ip-faces button").first.wait_for()
        expect(page.locator(".ip-audit").first).to_be_visible()
        snap("prediction")
        old = signature()
        page.get_by_label("TEM layer").select_option("difference")
        page.get_by_label("Prediction layer").select_option("linear")
        assert signature()!=old
        page.get_by_label("Serial candidate").select_option(index=1)
        page.locator(".ip-faces button").first.wait_for()
        before = signature()
        angle = page.get_by_label("Angle °",exact=True)
        angle.fill("37")
        angle.press("Tab")
        expect(page.get_by_role("button",name="Save exploration")).to_be_enabled()
        assert before!=signature()
        snap("cut")
        click("Save exploration")
        expect(page.locator(".ip-main")).to_contain_text("Exploration saved")
        click("Review & history")
        page.locator("dialog textarea").fill("Test only. Check the contour assignment.")
        click("Record decision")
        expect(page.locator("dialog")).not_to_be_visible()
        page.locator(".ip-faces button").first.wait_for()
        assert signature()==old
        page.locator(".ip-faces button").nth(3).click()
        expect(page.locator("dialog canvas")).to_be_visible()
        page.click("#close")
        page.locator(".ip-tray button").nth(1).click()
        page.wait_for_function("c=>new URL(location.href).searchParams.get('site')!==c",arg=case)
        for w,h in [(1366,768),(390,844)]:
            page.set_viewport_size(dict(width=w,height=h))
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        page.goto("about:blank")
    with serve(root,0) as port:
        page.set_viewport_size(dict(width=1500,height=940))
        page.goto(f"http://127.0.0.1:{port}/?collection={key}&batch={batch}&view=prediction&study={study}&site={case}")
        page.locator(".ip-faces button").first.wait_for()
        assert signature()==old
        click("Review & history")
        expect(page.locator("dialog")).to_contain_text("Unresolved")
        click("Reopen cut")
        expect(page.get_by_role("button",name="Save exploration")).to_be_enabled()
        expect(page.get_by_label("Angle °",exact=True)).to_have_value("37")
        click("Study evidence")
        expect(page.locator("dialog")).to_contain_text("paired")
        snap("evidence")
        assert not errors,errors


def main():
    source = Path(os.getenv("MICROSCOPY_ROOT",PROJECT/".nomad/microscopy"))
    with TemporaryDirectory(dir=source) as temp,sync_playwright() as pw:
        root = Path(temp)
        with store.database(source) as db,store.database(root) as backup:
            db.backup(backup)
            row = backup.execute("SELECT workspace,study,payload FROM interplane "
                "WHERE phase='completed' ORDER BY seq DESC LIMIT 1").fetchone()
        key,study,report = row
        batch = interplane.read(root,key,study,"plan")["batch"]
        case = max(json.loads(report)["cases"],key=lambda c:c["disagreement"] or 0)["id"]
        for d,pattern in [("products","*.npz"),("arrays","*/*.npy")]:
            for path in (source/d).glob(pattern):
                copy = root/path.relative_to(source)
                copy.parent.mkdir(parents=True,exist_ok=True)
                copy.hardlink_to(path)
        browser = pw.chromium.launch(headless=False,channel="msedge" if sys.platform=="win32" else None)
        try:
            exercise(browser.new_page(),root,key,batch,study,case)
        finally:
            browser.close()
    print("Conditional comparison browser checks passed")


if __name__=="__main__":
    main()
