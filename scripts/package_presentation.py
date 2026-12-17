"""Make a local, offline copy of the visual story from the checked-in assets."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
STORY = WEB / "presentation"
THREE = ROOT / "third_party/three"


def uri(content, mime):
    return f"data:{mime};base64," + base64.b64encode(content).decode("ascii")


def module(path, dependency, alias):
    code = path.read_bytes()
    if dependency not in code:
        raise ValueError(f"Check import in {path}")
    return uri(code.replace(dependency, alias), "text/javascript")


def package():
    modules = {
        "three-core": uri((THREE / "three.core.min.js").read_bytes(), "text/javascript"),
        "three": module(THREE / "three.module.min.js", b"./three.core.min.js", b"three-core"),
        "volume": module(STORY / "volume.js", b"/three.module.min.js", b"three"),
    }
    assets = STORY / "data"
    study = {
        "images": {p.stem: uri(p.read_bytes(), "image/png") for p in sorted(assets.glob("*.png"))},
        "data": json.loads((assets / "study.json").read_text()),
        "pilot": json.loads((assets / "pilot.json").read_text()),
    }
    css = (STORY / "story.css").read_text(encoding="utf-8-sig")
    css = css.replace("/instrument-sans.woff2", uri((WEB / "instrument-sans.woff2").read_bytes(), "font/woff2"))
    script = (STORY / "story.js").read_text(encoding="utf-8-sig").replace("./volume.js", "volume")
    html = (STORY / "index.html").read_text(encoding="utf-8-sig")
    html = html.replace("/interplane.svg", uri((WEB / "interplane.svg").read_bytes(), "image/svg+xml"))
    html = html.replace('href="/" aria-label="Interplane dashboard"', 'href="#" aria-label="Interplane"')
    # Remove links that require a running dashboard. Keep the acquisition citation.
    html = "\n".join(line for line in html.splitlines()
                     if not any(s in line for s in ('rel="preload"', 'rel="stylesheet"', 'href="/method"')))
    licenses = [(p.read_text(encoding="utf8")) for p in (THREE / "LICENSE", WEB / "instrument-sans-OFL.txt")]
    inline = [
        "<style>" + css + "</style>",
        '<script type="importmap">' + json.dumps({"imports": modules}) + "</script>",
        '<script type="text/plain">' + "\n".join(licenses) + "</script>",
        "<script>window.embeddedStudy=" + json.dumps(study) + "</script>",
        '<script type="module">' + script + "</script>",
    ]
    return html.replace('<script type="module" src="/presentation/story.js"></script>', "\n".join(inline))


if __name__ == "__main__":
    path = ROOT / ".nomad/Tracing-the-basement-membrane.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(package(), encoding="utf8")
    print(path)
