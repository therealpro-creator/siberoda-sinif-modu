"""Kart türlerinin çizimi. Her çizici, dokunulabilir alanların dikdörtgenlerini döndürür (alan -> Rect).

Vurgu: sınıfın bulduğu bayrak sarı, öğretmenin "ipuçlarını göster" ile açtığı turuncu çerçeve alır.
"""
import pygame

from arayuz import ARKA_PLAN, BEYAZ, KOYU_YAZI, SARI, SMS_BALONU, SOLUK, TURUNCU, YAZI, satirlara_bol

KART_ALANI = pygame.Rect(140, 80, 1000, 480)


def _vurgula(ekran, alan, rect, bulunan, gosterilen):
    if alan in bulunan:
        pygame.draw.rect(ekran, SARI, rect, width=5, border_radius=8)
    elif alan in gosterilen:
        pygame.draw.rect(ekran, TURUNCU, rect, width=5, border_radius=8)


def ciz_eposta(ekran, kart, yazilar, bulunan, gosterilen):
    pygame.draw.rect(ekran, BEYAZ, KART_ALANI, border_radius=12)
    alanlar = {}
    for alan, metin, y in (("gonderen", f"Kimden: {kart['gonderen']}", 110), ("konu", f"Konu: {kart['konu']}", 160)):
        etiket = yazilar.orta.render(metin, True, KOYU_YAZI)
        rect = etiket.get_rect(topleft=(170, y)).inflate(16, 10)
        _vurgula(ekran, alan, rect, bulunan, gosterilen)
        ekran.blit(etiket, (170, y))
        alanlar[alan] = rect
    pygame.draw.line(ekran, SOLUK, (160, 210), (1120, 210), 2)
    govde = pygame.Rect(160, 225, 960, 34 * len(kart["govde"]) + 10)
    _vurgula(ekran, "govde", govde, bulunan, gosterilen)
    for i, satir in enumerate(kart["govde"]):
        ekran.blit(yazilar.kucuk.render(satir, True, KOYU_YAZI), (170, 230 + i * 34))
    alanlar["govde"] = govde
    return alanlar


def ciz_sms(ekran, kart, yazilar, bulunan, gosterilen):
    telefon = pygame.Rect(0, 0, 560, 480)
    telefon.center = KART_ALANI.center
    pygame.draw.rect(ekran, (12, 14, 20), telefon, border_radius=36)
    pygame.draw.rect(ekran, BEYAZ, telefon.inflate(-28, -28), border_radius=26)
    alanlar = {}

    baslik = yazilar.orta.render(kart["gonderen"], True, KOYU_YAZI)
    baslik_rect = baslik.get_rect(midtop=(telefon.centerx, telefon.top + 34)).inflate(20, 10)
    _vurgula(ekran, "gonderen", baslik_rect, bulunan, gosterilen)
    ekran.blit(baslik, baslik.get_rect(midtop=(telefon.centerx, telefon.top + 34)))
    alanlar["gonderen"] = baslik_rect
    pygame.draw.line(ekran, SOLUK, (telefon.left + 30, telefon.top + 84), (telefon.right - 30, telefon.top + 84), 2)

    satirlar = satirlara_bol(kart["mesaj"], yazilar.kucuk, telefon.width - 110)
    balon = pygame.Rect(telefon.left + 34, telefon.top + 104, telefon.width - 80, 34 * len(satirlar) + 24)
    pygame.draw.rect(ekran, SMS_BALONU, balon, border_radius=18)
    _vurgula(ekran, "mesaj", balon, bulunan, gosterilen)
    for i, satir in enumerate(satirlar):
        ekran.blit(yazilar.kucuk.render(satir, True, KOYU_YAZI), (balon.left + 16, balon.top + 12 + i * 34))
    alanlar["mesaj"] = balon
    return alanlar


TARAYICI_CUBUGU = (225, 229, 236)
GIRIS_ALANI = (240, 242, 246)
FORM_BUTONU = (66, 103, 178)


def ciz_web(ekran, kart, yazilar, bulunan, gosterilen):
    """Tarayıcı penceresi: adres çubuğu, sayfa başlığı, metin ve (varsa) giriş formu."""
    pygame.draw.rect(ekran, BEYAZ, KART_ALANI, border_radius=12)
    cubuk = pygame.Rect(KART_ALANI.left, KART_ALANI.top, KART_ALANI.width, 64)
    pygame.draw.rect(ekran, TARAYICI_CUBUGU, cubuk, border_top_left_radius=12, border_top_right_radius=12)
    for i, renk in enumerate(((230, 90, 80), (235, 190, 60), (90, 180, 90))):
        pygame.draw.circle(ekran, renk, (cubuk.left + 28 + i * 24, cubuk.centery), 8)
    adres = pygame.Rect(cubuk.left + 110, cubuk.top + 12, cubuk.width - 130, 40)
    pygame.draw.rect(ekran, BEYAZ, adres, border_radius=20)
    ekran.blit(yazilar.kucuk.render(kart["adres"], True, KOYU_YAZI), (adres.left + 18, adres.top + 8))
    _vurgula(ekran, "adres", adres.inflate(8, 8), bulunan, gosterilen)
    alanlar = {"adres": adres.inflate(8, 8)}

    baslik = yazilar.orta.render(kart["baslik"], True, KOYU_YAZI)
    baslik_rect = baslik.get_rect(topleft=(180, 168)).inflate(16, 10)
    _vurgula(ekran, "baslik", baslik_rect, bulunan, gosterilen)
    ekran.blit(baslik, (180, 168))
    alanlar["baslik"] = baslik_rect

    govde = pygame.Rect(170, 222, 940, 32 * len(kart["govde"]) + 10)
    _vurgula(ekran, "govde", govde, bulunan, gosterilen)
    for i, satir in enumerate(kart["govde"]):
        ekran.blit(yazilar.kucuk.render(satir, True, KOYU_YAZI), (180, 227 + i * 32))
    alanlar["govde"] = govde

    if kart.get("form"):
        form = pygame.Rect(0, 0, 440, 170)
        form.midtop = (KART_ALANI.centerx, govde.bottom + 16)
        for i, ipucu in enumerate(("Kullanıcı adı", "Şifre")):
            kutu = pygame.Rect(form.left + 20, form.top + 12 + i * 52, form.width - 40, 42)
            pygame.draw.rect(ekran, GIRIS_ALANI, kutu, border_radius=8)
            pygame.draw.rect(ekran, SOLUK, kutu, width=2, border_radius=8)
            ekran.blit(yazilar.kucuk.render(ipucu, True, SOLUK), (kutu.left + 12, kutu.top + 9))
        dugme = pygame.Rect(form.left + 20, form.top + 118, form.width - 40, 42)
        pygame.draw.rect(ekran, FORM_BUTONU, dugme, border_radius=8)
        etiket = yazilar.kucuk.render("GİRİŞ YAP", True, BEYAZ)
        ekran.blit(etiket, etiket.get_rect(center=dugme.center))
        _vurgula(ekran, "form", form, bulunan, gosterilen)
        alanlar["form"] = form
    return alanlar


DURUM_ALANI = pygame.Rect(140, 80, 1000, 210)  # altındaki seçenek butonlarını ekranlar çizer


def ciz_durum(ekran, kart, yazilar, bulunan, gosterilen):
    pygame.draw.rect(ekran, BEYAZ, DURUM_ALANI, border_radius=12)
    etiket = yazilar.kucuk.render("DURUM · Sen olsan ne yapardın?", True, SOLUK)
    ekran.blit(etiket, (DURUM_ALANI.left + 30, DURUM_ALANI.top + 20))
    for i, satir in enumerate(satirlara_bol(kart["soru"], yazilar.orta, DURUM_ALANI.width - 60)[:4]):
        ekran.blit(yazilar.orta.render(satir, True, KOYU_YAZI), (DURUM_ALANI.left + 30, DURUM_ALANI.top + 62 + i * 44))
    return {}


BULMACA_ALANI = pygame.Rect(140, 80, 1000, 336)


def ciz_bulmaca(ekran, kart, yazilar, bulunan, gosterilen):
    """Soru ve altında koyu bir kanıt ekranı: kayıt tablosu, şifreli not..."""
    alan = BULMACA_ALANI
    pygame.draw.rect(ekran, BEYAZ, alan, border_radius=12)
    ekran.blit(yazilar.kucuk.render(kart["etiket"], True, (150, 90, 30)), (alan.left + 30, alan.top + 14))
    for i, satir in enumerate(satirlara_bol(kart["soru"], yazilar.orta, alan.width - 60)):
        ekran.blit(yazilar.orta.render(satir, True, KOYU_YAZI), (alan.left + 30, alan.top + 44 + i * 36))
    kutu = pygame.Rect(alan.left + 20, alan.top + 124, alan.width - 40, alan.height - 140)
    pygame.draw.rect(ekran, ARKA_PLAN, kutu, border_radius=10)
    satirlar = kart["kanit"]
    genislikler = [max(yazilar.kucuk.size(s[i])[0] for s in satirlar) for i in range(len(satirlar[0]))]
    for i, satir in enumerate(satirlar):
        x = kutu.left + 24
        y = kutu.centery - len(satirlar) * 18 + i * 36 + 8
        for hucre, genislik in zip(satir, genislikler):
            baslik = i == 0 and len(satir) > 1
            ekran.blit(yazilar.kucuk.render(hucre, True, SARI if baslik else YAZI), (x, y))
            x += genislik + 50
    return {}


CIZICILER = {"eposta": ciz_eposta, "sms": ciz_sms, "web": ciz_web, "durum": ciz_durum, "bulmaca": ciz_bulmaca}


def karti_ciz(ekran, kart, yazilar, bulunan=frozenset(), gosterilen=frozenset()):
    return CIZICILER[kart["tur"]](ekran, kart, yazilar, bulunan, gosterilen)
