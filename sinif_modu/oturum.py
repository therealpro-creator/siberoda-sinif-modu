"""Sınıf Modu oturum mantığı: kartlar, takımlar, sıra, puan ve geri alma. Çizim bilmez, test edilebilir.

Puan kuralı (kullanıcı, 2026-12-01): her kart en fazla KART_PUANI verir; böylece bütün kartlar eşittir.
- Güvenli kart: "güvenli" demek KART_PUANI, yanlış cevap 0.
- Tehlikeli kart: "tehlikeli" demek tek başına puan vermez; tehlike avını açar. Bulunan her tehlike payını alır,
  hepsi bulununca toplam KART_PUANI olur. "Güvenli" demek 0 verir ve tehlikeler puansız açılır (öğrenilsin diye).
- Durum ve bulmaca (çoktan seçmeli): doğru seçenek KART_PUANI, yanlış 0. Bulmacada ipucu açıldıysa IPUCLU_PUAN.

Geri al: öğretmen yanlış dokunuşu düzeltebilsin diye her eylemden önce durum saklanır.
"""
import copy

from kart_paketi import SECENEKLI_TURLER

KART_PUANI = 10
IPUCLU_PUAN = 5  # bulmacada ipucu açıldıysa
EN_AZ_TAKIM = 2
EN_COK_TAKIM = 4
GERI_AL_SINIRI = 30

# Geri alınınca eski haline dönen alanlar (kartlar ve takım adları değişmez, saklanmaz).
_SAKLANAN = (
    "kart_sirasi", "takim_sirasi", "cevaplandi", "son_cevap_dogru", "secilen", "kart_puani", "ipucu_acildi",
    "bulunan_bayraklar", "gosterilen_bayraklar",
)


def bulunan_icin_toplam(bulunan, toplam):
    """k tehlikeden kaçı bulunduysa kartın o ana kadarki toplam puanı (tam sayı, hepsi bulununca tam KART_PUANI).

    Her bulunan tehlike farkı alır: 3 tehlikede 3, 4, 3 → 10. Yuvarlama yukarı-yarım.
    """
    return (2 * KART_PUANI * bulunan + toplam) // (2 * toplam)


class Oturum:
    def __init__(self, kartlar, takim_adlari):
        if not kartlar:
            raise ValueError("Oturum en az bir kart ister.")
        if not EN_AZ_TAKIM <= len(takim_adlari) <= EN_COK_TAKIM:
            raise ValueError(f"Takım sayısı {EN_AZ_TAKIM}-{EN_COK_TAKIM} arasında olmalı.")
        self.kartlar = kartlar
        self.takimlar = [{"ad": ad, "puan": 0} for ad in takim_adlari]
        self.kart_sirasi = 0
        self.takim_sirasi = 0
        self._gecmis = []
        self._karti_sifirla()

    def _karti_sifirla(self):
        self.cevaplandi = False
        self.son_cevap_dogru = None
        self.secilen = None  # durum kartında seçilen seçeneğin sırası
        self.kart_puani = 0  # sıradaki takımın bu karttan aldığı
        self.ipucu_acildi = False
        self.bulunan_bayraklar = set()  # sınıfın dokunarak bulduğu (puanlı)
        self.gosterilen_bayraklar = set()  # puansız açılan: öğretmenin ipucu düğmesi ya da yanlış cevap

    # --- geri al ---

    def _sakla(self):
        anlik = {ad: copy.copy(getattr(self, ad)) for ad in _SAKLANAN}
        anlik["puanlar"] = [t["puan"] for t in self.takimlar]
        self._gecmis.append(anlik)
        del self._gecmis[:-GERI_AL_SINIRI]

    @property
    def geri_alinabilir(self):
        return bool(self._gecmis)

    def geri_al(self):
        if not self._gecmis:
            return False
        anlik = self._gecmis.pop()
        for takim, puan in zip(self.takimlar, anlik.pop("puanlar")):
            takim["puan"] = puan
        for ad, deger in anlik.items():
            setattr(self, ad, deger)
        return True

    # --- durum ---

    @property
    def kart(self):
        return self.kartlar[self.kart_sirasi]

    @property
    def sirada_takim(self):
        return self.takimlar[self.takim_sirasi]

    @property
    def bitti(self):
        return self.kart_sirasi >= len(self.kartlar)

    @property
    def durum_karti(self):
        """Seçenekli kart: durum ya da bulmaca."""
        return self.kart["tur"] in SECENEKLI_TURLER

    @property
    def ipucu_alinabilir(self):
        return not self.cevaplandi and not self.ipucu_acildi and "ipucu" in self.kart

    @property
    def tehlikeli_kart(self):
        return self.kart.get("dogru") == "tehlikeli"

    @property
    def tehlike_avi(self):
        """Doğru "tehlikeli" cevabından sonra, bulunacak tehlike kaldıkça açık."""
        return self.cevaplandi and self.son_cevap_dogru and self.tehlikeli_kart and self.kalan_bayrak_sayisi > 0

    @property
    def kalan_bayrak_sayisi(self):
        acilan = self.bulunan_bayraklar | self.gosterilen_bayraklar
        return sum(1 for b in self.kart.get("bayraklar", []) if b["alan"] not in acilan)

    @property
    def dogru_secenek(self):
        return next(i for i, s in enumerate(self.kart["secenekler"]) if s["dogru"])

    def bayrak(self, alan):
        return next((b for b in self.kart.get("bayraklar", []) if b["alan"] == alan), None)

    # --- eylemler ---

    def _puan_ekle(self, puan):
        self.kart_puani += puan
        self.sirada_takim["puan"] += puan

    def cevapla(self, cevap):
        """Güvenli/tehlikeli kartta cevap "guvenli" ya da "tehlikeli"; durum kartında seçeneğin sırası (0'dan)."""
        if self.cevaplandi:
            return self.son_cevap_dogru
        self._sakla()
        self.cevaplandi = True
        if self.durum_karti:
            self.secilen = cevap
            self.son_cevap_dogru = cevap == self.dogru_secenek
            if self.son_cevap_dogru:
                self._puan_ekle(IPUCLU_PUAN if self.ipucu_acildi else KART_PUANI)
            return self.son_cevap_dogru
        self.son_cevap_dogru = cevap == self.kart["dogru"]
        if self.son_cevap_dogru and not self.tehlikeli_kart:
            self._puan_ekle(KART_PUANI)
        elif not self.son_cevap_dogru and self.tehlikeli_kart:
            self.gosterilen_bayraklar = {b["alan"] for b in self.kart["bayraklar"]}
        return self.son_cevap_dogru

    def ipucu_al(self):
        if self.ipucu_alinabilir:
            self._sakla()
            self.ipucu_acildi = True

    def bayrak_bul(self, alan):
        """Tehlike avında dokunulan tehlikeyi sayar ve payını verir; her tehlike bir kez."""
        if not self.tehlike_avi or alan in self.bulunan_bayraklar or alan in self.gosterilen_bayraklar:
            return None
        bayrak = self.bayrak(alan)
        if bayrak is None:
            return None
        self._sakla()
        toplam = len(self.kart["bayraklar"])
        once = bulunan_icin_toplam(len(self.bulunan_bayraklar), toplam)
        self.bulunan_bayraklar.add(alan)
        self._puan_ekle(bulunan_icin_toplam(len(self.bulunan_bayraklar), toplam) - once)
        return bayrak

    def ipuclarini_goster(self):
        """Bulunamayan tehlikeleri puan vermeden açar (öğretmen anlatsın diye)."""
        if not self.tehlike_avi:
            return
        self._sakla()
        for bayrak in self.kart["bayraklar"]:
            if bayrak["alan"] not in self.bulunan_bayraklar:
                self.gosterilen_bayraklar.add(bayrak["alan"])

    def sonraki(self):
        if not self.cevaplandi:
            return
        self._sakla()
        self.kart_sirasi += 1
        self.takim_sirasi = (self.takim_sirasi + 1) % len(self.takimlar)
        self._karti_sifirla()

    def siralama(self):
        """(derece, takım) listesi, puana göre. Eşit puanlı takımlar aynı dereceyi paylaşır (1, 1, 3)."""
        sirali = sorted(self.takimlar, key=lambda t: t["puan"], reverse=True)
        sonuc = []
        for i, takim in enumerate(sirali):
            ayni = sonuc and sonuc[-1][1]["puan"] == takim["puan"]
            sonuc.append((sonuc[-1][0] if ayni else i + 1, takim))
        return sonuc
