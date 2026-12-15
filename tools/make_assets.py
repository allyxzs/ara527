#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) com PIL.

Desenha o mesmo objeto da UI: passaporte aberto com carimbos e bilhete.
O carimbo do Porto 'cai' ao longo dos quadros do GIF.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 820, 460


def fonte(tamanho, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for n in nomes:
        if os.path.exists(n):
            return ImageFont.truetype(n, tamanho)
    return ImageFont.load_default()


def carimbo(d, cx, cy, cor, linhas, escala=1.0):
    r = int(62 * escala)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=cor, width=3)
    d.ellipse([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], outline=cor, width=1)
    y = cy - 26
    for texto, tam, neg in linhas:
        f = fonte(tam, neg)
        larg = d.textlength(texto, font=f)
        d.text((cx - larg / 2, y), texto, font=f, fill=cor)
        y += tam + 5


def cena(queda=1.0):
    """queda: 0..1 progresso do carimbo do Porto caindo."""
    img = Image.new("RGB", (W, H), (43, 45, 66))
    d = ImageDraw.Draw(img)
    # capa
    d.rounded_rectangle([40, 30, 300, 430], 12, fill=(20, 33, 61))
    # avião desenhado à mão (sem depender de glifo de emoji)
    d.ellipse([128, 62, 212, 146], outline=(232, 200, 114), width=3)
    d.polygon([(150, 118), (196, 82), (202, 88), (168, 112), (186, 112), (178, 124), (158, 118)], fill=(232, 200, 114))
    d.text((62, 160), "PASSAPORTE", font=fonte(27, True), fill=(232, 200, 114))
    d.text((78, 205), "ARA 527 · Viagens", font=fonte(16), fill=(185, 198, 221))
    d.text((70, 235), "do voo ao roteiro,\nguardado na sua máquina", font=fonte(14), fill=(185, 198, 221))
    d.rectangle([70, 320, 270, 356], outline=(232, 200, 114))
    d.text((95, 329), "Nº 5270 · LOCAL", font=fonte(15), fill=(232, 200, 114))
    # páginas pautadas
    d.rounded_rectangle([306, 30, 786, 430], 12, fill=(253, 246, 227))
    for y in range(70, 425, 32):
        d.line([320, y, 772, y], fill=(239, 227, 194))
    d.text((330, 48), "Portugal em março (exemplo)", font=fonte(22, True), fill=(29, 53, 87))
    d.text((330, 80), "10 dias · 9 noites · 16.417 km · total R$ 8.365,00", font=fonte(15), fill=(90, 90, 90))
    carimbo(d, 420, 200, (69, 123, 157),
            [("SÃO PAULO", 12, False), ("→ LISBOA", 15, True), ("2027-03-10", 12, False)])
    # carimbo caindo: desce e encolhe até assentar
    cy = int(120 + 80 * queda)
    escala = 1.25 - 0.25 * queda
    carimbo(d, 580, cy, (157, 28, 40),
            [("LISBOA", 12, False), ("→ PORTO", 15, True), ("2027-03-15", 12, False)], escala)
    carimbo(d, 715, 200, (20, 102, 92),
            [("PORTO", 12, False), ("→ S. PAULO", 14, True), ("2027-03-19", 12, False)])
    # bilhete
    d.rectangle([330, 300, 762, 352], fill=(255, 255, 255), outline=(150, 150, 150))
    d.rectangle([330, 300, 342, 352], fill=(230, 57, 70))
    d.text((356, 312), "EMBARQUE  São Paulo → Lisboa", font=fonte(15), fill=(34, 34, 34))
    d.text((356, 332), "2027-03-10   PORTÃO 527   ASSENTO LOCAL", font=fonte(13), fill=(90, 90, 90))
    d.text((330, 375), "Aviso: passaporte vence 135 dias após o retorno", font=fonte(14), fill=(160, 90, 20))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(1.0).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(q / 11) for q in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
