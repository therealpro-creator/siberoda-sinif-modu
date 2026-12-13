"""Kart paketlerini (JSON) yükler ve doğrular. Hatalı paket oyun ortasında değil, yüklenirken anlaşılır.

Paket biçimi:
  {"ad": "...", "kartlar": [kart, ...]}

Üç aile kart var:
- Güvenli mi, tehlikeli mi? (eposta, sms, web): "dogru" ("guvenli" | "tehlikeli"), "aciklama", "bayraklar"
  ve türün alanları. Bayrak: {"alan": <türün dokunulabilir alanlarından biri>, "aciklama": "..."}.
- Durum (çoktan seçmeli): "soru", "secenekler" (2-4 tane {"metin": "...", "dogru": true|false}, tam biri
  doğru), "aciklama". Bayrağı yoktur.
- Bulmaca: durum gibi, ayrıca "etiket", "kanit" (satır listesi; her satır hücre listesi, çok sütunluysa ilk satır
  başlıktır) ve "ipucu" (açılınca kartın puanı yarıya iner).
"""
import json

DOGRU_CEVAPLAR = ("guvenli", "tehlikeli")
EN_AZ_SECENEK = 2
EN_COK_SECENEK = 4

# tür -> (zorunlu metin alanları, zorunlu satır listesi alanları, dokunulabilir (bayrak olabilen) alanlar)
TURLER = {
    "eposta": (("gonderen", "konu"), ("govde",), ("gonderen", "konu", "govde")),
    "sms": (("gonderen", "mesaj"), (), ("gonderen", "mesaj")),
    "web": (("adres", "baslik"), ("govde",), ("adres", "baslik", "govde", "form")),
}
DURUM = "durum"
BULMACA = "bulmaca"
SECENEKLI_TURLER = (DURUM, BULMACA)
EN_COK_KANIT = 5
TUM_TURLER = (*TURLER, *SECENEKLI_TURLER)


class KartPaketiHatasi(ValueError):
    pass


def _metin_mi(deger):
    return isinstance(deger, str) and deger.strip() != ""


def _durumu_dogrula(kart, yer):
    if not _metin_mi(kart.get("soru")):
        raise KartPaketiHatasi(f"{yer}: 'soru' boş olamaz")
    secenekler = kart.get("secenekler")
    if not isinstance(secenekler, list) or not EN_AZ_SECENEK <= len(secenekler) <= EN_COK_SECENEK:
        raise KartPaketiHatasi(f"{yer}: 'secenekler' {EN_AZ_SECENEK}-{EN_COK_SECENEK} seçenekli bir liste olmalı")
    for secenek in secenekler:
        if not isinstance(secenek, dict) or not _metin_mi(secenek.get("metin")):
            raise KartPaketiHatasi(f"{yer}: her seçeneğin 'metin' alanı dolu olmalı")
        if not isinstance(secenek.get("dogru"), bool):
            raise KartPaketiHatasi(f"{yer}: her seçeneğin 'dogru' alanı true ya da false olmalı")
    if sum(s["dogru"] for s in secenekler) != 1:
        raise KartPaketiHatasi(f"{yer}: seçeneklerden tam bir tanesi doğru olmalı")


def _bulmacayi_dogrula(kart, yer):
    for alan in ("etiket", "ipucu"):
        if not _metin_mi(kart.get(alan)):
            raise KartPaketiHatasi(f"{yer}: '{alan}' boş olamaz")
    kanit = kart.get("kanit")
    if not isinstance(kanit, list) or not 1 <= len(kanit) <= EN_COK_KANIT:
        raise KartPaketiHatasi(f"{yer}: 'kanit' 1-{EN_COK_KANIT} satırlık bir liste olmalı")
    for satir in kanit:
        if not isinstance(satir, list) or not satir or not all(_metin_mi(h) for h in satir):
            raise KartPaketiHatasi(f"{yer}: her 'kanit' satırı dolu hücrelerden oluşmalı")
    if len({len(satir) for satir in kanit}) != 1:
        raise KartPaketiHatasi(f"{yer}: 'kanit' satırlarında aynı sayıda hücre olmalı")


def _bayraklari_dogrula(kart, yer, dokunulabilir):
    bayraklar = kart.get("bayraklar")
    if not isinstance(bayraklar, list):
        raise KartPaketiHatasi(f"{yer}: 'bayraklar' bir liste olmalı (yoksa boş liste)")
    gorulen = set()
    for bayrak in bayraklar:
        alan = bayrak.get("alan") if isinstance(bayrak, dict) else None
        if alan not in dokunulabilir:
            raise KartPaketiHatasi(f"{yer}: bayrak alanı {alan!r} bu türde yok ({', '.join(dokunulabilir)})")
        if alan in gorulen:
            raise KartPaketiHatasi(f"{yer}: '{alan}' alanı iki kez bayrak olmuş")
        if not _metin_mi(bayrak.get("aciklama")):
            raise KartPaketiHatasi(f"{yer}: '{alan}' bayrağının açıklaması boş")
        gorulen.add(alan)
    if kart["dogru"] == "guvenli" and bayraklar:
        raise KartPaketiHatasi(f"{yer}: güvenli kartta kırmızı bayrak olamaz")
    if kart["dogru"] == "tehlikeli" and not bayraklar:
        # Tehlikeli kartın puanı bulunan tehlikelerden gelir; tehlikesiz kart hiç puan veremezdi.
        raise KartPaketiHatasi(f"{yer}: tehlikeli kartta en az bir kırmızı bayrak olmalı")


def karti_dogrula(kart, sira):
    yer = f"{sira + 1}. kart"
    tur = kart.get("tur")
    if tur not in TUM_TURLER:
        raise KartPaketiHatasi(f"{yer}: bilinmeyen tür {tur!r} (olabilecekler: {', '.join(TUM_TURLER)})")
    if not _metin_mi(kart.get("aciklama")):
        raise KartPaketiHatasi(f"{yer}: 'aciklama' boş olamaz")
    if tur in SECENEKLI_TURLER:
        _durumu_dogrula(kart, yer)
        if tur == BULMACA:
            _bulmacayi_dogrula(kart, yer)
        return
    metin_alanlari, liste_alanlari, dokunulabilir = TURLER[tur]
    for alan in metin_alanlari:
        if not _metin_mi(kart.get(alan)):
            raise KartPaketiHatasi(f"{yer}: '{alan}' boş olamaz")
    for alan in liste_alanlari:
        satirlar = kart.get(alan)
        if not isinstance(satirlar, list) or not satirlar or not all(isinstance(s, str) for s in satirlar):
            raise KartPaketiHatasi(f"{yer}: '{alan}' boş olmayan bir satır listesi olmalı")
    if tur == "web":
        if not isinstance(kart.get("form", False), bool):
            raise KartPaketiHatasi(f"{yer}: 'form' true ya da false olmalı")
        if not kart.get("form", False):
            dokunulabilir = tuple(a for a in dokunulabilir if a != "form")  # formsuz sayfada form bayrağı olmaz
    if kart.get("dogru") not in DOGRU_CEVAPLAR:
        raise KartPaketiHatasi(f"{yer}: 'dogru' 'guvenli' ya da 'tehlikeli' olmalı")
    _bayraklari_dogrula(kart, yer, dokunulabilir)


def paketi_dogrula(paket):
    if not isinstance(paket, dict) or not _metin_mi(paket.get("ad")):
        raise KartPaketiHatasi("Paketin 'ad' alanı boş olamaz")
    kartlar = paket.get("kartlar")
    if not isinstance(kartlar, list) or not kartlar:
        raise KartPaketiHatasi("Pakette en az bir kart olmalı")
    for sira, kart in enumerate(kartlar):
        if not isinstance(kart, dict):
            raise KartPaketiHatasi(f"{sira + 1}. kart bir nesne olmalı")
        karti_dogrula(kart, sira)
    return paket


def yukle(yol):
    with open(yol, encoding="utf-8") as f:
        try:
            paket = json.load(f)
        except json.JSONDecodeError as hata:
            raise KartPaketiHatasi(f"JSON okunamadı: {hata}") from hata
    return paketi_dogrula(paket)
