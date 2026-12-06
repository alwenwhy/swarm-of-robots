from build123d import *
from ocp_vscode import show

thickness   = 3.2   
base_width  = 20.0  
bar_depth   = 3.2  
stem_width  = 3.2   
stem_length = 12.0 

total_h = bar_depth + stem_length
y_top = total_h / 2
y_bar_bottom = y_top - bar_depth
y_bottom = -total_h / 2

with BuildPart() as t_part:
    with BuildSketch(Plane.XY):
        with Locations((0, y_top - bar_depth / 2)):
            Rectangle(base_width, bar_depth, align=(Align.CENTER, Align.CENTER))
        with Locations((0, (y_bottom + y_bar_bottom) / 2)):
            Rectangle(stem_width, y_bar_bottom - y_bottom, align=(Align.CENTER, Align.CENTER))
    extrude(amount=thickness, dir=(0, 0, 1))

show(t_part.part, names=["T-bracket"])
export_stl(t_part.part, "t_bracket.stl")