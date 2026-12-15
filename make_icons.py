# Fabrique les icones Android a partir de icon.png
import os, sys
from PIL import Image, ImageDraw

SRC = sys.argv[1] if len(sys.argv) > 1 else 'icon.png'
RES = sys.argv[2] if len(sys.argv) > 2 else 'android/app/src/main/res'

src = Image.open(SRC).convert('RGB')
bb = src.convert('L').point(lambda v: 255 if v > 25 else 0).getbbox()
x0, y0, x1, y1 = bb
s = min(x1 - x0, y1 - y0)
tile = src.crop((x0, y0, x0 + s, y0 + s))
inset = int(s * 0.09)
art = tile.crop((inset, inset, s - inset, s - inset))

# couleur de fond de l'icone adaptative : moyenne du bord de l'illustration
edge = art.resize((16, 16), Image.LANCZOS)
px = [edge.getpixel((i, j)) for i in range(16) for j in range(16) if i in (0, 15) or j in (0, 15)]
r = sum(p[0] for p in px) // len(px)
g = sum(p[1] for p in px) // len(px)
b = sum(p[2] for p in px) // len(px)
BG = '#%02x%02x%02x' % (int(r * 0.6), int(g * 0.6), int(b * 0.7))

def rounded(img, frac=0.235):
    n = img.size[0]
    m = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, n * 4 - 1, n * 4 - 1), radius=int(n * 4 * frac), fill=255)
    m = m.resize((n, n), Image.LANCZOS)
    out = img.convert('RGBA')
    out.putalpha(m)
    return out

def circle(img):
    n = img.size[0]
    m = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
    m = m.resize((n, n), Image.LANCZOS)
    out = img.convert('RGBA')
    out.putalpha(m)
    return out

sizes = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}
done = 0
for d, (leg, fg) in sizes.items():
    folder = os.path.join(RES, 'mipmap-' + d)
    if not os.path.isdir(folder):
        continue
    small = tile.resize((leg, leg), Image.LANCZOS)
    rounded(small).save(os.path.join(folder, 'ic_launcher.png'))
    circle(small).save(os.path.join(folder, 'ic_launcher_round.png'))
    canvas = Image.new('RGBA', (fg, fg), (0, 0, 0, 0))
    k = int(fg * 72 / 108)
    canvas.paste(art.resize((k, k), Image.LANCZOS).convert('RGBA'), ((fg - k) // 2, (fg - k) // 2))
    canvas.save(os.path.join(folder, 'ic_launcher_foreground.png'))
    done += 1

values = os.path.join(RES, 'values')
os.makedirs(values, exist_ok=True)
with open(os.path.join(values, 'ic_launcher_background.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">%s</color>\n</resources>\n' % BG)
print('icones ecrites pour', done, 'densites, fond', BG)
