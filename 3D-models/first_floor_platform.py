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

LATCH_DEPTH = 1.5
LATCH_LENGTH = 6
LATCH_HEIGHT = 8
LATCH_Z = 18
LATCH_Y = 14

with BuildPart() as platform:

    Box(PLATFORM_LENGTH, PLATFORM_WIDTH, PLATFORM_HEIGHT)

    fillet(
        platform.edges().filter_by(Axis.Z),
        radius=CORNER_RADIUS
    )

    with Locations((0, -BATTERY_WIDTH/2 - WALL_THICKNESS/2, 0)):
        Box(
            BATTERY_LENGTH + WALL_THICKNESS * 2,
            WALL_THICKNESS,
            WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.ADD
        )

    with Locations((-BATTERY_LENGTH/2 - WALL_THICKNESS/2, 0, 0)):
        Box(
            WALL_THICKNESS,
            BATTERY_WIDTH,
            WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.ADD
        )

    with Locations((BATTERY_LENGTH/2 + WALL_THICKNESS/2, 0, 0)):
        Box(
            WALL_THICKNESS,
            BATTERY_WIDTH,
            WALL_HEIGHT + PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.ADD
        )

    with Locations((
        -BATTERY_LENGTH/2,
        LATCH_Y,
        LATCH_Z
    )):
        Box(
            LATCH_DEPTH,
            LATCH_LENGTH,
            LATCH_HEIGHT,
            align=(Align.MAX, Align.MIN, Align.MIN),
            mode=Mode.SUBTRACT
        )

    with Locations((
        BATTERY_LENGTH/2,
        LATCH_Y,
        LATCH_Z
    )):
        Box(
            LATCH_DEPTH,
            LATCH_LENGTH,
            LATCH_HEIGHT,
            align=(Align.MIN, Align.MIN, Align.MIN),
            mode=Mode.SUBTRACT
        )
    post_positions = [
        (PLATFORM_LENGTH/2 - POST_OFFSET, PLATFORM_WIDTH/2 - POST_OFFSET),
        (-PLATFORM_LENGTH/2 + POST_OFFSET, PLATFORM_WIDTH/2 - POST_OFFSET),
        (PLATFORM_LENGTH/2 - POST_OFFSET, -PLATFORM_WIDTH/2 + POST_OFFSET),
        (-PLATFORM_LENGTH/2 + POST_OFFSET, -PLATFORM_WIDTH/2 + POST_OFFSET),
    ]

    for pos_x, pos_y in post_positions:
        with Locations((pos_x, pos_y, POST_Z)):
            Cylinder(
                radius=POST_DIAMETER/2,
                height=POST_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.ADD
            )

show(platform.part)