from build123d import *
from ocp_vscode import show

LENGTH = 20
PIN_WIDTH = 5.8
PIN_HEIGHT = 3.8
PIN_RADIUS = 1
AXIS_DIAMETER = 5.2
CROSS_ARM_WIDTH = 2
CROSS_ARM_LENGTH = AXIS_DIAMETER / 2

with BuildPart() as adapter:
    Cylinder(radius=AXIS_DIAMETER/2 + 1.5, height=LENGTH, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with BuildSketch(Plane.XY.offset(-0.1)):
        with BuildLine() as rect:
            Line((-PIN_WIDTH/2, -PIN_HEIGHT/2), (PIN_WIDTH/2, -PIN_HEIGHT/2))
            Line((PIN_WIDTH/2, -PIN_HEIGHT/2), (PIN_WIDTH/2, PIN_HEIGHT/2))
            Line((PIN_WIDTH/2, PIN_HEIGHT/2), (-PIN_WIDTH/2, PIN_HEIGHT/2))
            Line((-PIN_WIDTH/2, PIN_HEIGHT/2), (-PIN_WIDTH/2, -PIN_HEIGHT/2))
        make_face()
        fillet(rect.vertices(), radius=PIN_RADIUS)
    extrude(amount=LENGTH/2, mode=Mode.SUBTRACT)
    
    with BuildSketch(Plane.XY.offset(LENGTH - 10)):
        with BuildLine() as cross:
            Line((-CROSS_ARM_LENGTH, -CROSS_ARM_WIDTH/2), (-CROSS_ARM_WIDTH/2, -CROSS_ARM_WIDTH/2))
            Line((-CROSS_ARM_WIDTH/2, -CROSS_ARM_WIDTH/2), (-CROSS_ARM_WIDTH/2, -CROSS_ARM_LENGTH))
            Line((-CROSS_ARM_WIDTH/2, -CROSS_ARM_LENGTH), (CROSS_ARM_WIDTH/2, -CROSS_ARM_LENGTH))
            Line((CROSS_ARM_WIDTH/2, -CROSS_ARM_LENGTH), (CROSS_ARM_WIDTH/2, -CROSS_ARM_WIDTH/2))
            Line((CROSS_ARM_WIDTH/2, -CROSS_ARM_WIDTH/2), (CROSS_ARM_LENGTH, -CROSS_ARM_WIDTH/2))
            Line((CROSS_ARM_LENGTH, -CROSS_ARM_WIDTH/2), (CROSS_ARM_LENGTH, CROSS_ARM_WIDTH/2))
            Line((CROSS_ARM_LENGTH, CROSS_ARM_WIDTH/2), (CROSS_ARM_WIDTH/2, CROSS_ARM_WIDTH/2))
            Line((CROSS_ARM_WIDTH/2, CROSS_ARM_WIDTH/2), (CROSS_ARM_WIDTH/2, CROSS_ARM_LENGTH))
            Line((CROSS_ARM_WIDTH/2, CROSS_ARM_LENGTH), (-CROSS_ARM_WIDTH/2, CROSS_ARM_LENGTH))
            Line((-CROSS_ARM_WIDTH/2, CROSS_ARM_LENGTH), (-CROSS_ARM_WIDTH/2, CROSS_ARM_WIDTH/2))
            Line((-CROSS_ARM_WIDTH/2, CROSS_ARM_WIDTH/2), (-CROSS_ARM_LENGTH, CROSS_ARM_WIDTH/2))
            Line((-CROSS_ARM_LENGTH, CROSS_ARM_WIDTH/2), (-CROSS_ARM_LENGTH, -CROSS_ARM_WIDTH/2))
        make_face()
    extrude(amount=LENGTH/2, mode=Mode.SUBTRACT)

show(adapter.part)
export_stl(adapter.part, "adapter.stl")