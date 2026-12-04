from build123d import *
from ocp_vscode import show

unit_size = 8.0
plate_height = 3.2

with BuildPart() as lid:
    length = unit_size * 16.75
    width = unit_size * 6
    height = plate_height
    Box(length, width, height)
    
    roundable_edges = lid.edges().filter_by(Axis.Z)
    fillet(roundable_edges, radius=2)

show(lid.part)