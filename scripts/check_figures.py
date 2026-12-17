"""Inspect report graphics in one visible browser and retain the rendered pages locally."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


def check():
    root = Path(__file__).resolve().parents[1]
    output = root/'.nomad'/'desk'/'figures'
    diagrams = sorted((root/'docs'/'progress'/'experiments').glob('*/*.svg'))
    if not diagrams:
        raise ValueError('No report figures found')
    output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False,channel='msedge' if sys.platform=='win32' else None)
        try:
            page = browser.new_page(viewport=dict(width=1200,height=780))
            for diagram in diagrams:
                page.goto(diagram.as_uri())
                page.locator('svg').wait_for()
                page.evaluate('document.fonts.ready')
                overflow = page.evaluate("""() => {
                  const {width,height} = document.documentElement.viewBox.baseVal;
                  return [...document.querySelectorAll('text')].filter(t => {
                    const b=t.getBBox();
                    return b.x<0 || b.y<0 || b.x+b.width>width || b.y+b.height>height;
                  }).map(t => t.textContent);
                }""")
                target = output/(diagram.parent.name+'-'+diagram.stem+'.png')
                page.screenshot(path=target,full_page=True)
                if overflow:
                    raise ValueError(f'Labels outside {diagram.name} frame: {overflow}')
                print('Inspected',diagram.relative_to(root),flush=True)
        finally:
            browser.close()


if __name__ == '__main__':
    check()
