from build123d import *
from ocp_vscode import show

unit_size = 8.0
length = unit_size * 18.75

STRIP_W = 7.38
STRIP_H = 7.76
HOLE_D = 5.6
HOLE_SPACING = 7.97

RECT_LENGTH = 20
OFFSET = 30

STRIP_L = length
x_positions = [-length/2 + OFFSET, length/2 - OFFSET]
clearance = RECT_LENGTH/2 + 1

N_HOLES = int((length - STRIP_W) // HOLE_SPACING)
all_xs = [(i - (N_HOLES - 1)/2) * HOLE_SPACING for i in range(N_HOLES)]
hole_xs = [hx for hx in all_xs if all(abs(hx - x) > clearance for x in x_positions)]

with BuildPart() as strip:
    Box(STRIP_L, STRIP_W, STRIP_H, align=(Align.CENTER,)*3)
    fillet(strip.edges().filter_by(Axis.Y), radius=1.5)
    hole_plane = Plane(origin=(0,0,0), x_dir=(1,0,0), z_dir=(0,1,0))
    with Locations(hole_plane):
        for hx in hole_xs:
            with Locations((hx, 0, 0)):
                Hole(radius=HOLE_D/2, depth=STRIP_W)

show(strip.part, names=["strip"])
export_stl(strip.part, "strip.stl")