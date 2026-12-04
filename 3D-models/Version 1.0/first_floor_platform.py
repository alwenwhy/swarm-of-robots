from build123d import *
from ocp_vscode import show

unit_size = 8.0
unit_height = 9.6

PLATFORM_LENGTH = unit_size * 17.25  
PLATFORM_WIDTH = unit_size * 6.5    
PLATFORM_HEIGHT = 20


PROTRUSION_WIDTH = unit_size * 2    
PROTRUSION_HEIGHT = unit_height    
PROTRUSION_LENGTH = unit_size * 2   

spacing = PLATFORM_LENGTH / 5
protrusion_positions = [
    -PLATFORM_LENGTH/2 + spacing,
    -PLATFORM_LENGTH/2 + spacing * 2,
    -PLATFORM_LENGTH/2 + spacing * 3,
    -PLATFORM_LENGTH/2 + spacing * 4,
]

with BuildPart() as part:

    Box(PLATFORM_LENGTH, PLATFORM_WIDTH, PLATFORM_HEIGHT)
    
    with BuildPart(Location((0, 0, 0)), mode=Mode.SUBTRACT):
        Box(unit_size * 15.75, unit_size * 5, PLATFORM_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.CENTER))
    

    for x_pos in protrusion_positions:
        with BuildPart(Location((x_pos, PLATFORM_WIDTH/2 + PROTRUSION_WIDTH/2, -5))):
            Box(PROTRUSION_LENGTH, PROTRUSION_WIDTH, PROTRUSION_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MIN))

    for x_pos in protrusion_positions:
        with BuildPart(Location((x_pos, -PLATFORM_WIDTH/2 - PROTRUSION_WIDTH/2, -5))):
            Box(PROTRUSION_LENGTH, PROTRUSION_WIDTH, PROTRUSION_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MIN))
 
    roundable_edges = part.edges().filter_by(Axis.Z)
    fillet(roundable_edges, radius=2)

show(part.part)