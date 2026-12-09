"""Make the English copy of the before/after meme (the Chinese original stays for the Mandarin deck).
Each Chinese label is covered by a black rounded patch with yellow English text, in the meme's own style."""
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = 'assets/img/meme-before-after.webp', 'assets/img/meme-before-after-en.webp'
BLACK = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
Y = (255, 230, 0)
im = Image.open(SRC).convert('RGB'); d = ImageDraw.Draw(im)
def label(box, text, size, pad=0, r=16):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 - pad, y0 - pad, x1 + pad, y1 + pad), r, fill=(0, 0, 0))
    f = ImageFont.truetype(BLACK, size)
    l, t, rr, b = d.textbbox((0, 0), text, font=f)
    d.text(((x0 + x1 - (rr - l)) / 2 - l, (y0 + y1 - (b - t)) / 2 - t), text, font=f, fill=Y)
label((186, 32, 1276, 170), 'BEFORE AI  vs  AFTER AI', 76, r=10)      # title, on the black brush stroke
label((196, 230, 582, 310), 'BEFORE AI', 58, r=34)                    # left header pill
label((892, 230, 1278, 310), 'AFTER AI', 58, r=34)                    # right header pill
for box, t, s in [((56, 604, 306, 664), 'Staff on leave', 30), ((56, 676, 196, 722), 'High costs', 24),
                  ((200, 716, 416, 766), 'Wrong stock', 30), ((86, 790, 312, 856), 'Slow work', 36),
                  ((246, 884, 440, 936), "Can't hire", 30)]:
    label(box, t, s, pad=4, r=12)
label((436, 588, 610, 668), 'BOSS', 50, pad=4, r=14)                  # left: the boss gets beaten
label((820, 598, 1010, 692), 'BOSS', 56, pad=4, r=14)                 # right: the boss holds the whip
im.save(OUT, 'WEBP', quality=90)
print(OUT)
