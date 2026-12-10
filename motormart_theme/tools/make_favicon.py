"""Draws the MotorMart favicon: an alloy wheel with a red brake caliper.

Run from the module folder:  python3 tools/make_favicon.py   (needs Pillow)
The output, static/src/img/favicon.png, is committed to the repository.
"""
from math import cos, radians, sin

from PIL import Image, ImageDraw

SIZE = 256
SCALE = 4  # draw 4x larger, then shrink, to get smooth edges
ASPHALT, WHITE, RED, AMBER = '#16181D', '#FFFFFF', '#D7262E', '#F2A900'

image = Image.new('RGBA', (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)


def circle(radius, colour):
    low, high = (128 - radius) * SCALE, (128 + radius) * SCALE
    draw.ellipse([low, low, high, high], fill=colour)


def point(radius, angle):
    """Position at `radius` from the centre; 0 degrees is to the right."""
    return ((128 + radius * cos(radians(angle))) * SCALE,
            (128 + radius * sin(radians(angle))) * SCALE)


# Background square
draw.rounded_rectangle([0, 0, SIZE * SCALE - 1, SIZE * SCALE - 1], 40 * SCALE, fill=ASPHALT)
# Rim: white disc with a dark centre leaves a thick ring
circle(108, WHITE)
circle(84, ASPHALT)
# Brake caliper: a red arc visible behind the spokes
box = [(128 - 78) * SCALE, (128 - 78) * SCALE, (128 + 78) * SCALE, (128 + 78) * SCALE]
draw.arc(box, start=-65, end=35, fill=RED, width=30 * SCALE)
# Five spokes, the first pointing straight up
for spoke in range(5):
    angle = -90 + spoke * 72
    draw.polygon([point(20, angle - 50), point(90, angle - 8),
                  point(90, angle + 8), point(20, angle + 50)], fill=WHITE)
# Hub cap
circle(32, WHITE)
circle(14, AMBER)

image.resize((SIZE, SIZE), Image.LANCZOS).save('static/src/img/favicon.png')
