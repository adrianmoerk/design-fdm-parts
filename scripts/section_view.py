"""Generate a self-contained two-plane SVG for manual plate-coordinate inspection."""

from pathlib import Path

from mesh import require
from sections import contour
from shapely import union_all
from shapely.errors import GEOSException


def draw(parts, z, h, path):
    require(
        Path(path).suffix.lower() == ".svg" and 0 <= z <= 100000,
        "give a new .svg and a nonnegative plane",
    )

    def at(level):
        planes = []
        for _, ts in parts:
            shape = contour(ts, level + h * 1e-5)
            if shape is not None:
                planes.append(shape)
        return union_all(planes)

    try:
        now = at(z)
        require(not now.is_empty, "selected plane is empty")
        prev = at(z - h)
        overlap = now.intersection(prev)
        gain = now.difference(prev)
        lost = prev.difference(now)
    except GEOSException as e:
        raise ValueError(f"Cannot construct map: {e}") from e
    bounds = union_all([now, prev]).bounds
    x0, y0, x1, y1 = bounds
    scale = min(870 / (x1 - x0), 380 / (y1 - y0))

    def project(p):
        return 500 + (p[0] - (x0 + x1) / 2) * scale, 324 - (
            p[1] - (y0 + y1) / 2
        ) * scale

    def polygons(geom):
        if geom.is_empty:
            return
        if geom.geom_type == "Polygon":
            yield geom
        elif hasattr(geom, "geoms"):
            for item in geom.geoms:
                yield from polygons(item)

    def outline(poly):
        return " ".join(
            "M" + " L".join("%.4f,%.4f" % project(p) for p in ring.coords) + " Z"
            for ring in [poly.exterior, *poly.interiors]
        )

    colors = ["#cbd5e1", "#117466", "#ce481b"]
    labels = ["Nur vorige Ebene", "Überdeckung", "Neue Fläche"]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="630" viewBox="0 0 1000 630" font-family="DejaVu Sans,sans-serif" fill="#132f40">',
        '<rect width="1000" height="630" fill="#f7fafb"/>',
        f'<text x="40" y="46" font-size="26" font-weight="bold">XY-Schnitt bei Z {z:g} mm</text>',
        f'<text x="40" y="77" font-size="16">Vergleich mit Z {z - h:g} mm · Blick von oben · X nach rechts, Y nach oben</text>',
        '<rect x="38" y="101" width="924" height="438" rx="8" fill="white" stroke="#d6e0e7"/>',
    ]
    for i, area in enumerate((lost, overlap, gain)):
        color = colors[i]
        for poly in polygons(area):
            svg.append(
                f'<path fill-rule="evenodd" fill="{color}" d="{outline(poly)}"/>'
            )
        x = 40 + 315 * i
        svg.append(
            f'<rect x="{x}" y="561" width="16" height="16" rx="2" fill="{color}"/><text x="{x + 25}" y="575" font-size="15">{labels[i]} · {area.area:.2f} mm²</text>'
        )
    svg.append(
        f'<text x="40" y="610" font-size="14">X {x0:.2f} … {x1:.2f} mm   ·   Y {y0:.2f} … {y1:.2f} mm   ·   Neue Bereiche können auch Brücken oder reguläre Flanken sein.</text></svg>'
    )
    with open(path, "x", encoding="utf8") as f:
        f.write("\n".join(svg))
    return dict(
        svg=str(path),
        z_mm=z,
        reference_z_mm=round(z - h, 6),
        added_mm2=round(gain.area, 6),
        overlap_mm2=round(overlap.area, 6),
    )
