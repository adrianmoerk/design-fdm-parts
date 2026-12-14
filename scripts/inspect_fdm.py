"""Geometry screening for FFF. All output is evidence, never certification."""

import argparse
import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from mesh import read, require


def sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def bounds(tris):
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    for tri in tris:
        for p in tri:
            for i, c in enumerate(p):
                if c < lo[i]:
                    lo[i] = c
                if c > hi[i]:
                    hi[i] = c
    return lo, hi


def topology(tris):
    # Weld exact positions. Track incidence and orientation separately.
    ids = {}
    edges = {}
    signed = 0
    degenerate = 0
    root = list(range(len(tris)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for i, (a, b, c) in enumerate(tris):
        n = cross(sub(b, a), sub(c, a))
        if math.hypot(*n) < 1e-12:
            degenerate += 1
        signed += sum(p * q for p, q in zip(sub(a, tris[0][0]), n)) / 6
        u, v, w = [ids.setdefault(pt, len(ids)) for pt in (a, b, c)]
        for x, y in ((u, v), (v, w), (w, u)):
            key = (x, y) if x < y else (y, x)
            count, balance, j = edges.get(key, (0, 0, i))
            edges[key] = count + 1, balance + (1 if x < y else -1), j
            if count:
                root[find(i)] = find(j)
    del ids
    problems = dict(
        boundary_edges=sum(v[0] == 1 for v in edges.values()),
        nonmanifold_edges=sum(v[0] > 2 for v in edges.values()),
        winding_conflicts=sum(v[0] == 2 and v[1] != 0 for v in edges.values()),
        degenerate_faces=degenerate,
    )
    shells = len({find(i) for i in range(len(tris))})
    ok = not any(problems.values()) and signed > 0
    return dict(
        **problems,
        edge_connected_shells=shells,
        signed_volume_mm3=round(signed, 6),
        single_shell_edge_checks_ok=ok and shells == 1,
    )


def pose(tris, lo, hi, axis, sign, angle):
    # Normal component = -cos(alpha) for a downward face, alpha from the bed.
    base = lo[axis] if sign > 0 else hi[axis]
    cutoff = math.cos(math.radians(max(0, angle - 0.05)))
    upper = math.cos(math.radians(min(90, angle + 0.05)))
    foot = risk = borderline = 0.0
    largest = []
    for t in tris:
        a, b, c = t
        n = cross(sub(b, a), sub(c, a))
        down = -sign * n[axis]
        if down <= 0:
            continue
        area = down / 2
        if all(abs(p[axis] - base) < 1e-5 for p in t):
            foot += area
            continue
        cos = min(1.0, down / math.hypot(*n))
        if cos > cutoff + 1e-7:
            risk += area
            if axis == 2 and sign == 1 and (len(largest) < 3 or area > largest[-1][0]):
                largest.append(
                    (
                        area,
                        [round((a[i] + b[i] + c[i]) / 3, 4) for i in range(3)],
                        round(math.degrees(math.acos(cos)), 3),
                    )
                )
                largest.sort(reverse=True)
                largest = largest[:3]
        elif cos >= upper - 1e-7:
            borderline += area
    out = dict(
        up=("+" if sign == 1 else "-") + "XYZ"[axis],
        height_mm=round(hi[axis] - lo[axis], 5),
        flat_contact_mm2=round(foot, 5),
        below_limit_projected_mm2=round(risk, 5),
        at_limit_projected_mm2=round(borderline, 5),
    )
    if largest:
        out["sample_facets"] = [
            dict(projected_mm2=round(v, 5), centroid_mm=p, angle_deg=d)
            for v, p, d in largest
        ]
    return out


def inspect(label, tris, angle, compare):
    lo, hi = bounds(tris)
    checks = topology(tris)
    result = dict(
        id=label,
        triangles=len(tris),
        bounds_mm=[[round(d, 6) for d in v] for v in (lo, hi)],
        size_mm=[round(d, 6) for d in sub(hi, lo)],
        topology=checks,
    )
    if checks["single_shell_edge_checks_ok"]:
        axes = [(2, 1)]
        if compare:
            axes += [(2, -1), (0, 1), (0, -1), (1, 1), (1, -1)]
        result["poses_seated"] = [pose(tris, lo, hi, i, s, angle) for i, s in axes]
    else:
        result["note"] = (
            "Check shells, winding and mesh defects before orientation comparison."
        )
    return result


def report(
    path, angle=45, compare=False, layer=None, line=None, gap=None, svg=None, z=None
):
    require(0 < angle < 90, "angle in (0,90) degrees from horizontal")
    if layer is not None:
        require(
            0.01 <= layer <= 2 and line is not None and 0.01 <= line <= 5,
            "give layer and line in mm",
        )
        require(gap is None or 0 <= gap <= 100, "invalid gap")
    else:
        require(line is None and gap is None, "--line and --gap require --layer")
    parts, notes, records = read(path)
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    result = dict(
        file=Path(path).name,
        sha256=digest,
        angle_from_bed_deg=angle,
        parts=[inspect(k, t, angle, compare) for k, t in parts],
        saved_slicer_comments=records,
        notes=notes,
    )
    if parts:
        notes.append(
            "Each pose rests its own mesh on a plane. Sum of projected facets includes bridges. No self-intersection, bed fit, load or support verdict."
        )
    if records:
        notes.append(
            "Historical comments only. No re-slice. Z markers can include support layers. Missing markers do not exclude support."
        )
    if layer is not None:
        from sections import scan

        require(parts, "no mesh for sections")
        result["sections"] = scan(parts, layer, line, gap)
        if svg:
            from section_view import draw

            result["map"] = draw(parts, z, layer, svg)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument(
        "--angle", type=float, default=45, help="degrees from horizontal"
    )
    parser.add_argument(
        "--compare", action="store_true", help="compare 6 axial poses per mesh"
    )
    parser.add_argument(
        "--layer",
        type=float,
        help="optional horizontal cross-sections every H mm, needs Shapely 2.x",
    )
    parser.add_argument(
        "--line", type=float, help="requested minimum XY feature width mm"
    )
    parser.add_argument(
        "--gap", type=float, help="requested XY distance between mesh instances mm"
    )
    parser.add_argument(
        "--log",
        type=Path,
        help="review slicer log and adjacent result.json from the same run",
    )
    parser.add_argument(
        "--svg", type=Path, help="create a new two-plane SVG with --layer, --line, --z"
    )
    parser.add_argument("--z", type=float, help="XY plane in mm for --svg")
    a = parser.parse_args()
    if (a.svg is None) != (a.z is None) or (a.svg and a.layer is None):
        parser.error("use --svg and --z together with --layer and --line")
    try:
        out = report(a.file, a.angle, a.compare, a.layer, a.line, a.gap, a.svg, a.z)
        if a.log:
            from slice_log import review

            out["slicer_log"] = review(a.log)
        print(json.dumps(out, indent=2, allow_nan=False))
    except (
        ValueError,
        TypeError,
        ArithmeticError,
        KeyError,
        OSError,
        ET.ParseError,
        zipfile.BadZipFile,
        RuntimeError,
        ImportError,
        EOFError,
    ) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
