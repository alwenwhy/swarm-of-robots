from build123d import *
from ocp_vscode import show

unit_size = 8.0
unit_height = 9.6
RECT_LENGTH = 20
RECT_WIDTH = 7
RECT_HEIGHT = 22
OFFSET = 30

length = unit_size * 18.75
width = unit_size * 9
height = unit_height

STRIP_W = 7.38
STRIP_H = 7.76
HOLE_D = 5.6
HOLE_SPACING = 7.97

STRIP_L = length
x_positions = [-length/2 + OFFSET, length/2 - OFFSET]

clearance = RECT_LENGTH/2 + 1

N_HOLES = int((length - STRIP_W) // HOLE_SPACING)
all_xs = [(i - (N_HOLES - 1)/2) * HOLE_SPACING for i in range(N_HOLES)]
hole_xs = [hx for hx in all_xs if all(abs(hx - x) > clearance for x in x_positions)]

WEB = 2 * unit_size
SLOT_L = 17.5
SLOT_W = 50
SLOT_R = 2
PITCH = SLOT_L + WEB

margin = WEB
usable = length - 2 * margin
N_SLOTS = int((usable - SLOT_L) // PITCH) + 1
slot_xs = [(i - (N_SLOTS - 1)/2) * PITCH for i in range(N_SLOTS)]

SCREW_R = 1.5
SCREW_DEPTH = 7
SCREW_Y_INSET = 2

CONN_HOLE_R = 1.5
RIGHT_INSET = 9.0
EDGE_INSET = 2.5

with BuildPart() as plate:
    Box(length, width, height)

    for sx in slot_xs:
        with BuildSketch(Location((sx, 0, height/2))):
            Rectangle(SLOT_L, SLOT_W, align=(Align.CENTER, Align.CENTER))
            fillet(vertices(), radius=SLOT_R)
        extrude(amount=height, dir=(0, 0, -1), mode=Mode.SUBTRACT)

    fillet(plate.edges().filter_by(Axis.Z), radius=2)
    y_positions = [-width/2 + RECT_WIDTH/2, width/2 - RECT_WIDTH/2]
    for x in x_positions:
        for y in y_positions:
            with Locations((x, y, -height/2)):
                Box(RECT_LENGTH, RECT_WIDTH, RECT_HEIGHT,
                    align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.ADD)
            x_edge = 1 if x < 0 else -1
            hole_x = x + x_edge * (RECT_LENGTH/2 - RIGHT_INSET)
            top_z  = -height/2 - EDGE_INSET
            bot_z  = -height/2 - RECT_HEIGHT + EDGE_INSET -0.7
            for hz in (top_z, bot_z):
                with Locations((hole_x, y, hz)):
                    Cylinder(radius=CONN_HOLE_R, height=RECT_WIDTH + 2,
                             rotation=(90, 0, 0),
                             align=(Align.CENTER, Align.CENTER, Align.CENTER),
                             mode=Mode.SUBTRACT)

    for hx in (x_positions + [0]):
        for hy in y_positions:
            hy_adj = hy - SCREW_Y_INSET if hy > 0 else hy + SCREW_Y_INSET
            with Locations((hx, hy_adj, height/2)):
                Cylinder(radius=SCREW_R, height=SCREW_DEPTH,
                         align=(Align.CENTER, Align.CENTER, Align.MAX),
                         mode=Mode.SUBTRACT)

    side_x = -length/2 + margin/2
    with Locations((side_x, 0, height/2)):
        Cylinder(radius=SCREW_R, height=SCREW_DEPTH,
                 align=(Align.CENTER, Align.CENTER, Align.MAX),
                 mode=Mode.SUBTRACT)

with BuildPart() as strip:
    Box(STRIP_L, STRIP_W, STRIP_H, align=(Align.CENTER,)*3)
    hole_plane = Plane(origin=(0,0,0), x_dir=(1,0,0), z_dir=(0,1,0))
    with Locations(hole_plane):
        for hx in hole_xs:
            with Locations((hx, 0, 0)):
                Hole(radius=HOLE_D/2, depth=STRIP_W)

with BuildPart() as lid:
    insert(plate.part)

    GAP = 14
    DROP = 2.920
    cy_off = width/2 + STRIP_W/2 + GAP
    cz = -height/2 - STRIP_H/2 - 5 - DROP

    for side in (-1, 1):
        with Locations((0, side*cy_off, cz)):
            insert(strip.part)

        for x in x_positions:
            y_nock_edge = side * width/2
            y_strip_edge = side * (width/2 + GAP)
            y_conn = (y_nock_edge + y_strip_edge) / 2
            len_conn = abs(y_strip_edge - y_nock_edge)

            with Locations((x, y_conn, cz)):
                Box(RECT_LENGTH, len_conn, STRIP_H,
                    align=(Align.CENTER, Align.CENTER, Align.CENTER),
                    mode=Mode.ADD)

show(lid.part)
export_stl(lid.part, "motor_bracket.stl")