"""Exercise the real lung collection in a disposable workspace and one Edge tab."""
import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlparse

from playwright.sync_api import expect, sync_playwright

from . import store
from .nomad_data import PROJECT


@contextmanager
def serve(root, port):
    command = [sys.executable, "-m", "microscopy", "desk", "--root", str(root), "--port", str(port)]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True, cwd=PROJECT) as process:
        try:
            line = process.stdout.readline()
            assert line.startswith("Microscopy workspace "), line
            yield urlparse(line.split()[2]).port
        finally:
            process.terminate()
            process.wait(timeout=10)


def inspect(page, root, key):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    with serve(root, 0) as port:
        url = f"http://127.0.0.1:{port}/?collection={key}"
        page.goto(url)
        expect(page.locator("#legend span")).to_have_count(2)
        expect(page.locator("#strip button")).to_have_count(7)
        page.click("#validate")
        page.get_by_text("Verify stored pixels").click()
        expect(page.get_by_text("20 acquisitions passed", exact=False)).to_be_visible(timeout=30000)
        page.click("#close")
        page.click("#drawing")
        page.click("#line")
        for index in (0,2):
            box = page.locator(".stage canvas").nth(index).bounding_box()
            page.mouse.move(box["x"]+100, box["y"]+100)
            page.mouse.down()
            page.mouse.move(box["x"]+185, box["y"]+160, steps=4)
            page.mouse.up()
        expect(page.locator("#legend span")).to_have_count(3)
        page.click("#save")
        expect(page.locator("#status")).to_have_text("Saved · r1")
        page.keyboard.press("ArrowRight")
        expect(page.get_by_label("Serial plane",exact=True)).to_have_value("0029")
        page.fill("#question","Does the serial context change the interpretation?")
        expect(page.locator("#status")).to_have_text("Draft backed up")
        page.wait_for_load_state("networkidle")
        page.evaluate("key => localStorage.removeItem('nomad.draft.'+key)", key)
        browser = page.context.browser
        storage = page.context.storage_state()
        page.close()

    with serve(root, port):
        page = browser.new_page(storage_state=storage, device_scale_factor=1.5)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(url)
        expect(page.locator("#status")).to_have_text("Draft restored")
        expect(page.get_by_label("Serial plane",exact=True)).to_have_value("0029")
        page.click("#prev")
        expect(page.locator("#legend span")).to_have_count(3)
        page.click("#save")
        expect(page.locator("#status")).to_have_text("Saved · r2")
        report = page.request.get(f"http://127.0.0.1:{port}/api/{key}/revision/1?export").json()
        assert set(report["profiles"]) == {"T11","T17","0028"}
        assert report["state"]["overlay"]
        page.click("#history")
        expect(page.locator("details")).to_have_count(2)
        page.click("#close")
        page.click("#relation")
        expect(page.locator(".footprint span")).to_be_visible()
        page.get_by_text("T11 ↔ T13",exact=True).click()
        page.click("#relation")
        expect(page.get_by_text("Fixed repeat translation", exact=False)).to_be_visible()
        page.get_by_text("Open corresponding centre", exact=True).click()
        page.locator(".pane").first.locator("strong").click()
        page.click("#fit")
        page.click("#relation")
        expect(page.get_by_text("Outside overlap",exact=True)).to_be_visible()
        page.click("#close")
        page.click("#native")
        expect(page.locator("#zoom")).to_have_text("100%")
        for width,height in [(1366,768),(390,844),(1536,960)]:
            page.set_viewport_size(dict(width=width,height=height))
            expect(page.locator(".pane:visible")).to_have_count(1 if width < 900 else 3)
            assert page.evaluate("document.documentElement.scrollWidth") <= width
        page.wait_for_load_state("networkidle")
        page.click("#import")
        page.fill('input[name="title"]',"Calibration fixture")
        page.select_option('select[name="kind"]',"SEM")
        page.fill('input[name="x"]',"3.25")
        page.fill('input[name="y"]',"7")
        page.set_input_files('input[type=file]', {"name":"field.png", "mimeType":"image/png",
            "buffer":page.request.get(f"http://127.0.0.1:{port}/api/{key}/tile/T11/array/2/0/0").body()})
        page.locator("#content form button").click()
        expect(page.locator(".pane")).to_have_count(1)
        expect(page.locator(".pane .row span")).to_have_text("3.25 × 7 nm/px")
        page.wait_for_load_state("networkidle")
        assert not errors, errors
        page.goto("about:blank")


def main():
    source = Path(os.getenv("MICROSCOPY_ROOT", PROJECT / ".nomad/microscopy"))
    with TemporaryDirectory(dir=source) as folder, sync_playwright() as api:
        root = Path(folder)
        store.initialize(root)
        with store.database(source) as db:
            key = db.execute("SELECT id FROM collections WHERE json_extract(manifest,'$.origin') "
                             "LIKE 'https://nomad.%' ORDER BY rowid LIMIT 1").fetchone()[0]
        manifest = store.catalog(source, key)
        store.register(root, manifest)
        for item in manifest["records"]:
            for layer in ("array","drawing"):
                if layer in item:
                    relative = Path("arrays") / item[layer]
                    (root / relative).mkdir(parents=True, exist_ok=True)
                    for file in (source / relative).glob("*.npy"):
                        copy = root / relative / file.name
                        if not copy.exists():
                            copy.hardlink_to(file)
        browser = api.chromium.launch(channel="msedge" if sys.platform == "win32" else None)
        try:
            page = browser.new_page(viewport=dict(width=1440,height=920), device_scale_factor=1.5)
            inspect(page, root, key)
        finally:
            browser.close()
    print("Real-data browser checks passed")


if __name__ == "__main__":
    main()
