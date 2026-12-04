from build123d import *
from ocp_vscode import show

unit_size = 8.0
unit_height = 9.6

RECT_LENGTH = 20
RECT_WIDTH = 7
RECT_HEIGHT = 22
OFFSET = 30

with BuildPart() as lid:
    length = unit_size * 16.75
    width = unit_size * 6
    height = unit_height
    Box(length, width, height)
    
    x_positions = [-length/2 + OFFSET, length/2 - OFFSET]
    y_positions = [-width/2 + RECT_WIDTH/2, width/2 - RECT_WIDTH/2]
    
    for x in x_positions:
        for y in y_positions:
            with Locations((x, y, -height/2)):  # <-- сдвиг на нижнюю грань пластины
                Box(RECT_LENGTH, RECT_WIDTH, RECT_HEIGHT,
                    align=(Align.CENTER, Align.CENTER, Align.MAX),  # растут вниз
                    mode=Mode.ADD)
    
    roundable_edges = lid.edges().filter_by(Axis.Z)
    fillet(roundable_edges, radius=2)

show(lid.part)