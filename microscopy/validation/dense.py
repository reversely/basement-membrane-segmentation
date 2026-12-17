"""Seven-face transfer check on an independent, calibrated mouse-lung eFIB-SEM volume.

CellMap Project Team, Aubrey Weigel and Wei-Ping Li, CC BY 4.0.
https://doi.org/10.25378/janelia.32029575.v1
Only the 36 needed zarr inner chunks are fetched. No pretrained model is used.
"""

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from microscopy.virtual_section import reconstruct, section

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".nomad/validation/dense"
REPORT = ROOT / "docs/progress/validation/dense.json"
BASE = (
    "https://janelia-cosem-datasets.s3.amazonaws.com/"
    "jrc_mus-lung-2a/jrc_mus-lung-2a.zarr/recon-1/em/fibsem-uint16/"
)
SHARD = "s0/c/3/3/7"
ETAG = '"c9581417a3c2b4552e334406b2fca9c7-3"'
CORNERS = [(12, j, i) for j in (6, 8, 10) for i in (4, 6, 8)]
PITCH = 8
SHAPE = (64, 128, 128)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_object(name, offset=None, size=None):
    headers = {}
    if size:
        end = "" if offset < 0 else str(offset + size - 1)
        headers.update(
            {
                "Range": f"bytes={offset if offset >= 0 else ''}-{end or size}",
                "If-Match": ETAG,
            }
        )
    with urllib.request.urlopen(
        urllib.request.Request(BASE + name, headers=headers), timeout=30
    ) as reader:
        if size:
            if reader.status != 206 or reader.headers["ETag"] != ETAG:
                raise ValueError("Missing byte range or changed source shard")
            if offset >= 0 and not reader.headers["Content-Range"].startswith(
                f"bytes {offset}-"
            ):
                raise ValueError("Misdirected byte range")
        data = reader.read((size or 65536) + 1)
        if size and len(data) != size:
            raise ValueError("Short zarr response")
        return data


def checked(payload):
    import google_crc32c

    if int.from_bytes(payload[-4:], "little") != google_crc32c.value(payload[:-4]):
        raise ValueError("CRC32C mismatch")
    return payload[:-4]


def download(root=CACHE):
    import zstandard

    root.mkdir(exist_ok=True, parents=True)
    group = json.loads(read_object("zarr.json"))["attributes"]["ome"]["multiscales"][0]
    info = json.loads(read_object("s0/zarr.json"))
    codec = info["codecs"][0]["configuration"]
    level = group["datasets"][0]
    if (
        [a["name"] for a in group["axes"]] != ["z", "y", "x"]
        or {a["unit"] for a in group["axes"]} != {"nanometer"}
        or level["path"] != "s0"
        or level["coordinateTransformations"][0]["scale"] != [8] * 3
        or info["shape"] != [7715, 7723, 15129]
        or info["data_type"] != "uint16"
        or info["chunk_grid"]["configuration"]["chunk_shape"] != [1024] * 3
        or codec["chunk_shape"] != [64] * 3
        or [k["name"] for k in codec["codecs"]] != ["bytes", "zstd", "crc32c"]
    ):
        raise ValueError("Data layout or calibration changed")
    n = 16**3 * 16 + 4
    directory = np.frombuffer(checked(read_object(SHARD, -n, n)), "<u8").reshape(
        16, 16, 16, 2
    )
    audit = {"url": BASE + SHARD, "etag": ETAG, "index_bytes": n, "chunks": []}
    decoder = zstandard.ZstdDecompressor()
    for idx, (z, y, x) in enumerate(CORNERS):
        arr = np.empty(SHAPE, "<u2")
        for j, i in np.ndindex(2, 2):
            key = (z, y + j, x + i)
            start, size = map(int, directory[key])
            if not 4 < size < 600000:
                raise ValueError("Unexpected zarr chunk size")
            data = checked(read_object(SHARD, start, size))
            raw = decoder.decompress(data, max_output_size=2 * 64**3)
            arr[:, 64 * j : 64 * j + 64, 64 * i : 64 * i + 64] = np.frombuffer(
                raw, "<u2"
            ).reshape(64, 64, 64)
            audit["chunks"].append(
                {"index": key, "offset": start, "size": size, "sha256": sha(raw)}
            )
        np.save(root / f"block-{idx}.npy", arr)
    (root / "download.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf8"
    )


BLOCK_SHA256 = (
    "9c053e22d3a750d7f20dcd506f5d2cf2d5c3f47122ecd1921fccadb218086246",
    "1a3484644fc75c4e494f140796dfab5cd47b0d792167cfd527be446de7981d4f",
    "6ac24e64c7b3e95d88c9789c496a16ff8778288d8f32705f59db42b809a09ed2",
    "74a4902694bb53c9735ca2bf955d7e15fab9fbb018c422667750e792f20a1c79",
    "6814387128a16f49a8e4c175145daf9c266673d5aab66cf60b336c3fadb61be2",
    "b6b8629bb0a3c240242291ec72a35694b1fc82026bb8d5478ef3e37d90332321",
    "96b9b1e383ec2ac0bd38782f7ba88699e5f1f4bb2047aca084d79b6e61b0a230",
    "3bd6ce40363cd9a93a74765ea6c5dfadd95dbfb008554b77a37c93bf235da4aa",
    "a563ea4187e12fd7c925046651432f5f4d9e27b08875fa446f5f91e3222d8c2a",
)
MIDDLE = 32
SPACINGS = (50, 70)
ANGLES = (-15, 0, 15)
SLABS = (0, 70)


def load_volume(root=CACHE):
    blocks = []
    for i, expected in enumerate(BLOCK_SHA256):
        a = np.load(root / f"block-{i}.npy", allow_pickle=False)
        if a.shape != SHAPE or a.dtype != "<u2" or sha(a.tobytes()) != expected:
            raise ValueError(f"Wrong source data in block {i}")
        blocks.append(a)
    return (
        np.stack(blocks)
        .reshape(3, 3, *SHAPE)
        .transpose(2, 0, 3, 1, 4)
        .reshape(64, 384, 384)
    )


def faces(dz):
    return MIDDLE + np.arange(-3, 4) * dz / PITCH


def heldout(dz):
    """Exclude both contributors to any interpolated observation, even at the ends."""
    z = faces(dz)
    return set(range(int(np.ceil(z[0])), int(z[-1]) + 1)) - {
        int(f(k)) for f in (np.floor, np.ceil) for k in z
    }


def sample(data, dz, pitch):
    """Return seven faces. Read only the slices that contribute to observations."""
    zs = faces(dz)
    indices = np.unique(np.r_[np.floor(zs), np.ceil(zs)]).astype(int)
    src = data[indices].astype(np.float32)
    coords = [np.interp(zs, indices, np.arange(len(indices)))]
    for n in data.shape[1:]:
        count = int((n - 1) * PITCH / pitch) + 1
        coords.append(
            (n - 1) / 2 + (np.arange(count) - (count - 1) / 2) * pitch / PITCH
        )
    return ndi.map_coordinates(src, np.meshgrid(*coords, indexing="ij"), order=1)


def signals(data, pitch):
    # Strictly per-face derivatives. No filtering along z.
    src = data.astype(np.float32, copy=False)
    sigma = (0, PITCH / pitch, PITCH / pitch)
    gradient = (
        np.hypot(
            ndi.gaussian_filter(src, sigma, order=(0, 1, 0)),
            ndi.gaussian_filter(src, sigma, order=(0, 0, 1)),
        )
        / pitch
    )
    return {"dark": -src, "edge": gradient}


def calibrate(data):
    """Common cutoff from the one native XY image observed at both spacings."""
    return {
        key: float(np.quantile(a, 0.9))
        for key, a in signals(data[MIDDLE : MIDDLE + 1], PITCH).items()
    }


def predict(mask, dz, pitch, targets, side):
    """Predictions at native pixels and virtual windows, without reference data."""
    spacing = (dz, pitch, pitch)
    xy = (np.arange(16, side - 16) - (side - 1) / 2) * PITCH / pitch + (
        mask.shape[1] - 1
    ) / 2
    z = 3 + (np.array(targets) - MIDDLE) * PITCH / dz
    pos = np.meshgrid(z, xy, xy, indexing="ij")
    fields = {
        "linear_mask": 0.5 - mask.astype(np.float32),
        "signed_distance": reconstruct(mask, spacing),
    }
    planes = {
        key: ndi.map_coordinates(field, pos, order=1, cval=np.nan)
        for key, field in fields.items()
    }
    pos = (np.floor(pos[0] + 0.5), pos[1], pos[2])
    planes["nearest_z"] = ndi.map_coordinates(
        fields["linear_mask"], pos, order=1, cval=np.nan
    )
    cuts = {key: projections(field, spacing, 3) for key, field in fields.items()}
    return planes, cuts


def projections(field, spacing, z_index):
    # Fixed physical locations within the nine tiles, irrespective of pitch.
    mid = (field.shape[1] - 1) * spacing[1] / 2
    cuts = {}
    for slab in SLABS:
        for angle in ANGLES:
            windows = []
            for j, i in np.ndindex(3, 3):
                center = (
                    z_index * spacing[0] + 24,
                    mid + (j - 1) * 1024,
                    mid + (i - 1) * 1024,
                )
                image, _ = section(field, spacing, center, angle, PITCH, slab, (64, 64))
                windows.append(image)
            cuts[(slab, angle)] = np.stack(windows)
    return cuts


def score(truth, prediction):
    valid = np.isfinite(truth) & np.isfinite(prediction)
    a, b = truth[valid], prediction[valid]
    ab, bb = a >= 0.5, b >= 0.5
    positives = int(ab.sum() + bb.sum())
    return {
        "pixels": int(valid.sum()),
        "coverage": float(valid.mean()),
        "mae": float(np.mean(np.abs(a - b))) if valid.any() else None,
        "dice": 2 * int((ab & bb).sum()) / positives if positives else None,
        "reference_positive": int(ab.sum()),
        "predicted_positive": int(bb.sum()),
    }


def run(volume):
    if volume.shape != (64, 384, 384):
        raise ValueError("Expected a 3x3 grid of adjoining tiles")
    targets = sorted(set.intersection(*(heldout(dz) for dz in SPACINGS)))
    cutoffs = calibrate(volume)
    sparse = {
        (dz, p): signals(sample(volume, dz, p), p) for dz in SPACINGS for p in (7, 8)
    }
    report = {
        "source": {
            "doi": "https://doi.org/10.25378/janelia.32029575.v1",
            "credit": "CellMap Project Team, Aubrey Weigel and Wei-Ping Li",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "metadata": BASE + "zarr.json",
            "shard": BASE + SHARD,
            "etag": ETAG,
            "origin_zyx": [3840, 3456, 7424],
            "shape_zyx": volume.shape,
            "pitch_nm": PITCH,
            "tiles_zyx": CORNERS,
            "tile_shape_zyx": SHAPE,
            "tile_sha256_le_uint16": BLOCK_SHA256,
        },
        "protocol": {
            "middle_z": MIDDLE,
            "observed_z": {dz: faces(dz).tolist() for dz in SPACINGS},
            "angle_deg": ANGLES,
            "slab_nm": SLABS,
            "section_offset_nm": 24,
            "step_nm": 2,
            "crop_xy_px": 16,
            "common_heldout_z": targets,
            "thresholds": cutoffs,
        },
        "cases": [],
    }
    for key, cutoff in cutoffs.items():
        # Freeze all predictions for this proxy before forming the reference.
        predictions = {
            (dz, p): predict(s[key] >= cutoff, dz, p, targets, volume.shape[1])
            for (dz, p), s in sparse.items()
        }
        ref = signals(volume, PITCH)[key] >= cutoff
        observed = ref[targets, 16:-16, 16:-16].astype(float)
        native = (PITCH,) * 3
        reference = projections(reconstruct(ref, native), native, MIDDLE)
        for (dz, p), (planes, cuts) in predictions.items():
            plane_scores = {
                name: score(observed, np.where(np.isfinite(v), v <= 0, np.nan))
                for name, v in planes.items()
            }
            section_scores = [
                dict(
                    slab_nm=slab,
                    angle_deg=angle,
                    **{
                        name: score(truth, c[(slab, angle)]) for name, c in cuts.items()
                    },
                )
                for (slab, angle), truth in reference.items()
            ]
            report["cases"].append(
                {
                    "proxy": key,
                    "dz_nm": dz,
                    "xy_nm": p,
                    "heldout": plane_scores,
                    "sections": section_scores,
                }
            )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download", action="store_true", help="Fetch the pinned source crop"
    )
    args = parser.parse_args()
    if args.download:
        download()
    report = run(load_volume())
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    print(REPORT)


if __name__ == "__main__":
    main()
