"""Inspect report graphics in one visible browser and retain the rendered pages locally."""
from pathlib import Path
import base64
import hashlib
import io
import re
import sys
import tarfile
from urllib.request import urlopen

from playwright.sync_api import sync_playwright


def local_mermaid(cache):
    """Acquire the pinned renderer by published npm integrity. No document content leaves the browser."""
    version = '11.12.2'
    checksum = 'n34QPDPEKmaeCG4WDMGy0OT6PSyxKCfy2pJgShP+Qow2KLrvWjclwbc3yXfSIf4BanqWEhQEpngWwNp/XhZt6w=='
    file = cache/('mermaid-'+version+'.tgz')
    if not file.is_file():
        with urlopen('https://registry.npmjs.org/mermaid/-/'+file.name,timeout=45) as stream:
            content = stream.read()
    else:
        content = file.read_bytes()
    if hashlib.sha512(content).digest()!=base64.b64decode(checksum):
        raise RuntimeError('Mermaid renderer failed package integrity verification')
    if not file.is_file():
        file.write_bytes(content)
    with tarfile.open(fileobj=io.BytesIO(content),mode='r:gz') as package:
        return package.extractfile('package/dist/mermaid.min.js').read().decode('utf-8')


def check_maps(page,root,output):
    path = root/'docs'/'progress'
    diagrams = [path/'research-map.md',*sorted((path/'maps').glob('*.md')),
                *sorted((path/'cycles').glob('*/*.md')),
                *sorted((path/'experiments').glob('*/protocol.md')),
                *sorted((path/'experiments').glob('*/README.md'))]
    page.goto('about:blank')
    page.route('**/*',lambda route:route.abort())
    page.set_content('<html><style>body { margin:24px; font:16px Arial; } svg { max-width:100%; }</style><main></main></html>')
    page.add_script_tag(content=local_mermaid(output))
    page.evaluate("mermaid.initialize({startOnLoad:false,securityLevel:'strict',fontFamily:'Arial'})")
    total = 0
    for p in diagrams:
        graphs = re.findall(r'^```mermaid\s*\n(.*?)^```',p.read_text(encoding='utf-8'),flags=re.M|re.S)
        for i,graph in enumerate(graphs,1):
            total += 1
            name = (p.parent.name+'-'+p.stem if p.parent.parent.name=='experiments' else p.stem)+'-'+str(i)
            try:
                size = page.evaluate("""async ([id,body]) => {
                    const {svg} = await mermaid.render('chart'+id,body);
                    const main=document.querySelector('main');
                    main.innerHTML=svg;
                    await document.fonts.ready;
                    const image=main.querySelector('svg');
                    if(!image || image.querySelector('.error-icon') || !image.querySelector('g.node'))
                      throw Error('Missing diagram');
                    return [image.clientWidth,image.clientHeight];
                }""",[total,graph])
                if min(size)<30:
                    raise ValueError('Unreadable graphic')
                page.locator('main').screenshot(path=output/(name+'.png'))
            except Exception as exc:
                raise ValueError(f'Cannot render {p.relative_to(root)} diagram {i}: {exc}') from exc
        if graphs:
            print('Inspected',p.relative_to(root),len(graphs),'diagrams',flush=True)
    print('Rendered',total,'research diagrams',flush=True)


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
            check_maps(page,root,output)
        finally:
            browser.close()


if __name__ == '__main__':
    check()
