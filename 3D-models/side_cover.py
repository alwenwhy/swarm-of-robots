
from build123d import *
from ocp_vscode import show

# ===== Размеры стенки =====
BATTERY_LENGTH = 132
WALL_THICKNESS = 4

COVER_WIDTH = BATTERY_LENGTH
COVER_HEIGHT = 38
COVER_THICKNESS = 4

COVER_BOTTOM = 6
COVER_Y = 22.5

# ===== Параметры защёлок =====
CLIP_THICKNESS = 1.5
CLIP_LENGTH = 18
CLIP_HEIGHT = 8

CLIP_Z = 18
CLIP_START_Y = 4.5

HOOK_DEPTH = 1.3
HOOK_LENGTH = 2

with BuildPart() as side_cover:

    with Locations((-COVER_WIDTH/2, COVER_Y, COVER_BOTTOM)):
        Box(
            COVER_WIDTH,
            COVER_THICKNESS,
            COVER_HEIGHT,
            align=(Align.MIN, Align.MIN, Align.MIN)
        )

    with Locations((
        -65.5,
        CLIP_START_Y,
        CLIP_Z
    )):
        Box(
            CLIP_THICKNESS,
            CLIP_LENGTH + 0.2,
            CLIP_HEIGHT,
            align=(Align.MIN, Align.MIN, Align.MIN)
        )

    with Locations((
        -66.8,
        18,
        CLIP_Z
    )):
        Box(
            HOOK_DEPTH,
            HOOK_LENGTH,
            CLIP_HEIGHT,
            align=(Align.MIN, Align.MIN, Align.MIN)
        )

    with Locations((
        64,
        CLIP_START_Y,
        CLIP_Z
    )):
        Box(
            CLIP_THICKNESS,
            CLIP_LENGTH + 0.2,
            CLIP_HEIGHT,
            align=(Align.MIN, Align.MIN, Align.MIN)
        )

    with Locations((
        65.5,
        18,
        CLIP_Z
    )):
        Box(
            HOOK_DEPTH,
            HOOK_LENGTH,
            CLIP_HEIGHT,
            align=(Align.MIN, Align.MIN, Align.MIN)
        )

show(side_cover.part)
