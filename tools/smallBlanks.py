"""Small copies of the blank aircraft images for the gallery thumbnails: admin/aircraft/tails/s-<TYPE>.png, 1088 px wide
(the gallery works at 0.5 x the full size anyway), 256 colours with alpha. The frame loads them only for thumbnails; the full images stay for the display."""
import glob, os
from PIL import Image
D = os.path.join(os.path.dirname(__file__), '..', 'admin', 'aircraft')
for f in sorted(glob.glob(os.path.join(D, '[A-Z0-9][A-Z0-9][A-Z0-9]*.png'))):
    t = os.path.basename(f)[:-4]
    im = Image.open(f).convert('RGBA'); w = 1088; h = round(w * im.size[1] / im.size[0])
    im.resize((w, h), Image.LANCZOS).quantize(256, method=Image.FASTOCTREE, dither=Image.FLOYDSTEINBERG).save(os.path.join(D, 'tails', 's-%s.png' % t), optimize=True)
