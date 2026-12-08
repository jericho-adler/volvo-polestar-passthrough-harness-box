"""
Parametric two-part case for the Polestar FlexRay board (98 x 58 mm, 4x M3 corner holes).
Design language, stack-up and clearances copied from the Volvo/Polestar passthrough
harness box case (3D models/Case/Bottom.3mf + Top.3mf in that repo).

Coordinates (mm): case frame, origin at the outer bottom-left corner.
  X_case = x_kicad - 98      (VCU connector J3 at -X end, CAR HARNESS J4 at +X end)
  Y_case = 131 - y_kicad     (J1 USB-C / J2 Molex on the front wall Y=0, XIAO USB-C on back wall)
  Z_case = z_board_bottom + 5.5
"""
from build123d import *
import math

# ---------------- parameters ----------------
L, W = 106.0, 65.0          # outer footprint
H_BOT = 23.4                # bottom tray wall height (same as reference)
T_LID = 5.0                 # lid plate thickness (same as reference)
WALL = 3.0
FLOOR = 3.0
R_CORNER = 2.0
EDGE_CH = 0.4

B = 5.5                     # PCB underside height
PCB_T = 1.62
PCB_TOP = B + PCB_T         # 7.12

# inner cavity: board 98 x 58, 1.0 gap at the ends, 0.5 gap at the long sides
CAV_X0, CAV_X1 = WALL, L - WALL          # 3 .. 103
CAV_Y0, CAV_Y1 = WALL, W - WALL          # 3 .. 62
BOARD_X0, BOARD_X1 = 4.0, 102.0
BOARD_Y0, BOARD_Y1 = 3.5, 61.5

HOLES = [(7.8, 7.3), (98.2, 7.3), (7.8, 57.7), (98.2, 57.7)]

# end-support shelves under the board ends (stop 7 mm in from the board edge, clear of the
# MX34032 locating pegs at 10.1 mm)
SHELF_LEN = 7.0
BOSS_R = 4.5
INSERT_D = 4.7              # same as reference (M3x5x4 heat-set insert)
INSERT_SKIN = 0.5

# harness connector windows in the end walls (housing 41.1 wide, centred on board)
WIN_Y0, WIN_Y1 = 10.95, 54.05
WIN_Z = B + 4.0             # 9.5, connector overhang underside is at B + 4.2

# front / back wall openings: (x0, x1, notch floor z, lid tab bottom z)
J1_OPEN = (38.06, 48.66, B + 0.71, B + 5.72)     # comma USB-C (DX07S024)
J2_OPEN = (60.743, 68.903, B + 1.00, B + 12.90)  # Molex 212528-0400
XIAO_OPEN = (60.55, 71.15, PCB_TOP - 0.02, PCB_TOP + 6.0)  # XIAO RP2350 USB-C
NOTCH_R = 0.8
TAB_GAP = 0.1

# lid
POST_R = 3.6
POST_HOLE_D = 3.2
RAIL_W, RAIL_H, RAIL_GAP = 2.0, 2.0, 0.1
TEXT_DEPTH = 1.0
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SIZE = 10.0

# honeycomb vents
HEX_R = 2.5                 # circumradius -> 4.33 across flats
HEX_WEB = 1.2


def box(x0, y0, z0, x1, y1, z1):
    return Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
        Location((x0, y0, z0)))


def rbox(x0, y0, z0, x1, y1, z1, r):
    b = box(x0, y0, z0, x1, y1, z1)
    return fillet(b.edges().filter_by(Axis.Z), r) if r > 0 else b


def cyl(x, y, z0, z1, r):
    return Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((x, y, z0)))


def prism_xz(pts, y0, y1):
    """Extrude a polygon given in (X, Z) between Y=y0 and Y=y1."""
    pl = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    face = pl * Polygon(*pts, align=None)
    return extrude(face, amount=y1 - y0)


def notch_tool(x0, x1, z0, y0, y1, r=NOTCH_R, ztop=H_BOT + 5):
    t = box(x0, y0, z0, x1, y1, ztop)
    return fillet(t.edges().filter_by(Axis.Y).group_by(Axis.Z)[0], r)


def tab_body(x0, x1, zbot, y0, y1, r=0.6):
    t = box(x0 + TAB_GAP, y0, zbot, x1 - TAB_GAP, y1, H_BOT + 0.01)
    return fillet(t.edges().filter_by(Axis.Y).group_by(Axis.Z)[0], r)


def honeycomb(x0, y0, x1, y1, z0, z1, keepout=()):
    """Flat-top hex cells, uniform web, fully inside the rectangle and outside keepout circles."""
    flats = HEX_R * math.sqrt(3)
    s = flats + HEX_WEB
    dx, dy = s * math.cos(math.radians(30)), s
    cells = []
    nx = int((x1 - x0) / dx) + 2
    ny = int((y1 - y0) / dy) + 2
    cx0 = (x0 + x1) / 2 - (nx // 2) * dx
    cy0 = (y0 + y1) / 2 - (ny // 2) * dy
    for i in range(nx + 1):
        for j in range(-1, ny + 1):
            cx = cx0 + i * dx
            cy = cy0 + j * dy + (dy / 2 if i % 2 else 0)
            verts = [(cx + HEX_R * math.cos(math.radians(a)), cy + HEX_R * math.sin(math.radians(a)))
                     for a in range(0, 360, 60)]
            if all(x0 <= vx <= x1 and y0 <= vy <= y1 for vx, vy in verts) and \
               all(math.hypot(cx - kx, cy - ky) > kr + HEX_R for kx, ky, kr in keepout):
                cells.append((cx, cy))
    tool = None
    for cx, cy in cells:
        p = extrude(Plane.XY.offset(z0) * Pos(cx, cy) * RegularPolygon(HEX_R, 6), amount=z1 - z0)
        tool = p if tool is None else tool + p
    return tool, cells


# ---------------- bottom tray ----------------
def make_bottom():
    outer = rbox(0, 0, 0, L, W, H_BOT, R_CORNER)
    outer = chamfer(outer.edges().group_by(Axis.Z)[0], EDGE_CH)
    part = outer - box(CAV_X0, CAV_Y0, FLOOR, CAV_X1, CAV_Y1, H_BOT + 1)

    # board end shelves + corner bosses (board rests at Z = B)
    for xa, xb in ((CAV_X0, BOARD_X0 + SHELF_LEN), (BOARD_X1 - SHELF_LEN, CAV_X1)):
        part += box(xa, CAV_Y0, FLOOR - 0.01, xb, CAV_Y1, B)
    for hx, hy in HOLES:
        part += cyl(hx, hy, FLOOR - 0.01, B, BOSS_R)
    # heat-set insert pockets (closed 0.5 mm skin underneath, as reference)
    for hx, hy in HOLES:
        part -= cyl(hx, hy, INSERT_SKIN, B + 1, INSERT_D / 2)

    # harness connector windows in the end walls, with the reference's 45 deg inner chamfer
    part -= box(-1, WIN_Y0, WIN_Z, WALL + 0.01, WIN_Y1, H_BOT + 1)
    part -= prism_xz([(1.0, WIN_Z + 0.01), (WALL + 0.02, WIN_Z - 2.0 - 0.01), (WALL + 0.02, WIN_Z + 0.01)],
                     WIN_Y0, WIN_Y1)
    part -= box(L - WALL - 0.01, WIN_Y0, WIN_Z, L + 1, WIN_Y1, H_BOT + 1)
    part -= prism_xz([(L - 1.0, WIN_Z + 0.01), (L - WALL - 0.02, WIN_Z + 0.01), (L - WALL - 0.02, WIN_Z - 2.0 - 0.01)],
                     WIN_Y0, WIN_Y1)

    # front wall: comma USB-C + Molex;  back wall: XIAO USB-C
    for x0, x1, zf, _ in (J1_OPEN, J2_OPEN):
        part -= notch_tool(x0, x1, zf, -1, WALL + 0.01)
    x0, x1, zf, _ = XIAO_OPEN
    part -= notch_tool(x0, x1, zf, W - WALL - 0.01, W + 1)

    # floor vents
    vents, _ = honeycomb(16, 9, 90, 56, -1, FLOOR + 0.01)
    part -= vents
    return part


# ---------------- lid ----------------
def make_lid():
    z0, z1 = H_BOT, H_BOT + T_LID
    plate = rbox(0, 0, z0, L, W, z1, R_CORNER)
    plate = chamfer(plate.edges().group_by(Axis.Z)[-1], EDGE_CH)
    part = plate

    # locating rails inside the long walls
    for ya, yb, outer_side in ((CAV_Y0 + RAIL_GAP, CAV_Y0 + RAIL_GAP + RAIL_W, 0),
                               (CAV_Y1 - RAIL_GAP - RAIL_W, CAV_Y1 - RAIL_GAP, -1)):
        rail = box(HOLES[0][0], ya, z0 - RAIL_H, HOLES[1][0], yb, z0 + 0.01)
        e = rail.edges().filter_by(Axis.X).group_by(Axis.Z)[0].group_by(Axis.Y)[outer_side]
        part += chamfer(e, 0.5)

    # clamp posts (press the PCB onto the shelves)
    for hx, hy in HOLES:
        post = cyl(hx, hy, PCB_TOP - 0.02, z0 + 0.01, POST_R)
        post = chamfer(post.edges().group_by(Axis.Z)[0], 0.3)
        part += post

    # tabs that close the top of each wall opening
    for x0, x1, _, zt in (J1_OPEN, J2_OPEN):
        part += tab_body(x0, x1, zt, 0.0, WALL)
        part += box(x0 + TAB_GAP, WALL - 0.01, z0 - RAIL_H, x1 - TAB_GAP, CAV_Y0 + RAIL_GAP + 0.01, z0 + 0.01)
    x0, x1, _, zt = XIAO_OPEN
    part += tab_body(x0, x1, zt, W - WALL, W)
    part += box(x0 + TAB_GAP, CAV_Y1 - RAIL_GAP - 0.01, z0 - RAIL_H, x1 - TAB_GAP, W - WALL + 0.01, z0 + 0.01)

    # screw holes through posts + plate, with small top chamfer
    for hx, hy in HOLES:
        part -= cyl(hx, hy, PCB_TOP - 1, z1 + 1, POST_HOLE_D / 2)
        part -= Cone(POST_HOLE_D / 2, POST_HOLE_D / 2 + 0.4, 0.4,
                     align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((hx, hy, z1 - 0.4 + 1e-3)))

    # vents
    vents, _ = honeycomb(16, 10, 90, 55, z0 - 0.5, z1 + 0.5)
    part -= vents

    # connector labels, inlaid 1 mm (separate bodies so they can be printed in a second colour)
    inlays = []
    for txt, cx, rot in (("VCU", 8.3, -90), ("CAR", L - 8.3, 90)):
        t = Text(txt, font_size=FONT_SIZE, font_path=FONT, align=(Align.CENTER, Align.CENTER))
        t = Plane.XY.offset(z1 - TEXT_DEPTH) * Pos(cx, W / 2) * Rot(0, 0, rot) * t
        solid = extrude(t, amount=TEXT_DEPTH)
        part -= solid
        inlays.append(solid)
    return part, inlays


if __name__ == "__main__":
    import sys, time
    t = time.time()
    bottom = make_bottom()
    print("bottom", bottom.is_valid, round(bottom.volume, 1), bottom.bounding_box(), round(time.time() - t, 1), "s")
    t = time.time()
    lid, inlays = make_lid()
    print("lid", lid.is_valid, round(lid.volume, 1), lid.bounding_box(), round(time.time() - t, 1), "s")
    for i, s in enumerate(inlays):
        print("inlay", i, s.is_valid, round(s.volume, 2), s.bounding_box())
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    import os
    os.makedirs(out, exist_ok=True)
    export_step(bottom, f"{out}/FlexRay_Case_Bottom.step")
    lid_asm = Compound(label="FlexRay_Case_Top", children=[
        Compound(lid.solids(), label="Top"),
        Compound(inlays[0].solids(), label="Label_VCU"),
        Compound(inlays[1].solids(), label="Label_CAR")])
    export_step(lid_asm, f"{out}/FlexRay_Case_Top.step")
    export_stl(bottom, f"{out}/bottom.stl", tolerance=0.01, angular_tolerance=0.1)
    export_stl(lid, f"{out}/top.stl", tolerance=0.01, angular_tolerance=0.1)
    for i, s in enumerate(inlays):
        export_stl(s, f"{out}/inlay_{i}.stl", tolerance=0.005, angular_tolerance=0.1)
    print("exported")
