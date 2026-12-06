# /// script
# dependencies = ["cadquery==2.7.0"]
# ///
"""Two interchangeable cradle feet for the existing Mi 9T chassis."""
from pathlib import Path

import cadquery as cq

import mi9t_box as m

TILT, FIT, WIDTH, SEAT = 10, 0.35, 18, 15
REAR = -m.Z_OUT
FRONT = -m.Z_TOP


def tilt(shape):
    return shape.rotate((0, 0, 0), (1, 0, 0), -TILT).translate((0, 0, SEAT))


def foot():
    x = WIDTH / 2
    # ponytail: gravity seating, no moving hinge or fastener. The deeper pocket
    # catches the rack ear in landscape while the rear ledge supports the case.
    profile = [(FRONT - 11, 0), (REAR + 30, 0), (REAR + 30, 5), (REAR + 7, 12),
               (REAR + 7, 28), (FRONT - 5, 28), (FRONT - 11, 5)]
    stock = cq.Workplane('YZ', origin=(-x, 0, 0)).polyline(profile).close().extrude(WIDTH)
    pocket = m.box(-x-1, x+1, FRONT-FIT, REAR+FIT, 0, 35)
    ear = m.box(-x-1, x+1, FRONT-FIT, -m.Z_FR+FIT, -m.EAR-FIT, 35)
    return stock.cut(tilt(pocket.union(ear)))


def seat(shape, landscape, center):
    if landscape:
        shape = shape.rotate((0, 0, 0), (0, 0, 1), 90).translate((center, -m.X0, 0))
    else:
        shape = shape.translate((-center, -m.Y0, 0))
    return tilt(shape.rotate((0, 0, 0), (1, 0, 0), 90))


def main():
    f = foot()
    assert len(f.solids().vals()) == 1 and f.val().isValid()
    parts = m.build('guard')
    for name, horizontal, centers in [('portrait', False, (12, 62)), ('landscape', True, (8, 138))]:
        for center in centers:
            for key in ('than', 'bezel', 'tay_trai', 'tay_phai'):
                assert m.overlap(f, seat(parts[key], horizontal, center)) < 0.01, (name, center, key)
            assert m.overlap(f, seat(parts['than'], horizontal, center).translate((0, 0, -0.15))) > 0.01, (name, center, 'no seat contact')
        print(f'{name}: fits, chassis reaches both seats')
    cq.exporters.export(f, str(Path(__file__).with_name('Mini_Foot_x2.stl')), tolerance=0.03)
    bb = f.val().BoundingBox()
    print(f'{bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} mm, {2 * f.val().Volume() / 1000 * 1.27:.1f} g solid PETG for both')


if __name__ == '__main__':
    main()
