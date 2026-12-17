"""One disposable studio with two independent browser clients and real released inputs."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from contextlib import contextmanager

from playwright.sync_api import sync_playwright, expect


@contextmanager
def server(root):
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)
    with subprocess.Popen([sys.executable, "-m", "microscopy", "studio", "--port", "0", "--root", str(root)],
                          stdout=subprocess.PIPE, text=True, env=env) as process:
        try:
            line = process.stdout.readline()
            assert line.startswith("Investigation desk "), line
            yield line.split()[2]
        finally:
            process.terminate()
            process.wait(timeout=10)


def exercise(root,browser):
    errors = []

    def tab(url):
        p = browser.new_page(viewport={"width":1440,"height":940})
        p.on("pageerror",lambda exc:errors.append(str(exc)))
        p.on("console", lambda msg:errors.append(msg.text) if msg.type=="error" else None)
        p.set_default_timeout(10000)
        p.goto(url)
        expect(p.locator("#sync")).to_contain_text("Synced")
        return p

    submit = 'dialog button[type=submit]'
    with server(root) as url:
        p = tab(url)
        p.click("#settings")
        p.select_option("#provider","claude")
        expect(p.locator("#apiKey")).to_be_visible()
        p.click("#close")
        p.click("#new")
        p.fill("#question","Investigate the influence of one contour")
        p.fill("#researcher","Ada")
        p.click(submit)
        expect(p.locator("#owner")).to_have_text("By Ada")
        target=p.url.split("?")[1]
        q=tab(p.url)
        q.click("#identity")
        q.fill("#name","Lee")
        q.click(submit)
        q.select_option("#tem","gap")
        p.click("#run")
        p.click(submit)
        p.click("#pause")
        expect(p.locator("#status")).to_have_text("paused")
        q.fill("#message","Check 0028 before accepting.")
        q.click("#send")
        expect(p.locator("#feed")).to_contain_text("Check 0028")
        p.click("#run")
        p.click("#follow")
        expect(p.locator("#follow")).to_have_text("Return to my view")
        q.click("#edit")
        q.locator("#serialImage").click(position={"x":212,"y":256})
        q.fill("#why","Check the neighbouring strand.")
        q.click(submit)
        expect(p.locator("#feed")).to_contain_text("Check the neighbouring strand")
        expect(q.locator("#tem")).to_have_value("gap")
        expect(p.locator("#status")).to_have_text("completed",timeout=18000)
        p.click("#follow")
        expect(p.locator("#tem")).to_have_value("bend")
        p.click("#inferTab")
        p.click("#infer")
        expect(p.locator("#inference")).to_contain_text("Native W")
        p.click("#palette")
        p.select_option("#operation","profile")
        p.click(submit)
        expect(p.locator("#plotNote")).to_contain_text("native grayscale")
        p.click("#cutTab")
        p.select_option("#omit","28")
        p.click("#cut")
        expect(p.locator("#cutResult")).to_contain_text("all faces")
        p.click("#recordTab")
        p.click("#branch")
        p.click(submit)
        expect(p.locator("#up")).to_be_visible()
        p.click("#up")
        p.click("#export")
        p.click("#verify")
        expect(p.locator("#check")).to_contain_text("operations verified")
        p.click("#close")
        for width,height in [(1366,768),(390,844)]:
            p.set_viewport_size(dict(width=width,height=height))
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        p.close()
        q.close()
    with server(root) as url:
        p=tab(url+"?"+target)
        expect(p.locator("#status")).to_have_text("completed")
        expect(p.locator("#feed")).to_contain_text("Check the neighbouring strand")
        p.locator("#feed button").filter(has_text="Cut surface").first.click()
        expect(p.locator("#omit")).to_have_value("28")
        p.close()
    assert not errors,errors


if __name__=="__main__":
    with TemporaryDirectory() as temp, sync_playwright() as pw:
        b=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        try:
            exercise(Path(temp),b)
        finally:
            b.close()
    print("Investigation browser checks passed")
