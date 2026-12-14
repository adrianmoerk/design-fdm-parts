"""Read-only, bounded STL and core 3MF mesh reader. No archive extraction."""

import math
import posixpath
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile

IDENTITY = (1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
UNITS = dict(
    micron=0.001, millimeter=1, centimeter=10, inch=25.4, foot=304.8, meter=1000
)
MAX_FACES = 400000
MAX_BYTES = 100_000_000


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def coords(seq, n=3):
    v = tuple(map(float, seq))
    require(
        len(v) == n and all(math.isfinite(x) and abs(x) <= 1e9 for x in v),
        "bad coordinates",
    )
    return v


def stl(path):
    require(path.stat().st_size <= MAX_BYTES, "STL too large")
    data = path.read_bytes()
    if len(data) >= 84 and 84 + 50 * struct.unpack_from("<I", data, 80)[0] == len(data):
        require(84 < len(data) <= 84 + 50 * MAX_FACES, "empty or large binary STL")
        for rec in struct.iter_unpack("<12fH", memoryview(data)[84:]):
            yield tuple(coords(rec[i : i + 3]) for i in (3, 6, 9))
        return
    acc, opened, count, solids = [], False, 0, 0
    for line in data.decode("utf-8-sig").splitlines():
        p = line.lower().split()
        if not p:
            continue
        if p[0] == "solid":
            require(not solids, "nested solids")
            solids = 1
        elif p[0] == "endsolid":
            require(solids and not opened, "bad endsolid")
            solids = 0
        elif p[0] == "facet":
            require(solids and not opened, "bad STL facet")
            opened = True
        elif p[0] == "vertex":
            require(opened and len(acc) < 3, "bad STL vertex")
            acc.append(coords(p[1:]))
        elif p[0] == "endfacet":
            require(opened and len(acc) == 3, "incomplete STL facet")
            count += 1
            require(count <= MAX_FACES, "too many facets")
            yield tuple(acc)
            acc, opened = [], False
        else:
            require(opened and p in (["outer", "loop"], ["endloop"]), "invalid STL")
    require(count and not opened and not solids, "empty or truncated STL")


def xml(z, name):
    require(z.getinfo(name).file_size <= MAX_BYTES, "model XML exceeds review limit")
    raw = z.read(name)
    require(
        b"\x00" not in raw and not re.search(rb"<!\s*(DOCTYPE|ENTITY)", raw, re.I),
        "unsupported XML",
    )
    return ET.fromstring(raw)


def transform(p, m):
    x, y, z = p
    return coords(x * m[i] + y * m[i + 3] + z * m[i + 6] + m[i + 9] for i in range(3))


def det(m):
    a, b, c, d, e, f, g, h, i = m[:9]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def package(z, notes):
    require(
        len(z.infolist()) <= 4096
        and sum(e.file_size for e in z.infolist()) <= 256_000_000,
        "archive exceeds review limit",
    )
    require(len(set(z.namelist())) == len(z.namelist()), "duplicate ZIP paths")
    if not any(n.lower().endswith(".model") for n in z.namelist()) and any(
        re.fullmatch(r"Metadata/plate_\d+\.gcode", n) for n in z.namelist()
    ):
        notes.append("G-code only package. No geometry checks possible.")
        return []
    main = "3D/3dmodel.model"
    if "_rels/.rels" in z.namelist():
        roots = [
            r.attrib["Target"]
            for r in xml(z, "_rels/.rels")
            if r.get("Type", "").endswith("/3dmodel")
        ]
        require(len(roots) == 1, "ambiguous or missing root model")
        main = unquote(roots[0]).lstrip("/")
    else:
        notes.append("Missing package relationships. Assumed conventional model path.")
    cache = {}

    def load(name):
        if name not in cache:
            require(len(cache) < 128, "too many model files")
            root = xml(z, name)
            scale = UNITS[root.get("unit", "millimeter")]
            obj = root.findall("./{*}resources/{*}object")
            ids = {x.attrib["id"]: x for x in obj}
            require(len(ids) == len(obj), "duplicate object IDs")
            cache[name] = root, scale, ids
        return cache[name]

    root, unit, _ = load(main)
    if "Metadata/model_settings.config" in z.namelist():
        settings = xml(z, "Metadata/model_settings.config")
        if len(settings.findall("{*}plate")) > 1:
            notes.append(
                "Multiple plates. Check build coordinates and placements separately."
            )
        if any(
            m.get("key")
            in (
                "enable_support",
                "wall_loops",
                "sparse_infill_density",
                "layer_height",
                "line_width",
            )
            for m in settings.findall("./{*}object//{*}metadata")
        ):
            notes.append(
                "Object overrides present. Global settings may not describe every part."
            )
        for part in settings.iterfind(".//{*}part"):
            if part.get("subtype", "normal_part") != "normal_part":
                notes.append(
                    "Modifier or negative volume present. Raw meshes only. Confirm in slicer."
                )
                break
    if root.get("requiredextensions"):
        notes.append(
            "Check required extensions in target slicer. Only mesh and component placement evaluated."
        )
    result, total, visits = [], 0, 0

    def visit(ref, parent, chain, trace, label):
        nonlocal total, visits
        visits += 1
        require(visits <= 4096 and len(trace) < 32, "component depth or count exceeded")
        path = next(
            (v for k, v in ref.attrib.items() if k.split("}")[-1] == "path"), None
        )
        name = (
            posixpath.normpath(
                posixpath.join(posixpath.dirname(parent), unquote(path))
            ).lstrip("/")
            if path
            else parent
        )
        _, scale, objects = load(name)
        require(scale == unit, "mixed component units unsupported")
        key = (name, ref.attrib["objectid"])
        require(key not in trace, "component cycle")
        obj = objects[key[1]]
        m = (
            coords(ref.attrib["transform"].split(), 12)
            if "transform" in ref.attrib
            else IDENTITY
        )
        require(det(m) != 0, "singular transform")
        chain = (m,) + chain
        mesh = obj.find("{*}mesh")
        if mesh is None:
            children = obj.findall("./{*}components/{*}component")
            require(children, "unsupported non-mesh object")
            for j, c in enumerate(children, 1):
                visit(c, name, chain, trace + (key,), label + "." + str(j))
            return
        faces = mesh.findall("./{*}triangles/{*}triangle")
        total += len(faces)
        require(
            faces and total <= MAX_FACES and len(result) < 256,
            "empty mesh or size limit exceeded",
        )
        vertices = []
        for v in mesh.findall("./{*}vertices/{*}vertex"):
            p = coords(v.attrib[k] for k in "xyz")
            for mat in chain:
                p = transform(p, mat)
            vertices.append(coords(c * scale for c in p))
        flip = math.prod(det(t) for t in chain) < 0
        tris = []
        for face in faces:
            idx = [int(face.attrib[k]) for k in ("v1", "v2", "v3")]
            require(min(idx) >= 0 and max(idx) < len(vertices), "invalid vertex index")
            if flip:
                idx.reverse()
            tris.append(tuple(vertices[i] for i in idx))
        result.append((label + "#" + key[1], tris))

    for j, item in enumerate(root.findall("./{*}build/{*}item"), 1):
        if item.get("printable", "1").lower() in ("0", "false"):
            notes.append(f"Excluded nonprintable item {j}")
            continue
        visit(item, main, (), (), str(j))
    if (
        not result
        and not root.findall("./{*}build/{*}item")
        and any(re.fullmatch(r"Metadata/plate_\d+\.gcode", n) for n in z.namelist())
    ):
        notes.append("No build items. Only historical comments available.")
        return []
    require(result, "no printable build items")
    return result


def read(path):
    path = Path(path)
    notes, records = [], []
    ext = path.suffix.lower()
    if ext == ".stl":
        notes.append(
            "STL assumed mm. Raw Z retained. Orientation comparison seats each part separately."
        )
        return [("1", list(stl(path)))], notes, records
    if ext == ".3mf":
        with ZipFile(path) as z:
            parts = package(z, notes)
            if "Metadata/slice_info.config" in z.namelist():
                meta = xml(z, "Metadata/slice_info.config")
                for plate in meta.findall("{*}plate"):
                    values = {
                        m.get("key"): m.get("value")
                        for m in plate.findall("{*}metadata")
                    }
                    warnings = [
                        {k: w.get(k, "")[:250] for k in ("msg", "level", "error_code")}
                        for w in plate.findall("{*}warning")
                    ]
                    records.append(
                        dict(
                            source="Metadata/slice_info.config",
                            plate={
                                k: values[k]
                                for k in (
                                    "index",
                                    "support_used",
                                    "outside",
                                    "prediction",
                                    "weight",
                                )
                                if k in values
                            },
                            warnings=warnings,
                        )
                    )
                    if warnings or values.get("outside") == "true":
                        notes.append(
                            "Inspect saved plate warnings or out-of-bounds flag before reuse."
                        )
            for name in z.namelist():
                if re.fullmatch(r"Metadata/plate_\d+\.gcode", name):
                    with z.open(name) as stream:
                        records.append(gcode(stream, name))
        return parts, notes, records
    require(
        ext in (".gcode", ".gco") and path.stat().st_size <= 256_000_000,
        "expected STL, 3MF or text G-code within size limits",
    )
    with path.open("rb") as stream:
        return [], notes, [gcode(stream, path.name)]


def gcode(stream, name):
    """Read only allowlisted comments. Never execute, expand or return arbitrary G-code."""
    out = {"source": name, "profile": {}, "features": {}}
    z = None
    samples = set()
    for raw in stream:
        if not raw.startswith(b";") or len(raw) > 1024:
            continue
        line = raw[1:].decode("utf8", "replace").strip()
        match = re.fullmatch(r"(Z_HEIGHT|Z):\s*([-+\d.]+)", line)
        if match:
            z = coords([match[2]], 1)[0]
            require(len(samples) < 100000, "too many Z markers")
            samples.add(z)
        match = re.fullmatch(
            r"(?:FEATURE|TYPE):\s*(Support[^;]*|Bridge|Internal Bridge|Overhang wall|Floating vertical shell|Gap infill|Brim|Skirt|Raft)",
            line,
            re.I,
        )
        if match:
            key = match[1].lower()
            require(
                len(out["features"]) < 100 or key in out["features"],
                "too many feature labels",
            )
            f = out["features"].setdefault(key, dict(markers=0, first_z_mm=z))
            f["markers"] += 1
        match = re.fullmatch(
            r"(printer_model|printer_settings_id|filament_type|nozzle_diameter|layer_height|initial_layer_print_height|sparse_infill_density|enable_support|wall_loops|print_settings_id|curr_bed_type|textured_plate_temp|textured_plate_temp_initial_layer|filament_softening_temp)\s*=\s*(.{1,150})",
            line,
        )
        if match:
            out["profile"][match[1]] = match[2]
        for k, pat in [
            ("total_time", r"total estimated time:\s*([0-9hmsd ]+)"),
            ("mass_g", r"total filament weight \[g\]\s*:\s*([0-9., ]+)"),
            ("layers", r"total layer number:\s*(\d+)"),
        ]:
            match = re.search(pat, line)
            if match:
                out[k] = match[1].strip()
    out["distinct_z_comments"] = len(samples)
    out["z_steps_mm_sample"] = sorted(
        {round(b - a, 6) for a, b in zip(sorted(samples), sorted(samples)[1:])}
    )[:10]
    return out
