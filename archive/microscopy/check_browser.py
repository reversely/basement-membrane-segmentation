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


def inspect(page, root, key, batch, out):
    errors = []
    page.on("pageerror", lambda e: errors.append(e.stack))
    page.set_default_timeout(10000)
    page.set_viewport_size(dict(width=1440,height=900))

    def snap(name):
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        if out:
            page.screenshot(path=out/(name+".png"))

    def press(text):
        page.get_by_role("button", name=text, exact=True).click()

    def drag(canvas, dx=80, dy=40):
        box = canvas.bounding_box()
        page.mouse.move(box["x"]+box["width"]*.32,box["y"]+box["height"]*.36)
        page.mouse.down()
        page.mouse.move(box["x"]+box["width"]*.32+dx,box["y"]+box["height"]*.36+dy,steps=5)
        page.mouse.up()

    def signature():
        return page.get_by_label("Computed projection").evaluate("c=>c.toDataURL()")

    with serve(root, 0) as port:
        base = f"http://127.0.0.1:{port}"
        url = f"{base}/?collection={key}&batch={batch}"
        page.goto(url)
        page.locator(".results button").first.wait_for()
        expect(page.locator(".stage")).to_have_count(0)
        page.wait_for_load_state("networkidle")
        snap("collection")
        assert page.locator(".results button").evaluate_all("all=>all.every(b=>b.clientWidth>=b.scrollWidth)")
        page.get_by_label("Interval type").select_option(index=1)
        page.get_by_label("Interval type").select_option(index=0)
        page.click("#validate")
        press("Verify stored pixels")
        expect(page.get_by_text("acquisitions passed",exact=False)).to_be_visible(timeout=30000)
        page.click("#close")
        page.locator(".results button").first.click()
        page.locator(".ledger canvas").first.wait_for()
        page.wait_for_load_state("networkidle")
        original = page.url
        original_pixels = signature()
        snap("cut")
        drag(page.locator(".volume canvas"))
        assert original_pixels == signature()
        angle = page.get_by_label("Angle °",exact=True)
        angle.fill("31")
        angle.press("Tab")
        expect(page.locator(".cutControls p")).to_contain_text("Preview")
        assert signature()!=original_pixels
        snap("tilt")
        press("Search activity")
        if page.get_by_text("Follow agent",exact=True).count():
            press("Follow agent")
            page.get_by_label("Agent projection").wait_for()
            press("Return to my view")
        else:
            page.click("#close")
        expect(page.locator(".cutControls p")).to_contain_text("Preview")
        page.keyboard.press("Escape")
        assert signature()==original_pixels
        # A late preview must not overwrite another patch or its ranking.
        pending = []
        page.route("**/preview",lambda r: pending.append(r))
        angle.fill("26")
        angle.press("Tab")
        page.wait_for_timeout(180)
        assert pending
        page.locator(".ledger canvas").nth(1).locator("..").locator("button").click()
        page.wait_for_function("url=>location.href!==url",arg=original)
        for request in pending:
            request.continue_()
        page.unroute("**/preview")
        page.wait_for_load_state("networkidle")
        expect(page.locator(".cutControls p")).to_contain_text("Saved")
        assert page.url!=original
        angle.fill("18")
        angle.press("Tab")
        page.get_by_label("Z nm",exact=True).fill("14")
        page.get_by_label("Slab nm",exact=True).fill("54")
        page.get_by_label("Slab nm",exact=True).press("Tab")
        expect(page.locator(".cutControls p")).to_contain_text("Preview")
        snap("preview")
        pixels = signature()
        press("Save trial")
        page.locator("dialog textarea").fill("Isolated browser check")
        press("Save branch")
        expect(page.locator(".cutControls p")).to_contain_text("Saved")
        assert pixels==signature()
        branch = page.url
        press("Record judgment")
        page.select_option("dialog select","unresolved")
        page.locator("dialog textarea").fill("Check support across neighbouring sections.")
        press("Record decision")
        expect(page.locator(".ledger")).to_contain_text("Check support")
        press("Source contours")
        snap("contour")
        press("Open section")
        page.locator("#inspector .model").wait_for()
        expect(page.locator("#strip button")).to_have_count(len([r for r in store.catalog(root,key)["records"] if r["kind"]=="SBF-SEM"]))
        snap("serial")
        page.keyboard.press("ArrowRight")
        press("Return to trial")
        press("Open TEM")
        page.locator("#inspector canvas").first.wait_for()
        page.get_by_text("Segmentation",exact=True).click()
        page.wait_for_load_state("networkidle")
        snap("tem")
        page.click("#roi")
        drag(page.locator(".stage canvas").first)
        page.click("#line")
        drag(page.locator(".stage canvas").first)
        expect(page.locator("#legend span")).to_have_count(1)
        page.click("#save")
        expect(page.locator("#status")).to_contain_text("Saved")
        exported=page.request.get(f"{base}/api/{key}/revision/1?export").json()
        assert "region" in exported["state"]["views"][exported["state"]["active"]]
        assert len(exported["profiles"])==1 and "question" not in exported["state"]
        press("Return to trial")
        expect(page.locator(".ledger")).to_contain_text("Check support")
        expect(page.locator("#status")).to_have_text("Draft backed up")
        page.evaluate("key=>localStorage.removeItem('microscopy.v3.'+key)",key)
        page.goto("about:blank")

    with serve(root,port):
        page.goto(base)
        expect(page.locator(".ledger")).to_contain_text("Check support")
        assert page.url==branch and signature()==pixels
        snap("replay")
        for width,height in [(1366,768),(390,844),(1536,960)]:
            page.set_viewport_size(dict(width=width,height=height))
            assert page.evaluate("document.documentElement.scrollWidth")<=width, width
        page.goto(original)
        expect(page.locator(".cutControls p")).to_contain_text("Saved")
        assert signature()==original_pixels
        press("Candidates")
        page.wait_for_load_state("networkidle")
        snap("original")
        press("Experiments")
        page.get_by_label("Trial patch").select_option(index=1)
        press("Candidates")
        press("Why this match?")
        expect(page.locator("#content")).to_contain_text("Score contributions")
        page.click("#close")
        press("What changed?")
        page.click("#close")
        page.locator(".chooser select").nth(1).select_option(index=1)
        expect(page.locator(".cutControls p")).to_have_text("Geometric cut")
        press("Find TEM analogues")
        expect(page.locator("#content")).to_contain_text("eligible", timeout=20000)
        page.click("#close")
        page.goto(url+"&view=virtual&trial=missing")
        expect(page.locator(".chooser")).to_contain_text("unavailable",ignore_case=True)
        expect(page.locator(".volume")).to_have_count(0)
        press("Back to collection")
        page.click("#import")
        page.fill('input[name="title"]',"Calibration fixture")
        page.select_option('select[name="kind"]',"SEM")
        page.fill('input[name="x"]',"3.25")
        page.fill('input[name="y"]',"7")
        name=store.catalog(root,key)["records"][0]["name"]
        page.set_input_files('input[type=file]', {"name":"field.png","mimeType":"image/png",
            "buffer":page.request.get(f"{base}/api/{key}/tile/{name}/array/2/0/0").body()})
        page.locator("#content form button").click()
        page.locator(".gallery button").first.click()
        expect(page.locator(".pane .row span")).to_have_text("3.25 × 7 nm/px")
        assert not errors, errors
        page.goto("about:blank")


def check_startup(page, root, out):
    """Start empty, import unrelated data and upgrade the old browser cache twice."""
    from uuid import uuid4
    from io import BytesIO
    import numpy as np
    from PIL import Image

    with serve(root, 0) as port:
        url = f"http://127.0.0.1:{port}"
        page.goto(url)
        expect(page.locator("#empty")).to_be_visible()
        if out:
            page.screenshot(path=out/"empty.png")
        files = []
        for i in range(4):
            buf = BytesIO()
            Image.fromarray(np.arange(96*128,dtype=np.uint8).reshape(96,128)+i).save(buf,format="PNG")
            files.append({"name":str(uuid4())+".png","mimeType":"image/png","buffer":buf.getvalue()})
        def upload(kind, images):
            response = page.request.post(url+"/api/collections",multipart={
                "title":str(uuid4()),"kind":kind,"x":"4.7","y":"8.9","step":"43","files":images},
                headers={"X-NOMAD":"microscopy"})
            assert response.ok
            return response.json()["id"]
        key = upload("TEM",files[0])
        page.goto(url+"/?collection="+key)
        expect(page.locator(".gallery button")).to_have_count(1)
        page.locator(".gallery button").click()
        expect(page.locator(".pane .row span")).to_have_text("4.7 × 8.9 nm/px")
        page.click("#virtual")
        expect(page.locator(".volume")).to_have_count(0)
        page.click("#collection")
        page.click("#import")
        page.fill('input[name="title"]',str(uuid4()))
        page.select_option('select[name="kind"]',"SBF-SEM")
        page.fill('input[name="x"]',"2.77")
        page.fill('input[name="y"]',"8.3")
        page.fill('input[name="step"]',"42")
        page.set_input_files('input[type=file]',files[::-1])
        page.locator("#content form button").click()
        expect(page.locator(".gallery button")).to_have_count(len(files))
        page.locator(".gallery button").first.click()
        page.keyboard.press("ArrowRight")
        expect(page.locator("#depth")).to_contain_text("42 nm")
        expect(page.locator("#legend span")).to_have_count(0)

        # Browser snapshot of a pre-upgrade imported project with an authored profile.
        record = store.catalog(root,key)
        name = record["records"][0]["name"]
        view = dict(x=10,y=15,zoom=1,contrast=1,brightness=1,line=[2,3,22,23])
        state = dict(question="Inspect "+record["title"],notes="Keep my note",pair=[name],plane=None,
                     active=name,views={name:view},overlay=False)
        page.evaluate("""([key,state])=>{
          localStorage.removeItem('microscopy.v3.'+key)
          localStorage.nomadCollection=key
          const data=JSON.stringify({base:0,stamp:Date.now()+10000,client:localStorage.nomadBrowser,state})
          localStorage.setItem('nomad.draft.'+key,data)
          localStorage.setItem('nomad.draft.'+key+'.pending',data)
        }""",[key,state])
        for _ in range(2):
            page.goto(url+"/?collection="+key)
            expect(page.locator(".gallery button")).to_have_count(1)
            expect(page.locator(".stage")).to_have_count(0)
            expect(page.get_by_text("Saved profile")).to_be_visible()
            cache = page.evaluate("JSON.stringify(localStorage)")
            assert "nomad.draft." not in cache and state["question"] not in cache
            assert "Keep my note" in cache
        if out:
            page.screenshot(path=out/"upgraded.png")
        page.locator(".gallery button").click()
        expect(page.locator("#legend span")).to_have_count(1)
        page.click("#notes")
        expect(page.locator("dialog textarea")).to_have_value("Keep my note")
        page.click("#close")
        page.route("**/join",lambda route:route.fulfill(status=503,json={"error":"Request failed"}))
        page.reload()
        expect(page.locator("#library")).to_contain_text("Request failed")
        expect(page.locator(".volume")).to_have_count(0)
        page.unroute("**/join")
        page.goto("about:blank")


def main():
    source = Path(os.getenv("MICROSCOPY_ROOT", PROJECT / ".nomad/microscopy"))
    out = os.getenv("MICROSCOPY_CAPTURES")
    if out:
        out=Path(out)
        out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=source) as folder, sync_playwright() as api:
        root=Path(folder)
        with store.database(source) as db, store.database(root) as copy:
            db.backup(copy)
            key,batch = copy.execute("""SELECT workspace,id FROM analysis WHERE state='completed'
                AND json_array_length(result,'$.sources')>=2 AND json_array_length(result,'$.targets')>0
                ORDER BY created DESC LIMIT 1""").fetchone()
            copy.execute("DELETE FROM drafts")
            copy.execute("DELETE FROM revisions")
        for directory,pattern in [("arrays","*/*.npy"),("products","*.npz")]:
            for file in (source/directory).glob(pattern):
                target=root/file.relative_to(source)
                target.parent.mkdir(parents=True,exist_ok=True)
                target.hardlink_to(file)
        browser = api.chromium.launch(headless=False,channel="msedge" if sys.platform == "win32" else None)
        try:
            page=browser.new_page(device_scale_factor=1.25)
            check_startup(page,root/'fresh',out)
            inspect(page,root,key,batch,out)
        finally:
            browser.close()
    print("Real-data browser checks passed")


if __name__ == "__main__":
    main()
