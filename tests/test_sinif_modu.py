"""Sınıf Modu: kart paketi doğrulaması, puan kuralı, geri al, sayaç ve bütün ekranların dokunarak oynanması."""
import copy
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
# Kullanım: python tests/test_sinif_modu.py [ekran_goruntusu_klasoru]
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SINIF = os.path.join(KOK, "sinif_modu")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "tests", "ekran")
sys.path.insert(0, SINIF)
os.makedirs(OUT, exist_ok=True)

import pygame  # noqa: E402

pygame.init()
from arayuz import GENISLIK, YUKSEKLIK, Yazilar, satirlara_bol  # noqa: E402
from ekranlar import ACIKLAMA_GENISLIGI, SinifModu, secenek_alanlari  # noqa: E402
from kart_paketi import KartPaketiHatasi, paketi_dogrula, yukle  # noqa: E402
from oturum import IPUCLU_PUAN, KART_PUANI, Oturum, bulunan_icin_toplam  # noqa: E402
from sayac import Sayac  # noqa: E402

# Her kart türünü içeren sabit deneme paketi; oyundaki kartlar değişse de mantık testleri aynı kalır.
PAKET = yukle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "veri", "sinif_temel_kartlar.json"))
LISE = yukle(os.path.join(SINIF, "kartlar.json"))
KARTLAR = PAKET["kartlar"]
ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))


def kart(tur, dogru=None):
    return next(k for k in KARTLAR if k["tur"] == tur and (dogru is None or k.get("dogru") == dogru))


EPOSTA_T, SMS_T, WEB_T = kart("eposta", "tehlikeli"), kart("sms", "tehlikeli"), kart("web", "tehlikeli")
EPOSTA_G, DURUM = kart("eposta", "guvenli"), kart("durum")
DOGRU_SIK = next(i for i, s in enumerate(DURUM["secenekler"]) if s["dogru"])
YANLIS_SIK = (DOGRU_SIK + 1) % len(DURUM["secenekler"])


def hata_bekle(kartlar, parca):
    try:
        paketi_dogrula({"ad": "deneme", "kartlar": kartlar})
    except KartPaketiHatasi as e:
        assert parca in str(e), (parca, str(e))
        return
    raise AssertionError(f"hata bekleniyordu: {parca}")


def degistir(kaynak, **alanlar):
    k = copy.deepcopy(kaynak)
    k.update(alanlar)
    return k


# --- kart paketi doğrulaması ---
assert {k["tur"] for k in KARTLAR} == {"eposta", "sms", "web", "durum"}, "deneme paketinde bütün türler olmalı"
hata_bekle([degistir(EPOSTA_T, tur="faks")], "bilinmeyen tür")
hata_bekle([degistir(SMS_T, bayraklar=[{"alan": "konu", "aciklama": "x"}])], "bu türde yok")
hata_bekle([degistir(EPOSTA_T, bayraklar=EPOSTA_T["bayraklar"] + EPOSTA_T["bayraklar"][:1])], "iki kez")
hata_bekle([degistir(EPOSTA_G, bayraklar=[{"alan": "konu", "aciklama": "x"}])], "güvenli kartta")
hata_bekle([degistir(EPOSTA_T, bayraklar=[])], "en az bir kırmızı bayrak")
hata_bekle([degistir(EPOSTA_T, dogru="belki")], "'dogru'")
hata_bekle([degistir(WEB_T, form=False)], "bu türde yok")  # formsuz sayfada form bayrağı olmaz
hata_bekle([degistir(WEB_T, form="evet")], "'form'")
hata_bekle([degistir(DURUM, secenekler=DURUM["secenekler"][:1])], "seçenekli")
hata_bekle([degistir(DURUM, secenekler=[dict(s, dogru=True) for s in DURUM["secenekler"]])], "tam bir")
hata_bekle([degistir(DURUM, soru=" ")], "'soru'")
BULMACA = next(k for k in LISE["kartlar"] if k["tur"] == "bulmaca")
hata_bekle([degistir(BULMACA, kanit=[["a", "b"], ["c"]])], "aynı sayıda")
hata_bekle([degistir(BULMACA, kanit=[])], "'kanit'")
hata_bekle([degistir(BULMACA, ipucu="")], "'ipucu'")
hata_bekle([], "en az bir kart")

# --- lise paketi: yazılar ekrana sığmalı ---
yz = Yazilar()
assert len(LISE["kartlar"]) == 12, "2, 3 ve 4 takıma eşit bölünmeli"
for k in LISE["kartlar"]:
    for metin in [k["aciklama"]] + [b["aciklama"] for b in k.get("bayraklar", [])]:
        assert len(satirlara_bol(metin, yz.kucuk, ACIKLAMA_GENISLIGI)) <= 3, metin
    for i, sec in enumerate(k.get("secenekler", [])):
        sinir = 2 if k["tur"] == "bulmaca" else 3
        assert len(satirlara_bol(f"A)  {sec['metin']}", yz.kucuk, 455)) <= sinir, sec
    if k["tur"] == "durum":
        assert len(satirlara_bol(k["soru"], yz.orta, 940)) <= 3, k["soru"]
    if k["tur"] == "bulmaca":
        assert len(satirlara_bol(k["soru"], yz.orta, 940)) <= 2, k["soru"]
        assert len(satirlara_bol("İpucu: " + k["ipucu"], yz.kucuk, ACIKLAMA_GENISLIGI)) <= 3, k["ipucu"]
        sutunlar = [max(yz.kucuk.size(h)[0] for h in sutun) for sutun in zip(*k["kanit"])]
        assert sum(sutunlar) + 50 * (len(sutunlar) - 1) <= 912, k["soru"]
bozuk_yol = os.path.join(OUT, "bozuk_paket.json")
with open(bozuk_yol, "w", encoding="utf-8") as f:
    f.write("{bozuk")
try:
    yukle(bozuk_yol)
    raise AssertionError("bozuk JSON kabul edildi")
except KartPaketiHatasi:
    pass

# --- puan kuralı: her kart en fazla KART_PUANI ---
for n in range(1, 6):
    adimlar = [bulunan_icin_toplam(k, n) for k in range(n + 1)]
    assert adimlar[0] == 0 and adimlar[-1] == KART_PUANI and adimlar == sorted(adimlar), (n, adimlar)

o = Oturum([EPOSTA_G], ["A", "B"])
assert o.cevapla("guvenli") and o.takimlar[0]["puan"] == KART_PUANI and not o.tehlike_avi
o = Oturum([EPOSTA_G], ["A", "B"])
assert o.cevapla("tehlikeli") is False and o.takimlar[0]["puan"] == 0

o = Oturum([EPOSTA_T, SMS_T], ["A", "B", "C"])
assert o.bayrak_bul("gonderen") is None, "cevaptan önce tehlike sayılmaz"
assert o.cevapla("tehlikeli") is True and o.takimlar[0]["puan"] == 0 and o.tehlike_avi
assert o.cevapla("guvenli") is True, "ikinci cevap ilkini değiştirmez"
assert o.bayrak_bul("gonderen") and o.bayrak_bul("gonderen") is None and o.takimlar[0]["puan"] == 3
assert o.bayrak_bul("konu") and o.takimlar[0]["puan"] == 7
assert o.bayrak_bul("govde") and o.takimlar[0]["puan"] == KART_PUANI == o.kart_puani
assert not o.tehlike_avi and o.bayrak_bul("govde") is None

o = Oturum([WEB_T], ["A", "B"])
o.cevapla("tehlikeli")
assert o.bayrak_bul("form") and o.bayrak_bul("baslik") is None, "bayrak olmayan alan puan vermez"
o.ipuclarini_goster()
assert o.kalan_bayrak_sayisi == 0 and o.gosterilen_bayraklar == {"adres", "govde"} and not o.tehlike_avi
assert o.bayrak_bul("adres") is None and o.takimlar[0]["puan"] == 3, "gösterilen tehlike puan vermez"

y = Oturum([EPOSTA_T], ["A", "B"])
assert y.cevapla("guvenli") is False and y.takimlar[0]["puan"] == 0 and not y.tehlike_avi
assert y.gosterilen_bayraklar == {b["alan"] for b in EPOSTA_T["bayraklar"]}

d = Oturum([DURUM], ["A", "B"])
assert d.durum_karti and d.cevapla(DOGRU_SIK) is True and d.takimlar[0]["puan"] == KART_PUANI
d = Oturum([DURUM], ["A", "B"])
assert d.cevapla(YANLIS_SIK) is False and d.secilen == YANLIS_SIK and d.takimlar[0]["puan"] == 0
assert d.kalan_bayrak_sayisi == 0 and not d.tehlike_avi

# --- geri al ---
g = Oturum([EPOSTA_T, EPOSTA_G], ["A", "B"])
assert not g.geri_alinabilir and g.geri_al() is False
g.cevapla("tehlikeli")
g.bayrak_bul("gonderen")
assert g.takimlar[0]["puan"] == 3 and g.geri_al()
assert g.takimlar[0]["puan"] == 0 and g.bulunan_bayraklar == set() and g.tehlike_avi, "bayrak geri alındı"
g.bayrak_bul("gonderen")
g.ipuclarini_goster()
g.geri_al()
assert g.gosterilen_bayraklar == set() and g.bulunan_bayraklar == {"gonderen"}, "ipucu geri alındı"
g.sonraki()
assert g.kart_sirasi == 1 and g.takim_sirasi == 1
g.geri_al()
assert g.kart_sirasi == 0 and g.takim_sirasi == 0 and g.cevaplandi and g.bulunan_bayraklar == {"gonderen"}
g.geri_al()
g.geri_al()
assert not g.cevaplandi and g.takimlar[0]["puan"] == 0 and not g.geri_alinabilir, "en başa dönüldü"
d = Oturum([DURUM], ["A", "B"])
d.cevapla(YANLIS_SIK)
d.geri_al()
assert not d.cevaplandi and d.secilen is None and d.cevapla(DOGRU_SIK) and d.takimlar[0]["puan"] == KART_PUANI

# --- bulmaca ipucu: puan yarıya iner, geri alınabilir ---
b_dogru = next(i for i, s in enumerate(BULMACA["secenekler"]) if s["dogru"])
b = Oturum([BULMACA], ["A", "B"])
b.ipucu_al()
assert b.ipucu_acildi and not b.ipucu_alinabilir
b.geri_al()
assert not b.ipucu_acildi
b.ipucu_al()
assert b.cevapla(b_dogru) and b.takimlar[0]["puan"] == IPUCLU_PUAN
b = Oturum([BULMACA], ["A", "B"])
assert b.cevapla(b_dogru) and b.takimlar[0]["puan"] == KART_PUANI and not b.ipucu_alinabilir

# --- sıralama ve takım sınırı ---
s = Oturum(KARTLAR, ["A", "B", "C"])
s.takimlar[0]["puan"], s.takimlar[1]["puan"], s.takimlar[2]["puan"] = 15, 15, 10
assert [(d_, t["ad"]) for d_, t in s.siralama()] == [(1, "A"), (1, "B"), (3, "C")], "eşit puan aynı derece"
for sayi in (1, 5):
    try:
        Oturum(KARTLAR, ["T"] * sayi)
        raise AssertionError(f"{sayi} takım kabul edildi")
    except ValueError:
        pass

# --- sayaç ---
kapali = Sayac(0)
kapali.guncelle(100)
assert not kapali.acik and not kapali.bitti
sy = Sayac(30)
assert sy.metin == "0:30" and not sy.uyari
sy.guncelle(20.5)
assert sy.uyari and sy.metin == "0:10"
sy.duraklat_devam()
sy.guncelle(50)
assert sy.kalan == 9.5 and "durdu" in sy.metin
sy.duraklat_devam()
sy.guncelle(50)
assert sy.bitti and sy.metin == "SÜRE DOLDU"
sy.duraklat_devam()
assert not sy.duraklatildi, "biten sayaç duraklatılmaz"
sy.sifirla()
assert sy.kalan == 30 and not sy.bitti

# --- ekranlar: dokunarak baştan sona (4 takım, 30 sn sayaç) ---
mod = SinifModu(PAKET)


def kaydet(ad):
    mod.ciz(ekran)
    pygame.image.save(ekran, os.path.join(OUT, f"sinif_{ad}.png"))


def dokun(rect):
    mod.dokun(rect.center)


assert mod.ekran_adi == "kurulum"
kaydet("01_kurulum")
dokun(mod.sayi_butonlari[4].rect)
dokun(mod.sure_butonlari[30].rect)
assert mod.takim_sayisi == 4 and mod.sure == 30
kaydet("02_kurulum_4_takim_30sn")
dokun(mod.basla.rect)
assert mod.ekran_adi == "kart" and len(mod.oturum.takimlar) == 4 and mod.sayac.acik

mod.guncelle(25)
kaydet("03_sayac_uyari")
assert mod.sayac.uyari
dokun(mod.sayac_alani)
assert mod.sayac.duraklatildi
dokun(mod.sayac_alani)
mod.guncelle(10)
assert mod.sayac.bitti
kaydet("04_sure_doldu")

for sira, k in enumerate(KARTLAR):
    assert mod.ekran_adi == "kart"
    if sira:
        assert mod.sayac.kalan == 30, "yeni kartta sayaç baştan başlar"
    kaydet(f"1{sira}_kart_{k['tur']}")
    if k["tur"] == "durum":
        alanlar = secenek_alanlari(len(k["secenekler"]))
        dogru_sik = next(i for i, s in enumerate(k["secenekler"]) if s["dogru"])
        dokun(alanlar[(dogru_sik + 1) % len(k["secenekler"])])
        assert mod.ekran_adi == "aciklama" and not mod.oturum.son_cevap_dogru
        kaydet(f"1{sira}_durum_yanlis")
        dokun(mod.geri.rect)
        assert mod.ekran_adi == "kart" and not mod.oturum.cevaplandi, "geri al cevabı siler"
        dokun(alanlar[dogru_sik])
        assert mod.oturum.son_cevap_dogru
        kaydet(f"1{sira}_durum_dogru")
    else:
        dogru_buton = mod.tehlikeli if k["dogru"] == "tehlikeli" else mod.guvenli
        dokun(dogru_buton.rect)
        assert mod.ekran_adi == "aciklama" and mod.oturum.son_cevap_dogru
        mod.ciz(ekran)  # dokunulabilir alanlar çizimle güncellenir
        assert set(mod.dokunulabilir) >= {b["alan"] for b in k["bayraklar"]}
        if k["bayraklar"]:
            ilk = k["bayraklar"][0]["alan"]
            puan = mod.oturum.sirada_takim["puan"]
            dokun(mod.dokunulabilir[ilk])
            assert ilk in mod.oturum.bulunan_bayraklar and mod.secili_alan == ilk
            kaydet(f"1{sira}_bayrak")
            dokun(mod.geri.rect)
            assert ilk not in mod.oturum.bulunan_bayraklar and mod.oturum.sirada_takim["puan"] == puan
            dokun(mod.dokunulabilir[ilk])
            if mod.oturum.kalan_bayrak_sayisi:
                dokun(mod.ipuclari.rect)
                assert mod.oturum.kalan_bayrak_sayisi == 0
                kaydet(f"1{sira}_ipuclari")
        else:
            kaydet(f"1{sira}_aciklama")
    mod.ciz(ekran)
    son_mu = sira == len(KARTLAR) - 1
    assert mod.devam.metin.startswith("BİTİR") == son_mu, "son kartta buton 'BİTİR' der, öncekilerde 'SONRAKİ KART'"
    if son_mu:
        kaydet("29_son_kart_bitir")
    dokun(mod.devam.rect)

rozet = pygame.Rect(1280 - 197, 720 - 64, 197, 64)
for ad in ("basla", "guvenli", "tehlikeli", "ipuclari", "devam", "yeniden", "geri", "ipucu"):
    assert not getattr(mod, ad).rect.colliderect(rozet), f"{ad} butonu Netlify rozetinin altında kalıyor"

assert mod.ekran_adi == "son"
kaydet("30_son")
dokun(mod.geri.rect)
assert mod.ekran_adi == "aciklama" and mod.oturum.kart_sirasi == len(KARTLAR) - 1, "sonuçtan geri dönülür"
dokun(mod.devam.rect)
dokun(mod.yeniden.rect)
assert mod.ekran_adi == "kurulum" and mod.oturum is None

# --- lise paketi baştan sona: her kart doğru cevaplanır, ilk bulmacada ipucu alınır ---
mod = SinifModu(LISE)
dokun(mod.sayi_butonlari[2].rect)
dokun(mod.basla.rect)
ipucu_alindi = False
for sira, k in enumerate(LISE["kartlar"]):
    mod.ciz(ekran)
    kaydet(f"4{sira:02}_lise")
    if "secenekler" in k:
        if k["tur"] == "bulmaca" and not ipucu_alindi:
            dokun(mod.ipucu.rect)
            ipucu_alindi = mod.oturum.ipucu_acildi
            kaydet(f"4{sira:02}_lise_ipucu")
        dogru_sik = next(i for i, s in enumerate(k["secenekler"]) if s["dogru"])
        dokun(secenek_alanlari(len(k["secenekler"]), k["tur"])[dogru_sik])
    else:
        dokun((mod.tehlikeli if k["dogru"] == "tehlikeli" else mod.guvenli).rect)
        mod.ciz(ekran)
        for bayrak in k["bayraklar"]:
            dokun(mod.dokunulabilir[bayrak["alan"]])
    assert mod.ekran_adi == "aciklama" and mod.oturum.son_cevap_dogru
    kaydet(f"4{sira:02}_lise_sonra")
    dokun(mod.devam.rect)
assert ipucu_alindi and mod.ekran_adi == "son"
assert sum(t["puan"] for t in mod.oturum.takimlar) == 11 * KART_PUANI + IPUCLU_PUAN
print("OK")
