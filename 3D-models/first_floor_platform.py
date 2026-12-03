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

    fillet(
        platform.edges()
        .filter_by(Axis.Z)
        .filter_by_position(Axis.Z, PLATFORM_HEIGHT, PLATFORM_HEIGHT + WALL_HEIGHT + 1),
        radius=CORNER_RADIUS
    )

show(platform.part)