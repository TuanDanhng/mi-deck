# /// script
# dependencies = ["trimesh", "shapely", "networkx", "numpy", "scipy", "rtree"]
# ///
"""Kiểm tra STL trước khi in: kín, nằm trên bàn, đảo lơ lửng, nhô ngang, nét mỏng.
Chạy:  uv run check_print.py"""
from pathlib import Path

import numpy as np
import trimesh
from shapely.ops import unary_union

LAYER, NOZZLE = 0.2, 0.4


def polys(g):
    return [] if g.is_empty else list(getattr(g, "geoms", [g]))


for f in sorted(Path(__file__).parent.glob("*.stl")):
    m = trimesh.load_mesh(f)
    lo, hi = m.bounds
    print(f"\n== {f.name}: kín={m.is_watertight} pháp tuyến đều={m.is_winding_consistent} "
          f"thể tích={m.volume / 1000:.1f}cm3 khối={len(m.split(only_watertight=False))} "
          f"đáy z={lo[2]:.3f} cỡ={np.round(hi - lo, 1)}")
    zs = np.arange(LAYER / 2, hi[2], LAYER)
    prev, islands, spans, thin = None, [], [], []
    for z, s in zip(zs, m.section_multiplane((0, 0, 0), (0, 0, 1), zs)):
        if s is None:
            continue
        cur = unary_union(s.polygons_full)
        if prev is not None:
            for p in polys(cur):
                if p.area > 0.05 and not p.intersects(prev.buffer(0.05)):
                    islands.append((round(float(z), 1), round(p.area, 2), np.round(p.centroid.coords[0], 1).tolist()))
            # phần nhô quá nửa đường in so với lớp dưới
            for p in polys(cur.difference(prev.buffer(NOZZLE / 2 + 0.02))):
                if p.area > 3:
                    x0, y0, x1, y1 = p.bounds
                    spans.append((round(p.area), round(float(z), 1), round(x1 - x0, 1), round(y1 - y0, 1)))
        # nét hẹp hơn một đường in (slicer có thể bỏ)
        r = NOZZLE / 2 - 0.01
        lost = cur.difference(cur.buffer(-r).buffer(r + 0.02))
        a = sum(p.area for p in polys(lost) if p.area > 1.0)
        if a:
            thin.append((round(a, 1), round(float(z), 1)))
        prev = cur
    print("  đảo lơ lửng:", len(islands), islands[:8])
    print("  nhô/bắc cầu lớn nhất (mm2, z, dx, dy):", sorted(spans, reverse=True)[:6])
    print(f"  lớp có nét < {NOZZLE}: {len(thin)}", sorted(thin, reverse=True)[:5])
