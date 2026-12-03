from build123d import *
from ocp_vscode import show

PLATFORM_LENGTH = 220
PLATFORM_WIDTH = 130
PLATFORM_HEIGHT = 12
BATTERY_LENGTH = 132
BATTERY_WIDTH = 45
WALL_HEIGHT = 32
WALL_THICKNESS = 4
CORNER_RADIUS = 10  

POST_DIAMETER = 8
POST_HEIGHT = 45
POST_OFFSET = 20
POST_Z = PLATFORM_HEIGHT - 6

with BuildPart() as platform:
    Box(PLATFORM_LENGTH, PLATFORM_WIDTH, PLATFORM_HEIGHT)
    fillet(platform.edges().filter_by(Axis.Z), radius=CORNER_RADIUS)

    with Locations((0, BATTERY_WIDTH/2 + WALL_THICKNESS/2, 0)):
        Box(BATTERY_LENGTH + WALL_THICKNESS * 2, WALL_THICKNESS, WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.ADD)
    with Locations((0, -BATTERY_WIDTH/2 - WALL_THICKNESS/2, 0)):
        Box(BATTERY_LENGTH + WALL_THICKNESS * 2, WALL_THICKNESS, WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.ADD)
    with Locations((-BATTERY_LENGTH/2 - WALL_THICKNESS/2, 0, 0)):
        Box(WALL_THICKNESS, BATTERY_WIDTH, WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.ADD)
    with Locations((BATTERY_LENGTH/2 + WALL_THICKNESS/2, 0, 0)):
        Box(WALL_THICKNESS, BATTERY_WIDTH, WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.ADD)

    post_positions = [
        (PLATFORM_LENGTH/2 - POST_OFFSET, PLATFORM_WIDTH/2 - POST_OFFSET),
        (-PLATFORM_LENGTH/2 + POST_OFFSET, PLATFORM_WIDTH/2 - POST_OFFSET),
        (PLATFORM_LENGTH/2 - POST_OFFSET, -PLATFORM_WIDTH/2 + POST_OFFSET),
        (-PLATFORM_LENGTH/2 + POST_OFFSET, -PLATFORM_WIDTH/2 + POST_OFFSET),
    ]
    for pos_x, pos_y in post_positions:
        with Locations((pos_x, pos_y, POST_Z)):
            Cylinder(radius=POST_DIAMETER/2, height=POST_HEIGHT,
                     align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.ADD)

SECOND_FLOOR_Z = POST_Z + POST_HEIGHT

with BuildPart() as second_floor:
    Box(PLATFORM_LENGTH, PLATFORM_WIDTH, PLATFORM_HEIGHT,
        align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.ADD)
    fillet(second_floor.edges().filter_by(Axis.Z), radius=CORNER_RADIUS)

second_floor = second_floor.part.moved(Location((0, 0, SECOND_FLOOR_Z)))

T = 15; W = 15; L1 = 108; L2 = 93
HOLE_D = 4.3; SPACING = 12; R = T/2
Z_OFFSET = -6

def make_bracket():
    with BuildPart() as b:
        with BuildSketch() as profile:
            with BuildLine() as outer:
                Line((0, 0), (L1, 0)); Line((L1, 0), (L1, L2))
                Line((L1, L2), (L1 - T, L2)); Line((L1 - T, L2), (L1 - T, T))
                Line((L1 - T, T), (0, T)); Line((0, T), (0, 0))
            make_face()
            fillet(profile.vertices(), radius=R)
        extrude(amount=W)
        for i in range(int((L1 - T) // SPACING) + 1):
            with Locations((T/2 + i*SPACING, T/2, 0)):
                Hole(radius=HOLE_D/2, depth=W)
        for i in range(1, int((L2 - T) // SPACING) + 1):
            with Locations((L1 - T/2, T/2 + i*SPACING, 0)):
                Hole(radius=HOLE_D/2, depth=W)
    return b.part

bracket = make_bracket()

x_f = PLATFORM_LENGTH/2 - L1 + 5
y_r = PLATFORM_WIDTH/2 + 15

right_front = bracket.moved(Location((x_f, y_r, Z_OFFSET), (90, 0, 0)))
right_back  = right_front.mirror(Plane.YZ)
left_front  = right_front.mirror(Plane.XZ)
left_back   = right_back.mirror(Plane.XZ)

show([platform.part, second_floor, right_front, right_back, left_front, left_back])