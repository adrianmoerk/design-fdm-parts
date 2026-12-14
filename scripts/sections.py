"""Optional uniform mid-plane sampler. Not a toolpath simulation."""

import math
from collections import defaultdict
from itertools import combinations

from mesh import require

try:
    from shapely import (
        MultiLineString,
        build_area,
        get_parts,
        polygonize_full,
        union_all,
    )
    from shapely.errors import GEOSException
except ImportError as exc:
    raise ImportError(
        "Optional sections require Shapely 2.x. Omit --layer, --line, --gap for base analysis."
    ) from exc


def contour(active, z):
    segments = []
    for a, b, c in active:
        xy = []
        for p, q in ((a, b), (b, c), (c, a)):
            if (p[2] > z) == (q[2] > z):
                continue
            if p[2] > q[2]:
                p, q = q, p
            t = (z - p[2]) / (q[2] - p[2])
            xy.append(tuple(round(p[i] + t * (q[i] - p[i]), 7) for i in (0, 1)))
        if len(xy) == 2 and xy[0] != xy[1]:
            segments.append(xy)
    if not segments:
        return None
    lines = MultiLineString(segments)
    _, cuts, dangles, bad = polygonize_full(get_parts(lines))
    if any(not x.is_empty for x in (cuts, dangles, bad)):
        raise ValueError(f"open or ambiguous contours near Z={z:.6f}")
    shape = build_area(lines)
    require(shape.is_valid and not shape.is_empty, "invalid contour")
    return shape


def scan(parts, h, width, gap):
    """Report first occurrences plus counts. Positive overlap across Z is a necessary proxy only."""
    low = min(p[2] for _, ts in parts for t in ts for p in t)
    high = max(p[2] for _, ts in parts for t in ts for p in t)
    require(
        len(parts) <= 32 and low >= -1e-5 and 0 < high <= 5000 * h,
        "check plate origin, mesh count or sample count",
    )
    starts, ends = defaultdict(list), defaultdict(list)
    work = 0
    for label, ts in parts:
        for i, t in enumerate(ts):
            levels = [p[2] for p in t]
            first = max(0, math.ceil(min(levels) / h - 0.5 - 1e-5))
            stop = math.ceil(max(levels) / h - 0.5 - 1e-5)
            if first < stop:
                starts[first].append((label, i, t))
                ends[stop].append((label, i))
                work += stop - first
    require(work <= 3000000, "too many section intersections. Increase sampling step.")
    active = defaultdict(dict)
    seen = set()
    counts = defaultdict(int)
    examples = defaultdict(list)

    def mark(kind, part, shape, **detail):
        counts[kind] += 1
        if len(examples[kind]) < 5:
            p = shape.representative_point()
            examples[kind].append(
                dict(
                    mesh=part,
                    z_mm=round(z, 6),
                    xy_mm=[round(p.x, 4), round(p.y, 4)],
                    **detail,
                )
            )

    previous = None
    n = math.ceil(high / h - 1e-8)
    try:
        for k in range(n):
            z = (k + 0.5 + 1e-5) * h
            for key, i in ends[k]:
                del active[key][i]
            for key, i, t in starts[k]:
                active[key][i] = t
            current = {}
            for key, tris in active.items():
                shape = contour(tris.values(), z)
                if shape is None:
                    continue
                seen.add(key)
                current[key] = shape
                for poly in get_parts(shape):
                    if k and (
                        previous is None or poly.intersection(previous).area <= 1e-9
                    ):
                        mark(
                            "no_previous_area", key, poly, area_mm2=round(poly.area, 6)
                        )
                    r = width * 0.4999
                    core = poly.buffer(-r, join_style="mitre")
                    lost = (
                        poly
                        if core.is_empty
                        else poly.difference(core.buffer(r + 1e-6, join_style="mitre"))
                    )
                    if lost.area > max(1e-6, width * width * 0.05):
                        mark(
                            "narrow_xy_candidate",
                            key,
                            max(get_parts(lost), key=lambda x: x.area),
                            lost_mm2=round(lost.area, 6),
                        )
            for (p, a), (q, b) in combinations(current.items(), 2):
                distance = a.distance(b)
                if distance == 0 and a.intersection(b).area > 1e-8:
                    mark("xy_overlap", [p, q], a.intersection(b))
                elif gap and distance + 1e-6 < gap:
                    from shapely import shortest_line

                    mark(
                        "below_xy_gap",
                        [p, q],
                        shortest_line(a, b),
                        gap_mm=round(distance, 6),
                    )
            previous = union_all(list(current.values())) if current else None
    except GEOSException as exc:
        raise ValueError(f"geometry error at Z={z}: {exc}") from exc
    return dict(
        step_mm=h,
        minimum_width_mm=width,
        requested_gap_mm=gap,
        planes=n,
        unsampled_meshes=[k for k, _ in parts if k not in seen],
        counts=dict(counts),
        examples=dict(examples),
        limits="Sampled XY only. Assumes plate Z=0, ideal solids and uniform layers. Thin details may be missed. Separate mesh overlap may be intentional. Check first paths, partial overhangs, narrow tips and assembly in CAD/slicer.",
    )
