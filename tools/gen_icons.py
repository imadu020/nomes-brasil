#!/usr/bin/env python3
"""Gera favicons, ícones PWA e a imagem OG do Nomes do Brasil (PIL).
Cor da marca: verde-Brasil duro #009739 sobre branco puro."""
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


def icon(size):
    img = Image.new("RGB", (size, size), GREEN)
    d = ImageDraw.Draw(img)
    f = font(int(size * 0.62))
    d.text((size / 2, size / 2), "N", font=f, fill=WHITE, anchor="mm")
    return img


for name, size in [("favicon-16.png", 16), ("favicon-32.png", 32),
                   ("apple-touch-icon.png", 180), ("icon-192.png", 192),
                   ("icon-512.png", 512)]:
    icon(size).save(os.path.join(ROOT, name))

# OG 1200x630
og = Image.new("RGB", (1200, 630), WHITE)
d = ImageDraw.Draw(og)
d.rectangle([0, 0, 1200, 26], fill=GREEN)
d.rectangle([0, 604, 1200, 630], fill=GREEN)
d.rounded_rectangle([70, 90, 230, 250], radius=28, fill=GREEN)
d.text((150, 170), "N", font=font(120), fill=WHITE, anchor="mm")
d.text((270, 130), "Nomes do Brasil", font=font(74), fill=INK)
d.text((272, 225), "Significado dos nomes", font=font(46), fill=GREEN)
d.text((70, 330), "Origem, variantes e nomes parecidos de mais de 900 nomes —", font=font(34), fill=INK)
d.text((70, 380), "com a etimologia de verdade e os nomes mais registrados", font=font(34), fill=INK)
d.text((70, 430), "nos cartórios do Brasil (Arpen-Brasil, 2025).", font=font(34), fill=INK)
d.text((70, 520), "nomes-brasil.pages.dev", font=font(30), fill=GREEN)
og.save(os.path.join(ROOT, "assets", "og.png"))
print("icons + og.png OK")
