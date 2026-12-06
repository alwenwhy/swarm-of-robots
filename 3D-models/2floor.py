from build123d import *
from ocp_vscode import show

unit_size = 8.0
unit_height = 9.6
OFFSET = 30

length = unit_size * 18.75
width = unit_size * 9
height = unit_height

SLOT_X = 3.2
SLOT_Y = 3.2
SLOT_DEPTH = height

side_x = -length/2 + OFFSET

with BuildPart() as platform:
    Box(length, width, height)
    fillet(platform.edges().filter_by(Axis.Z), radius=2)

    
    with BuildSketch(Plane.XY.offset(height/2)):
        with Locations((side_x, 0)):
            Rectangle(SLOT_X, SLOT_Y, align=(Align.CENTER, Align.CENTER))
    extrude(amount=-SLOT_DEPTH, mode=Mode.SUBTRACT)

show(platform.part)
export_stl(platform.part, "2nd_floor_platform.stl")