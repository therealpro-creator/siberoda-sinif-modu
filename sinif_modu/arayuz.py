"""Sınıf Modu'nun ortak çizim parçaları: ekran boyutu, renkler, yazı tipleri, buton, satır kaydırma."""
import pygame

GENISLIK, YUKSEKLIK = 1280, 720

ARKA_PLAN = (18, 24, 38)
PANEL = (32, 42, 64)
YAZI = (235, 240, 250)
SOLUK = (150, 165, 190)
YESIL = (46, 160, 90)
KIRMIZI = (200, 60, 60)
SARI = (240, 200, 60)
TURUNCU = (240, 140, 50)
MAVI = (60, 120, 220)
BEYAZ = (250, 250, 252)
KOYU_YAZI = (30, 35, 45)
SMS_BALONU = (225, 232, 242)

# Takımların adı ve rengi birlikte seçilir: tahtada ad okunmasa da renk tanınır.
TAKIMLAR = [
    ("Kırmızı Takım", (220, 70, 70)),
    ("Mavi Takım", (70, 130, 230)),
    ("Yeşil Takım", (60, 175, 100)),
    ("Sarı Takım", (235, 190, 50)),
]
TAKIM_RENGI = dict(TAKIMLAR)
# Açık renkli kutuda beyaz yazı okunmaz (sarı takım).
TAKIM_YAZI_RENGI = {ad: KOYU_YAZI if sum(renk) > 450 else BEYAZ for ad, renk in TAKIMLAR}


class Yazilar:
    """Tarayıcıda sistem yazı tipi yok; pygame'in gömülü yazı tipi her yerde aynı çalışır ve Türkçe çizer."""

    def __init__(self):
        self.buyuk = pygame.font.Font(None, 64)
        self.orta = pygame.font.Font(None, 40)
        self.kucuk = pygame.font.Font(None, 30)


class Buton:
    def __init__(self, metin, rect, renk):
        self.metin = metin
        self.rect = pygame.Rect(rect)
        self.renk = renk

    def ciz(self, ekran, font, cerceve=None):
        pygame.draw.rect(ekran, self.renk, self.rect, border_radius=18)
        if cerceve:
            pygame.draw.rect(ekran, cerceve, self.rect, width=6, border_radius=18)
        etiket = font.render(self.metin, True, BEYAZ)
        ekran.blit(etiket, etiket.get_rect(center=self.rect.center))

    def tiklandi(self, konum):
        return self.rect.collidepoint(konum)


def satirlara_bol(metin, font, genislik):
    satirlar, satir = [], ""
    for kelime in metin.split():
        aday = f"{satir} {kelime}".strip()
        if satir and font.size(aday)[0] > genislik:
            satirlar.append(satir)
            satir = kelime
        else:
            satir = aday
    return satirlar + [satir]


def ortala(ekran, metin, font, y, renk=YAZI):
    etiket = font.render(metin, True, renk)
    ekran.blit(etiket, etiket.get_rect(center=(GENISLIK // 2, y)))
