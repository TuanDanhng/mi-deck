# /// script
# dependencies = ["cadquery==2.7.0"]
# ///
"""Vỏ Mi 9T Pro không pin, bản 3: "mini server rack", KHÔNG ỐC VÍT.  Chạy:  uv run mi9t_box.py

Máy đứng thẳng như mặt trước một server: bezel có tai rack + 2 tay nắm, dải lưới gió + tem SRV-01.
Phía sau máy là khoang linh kiện; quạt hút khí qua lưới lưng và thổi vào phía điện thoại.

Mạch theo số đo thật, bấm vào là giữ (không keo, không dây rút; vẫn có khe dây rút dự phòng):
  XL4015 54 x 24: 4 trụ góc có ngàm.   PD G211 28 x 11: máng có gờ ép + chặn cuối, cổng ra hông PHẢI.
Nửa trên lưng để trống (cửa sổ + vòm nóc) cho camera sau; quạt ở nửa dưới-trái.

Toạ độ (mm): X = ngang (nhìn từ màn hình, trái -> phải), Y = dọc (đáy -> đỉnh), Z = sâu, màn hình hướng +Z.
Gốc = góc dưới-trái mặt lưng điện thoại.
"""
import argparse
import math
from pathlib import Path

import cadquery as cq

# ---------------- ĐỘ KHÍT: chỉnh sau khi in Test_Snap ----------------
FIT = 0.15          # khe giữa váy bezel và bậc của thân
SNAP = 0.25         # độ ngoạm gờ bấm (lỏng -> 0.35, chặt -> 0.15)
FAN_CRUSH = 0.25    # gờ ép giữ quạt
PEG_FIT = 0.15      # chân tay nắm
DOCK_FIT = 0.4      # thân trong đế
XL_SNAP = 0.35      # ngàm 4 góc XL4015 (lỏng -> 0.45, cứng quá -> 0.25)
PD_CRUSH = 0.25     # gờ ép giữ PD

# ---------------- ĐIỆN THOẠI ----------------
PH_W, PH_H, PH_D = 74.3, 156.7, 8.8
CLR = 0.3
CAM_X, CAM_W, CAM_D = 14.0, 20.0, 11.0       # camera pop-up -- ĐO LẠI TRÊN MÁY THẬT
BTN_FROM_TOP, BTN_TO_TOP, BTN_D = 48.0, 90.0, 5.0
LIP_SIDE, LIP_TOP, LIP_BOT = 1.5, 1.5, 3.0

# ---------------- VỎ ----------------
WALL = 3.0
REAR_T = 2.4
BEZEL_T = 3.0
SK, SKIRT = 1.2, 6.0          # váy bezel: dày, cao
CABLE_ROOM = 22.0             # khoang dưới máy cho đầu USB-C vuông góc
CHAMBER = 26.0                # sâu khoang linh kiện (quạt 4020 vẫn vừa)
EAR = 9.0                     # tai rack hai bên
R_OUT = 3.0

# ---------------- LINH KIỆN (vùng chứa TỐI ĐA, không phải kích thước đúng) ----------------
FAN, FAN_T_MAX = 40.0, 20.0
FAN_CX, FAN_CY = 23.0, 72.0      # quạt nửa dưới-trái: nửa trên lưng để trống cho camera sau
XL_X0, XL_Y0, XL_HMAX, XL_SO = 5.0, 8.0, 18.0, 3.0
XL_L, XL_W = 54.0, 24.0       # ĐÃ ĐO trên mạch thật (04/12)
EXP_Y0, EXP_Y1 = 68.0, 90.0   # khu mở rộng bên phải quạt, trên PD
WIN_Y0 = 94.0                 # cửa sổ lưng cho camera sau: từ đây lên đỉnh máy
PD_Y0, PD_L, PD_W, PD_HMAX, PD_SO = 50.0, 28.0, 11.0, 13.0, 2.0   # PD G211 ĐÃ ĐO 28x11 (04/12)
PCB_T, CLR_PCB = 1.6, 0.2
PD_USB_Z = 1.6 + 1.6          # tâm cổng USB-C trên mặt PCB (mạch thường 1.6, bù sai số bằng lỗ rộng)

# ---------------- DẪN XUẤT ----------------
X0, X1 = -CLR - WALL, PH_W + CLR + WALL
Y0, Y1 = -CLR - CABLE_ROOM - WALL, PH_H + CLR + WALL
Z_FR = PH_D + CLR                     # mép trước thân
Z_TOP = Z_FR + BEZEL_T
Z_IN = -CHAMBER
Z_OUT = Z_IN - REAR_T
MID_X, MID_Z = PH_W / 2, PH_D / 2
PD_UZ = Z_IN + PD_SO + PD_USB_Z
PD_X1 = PH_W + CLR                    # PD tì thành PHẢI, cổng Type-C ra hông phải
CAM_REAR = (MID_X - 12, MID_X + 12, 100.0)   # vùng cụm camera sau + flash (x0, x1, y thấp nhất) -- ĐO LẠI
PD_UY = PD_Y0 + PD_W / 2
H_SPAN = 60.0                         # khoảng cách 2 chân tay nắm
H_Y = (Y0 + Y1) / 2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r, axis="Z"):
    return box(x0, x1, y0, y1, z0, z1).edges("|" + axis).fillet(r)


def cyl(x, y, d, z0, z1):
    return cq.Workplane().center(x, y).circle(d / 2).extrude(z1 - z0).translate((0, 0, z0))


def outline(z0, z1, inset=0.0):
    return rbox(X0 + inset, X1 - inset, Y0 + inset, Y1 - inset, z0, z1, R_OUT - inset)


def ring(z0, z1, width):
    return outline(z0, z1).cut(outline(z0 - 1, z1 + 1, width))


def ridge(side, pos, zc, length, depth):
    """Gờ hình thang 45° trên mặt trong váy bezel, nhô `depth` vào phía thân."""
    face, d = {"L": (X0 + SK, 1), "R": (X1 - SK, -1), "B": (Y0 + SK, 1), "T": (Y1 - SK, -1)}[side]
    w = depth + 0.2
    pts = [(face + d * n, z) for n, z in
           ((-0.05, zc - w), (depth, zc - 0.2), (depth, zc + 0.2), (-0.05, zc + w))]
    if side in "LR":
        wp = cq.Workplane("XZ", origin=(0, pos + length / 2, 0))
    else:
        wp = cq.Workplane("YZ", origin=(pos - length / 2, 0, 0))
    return wp.polyline(pts).close().extrude(length)


SNAPS = {"L": (-10, 30, 120, 148), "R": (-10, 30, 125, 148), "T": (52, 66), "B": (12, 62)}
SNAP_LEN, SNAP_Z = 10.0, Z_FR - SKIRT / 2


def snaps(part, groove=False):
    for side, positions in SNAPS.items():
        for p in positions:
            if groove:
                part = part.cut(ridge(side, p, SNAP_Z, SNAP_LEN + 1, FIT + SNAP + 0.15))
            else:
                part = part.union(ridge(side, p, SNAP_Z, SNAP_LEN, FIT + SNAP))
    return part


def openings(part):
    """Lỗ xuyên thân + váy bezel: camera pop-up, nút bên phải, cổng PD."""
    part = part.cut(box(CAM_X, CAM_X + CAM_W, PH_H - 1, Y1 + 1, MID_Z - CAM_D / 2, Z_FR + 1))
    ya, yb = PH_H - BTN_TO_TOP, PH_H - BTN_FROM_TOP
    part = part.cut(rbox(PH_W - 0.5, X1 + 1, ya - 1, yb + 1, MID_Z - BTN_D / 2 - 0.5, MID_Z + BTN_D / 2 + 0.5,
                         1.2, "X"))
    # hõm ngón tay quanh khe nút
    part = part.cut(cq.Workplane("XZ", origin=(0, yb + 2, 0)).center(X1 + 6.5, MID_Z).circle(8)
                    .extrude(yb - ya + 4))
    # cổng PD: lỗ rộng cho đầu kim loại, hõm ngoài sâu để vỏ nhựa đầu cáp chạm sát cổng
    part = part.cut(rbox(PD_X1 - 0.01, X1 + 1, PD_UY - 6, PD_UY + 6, PD_UZ - 3.5, PD_UZ + 3.5, 1.5, "X"))
    return part.cut(rbox(X1 - WALL + 0.8, X1 + 1, PD_UY - 9, PD_UY + 9, PD_UZ - 5.5, PD_UZ + 5.5, 2.5, "X"))


def hex_holes(x0, x1, y0, y1, z0, z1, flat, web):
    p = flat + web
    pts = [(x0 + i * p * math.sqrt(3) / 2, y0 + (j + (i % 2) / 2) * p)
           for i in range(int((x1 - x0) / p * 1.2) + 2) for j in range(-1, int((y1 - y0) / p) + 2)]
    hexes = cq.Workplane().pushPoints(pts).polygon(6, flat * 2 / math.sqrt(3)).extrude(z1 - z0)
    keep = box(x0, x1, y0, y1, 0, z1 - z0)
    return hexes.intersect(keep).translate((0, 0, z0)), pts


def crush_rib(x, y, z1):
    return cyl(x, y, 1.6, Z_IN, z1).faces(">Z").chamfer(0.5)


# máng dây: mỗi rãnh ôm khít 1 cặp dây xếp chồng. ĐO đường kính ngoài 1 sợi rồi chỉnh WIRE_D
WIRE_D = 1.4                  # dây quạt / 24-26 AWG ~1.1-1.4; 22 AWG ~1.6-1.8
LANE_W = WIRE_D + 0.2         # lòng rãnh
LANE_H = 2 * WIRE_D + 0.3     # cao tới gờ (2 sợi chồng)
LIP = 0.3                     # gờ mỗi bên: miệng hẹp hơn dây 0.4 mm -> ấn "tách" vào
CLIP_T, CLIP_LEN = 1.2, 6.0
# (x, y, hướng dây, số rãnh): trục ngang 3 rãnh (12V->XL, 12V->quạt, 4V->BMS), trục dọc 1 rãnh (quạt)
CLIPS = [(26.0, 37.1, "x", 3), (40.0, 37.1, "x", 3)]


def lane_centers(n):
    pitch = LANE_W + CLIP_T
    return [(i - (n - 1) / 2) * pitch for i in range(n)]


def wire_clip(x, y, along, n):
    """Kẹp nhiều rãnh mọc từ lưng; gờ 45° ở miệng mỗi rãnh: ấn dây vào là giữ, in không support."""
    cs = lane_centers(n)
    w = n * LANE_W + (n + 1) * CLIP_T
    top = LANE_H + LIP + 0.6
    u = cq.Workplane().box(w, CLIP_LEN, top, centered=(True, True, False))
    for c in cs:
        u = u.cut(cq.Workplane().box(LANE_W - 2 * LIP, CLIP_LEN + 1, top + 1, centered=(True, True, False))
                  .translate((c, 0, 0)))
        u = u.cut(cq.Workplane().box(LANE_W, CLIP_LEN + 1, LANE_H, centered=(True, True, False))
                  .translate((c, 0, -0.01)))
        for d in (-1, 1):            # vát 45° dưới gờ
            wall, tip = c + d * (LANE_W / 2 + 0.01), c + d * (LANE_W / 2 - LIP - 0.01)
            pts = [(wall, LANE_H - 0.01), (tip, LANE_H - 0.01), (tip, LANE_H + LIP)]
            u = u.cut(cq.Workplane("XZ").polyline(pts).close().extrude((CLIP_LEN + 1) / 2, both=True))
    u = u.translate((0, 0, Z_IN - 0.01))
    u = u if along == "y" else u.rotate((0, 0, 0), (0, 0, 1), 90)
    return u.translate((x, y, 0))


def tie_slot(x, y, along_x=True):
    w, h = (4.5, 2.2) if along_x else (2.2, 4.5)
    return box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, Z_OUT - 1, Z_IN + 1)


FAN_GAP = 5.0


def fan_intake(mode="hex"):
    disc = cyl(FAN_CX, FAN_CY, 37, Z_OUT - 1, Z_IN + 0.5)
    if mode == "hex":
        grille, _ = hex_holes(FAN_CX - 19, FAN_CX + 19, FAN_CY - 19, FAN_CY + 19,
                              Z_OUT - 1, Z_IN + 0.5, 4.6, 1.4)
        return grille.intersect(disc)
    if mode in ("turbine", "guard"):
        # ponytail: thêm hai vòng đỡ đồng tâm giữa các nan cong, giữ nguyên gá và khoang hút.
        bands = ((3.4, 7.9), (9.1, 13.6), (14.8, 18.5)) if mode == "guard" else ((4, 18.5),)
        cuts = []
        for i in range(5):
            angle = i * math.tau / 5

            def point(r, t):
                twist = math.radians(32) * (r - 4) / 14.5
                margin = math.asin(0.75 / r)
                a = angle + twist + margin + t * (math.tau / 5 - 2 * margin)
                return FAN_CX + r * math.cos(a), FAN_CY + r * math.sin(a)

            for lo, hi in bands:
                rs = [lo + n * (hi - lo) / 24 for n in range(25)]
                pts = ([point(r, 0) for r in rs] + [point(hi, n / 36) for n in range(1, 36)]
                       + [point(r, 1) for r in reversed(rs)] + [point(lo, n / 36) for n in range(35, 0, -1)])
                cuts.append(cq.Workplane().polyline(pts).close().extrude(Z_IN - Z_OUT + 1.5)
                            .translate((0, 0, Z_OUT - 1)).val())
        if mode == "guard":
            assert len(cuts) == 15 and max(hi - lo for lo, hi in bands) <= 4.5
        return cq.Workplane().add(cuts)
    if mode == "plenum":
        # Khe capsule song song, mỗi đầu bo theo đường bao tròn.
        z0, height = Z_OUT - 1, Z_IN - Z_OUT + 1.5
        slots = [cq.Workplane().center(FAN_CX, FAN_CY + y)
                 .slot2D(2 * (18.5**2 - y**2)**0.5 - 0.3, 4.4).extrude(height)
                 .translate((0, 0, z0)).val() for y in (-15, -10, -5, 0, 5, 10, 15)]
        return disc.intersect(cq.Workplane().add(slots))
    # ponytail: khe thẳng, giữ nguyên đường kính và gá quạt để so A/B.
    slots = [box(FAN_CX - 19, FAN_CX + 19, FAN_CY + y - 2, FAN_CY + y + 2, Z_OUT - 1, Z_IN + 0.5).val()
             for y in (-14, -8.4, -2.8, 2.8, 8.4, 14)]
    return disc.intersect(cq.Workplane().add(slots))


def make_chassis(mode="hex"):
    c = outline(Z_OUT, Z_FR).faces("<Z").chamfer(1.5)
    c = c.cut(box(-CLR, PH_W + CLR, Y0 + WALL, PH_H + CLR, Z_IN, Z_FR + 1))     # khoang
    c = c.cut(ring(Z_FR - SKIRT - 0.1, Z_FR + 1, SK + FIT))                    # bậc cho váy bezel
    c = snaps(c, groove=True)

    # gờ đỡ lưng máy hai bên: dạng côngxon 45° để in không support
    for xa, d in ((-CLR, 1), (PH_W + CLR, -1)):
        pts = [(xa, -7.0), (xa + d * 3.0, -4.0), (xa + d * 3.0, 0.0), (xa, 0.0)]
        c = c.union(cq.Workplane("XZ", origin=(0, PH_H + CLR, 0)).polyline(pts).close().extrude(PH_H + CLR - 2))
    # 2 trụ đỡ đáy máy (tránh USB-C và loa ở giữa)
    for xa, xb in ((-CLR, 10.0), (64.0, PH_W + CLR)):
        c = c.union(box(xa, xb, Y0 + WALL - 0.1, -CLR, Z_IN - 0.1, Z_FR))

    # quạt: 4 góc chữ L + gờ ép, hút từ lưng vỏ và thổi vào điện thoại
    gap = FAN_GAP if mode in ("plenum", "turbine", "guard") else 0
    h = FAN / 2 + 0.2
    frame = box(FAN_CX - h - 1.6, FAN_CX + h + 1.6, FAN_CY - h - 1.6, FAN_CY + h + 1.6, Z_IN, Z_IN + gap + 7) \
        .cut(box(FAN_CX - h, FAN_CX + h, FAN_CY - h, FAN_CY + h, Z_IN - 1, Z_IN + gap + 8))
    frame = frame.cut(box(FAN_CX - 13, FAN_CX + 13, -50, 250, Z_IN, Z_IN + gap + 8))
    frame = frame.cut(box(-50, 150, FAN_CY - 13, FAN_CY + 13, Z_IN, Z_IN + gap + 8))
    c = c.union(frame)
    off = h + 0.8 - (0.2 + FAN_CRUSH)
    for s in (-1, 1):
        for t in (-16.5, 16.5):
            for x, y in ((FAN_CX + s * off, FAN_CY + t), (FAN_CX + t, FAN_CY + s * off)):
                c = c.union(cyl(x, y, 1.6, Z_IN, Z_IN + gap + 7).faces(">Z").chamfer(0.5))
    if gap:
        # Vành kín hạn chế hút lại khí từ khoang máy; mặt vành là cữ đặt quạt.
        c = c.union(cyl(FAN_CX, FAN_CY, 40.2, Z_IN - 0.05, Z_IN + gap)
                    .cut(cyl(FAN_CX, FAN_CY, 37, Z_IN - 1, Z_IN + gap + 1)))
    c = c.cut(fan_intake(mode))

    # XL4015 54x24: 4 trụ góc có ngàm bấm (ấn xuống là giữ), 2 gân đỡ 3 mm; khe dây rút để dự phòng
    pcb_top = Z_IN + XL_SO + PCB_T
    pocket = box(XL_X0 - CLR_PCB, XL_X0 + XL_L + CLR_PCB, XL_Y0 - CLR_PCB, XL_Y0 + XL_W + CLR_PCB, Z_IN - 1, 0)
    for cx, sx in ((XL_X0, -1), (XL_X0 + XL_L, 1)):
        for cy, sy in ((XL_Y0, -1), (XL_Y0 + XL_W, 1)):
            xa, xb = sorted((cx - 1.5 * sx, cx + 3.5 * sx))
            ya, yb = sorted((cy - 1.5 * sy, cy + 3.5 * sy))
            c = c.union(box(xa, xb, ya, yb, Z_IN, pcb_top + 1.2).cut(pocket))
            face, pr = cx + CLR_PCB * sx, CLR_PCB + XL_SNAP
            pts = [(face + sx * 0.05, pcb_top + 0.05), (face - sx * pr, pcb_top + 0.6),
                   (face - sx * pr, pcb_top + 0.7), (face + sx * 0.05, pcb_top + 1.2)]
            ny = sorted((cy, cy - 1.5 * sy))
            c = c.union(cq.Workplane("XZ", origin=(0, ny[1], 0)).polyline(pts).close().extrude(1.5))
    for dy in (2.0, 19.5):
        c = c.union(box(XL_X0 + 4, XL_X0 + XL_L - 4, XL_Y0 + dy, XL_Y0 + dy + 2.5, Z_IN, Z_IN + XL_SO))
    for dx in (14.0, 28.0, 42.0):
        c = c.cut(tie_slot(XL_X0 + dx, XL_Y0 - 3.2)).cut(tie_slot(XL_X0 + dx, XL_Y0 + XL_W + 3.2))

    # khu mở rộng: lưới khe dây rút cho mạch thêm sau này (hub USB, LED...) + điểm buộc dây
    for x in (53.0, 67.0):
        for y in (EXP_Y0, EXP_Y1):
            c = c.cut(tie_slot(x, y))
    for y in (40.0,):                     # buộc bó dây thành phải
        c = c.cut(tie_slot(PH_W - 6, y - 3, False)).cut(tie_slot(PH_W - 6, y + 3, False))
    # máng dây: trục ngang giữa XL4015 và PD, trục dọc bên phải lên quạt
    for x, y, along, n in CLIPS:
        c = c.union(wire_clip(x, y, along, n))

    # PD 28x11: máng 2 thành + gờ ép, chặn cuối chịu lực cắm cáp, thành phải chịu lực rút cáp
    px0 = PD_X1 - PD_L - CLR_PCB
    py0, py1 = PD_Y0 - CLR_PCB, PD_Y0 + PD_W + CLR_PCB
    rail_z = Z_IN + PD_SO + PCB_T + 1.6
    for dy in (1.0, 7.5):
        c = c.union(box(px0 + 1, PD_X1 - 3.0, PD_Y0 + dy, PD_Y0 + dy + 2.5, Z_IN, Z_IN + PD_SO))
    for a, b in ((py0 - 1.6, py0), (py1, py1 + 1.6)):
        c = c.union(box(px0, PD_X1, a, b, Z_IN, rail_z))
    c = c.union(box(px0 - 1.6, px0, py0 - 1.6, py1 + 1.6, Z_IN, rail_z))
    off = 0.8 - (CLR_PCB + PD_CRUSH)
    for x in (PD_X1 - 9.0, PD_X1 - 21.0):
        c = c.union(crush_rib(x, py0 - off, rail_z)).union(crush_rib(x, py1 + off, rail_z))

    # khe cáp USB-C của máy ra phía sau, khe gió hai bên kiểu server
    c = c.cut(rbox(MID_X - 9, MID_X + 9, Y0 + 12, -1.3, Z_OUT - 1, Z_IN + 1, 3))
    # cửa sổ lưng cho camera sau + vòm 45° ở nóc (in không support, cầu 30 mm ở z=-3)
    c = c.cut(rbox(-CLR, PH_W + CLR, WIN_Y0, PH_H + CLR, Z_OUT - 1, Z_IN + 0.01, 3))
    arch = [(X0 - 1, Z_OUT - 1), (X1 + 1, Z_OUT - 1), (X1 + 1, Z_OUT - 0.5), (X1 - 25.4, -3.0),
            (X0 + 25.4, -3.0), (X0 - 1, Z_OUT - 0.5)]
    c = c.cut(cq.Workplane("XZ", origin=(0, Y1 + 1, 0)).polyline(arch).close().extrude(Y1 + 1 - PH_H - CLR + 0.01))
    # ponytail: bỏ khe đầu ở cả hai hông để giữ đối xứng và tách hõm Type-C.
    vent_start = 68.0
    assert vent_start - 1.3 - (PD_UY + 9) >= 2.0, "Khe gió quá sát hõm Type-C"
    for y in range(int(vent_start), 93, 6):
        for x0, x1 in ((X0 - 1, -CLR + 3.5), (PH_W + CLR - 3.5, X1 + 1)):
            c = c.cut(rbox(x0, x1, y - 1.3, y + 1.3, Z_IN + 4, -8, 1.2, "X"))
    return openings(c)


def make_bezel(edge=False):
    b = outline(Z_FR, Z_TOP).union(rbox(X0 - EAR, X1 + EAR, Y0, Y1, Z_FR, Z_TOP, R_OUT))
    side, top, bottom, radius = (1.0, 1.0, 2.0, 6.5) if edge else (LIP_SIDE, LIP_TOP, LIP_BOT, 8)
    b = b.cut(rbox(side, PH_W - side, bottom, PH_H - top, Z_FR - 1, Z_TOP + 1, radius))
    if edge:
        # ponytail: bevel the screen opening only; keep the rack, snaps and foot envelope unchanged.
        rim = [e for e in b.faces(">Z").edges().vals()
               if e.BoundingBox().xmin >= side - 0.001 and e.BoundingBox().xmax <= PH_W - side + 0.001
               and e.BoundingBox().ymin >= bottom - 0.001 and e.BoundingBox().ymax <= PH_H - top + 0.001]
        assert len(rim) == 8
        b = b.newObject(rim).chamfer(1.65)
    else:
        b = b.faces(">Z").edges().chamfer(0.6)
    b = b.union(ring(Z_FR - SKIRT, Z_FR + 0.01, SK))
    b = snaps(b)
    # dải lưới gió + tem SRV-01
    vy0, vy1 = Y0 + 4.0, -CLR - 1.5
    vent, _ = hex_holes(X0 + 4, 50, vy0, vy1, Z_FR - 1, Z_TOP + 1, 3.4, 1.2)
    b = b.cut(vent)
    txt = (cq.Workplane().text("SRV-01", 5.0, 1.0, kind="bold", halign="center", valign="center")
           .translate((64.5, (vy0 + vy1) / 2 + 3.2, Z_TOP - 0.6)))
    b = b.cut(txt)
    for i in range(3):                     # 3 "đèn trạng thái" chìm
        b = b.cut(cyl(57.5 + i * 6.5, (vy0 + vy1) / 2 - 4.2, 2.6, Z_TOP - 0.8, Z_TOP + 1))
    # tai rack: lỗ chân tay nắm + lỗ ốc rack giả
    for xc in (X0 - EAR / 2, X1 + EAR / 2):
        for y in (H_Y - H_SPAN / 2, H_Y + H_SPAN / 2):
            b = b.cut(box(xc - 3 - PEG_FIT, xc + 3 + PEG_FIT, y - 2.5 - PEG_FIT, y + 2.5 + PEG_FIT,
                          Z_FR - 1, Z_TOP + 1))
        for y in (Y0 + 12, Y1 - 12):
            b = b.cut(rbox(xc - 2, xc + 2, y - 3.5, y + 3.5, Z_FR - 1, Z_TOP + 1, 1.9))
    return openings(b)


def make_handle(xc):
    """Tay nắm chữ U, chân cắm vào tai rack. Dựng ở vị trí lắp ráp."""
    ya, yb = H_Y - H_SPAN / 2, H_Y + H_SPAN / 2
    x0, x1 = xc - 3, xc + 3
    h = box(x0, x1, ya - 4, ya + 4, Z_TOP, Z_TOP + 16).union(box(x0, x1, yb - 4, yb + 4, Z_TOP, Z_TOP + 16))
    h = h.union(box(x0, x1, ya - 4, yb + 4, Z_TOP + 10, Z_TOP + 16).edges("|X").fillet(2.5))
    return h.union(box(xc - 3, xc + 3, ya - 2.5, ya + 2.5, Z_FR, Z_TOP)).union(
        box(xc - 3, xc + 3, yb - 2.5, yb + 2.5, Z_FR, Z_TOP))


PL_H, SOCK, PL_FRONT, PL_BACK = 18.0, 10.0, 30.0, 40.0


def make_dock():
    """Đế kiểu thanh ray rack, thân cắm thẳng đứng. Dựng ở toạ độ lắp ráp."""
    xa, xb = X0 - EAR - 8, X1 + EAR + 8
    za, zb = Z_OUT - PL_BACK, Z_TOP + PL_FRONT
    d = box(xa, xb, Y0 - PL_H + SOCK, Y0 + SOCK, za, zb).edges("|Y").fillet(6).faces(">Y").edges().chamfer(2)
    f = DOCK_FIT
    d = d.cut(box(X0 - EAR - f, X1 + EAR + f, Y0, Y0 + SOCK + 1, Z_OUT - f, Z_TOP + f))
    for x in (xa + 5, xb - 5):           # 2 rãnh "ray rack"
        d = d.cut(box(x - 1, x + 1, Y0 + SOCK - 1, Y0 + SOCK + 1, za + 4, zb - 4))
    return d


def make_dock_ngang():
    """Đế nằm ngang (màn hình ngang): thân nằm nghiêng trên hông TRÁI, nút + cổng PD hướng lên.
    Dựng ở toạ độ lắp ráp, "xuống" = -X. Trước tay nắm để trống."""
    f, base = DOCK_FIT, 8.0
    xb, xt = X0 - EAR - base, X0 + 8.0                  # đáy đế, mặt trên đế (thân lún 8 mm)
    ya, yb = Y0 - 8, Y1 + 8
    za, zb = Z_OUT - 30, Z_TOP + 30
    d = box(xb, xt, ya, yb, za, zb).edges("|X").fillet(6).faces(">X").edges().chamfer(2)
    d = d.cut(box(X0 - f, xt + 1, Y0 - f, Y1 + f, Z_OUT - f, Z_FR + f))              # thân
    d = d.cut(box(X0 - EAR - f, xt + 1, Y0 - f, Y1 + f, Z_FR - f, Z_TOP + f))        # bezel + tai rack
    hy0, hy1 = H_Y - H_SPAN / 2 - 5, H_Y + H_SPAN / 2 + 5
    d = d.cut(box(X0 - EAR - f, xt + 1, hy0, hy1, Z_TOP - 0.01, zb + 1))             # tay nắm thò ra trước
    d = d.cut(box(X0 - 6, xt + 1, 55, 100, Z_IN + 2, -6))                            # khe gió hông trái ...
    d = d.cut(box(X0 - 6, X0 + 0.01, 55, 100, za - 1, -6))                           # ... thoát ra sau
    for z in (za + 6, zb - 6):                                                       # rãnh "ray rack"
        d = d.cut(box(xt - 1, xt + 1, ya + 4, yb - 4, z - 1, z + 1))
    return d


def overlap(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def verify(parts, gap=0):
    for name, p in parts.items():
        assert len(p.solids().vals()) == 1 and p.val().isValid(), f"{name}: không phải 1 khối kín"
    fc, pc = FAN_CRUSH + 0.05, PD_CRUSH + 0.05
    ya, yb = PH_H - BTN_TO_TOP, PH_H - BTN_FROM_TOP
    keep = {
        "than may": box(0, PH_W, 0, PH_H, 0, PH_D).edges("|Z").fillet(4),
        "camera pop-up": box(CAM_X, CAM_X + CAM_W, PH_H, PH_H + 25, MID_Z - CAM_D / 2, MID_Z + CAM_D / 2),
        "nut ben phai": box(PH_W, PH_W + 20, ya, yb, MID_Z - BTN_D / 2, MID_Z + BTN_D / 2),
        "dau USB-C vuong goc": box(MID_X - 6.5, MID_X + 6.5, -16, -CLR - 0.01, MID_Z - 3.5, MID_Z + 3.5),
        "cap USB-C ra sau": box(MID_X - 4, MID_X + 4, -12, -3, Z_OUT - 20, 0),
        "vung quat": box(FAN_CX - FAN / 2 + fc, FAN_CX + FAN / 2 - fc, FAN_CY - FAN / 2 + fc,
                              FAN_CY + FAN / 2 - fc, Z_IN + gap, Z_IN + gap + (10 if gap else FAN_T_MAX)),
        "XL4015 54x24": box(XL_X0, XL_X0 + XL_L, XL_Y0, XL_Y0 + XL_W, Z_IN + XL_SO, Z_IN + XL_SO + PCB_T).union(
            box(XL_X0 + 1.5, XL_X0 + XL_L - 1.5, XL_Y0, XL_Y0 + XL_W, Z_IN + XL_SO + PCB_T,
                Z_IN + XL_SO + PCB_T + XL_HMAX)),
        "camera sau (nhin thang ra sau)": box(CAM_REAR[0], CAM_REAR[1], CAM_REAR[2], PH_H, Z_OUT - 40, 0),
        "PD 28x11": box(PD_X1 - PD_L, PD_X1, PD_Y0 + pc, PD_Y0 + PD_W - pc, Z_IN + PD_SO, Z_IN + PD_SO + PD_HMAX),
        "khu mo rong": box(48, PH_W - 3, EXP_Y0 - 1, EXP_Y1 + 1, Z_IN + 2, -8),
        "dau cap PD": box(X1 - WALL + 0.85, X1 + 25, PD_UY - 6, PD_UY + 6, PD_UZ - 3.5, PD_UZ + 3.5),
    }
    for i, (x, y, a, n) in enumerate(CLIPS):   # lòng từng rãnh phải trống, vừa đúng 2 sợi WIRE_D
        for j, c in enumerate(lane_centers(n)):
            r = WIRE_D / 2
            lane = box(c - r, c + r, -CLIP_LEN / 2, CLIP_LEN / 2, Z_IN, Z_IN + 2 * WIRE_D)
            lane = lane if a == "y" else lane.rotate((0, 0, 0), (0, 0, 1), 90)
            keep[f"ranh day {i + 1}.{j + 1}"] = lane.translate((x, y, 0))
    for kn, k in keep.items():
        for pn, p in parts.items():
            v = overlap(k, p)
            assert v < 0.01, f"{pn} lấn vào '{kn}': {v:.2f} mm3"
        print(f"  OK  trống: {kn}")
    for a, b in (("vung quat", "XL4015 54x24"), ("vung quat", "PD 28x11"),
                 ("PD 28x11", "XL4015 54x24")):
        assert overlap(keep[a], keep[b]) < 0.01, f"{a} chạm {b}"
    names = list(parts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if {a, b} == {"de", "de_ngang"}:      # hai đế dùng lúc khác nhau
                continue
            v = overlap(parts[a], parts[b])
            assert v < 0.01, f"{a} đâm vào {b}: {v:.2f} mm3"
    print("  OK  linh kiện và chi tiết in không đâm nhau")
    v = overlap(parts["bezel"].translate((0, 0, 0.8)), parts["than"])
    assert v > 0.5, "bezel kéo ra không vướng gờ bấm"
    print(f"  OK  bezel có gờ ngoạm thân (kéo 0.8 mm vướng {v:.1f} mm3)")
    pcb = box(XL_X0, XL_X0 + XL_L, XL_Y0, XL_Y0 + XL_W, Z_IN + XL_SO, Z_IN + XL_SO + PCB_T)
    v = overlap(pcb.translate((0, 0, 0.6)), parts["than"])
    assert v > 0.1, "XL4015 nhấc lên không vướng ngàm"
    print(f"  OK  XL4015 có ngàm 4 góc (nhấc 0.6 mm vướng {v:.2f} mm3)")
    pd = box(PD_X1 - PD_L, PD_X1, PD_Y0, PD_Y0 + PD_W, Z_IN + PD_SO, Z_IN + PD_SO + PCB_T)
    v = overlap(pd, parts["than"])
    assert v > 0.05, "gờ ép không chạm PD"
    print(f"  OK  PD bị gờ ép kẹp ({v:.2f} mm3), chặn cuối sau mạch")


def printable(parts, gap=0):
    def flat(s):
        bb = s.BoundingBox()
        return s.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    out = {
        "Part_1_Chassis": flat(parts["than"].val()),                                         # lưng xuống
        "Part_2_Bezel": flat(parts["bezel"].val().rotate((0, 0, 0), (1, 0, 0), 180)),          # mặt trước xuống
        "Part_3_Handle_x2": flat(parts["tay_trai"].val().rotate((0, 0, 0), (0, 1, 0), 90)),   # nằm nghiêng
        "Part_4_Dock": flat(parts["de"].val().rotate((0, 0, 0), (1, 0, 0), 90)),              # đáy xuống
        "Part_5_Dock_Ngang": flat(parts["de_ngang"].val().rotate((0, 0, 0), (0, 1, 0), -90)),  # đáy xuống
    }
    # mẫu thử: 30 mm dưới cùng của thân + bezel (thử khớp bấm, lỗ chân tay nắm, lưới gió, đế)
    low = box(-100, 200, Y0 - 1, Y0 + 30, -100, 100)
    a = flat(parts["than"].intersect(low).val())
    b = flat(parts["bezel"].intersect(low).val().rotate((0, 0, 0), (1, 0, 0), 180))
    out["Test_Snap"] = cq.Compound.makeCompound([a, b.translate((0, a.BoundingBox().ylen + 8, 0))])
    # mẫu thử mạch: tấm lưng chỗ XL4015 + PD, cắt thấp (~15 g), bấm thử 2 mạch thật trước khi in thân
    out["Test_Mach"] = flat(parts["than"].intersect(box(X0 - 1, X1 + 1, 2, PD_Y0 + PD_W + 6, Z_OUT - 1, Z_IN + 8)).val())
    # mẫu thử quạt: tấm lưng quanh khung quạt (~10 g), ấn thử quạt thật trước khi in thân
    h = FAN / 2 + 5
    out["Test_Quat"] = flat(parts["than"].intersect(
        box(FAN_CX - h, FAN_CX + h, FAN_CY - h, FAN_CY + h, Z_OUT - 1, Z_IN + 8 + gap)).val())
    return out


def build(mode="hex", edge=False):
    return {"than": make_chassis(mode), "bezel": make_bezel(edge), "tay_trai": make_handle(X0 - EAR / 2),
            "tay_phai": make_handle(X1 + EAR / 2), "de": make_dock(),
            "de_ngang": make_dock_ngang()}


def main():
    out = Path(__file__).parent
    parser = argparse.ArgumentParser()
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--slot-intake", dest="mode", action="store_const", const="slot")
    options.add_argument("--plenum-intake", dest="mode", action="store_const", const="plenum")
    options.add_argument("--turbine-intake", dest="mode", action="store_const", const="turbine")
    options.add_argument("--guard-intake", dest="mode", action="store_const", const="guard")
    mode = parser.parse_args().mode or "hex"
    gap = FAN_GAP if mode in ("plenum", "turbine", "guard") else 0
    parts = build(mode)
    verify(parts, gap)
    models = printable(parts, gap)
    if mode != "hex":
        depth = Z_IN - Z_OUT + 1.5
        old, new = (sum(s.Volume() for s in fan_intake(m).solids().vals()) / depth for m in ("hex", mode))
        assert new > old, "Diện tích thoáng phải lớn hơn tổ ong"
        if gap:
            # Vùng hút Ø37 phải thông suốt từ sau lưới đến mặt quạt.
            assert overlap(parts["than"], cyl(FAN_CX, FAN_CY, 37, Z_IN, Z_IN + gap)) < 0.01
        print(f"Diện tích hút: tổ ong {old:.0f} → {new:.0f} mm² (+{(new / old - 1):.0%})")
        if mode == "turbine":
            plenum = sum(s.Volume() for s in fan_intake("plenum").solids().vals()) / depth
            assert new > plenum, "Bản turbine phải mở hơn bản Plenum"
            print(f"So với Plenum {plenum:.0f} mm²: +{(new / plenum - 1):.1%}")
        suffix = f"{mode.title()}_Intake"
        models = {f"{name}_{suffix}": models[name] for name in ("Part_1_Chassis", "Test_Quat", "Test_Mach")}
    for name, s in models.items():
        b = s.BoundingBox()
        assert b.xlen <= 256 and b.ylen <= 256 and b.zlen <= 250, name
        cq.exporters.export(s, str(out / f"{name}.stl"), tolerance=0.03, angularTolerance=0.15)
        vol = sum(x.Volume() for x in s.Solids()) / 1000
        print(f"{name}.stl  {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, thể tích đặc {vol:.0f} cm3")


if __name__ == "__main__":
    main()
