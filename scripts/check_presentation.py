"""Check the visual story against a running dashboard in one disposable tab."""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(page, url, output):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.set_default_timeout(10000)
    page.goto(url)
    expect(page.locator("#message")).to_be_hidden()
    page.locator("#source").click()
    expect(page.locator("dialog")).to_be_visible()
    expect(page.locator("dialog a[target='_blank']")).to_have_text("Challenge 1.12 source data ↗")
    page.keyboard.press("Escape")
    expect(page.locator("#playback, #kicker, h1 em, #leaders circle")).to_have_count(0)

    def chapter(index):
        button = page.locator("nav button").nth(index)
        button.click()
        expect(button).to_have_attribute("aria-current", "step")
        expect(page.locator("h1")).to_have_css("font-style", "normal")
        assert "Instrument Sans" in page.locator("h1").evaluate("e => getComputedStyle(e).fontFamily")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        if output:
            page.screenshot(path=output / f"chapter-{index}-{page.viewport_size['width']}.png",
                            full_page=index == 5)

    chapter(0)
    leader = page.locator("#leaders path").first
    page.wait_for_function("document.querySelector('#leaders path').getTotalLength() > 0")
    before = leader.get_attribute("d")
    page.locator("#volume").press("ArrowLeft")
    expect(leader).not_to_have_attribute("d", before)
    page.locator("#home").click()
    expect(leader).to_have_attribute("d", before)

    chapter(1)
    expect(page.locator("#field")).to_contain_text("T11")
    signal = page.locator("#signal")
    first = signal.get_attribute("d")
    page.locator("#intensity input").press("End")
    expect(signal).not_to_have_attribute("d", first)
    expect(page.locator("#intensity output")).to_have_text("700")
    chapter(2)
    expect(page.locator("#examples .crop:first-child .field")).to_contain_text(["TEM T44", "TEM T11", "TEM T39", "TEM T17"])
    expect(page.locator("#examples h2 span")).to_have_text(
        ["Crop Dice 73.0%", "Crop Dice 47.5%", "Crop Dice 40.1%", "Crop Dice 25.7%"])
    panels = page.locator("#examples figure")
    boxes = [panel.bounding_box() for panel in panels.all()]
    assert boxes[0]["x"] == boxes[2]["x"] < boxes[1]["x"] == boxes[3]["x"]
    assert boxes[0]["y"] == boxes[1]["y"] < boxes[2]["y"] == boxes[3]["y"]
    for panel in panels.all():
        expect(panel).to_be_in_viewport(ratio=0.99)
    images = page.locator("#examples .crop:first-child canvas")
    # The source pixels are greyscale. Only the drawing adds colour.
    has_drawing = """list => list.map(c => {
        const pixels = c.getContext('2d').getImageData(0, 0, c.width, c.height).data
        for (let i = 0; i < pixels.length; i += 4) {
            if (pixels[i] !== pixels[i+1]) return true
        }
        return false
    })"""
    assert all(images.evaluate_all(has_drawing))
    page.locator("#drawings").click()
    assert not any(images.evaluate_all(has_drawing))
    page.locator("#drawings").click()
    page.locator("#forward").click()
    expect(page.locator("#stackTitle")).to_be_visible()
    page.locator("#prev").click()
    expect(page.locator("#examples")).to_be_visible()

    chapter(3)
    expect(page.locator("#modes")).to_have_count(0)
    stack = page.locator("#scene").bounding_box()
    face = page.locator("#micrograph").bounding_box()
    assert stack["x"] + stack["width"] <= face["x"] and stack["y"] == face["y"]
    slider = page.locator("#slider input")
    for i in reversed(range(25, 32)):
        expect(page.locator("#faceTitle")).to_contain_text(f"00{i}")
        expect(page.locator("#lamina")).to_contain_text(f"00{i}")
        expect(page.locator("#field")).to_contain_text(f"00{i}")
        if i > 25:
            slider.press("ArrowLeft")
    page.locator("#annotation").click()
    expect(page.locator("#annotation")).to_have_text("Show contours")
    chapter(4)
    expect(page.locator("#leaders")).to_be_hidden()
    path = page.locator("#cut")
    baseline = page.locator("#baseline").get_attribute("d")
    page.wait_for_function("document.querySelector('#profile path').getTotalLength() > 0")
    first = path.get_attribute("d")
    slider.press("End")
    expect(path).not_to_have_attribute("d", first)
    slider.fill("0")
    expect(path).to_have_attribute("d", baseline)
    assert page.evaluate("document.querySelector('#profile path').getTotalLength() > 0")
    chapter(5)
    expect(page.locator(".process tbody tr td:first-child")).to_have_text(["S05", "S06", "S01"])
    expect(page.locator("#strips canvas")).to_have_count(4)
    expect(page.locator("#windows .marked")).to_have_count(5)
    expect(page.locator("#scores strong")).to_have_text(["5.39%", "0.00%", "6.73%", "42.42%", "42.39%"])
    # Sample the actual marked pixels during and after one pass.
    page.emulate_media(reduced_motion="no-preference")
    for i in (1, 2, 3):
        page.locator("nav button").nth(i).click()
        canvas = page.locator("#examples canvas" if i == 2 else "#tem").first
        count = """c => {
            const pixels = c.getContext('2d').getImageData(0, 0, c.width, c.height).data
            let n = 0
            for (let i = 0; i < pixels.length; i += 4) n += pixels[i] !== pixels[i+1]
            return n
        }"""
        page.wait_for_timeout(650)
        partial = canvas.evaluate(count)
        page.wait_for_timeout(1150)
        complete = canvas.evaluate(count)
        assert 0 < partial < complete, (i, partial, complete)
        page.wait_for_timeout(250)
        assert canvas.evaluate(count) == complete
    page.emulate_media(reduced_motion="reduce")
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8765/presentation")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with sync_playwright() as api:
        browser = api.chromium.launch(headless=False, channel="msedge" if sys.platform == "win32" else None)
        page = browser.new_page(reduced_motion="reduce")
        try:
            for width, height in ((1440, 900), (1280, 720), (390, 844)):
                page.set_viewport_size(dict(width=width, height=height))
                check(page, args.url, args.output)
                print(f"Presentation checked at {width} x {height}")
        finally:
            browser.close()
