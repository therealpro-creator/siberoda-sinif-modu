"""Siber Oda · Sınıf Modu — akıllı tahtada, öğretmen yönetimli sınıf etkinliği.

Masaüstünde:   python sinif_modu/main.py
Tarayıcı için: python -X utf8 araclar/sinif_modu_web.py  (pygbag bu dosyadaki async döngüyü ister)
"""
import asyncio
import os
import traceback

import pygame

from arayuz import GENISLIK, YUKSEKLIK, Yazilar
from ekranlar import SinifModu, hata_ciz
from kart_paketi import KartPaketiHatasi, yukle

KART_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kartlar.json")


async def main():
    pygame.init()
    ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
    pygame.display.set_caption("Siber Oda · Sınıf Modu")
    try:
        mod, hata = SinifModu(yukle(KART_DOSYASI)), None
    except (KartPaketiHatasi, OSError) as e:
        mod, hata = None, str(e)
    yazilar = Yazilar()
    saat = pygame.time.Clock()
    calisiyor = True
    gecen = 0.0
    while calisiyor:
        try:
            if mod:
                mod.guncelle(gecen)
            for olay in pygame.event.get():
                if olay.type == pygame.QUIT:
                    calisiyor = False
                elif mod and olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
                    # Dokunmatik tahtada parmak dokunuşu da sol tık olarak gelir.
                    mod.dokun(olay.pos)
            if mod:
                mod.ciz(ekran)
            else:
                hata_ciz(ekran, yazilar, hata)
        except Exception as e:  # tarayıcıda yakalanmayan hata döngüyü sessizce dondurur; ekrana yaz
            traceback.print_exc()
            mod, hata = None, f"{type(e).__name__}: {e}"
        pygame.display.flip()
        gecen = saat.tick(30) / 1000
        await asyncio.sleep(0)  # tarayıcıya sıra ver (pygbag şartı)
    pygame.quit()


asyncio.run(main())
