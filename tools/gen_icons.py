#!/usr/bin/env python3
"""Gera a imagem OG do Nomes do Brasil (PIL).

Os ícones (favicon/PWA) vêm de assets/logo.svg via
~/workspace/product-hunt-launch/logo-programme/render_icons.py.
Marca: etiqueta verde-Brasil #009739 com canto cortado, furo de etiqueta
e "N" branco em negrito — mesma geometria do logo.svg.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GREEN = (0, 151, 57)
WHITE = (255, 255, 255)
INK = (18, 33, 26)


def font(size, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
              else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def tag_mark(size):
    """A marca da etiqueta em `size`x`size` (RGBA, fundo transparente)."""
    s = size / 64.0
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2 * s, 2 * s, 62 * s, 62 * s], radius=14 * s,
                        fill=GREEN + (255,))
    # canto superior direito cortado (diagonal da etiqueta)
    d.polygon([(38 * s, 0), (64 * s, 0), (64 * s, 26 * s)], fill=(0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # furo da etiqueta
    d.ellipse([(44 * s, 13 * s), (50 * s, 19 * s)], fill=WHITE + (255,))
    d.text((28 * s, 33 * s), "N", font=font(int(38 * s)), fill=WHITE + (255,),
           anchor="mm")
    return img


# OG 1200x630
og = Image.new("RGB", (1200, 630), WHITE)
d = ImageDraw.Draw(og)
mark = tag_mark(160)
og.paste(mark, (70, 90), mark)
d.rectangle([0, 0, 1200, 26], fill=GREEN)
d.rectangle([0, 604, 1200, 630], fill=GREEN)
d.text((270, 130), "Nomes do Brasil", font=font(74), fill=INK)
d.text((272, 225), "Significado dos nomes", font=font(46), fill=GREEN)
d.text((70, 330), "Origem, variantes e nomes parecidos de mais de 900 nomes —", font=font(34), fill=INK)
d.text((70, 380), "com a etimologia de verdade e os nomes mais registrados", font=font(34), fill=INK)
d.text((70, 430), "nos cartórios do Brasil (Arpen-Brasil, 2025).", font=font(34), fill=INK)
d.text((70, 520), "nomes-brasil.pages.dev", font=font(30), fill=GREEN)
og.save(os.path.join(ROOT, "assets", "og.png"))
print("og.png OK")
