#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460): mapa de metrô da
cobertura da demo; o GIF acende as estações cobertas uma a uma."""
from PIL import Image, ImageDraw, ImageFont
import os

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 820, 460


def fonte(tam, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for n in nomes:
        if os.path.exists(n):
            return ImageFont.truetype(n, tam)
    return ImageFont.load_default()


# (arquivo, pct, cor, hits por linha — dados reais da demo)
LINHAS = [
    ("src/pagamento.py — 40.0%", (230, 57, 70), [14, 14, 9, 5, 0, 0, 0, 0, 0, 0]),
    ("src/relatorio.py — 62.5%", (42, 157, 143), [3, 3, 0, 3, 3, 3, 0, 0]),
    ("src/util.py — 100.0%", (67, 97, 238), [22, 22, 18, 4, 22]),
]


def cena(quadro=99):
    img = Image.new("RGB", (W, H), (13, 27, 42))
    d = ImageDraw.Draw(img)
    d.text((410, 42), "ARA 705 · Cobertura Viva", font=fonte(30, True),
           fill=(224, 231, 255), anchor="mm")
    d.text((410, 76), "linhas 60.9% · ramos 83.3% · funções 80.0% — estação apagada = nunca executada",
           font=fonte(15), fill=(142, 166, 193), anchor="mm")
    acesas = 0
    for i, (nome, cor, hits) in enumerate(LINHAS):
        y = 150 + i * 96
        d.text((56, y - 34), nome, font=fonte(16, True), fill=(224, 231, 255))
        d.line([70, y, 750, y], fill=cor, width=7)
        for j, h in enumerate(hits):
            x = 90 + round(j * 640 / max(len(hits) - 1, 1))
            acende = h > 0 and acesas < quadro
            if h > 0:
                acesas += 1
            d.ellipse([x - 13, y - 13, x + 13, y + 13],
                      fill=cor if acende else (13, 27, 42),
                      outline=(224, 231, 255), width=3)
    d.text((410, 432), "mapa local em 127.0.0.1:7050 — nenhum LCOV sai da máquina",
           font=fonte(14), fill=(142, 166, 193), anchor="mm")
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena().save(os.path.join(RAIZ, "assets", "print.png"))
    # 14 estações cobertas acendem ao longo de 12 quadros
    quadros = [cena(round(q * 14 / 11)) for q in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=200, loop=0)
    print("print.png e demo.gif gerados")


if __name__ == "__main__":
    main()
