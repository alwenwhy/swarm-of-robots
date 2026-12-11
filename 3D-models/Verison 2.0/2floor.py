from build123d import *
from ocp_vscode import show

unit_size = 8.0
unit_height = 9.6
OFFSET = 30
length = unit_size * 18.75   
width = unit_size * 9          
height = unit_height          

SLOT_X = 3.4
SLOT_Y = 15.2
SLOT_DEPTH = height
side_x = -length / 2 + OFFSET - 21.9
side_x_right = length / 2 - OFFSET + 22

RECT_WIDTH = 7
SCREW_Y_INSET = 1
x_positions = [-length / 2 + OFFSET, length / 2 - OFFSET]  
y_base = width / 2 - RECT_WIDTH / 2 

SUPPORT_W = 8.5
SUPPORT_D = 20
SUPPORT_H = 20

CBORE_R = 6.5/2
CBORE_DEPTH = 1.5
X_OFFSET = 3

RED_SMALL_X1 = length / 2 - OFFSET + 8 - 15 + 5
RED_SMALL_X2 = length / 2 - OFFSET + 18 - 3 + 5
RED_SMALL_Y1 = -width / 4 - 5 
RED_SMALL_Y2 = width / 4 + 6

RED_BIG_X1 = -length / 2 + OFFSET + 8 - 15 - 8 - 8 + 4
RED_BIG_X2 = -length / 2 + OFFSET + 18 - 3 - 8 + 5
RED_BIG_Y1 = -width / 4 - 5 - 3.5
RED_BIG_Y2 = width / 4 + 6 + 3.5

PCB_X1 = -10 + 23 - 46 + 5
PCB_X2 = 10 + 23 + 5
PCB_Y1 = -7.5 - 15.25 
PCB_Y2 = 7.5 + 15.25

CORNER_HOLE_RADIUS = 3.0 / 2 
CORNER_OFFSET = 4  

with BuildPart() as assembly:
    with BuildPart() as platform:
        Box(length, width, height)
        fillet(platform.edges().filter_by(Axis.Z), radius=2)
        
        with BuildSketch(Plane.XY.offset(height / 2)):
            with Locations((side_x - 3, 0)):
                Rectangle(SLOT_X, SLOT_Y, align=(Align.CENTER, Align.CENTER))
        extrude(amount=-SLOT_DEPTH, mode=Mode.SUBTRACT)

        for hx in x_positions + [0]:
            hx_adj = (hx - X_OFFSET if hx < 0 else hx + X_OFFSET) if hx != 0 else hx
            for hy_sign in (-1, 1):
                hy_base = hy_sign * y_base        
                hy_adj = hy_base - hy_sign * SCREW_Y_INSET 
                with Locations((hx_adj, hy_adj, height / 2)):
                    Cylinder(CBORE_R, CBORE_DEPTH,
                             align=(Align.CENTER, Align.CENTER, Align.MAX),
                             mode=Mode.SUBTRACT)

        with Locations((side_x_right, 0, height / 2)):
            Cylinder(CBORE_R, CBORE_DEPTH,
                     align=(Align.CENTER, Align.CENTER, Align.MAX),
                     mode=Mode.SUBTRACT)

        for rx in [RED_SMALL_X1, RED_SMALL_X2]:
            for ry in [RED_SMALL_Y1, RED_SMALL_Y2]:
                with Locations((rx, ry, height / 2)):
                    Hole(radius=1.0, depth=height)

        for rx in [RED_BIG_X1, RED_BIG_X2]:
            for ry in [RED_BIG_Y1, RED_BIG_Y2]:
                with Locations((rx, ry, height / 2)):
                    Hole(radius=1.5, depth=height)

        for px in [PCB_X1, PCB_X2]:
            for py in [PCB_Y1, PCB_Y2]:
                with Locations((px, py, height / 2)):
                    Hole(radius=1.0, depth=height)

        corner_positions = [
            (-length / 2 + CORNER_OFFSET, -width / 2 + CORNER_OFFSET),
            (length / 2 - CORNER_OFFSET, -width / 2 + CORNER_OFFSET),  
            (-length / 2 + CORNER_OFFSET, width / 2 - CORNER_OFFSET),
            (length / 2 - CORNER_OFFSET, width / 2 - CORNER_OFFSET),  
        ]
        
        for cx, cy in corner_positions:
            with Locations((cx, cy, height / 2)):
                Hole(radius=CORNER_HOLE_RADIUS, depth=height)

    insert(platform.part)

    for hx in x_positions + [0]:
        hx_adj = (hx - X_OFFSET if hx < 0 else hx + X_OFFSET) if hx != 0 else hx
        for hy_sign in (-1, 1):
            hy_base = hy_sign * y_base        
            hy_adj = hy_base - hy_sign * SCREW_Y_INSET 
            
            z_pos = -height / 2
            
            with Locations((hx_adj, hy_adj, z_pos)):
                Box(SUPPORT_W, SUPPORT_D, SUPPORT_H,
                    rotation=(0, 0, 90), 
                    align=(Align.CENTER, Align.CENTER, Align.MAX),
                    mode=Mode.ADD)
                Hole(radius=1.5, depth=SUPPORT_H)


    with Locations((side_x_right, 0, -height / 2)):
        Box(SUPPORT_W, SUPPORT_D, SUPPORT_H,
            rotation=(0, 0, 0), 
            align=(Align.CENTER, Align.CENTER, Align.MAX),
            mode=Mode.ADD)
        Hole(radius=1.5, depth=SUPPORT_H)

show(assembly.part)
export_stl(assembly.part, "2nd_floor_with_supports.stl")