#!/usr/bin/env python3
"""Figure 1 (revision 1): adds unit, sample-size and source notes to each panel of the submitted Figure 1 image
(national MoALD statistics as plotted in the submitted version). Usage: python scripts/05t_figure1_notes.py in.png out.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-regular.otf", 44)
for y, t in ((128, "Unit: colonies (thousand); n = 15 FY; national totals; source: MoALD [5,6]"),
             (1503, "Unit: metric tons (t); n = 15 FY; national totals; source: MoALD [5,6]"),
             (3000, "Unit: NPR million; n = 5 FY; HS 0409 import minus export value; source: MoALD [6]")):
    d.text((W - 125 - d.textlength(t, font=f), y - 26), t, font=f, fill=(82, 81, 78))
im.save(sys.argv[2])
