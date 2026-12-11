"""Make the logo for dark backgrounds: dark lettering becomes light, red stays.

Run:  python3 motormart_theme/tools/make_dark_logo.py <original logo file>
"""
import sys
from pathlib import Path

from PIL import Image

image = Image.open(sys.argv[1]).convert('RGBA')
pixels = image.load()
for y in range(image.height):
    for x in range(image.width):
        r, g, b, a = pixels[x, y]
        if r - max(g, b) > 60:      # the red parts: leave as they are
            continue
        if r > 235 and g > 235 and b > 235:  # white background: make see-through
            pixels[x, y] = (255, 255, 255, 0)
        else:                       # dark or grey lettering: flip the lightness
            light = min(255, 285 - (r + g + b) // 3)
            pixels[x, y] = (light, light, light, a)
target = Path(__file__).resolve().parent.parent / 'static/src/img/logo_dark.png'
image.save(target)
print(target, image.size)
