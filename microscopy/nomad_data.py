"""Import the pinned public lung subset independently of study jobs and weights."""
import json
import os
import subprocess
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np

from .images import add_image, digest

PROJECT = Path(__file__).resolve().parents[1]
BASE = "https://nomad.physik.hu-berlin.de/backend/api/v1/uploads/NE1mfyAZTMGXYMzBg_bhCQ/raw/"
SEM_HASHES = {
    "0025": "761e1a605bf9f959c0ef7da6820da1129df5cfc1e711adbf0c96cbed28f5911d",
    "0026": "ba89657b671ad43338df9cc437f9544cbd1e4897317923a8e344b29e6b286850",
    "0027": "b4fd92e5ed84ffc0c9db99a9527630a1f084b1196670b0a7a5890427db4b5040",
    "0028": "edb49cdee8159a679a41c067742a1db590646cd359d175f1e8e51483d6d95b29",
    "0029": "ed6b01152b6679fd3bcb5fdd44640d750c351abad813a667806fe99c18a51a24",
    "0030": "d81473e7e6977257cfc864eda48142cc7c48e7b5c2107c71cab3379f14e46f03",
    "0031": "07b71890386c32e76ed9606636001b2f8f8da8aa14d94c270c777c842a9428c0",
    "0031_Basalamina": "668a35e629d4fd59121138a5f8439ceeda5359c3922d8642294fcafb7ec0d329",
}


def read(root, relative, spec, marked=False):
    path = PROJECT / ".nomad/inputs/nomad" / relative
    if not path.exists():
        path = root / "source" / Path(relative).name
    temporary = None
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(f".{uuid.uuid4()}.tmp")
        subprocess.run(["curl.exe" if os.name == "nt" else "curl", "-fsSL", "--retry", "2",
                        "--proto", "=https", "--max-time", "90", "-o", str(temporary),
                        BASE + relative], check=True)
    source = temporary or path
    checksum = digest(source.read_bytes())
    sem = isinstance(spec, str)
    if sem and checksum != SEM_HASHES[spec]:
        raise ValueError(f"Changed SEM file {relative}")
    pitch = []
    event = 2 if marked else 1
    with h5py.File(source) as handle:
        group = handle[f"entry1/measurement/event{event}/image1/image_2d"]
        pixels = group["real"][()]
        expected_shape = (4068, 4638) if sem else (2048, 2048)
        if pixels.dtype != np.uint8 or pixels.shape != expected_shape:
            raise ValueError(f"Unexpected NeXus array in {relative}")
        if not sem and digest(pixels) != spec["sha256_uint8_c_order"]:
            raise ValueError(f"Changed TEM array {relative}")
        if marked:
            count = 136179 if sem else spec["painted_pixels"]
            if np.count_nonzero(pixels) != count:
                raise ValueError(f"Drawing count mismatch in {relative}")
        else:
            for axis, size in zip(("axis_i", "axis_j"), pixels.shape[::-1]):
                dataset = group[axis]
                unit = dataset.attrs["units"]
                if isinstance(unit, bytes):
                    unit = unit.decode()
                scale = {"nm": 1, "um": 1000, "µm": 1000}.get(unit)
                expected = 7 if sem else spec[axis+"_step_nm"]
                if (not scale or dataset.shape != (size,) or
                        not np.allclose(np.diff(dataset[:])*scale, expected, rtol=1e-5)):
                    raise ValueError(f"Unexpected {axis} calibration in {relative}")
                pitch.append(expected)
    if temporary:
        temporary.replace(path)
    return pixels, checksum, pitch


def lung(root):
    manifest = json.loads((PROJECT / "docs/reference/nomad_inputs.json").read_text())

    def acquire(name):
        tem = name in manifest["fields"]
        if tem:
            entry = manifest["fields"][name]
            spec = entry["image"]
            path = spec["path"]
            mark = entry.get("drawing")
            mark_path = mark["path"] if mark else None
        else:
            spec = name
            prefix = "SEM_nxs_files/03_Image_sequence_sorted_Hackathon"
            path = prefix + name + ".nxs"
            mark = "0031_Basalamina" if name == "0031" else None
            mark_path = prefix + mark + ".nxs" if mark else None
        raw, checksum, pitch = read(root, path, spec)
        metadata = {}
        if mark:
            mask, mask_hash, _ = read(root, mark_path, mark, marked=True)
            metadata.update(drawing=mask, drawing_source=mark_path, drawing_file_sha256=mask_hash)
        return add_image(root, raw, name=name, kind="TEM" if tem else "SBF-SEM",
                         source=path, source_hash=checksum, pitch=pitch, calibration="NeXus axes",
                         **metadata)

    names = [*manifest["fields"], *list(SEM_HASHES)[:7]]
    with ThreadPoolExecutor(2) as pool:
        records = list(pool.map(acquire, names))
    return dict(title="Human lung · Os80_IIb", origin=BASE, records=records,
                repeats=manifest["repeat_translations"], step_nm=None,
                depth_note="README ≈70 nm section · NeXus 0028 sample 50 nm · cut step unverified")
