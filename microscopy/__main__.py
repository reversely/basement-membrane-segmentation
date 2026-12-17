import argparse
import os
import sys
import webbrowser
from pathlib import Path

from waitress import create_server

from . import images, store
from .nomad_data import PROJECT, lung
from .server import create_app


def verify(root):
    with store.database(root) as db:
        keys = [row[0] for row in db.execute("SELECT id FROM collections")]
    if not keys:
        raise SystemExit("Import a collection first.")
    for key in keys:
        manifest = store.catalog(root, key)
        for record in manifest["records"]:
            images.verify(root, record)
        print(key, len(manifest["records"]), "acquisitions verified")


def main():
    parser = argparse.ArgumentParser(prog="nomad microscopy")
    parser.add_argument("action", choices=["import-lung", "desk", "verify"])
    parser.add_argument("--root", type=Path, default=os.getenv("MICROSCOPY_ROOT", PROJECT/".nomad/microscopy"))
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(sys.argv[2:] if sys.argv[1:2] == ["microscopy"] else None)
    root = args.root.resolve()
    app = create_app(root)
    if args.action == "import-lung":
        print("Human lung collection", store.register(root, lung(root)))
    elif args.action == "verify":
        verify(root)
    else:
        server = create_server(app, host=args.host, port=args.port, threads=6,
                               max_request_body_size=256*1024**2)
        url = f"http://{args.host}:{server.effective_port}/"
        print("Microscopy workspace", url, root, flush=True)
        if args.open:
            webbrowser.open(url)
        server.run()


if __name__ == "__main__":
    main()
