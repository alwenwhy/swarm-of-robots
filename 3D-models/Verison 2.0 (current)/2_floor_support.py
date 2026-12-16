from build123d import *
from ocp_vscode import show

with BuildPart() as support:
    Box(8.5, 20, 20)
    fillet(support.edges().filter_by(Axis.Z), radius=2)
    Hole(radius=1.5)

show(support.part)
export_stl(support.part, "2_floor_support.stl")