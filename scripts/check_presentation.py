"""Check the visual story against a running dashboard in one disposable tab."""
import argparse
import re
import sys

from playwright.sync_api import expect, sync_playwright


def check(page, url):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.set_default_timeout(10000)
    page.goto(url)
    expect(page.locator("#message")).to_be_hidden()
    page.locator("#source").click()
    expect(page.locator("dialog")).to_be_visible()
    page.keyboard.press("Escape")
    page.locator("#playback").click()
    expect(page.locator("#elapsed")).to_have_text("0:01")
    page.locator("#playback").click()

    def chapter(index):
        button = page.locator("nav button").nth(index)
        button.click()
        expect(button).to_have_attribute("aria-current", "step")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")

    chapter(0)
    dot = page.locator("#leaders circle").first
    expect(dot).to_have_attribute("cx", re.compile(r"[0-9.]+"))
    before = dot.get_attribute("cx")
    page.locator("#volume").press("ArrowLeft")
    expect(dot).not_to_have_attribute("cx", before)
    page.locator("#home").click()
    expect(dot).to_have_attribute("cx", before)

    chapter(1)
    expect(page.locator("#field")).to_contain_text("T11")
    chapter(2)
    for i, name in enumerate(("T44", "T11", "T39", "T17")):
        page.locator("#choices button").nth(i).click()
        expect(page.locator("#field")).to_contain_text(name)
        page.locator("#annotation").click()
        expect(page.locator("#spot")).to_be_hidden()
        page.locator("#annotation").click()
        expect(page.locator("#spot")).to_be_visible()

    chapter(3)
    page.locator("#modes button").last.click()
    slider = page.locator("#slider input")
    for i in reversed(range(25, 32)):
        expect(page.locator("#field")).to_contain_text(f"00{i}")
        if i > 25:
            slider.press("ArrowLeft")
    page.locator("#annotation").click()
    expect(page.locator("#annotation")).to_have_text("Show contour")
    chapter(4)
    expect(page.locator("#leaders")).to_be_hidden()
    path = page.locator("#profile path")
    page.wait_for_function("document.querySelector('#profile path').getTotalLength() > 0")
    first = path.get_attribute("d")
    slider.press("End")
    expect(path).not_to_have_attribute("d", first)
    assert page.evaluate("document.querySelector('#profile path').getTotalLength() > 0")
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8765/presentation")
    args = parser.parse_args()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel="msedge" if sys.platform == "win32" else None)
        page = browser.new_page(reduced_motion="reduce")
        try:
            for width, height in ((1440, 900), (390, 844)):
                page.set_viewport_size(dict(width=width, height=height))
                check(page, args.url)
                print(f"Presentation checked at {width} x {height}")
        finally:
            browser.close()
