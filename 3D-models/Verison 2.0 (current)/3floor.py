from build123d import *
from ocp_vscode import show

unit_size = 8.0
unit_height = 9.6
length = unit_size * 18.75  
width = unit_size * 9        
height = unit_height        

CORNER_OFFSET = 4      
HOLE_RADIUS = 1.7      

POST_HEIGHT = 37.0     
POST_SIZE = 8.0 
POST_HOLE = 3.4      
POST_FILLET_R = 1.5  


CAM_HOLE_RADIUS = 2.7  

BOARD_LENGTH = 85.0
BOARD_WIDTH = 49.0
MOUNT_OFFSET_X = 3.5
MOUNT_OFFSET_Y = 6.0
MOUNT_HOLE_RADIUS = 1

with BuildPart() as assembly:


    with BuildPart() as platform:
        Box(length, width, height)
        fillet(platform.edges().filter_by(Axis.Z), radius=2)

        corner_positions = [
            (-length / 2 + CORNER_OFFSET, -width / 2 + CORNER_OFFSET),
            (length / 2 - CORNER_OFFSET, -width / 2 + CORNER_OFFSET),
            (-length / 2 + CORNER_OFFSET, width / 2 - CORNER_OFFSET),
            (length / 2 - CORNER_OFFSET, width / 2 - CORNER_OFFSET),
        ]
        
        for cx, cy in corner_positions:
            with Locations((cx, cy, height / 2)):
                Hole(radius=HOLE_RADIUS, depth=height)

        with Locations((-length/4 - length/10, 0, height / 2)):
            Hole(radius=CAM_HOLE_RADIUS, depth=height)


        mount_positions = [
            (-BOARD_LENGTH / 2 + MOUNT_OFFSET_X + 16+12, -BOARD_WIDTH / 2 + MOUNT_OFFSET_Y -2.5 -3.5),
            (BOARD_LENGTH / 2 - MOUNT_OFFSET_X + 8 , -BOARD_WIDTH / 2 + MOUNT_OFFSET_Y - 2.5 -3.5),
            (BOARD_LENGTH / 2 - MOUNT_OFFSET_X + 8 , -BOARD_WIDTH / 2 + MOUNT_OFFSET_Y - 2.5 +2.5),
            (-BOARD_LENGTH / 2 + MOUNT_OFFSET_X + 16+12, BOARD_WIDTH / 2 - MOUNT_OFFSET_Y + 2.5 +3.5),
            (-BOARD_LENGTH / 2 + MOUNT_OFFSET_X + 16+12, BOARD_WIDTH / 2 - MOUNT_OFFSET_Y + 2.5 -2.5),
            (BOARD_LENGTH / 2 - MOUNT_OFFSET_X + 8 , BOARD_WIDTH / 2 - MOUNT_OFFSET_Y + 2.5+3.5),
        ]

        for mx, my in mount_positions:
            with Locations((mx, my, height / 2)):
                Hole(radius=MOUNT_HOLE_RADIUS, depth=height)

    insert(platform.part)

    for cx, cy in corner_positions:
        with BuildPart() as post_builder:
            with Locations((cx, cy, -height / 2)):
                Box(
                    POST_SIZE, POST_SIZE, POST_HEIGHT,
                    align=(Align.CENTER, Align.CENTER, Align.MAX)
                )
                Hole(
                    radius=POST_HOLE / 2, 
                    depth=POST_HEIGHT
                )

            fillet(
                post_builder.edges().filter_by(GeomType.LINE).filter_by(Axis.Z), 
                radius=POST_FILLET_R
            )
        
        add(post_builder.part)

show(assembly.part)
export_stl(assembly.part, "3rd_floor_final.stl")