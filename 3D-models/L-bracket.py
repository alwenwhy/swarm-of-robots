from build123d import *
from ocp_vscode import show

T = 15        
W = 15      
L1 = 108        #для себя - одна единица - 12 мм
L2 = 81 
HOLE_D = 4.3     
SPACING = 12 
R = T / 2    

with BuildPart() as bracket:
    with BuildSketch() as profile:
        with BuildLine() as outer:
            Line((0, 0), (L1, 0))
            Line((L1, 0), (L1, L2))
            Line((L1, L2), (L1 - T, L2))
            Line((L1 - T, L2), (L1 - T, T))
            Line((L1 - T, T), (0, T))
            Line((0, T), (0, 0))
        make_face()
        fillet(profile.vertices(), radius=R)
    
    extrude(amount=W, mode=Mode.ADD)
    
    n1 = int((L1 - T) // SPACING) + 1
    for i in range(n1):
        x_pos = T/2 + i * SPACING
        with Locations((x_pos, T/2, 0)):
            Hole(radius=HOLE_D/2, depth=W)

    n2 = int((L2 - T) // SPACING) + 1
    for i in range(1, n2):
        z_pos = T/2 + i * SPACING
        with Locations((L1 - T/2, z_pos, 0)):
            Hole(radius=HOLE_D/2, depth=W)

show(bracket.part)