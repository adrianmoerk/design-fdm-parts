"""Worst-case linear fit budget in mm and an optional XY slide-fit test plate."""

import argparse
import json
import xml.etree.ElementTree as ET
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from mesh import require


def number(v):
    x = D(str(v))
    require(x.is_finite() and abs(x) <= 100000, "invalid mm value")
    return x


def budget(slot, tab, slot_tol, tab_tol, target_min, target_max):
    a, b, u, v, m, n = map(
        number, (slot, tab, slot_tol, tab_tol, target_min, target_max)
    )
    require(
        u >= 0 and v >= 0 and a > u and b > v and n >= m,
        "check sizes, tolerances and target order",
    )
    low = a - b - u - v
    high = a - b + u + v
    xmin = b + m + u + v
    xmax = b + n - u - v
    return dict(
        total_gap_mm=[str(low), str(high)],
        nominal_centered_each_side_mm=str((a - b) / 2),
        interference_possible=low < 0,
        within_requested_total_gap=low >= m and high <= n,
        permitted_nominal_slot_mm=[str(xmin), str(xmax)]
        if xmin <= xmax and xmin > u
        else None,
        remaining_budget_mm=str(n - m - 2 * (u + v)),
        scope="One dimension, independent symmetric worst cases. Check form, position, tilt, wear and temperature separately.",
    )


def comb(width, gaps, wall, length):
    # Orthogonal grid, consistent CCW top faces. Avoid internal faces and T-junctions.
    xs = [0, wall]
    for g in gaps:
        xs.extend([xs[-1] + width + 2 * g, xs[-1] + width + 2 * g + wall])
    ys = [0, wall, wall + length]
    cells = {(i, j) for i in range(len(xs) - 1) for j in (0, 1) if j == 0 or i % 2 == 0}
    return xs, ys, cells


def solid(resources, build, idx, name, grid, h, offset):
    xs, ys, cells = grid
    obj = ET.SubElement(resources, "object", id=str(idx), type="model", name=name)
    mesh = ET.SubElement(obj, "mesh")
    vertices = ET.SubElement(mesh, "vertices")
    triangles = ET.SubElement(mesh, "triangles")
    ids = {}

    def point(i, j, z):
        key = (i, j, z)
        if key not in ids:
            ids[key] = str(len(ids))
            ET.SubElement(
                vertices,
                "vertex",
                x=f"{xs[i] + offset:.6f}",
                y=f"{ys[j]:.6f}",
                z=f"{z:.6f}",
            )
        return ids[key]

    def quad(a, b, c, d):
        for v in [(a, b, c), (a, c, d)]:
            ET.SubElement(triangles, "triangle", v1=v[0], v2=v[1], v3=v[2])

    for i, j in sorted(cells):
        corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        bot = [point(x, y, 0) for x, y in corners]
        top = [point(x, y, h) for x, y in corners]
        quad(*top)
        quad(*reversed(bot))
        for k, neighbor in enumerate(((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j))):
            if neighbor not in cells:
                next_corner = (k + 1) % 4
                quad(bot[k], bot[next_corner], top[next_corner], top[k])
    ET.SubElement(build, "item", objectid=str(idx))


def coupon(path, width, gaps, wall, length, h):
    width, wall, length, h = map(float, map(number, [width, wall, length, h]))
    gaps = [float(number(g)) for g in gaps]
    require(
        1 <= len(gaps) <= 12
        and gaps == sorted(set(gaps))
        and min(gaps) >= 0
        and max(gaps) <= 5,
        "give 1-12 increasing clearances per side, 0 to 5 mm",
    )
    require(
        min(width, wall, length, h) >= 1 and Path(path).suffix.lower() == ".3mf",
        "dimensions >= 1 mm and .3mf output required",
    )
    root = ET.Element(
        "model",
        xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        unit="millimeter",
    )
    resources = ET.SubElement(root, "resources")
    build = ET.SubElement(root, "build")
    grid = comb(width, gaps, wall, length)
    span = grid[0][-1]
    solid(
        resources,
        build,
        1,
        "Comb +X gaps per side mm " + ",".join(map(str, gaps)),
        grid,
        h,
        0,
    )
    solid(
        resources,
        build,
        2,
        "Gauge tab",
        ([0, width], [0, length + 8], {(0, 0)}),
        h,
        span + 6,
    )
    with ZipFile(path, "x", ZIP_DEFLATED) as z:
        z.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        z.writestr(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
        z.writestr(
            "3D/3dmodel.model",
            ET.tostring(root, encoding="utf-8", xml_declaration=True),
        )
    return dict(
        file=str(path),
        xy_span_mm=[round(span + 6 + width, 6), max(wall + length, length + 8)],
        tab_mm=width,
        each_side_mm=gaps,
        slot_widths_mm=[round(width + 2 * g, 6) for g in gaps],
        use="Top view, slots open towards +Y. Left to right, narrow to wide. Test with both bottom faces on same plane. Geometry only, arrange and check bed before slicing.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    b = sub.add_parser("budget", help="all gaps are TOTAL mm")
    for key in ("slot", "tab", "slot-tol", "tab-tol", "target-min", "target-max"):
        b.add_argument("--" + key, required=True)
    c = sub.add_parser("coupon", help="create a new geometry-only 3MF")
    c.add_argument("path")
    c.add_argument("--width", default="10")
    c.add_argument(
        "--each-side", dest="gaps", nargs="+", default=[".1", ".2", ".3", ".4"]
    )
    c.add_argument("--wall", default="2")
    c.add_argument("--length", default="12")
    c.add_argument("--height", dest="h", default="4")
    args = vars(parser.parse_args())
    fn = budget if args.pop("operation") == "budget" else coupon
    try:
        print(json.dumps(fn(**args), indent=2))
    except (ValueError, ArithmeticError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
