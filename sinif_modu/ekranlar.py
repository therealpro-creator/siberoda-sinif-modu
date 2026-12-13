"""Sınıf Modu ekran akışı: kurulum (takım sayısı, süre) → kart → açıklama → ... → sonuç.

Her şey dokunmayla yönetilir; klavye gerekmez (akıllı tahta). Öğretmen yanlış dokunuşu GERİ AL ile düzeltir.
Ölçme (ön/son test, anket) oyunun dışında, öğretmenin telefondan doldurduğu Google Form ile toplanır.
"""
import pygame

from arayuz import (
    ARKA_PLAN, BEYAZ, GENISLIK, KIRMIZI, MAVI, PANEL, SARI, SOLUK, TAKIM_RENGI, TAKIM_YAZI_RENGI, TAKIMLAR,
    TURUNCU, YAZI, YESIL, Buton, Yazilar, ortala, satirlara_bol,
)
from kart_cizimi import BULMACA_ALANI, DURUM_ALANI, karti_ciz
from oturum import EN_AZ_TAKIM, EN_COK_TAKIM, IPUCLU_PUAN, KART_PUANI, Oturum
from sayac import SURE_SECENEKLERI, Sayac

ACIKLAMA_GENISLIGI = 800  # sağdaki butonlara taşmasın
VARSAYILAN_TAKIM_SAYISI = 2
VARSAYILAN_SURE = 0
HARFLER = "ABCD"
SONUK = (52, 60, 80)  # cevaptan sonra seçilmemiş ve yanlış olmayan seçenekler
OTURUM_EKRANLARI = ("kart", "aciklama", "son")  # GERİ AL bunlarda görünür


def _sure_etiketi(sure):
    return "Kapalı" if sure == 0 else f"{sure} sn"


def secenek_alanlari(adet, tur="durum"):
    """Durum ve bulmaca seçenekleri: kart alanının altında ikişerli ızgara."""
    genislik, bosluk = 495, 10
    yukseklik, ust = (64, BULMACA_ALANI.bottom + 8) if tur == "bulmaca" else (118, DURUM_ALANI.bottom + 16)
    return [
        pygame.Rect(DURUM_ALANI.left + (i % 2) * (genislik + bosluk), ust + (i // 2) * (yukseklik + bosluk),
                    genislik, yukseklik)
        for i in range(adet)
    ]


class SinifModu:
    def __init__(self, paket):
        self.paket = paket
        self.yazilar = Yazilar()
        self.takim_sayisi = VARSAYILAN_TAKIM_SAYISI
        self.sure = VARSAYILAN_SURE
        self.sayac = Sayac(0)
        self.oturum = None
        self.ekran_adi = "kurulum"
        self.dokunulabilir = {}
        self.secili_alan = None

        self.ipucu = Buton(f"İPUCU AL (kart {IPUCLU_PUAN} puan olur)", (440, 600, 400, 64), (150, 90, 30))
        self.sayi_butonlari = {
            sayi: Buton(str(sayi), (440 + i * 140, 262, 120, 84), PANEL)
            for i, sayi in enumerate(range(EN_AZ_TAKIM, EN_COK_TAKIM + 1))
        }
        self.sure_butonlari = {
            sure: Buton(_sure_etiketi(sure), (GENISLIK // 2 - len(SURE_SECENEKLERI) * 85 + 10 + i * 170, 500, 150, 70), PANEL)
            for i, sure in enumerate(SURE_SECENEKLERI)
        }
        self.basla = Buton("BAŞLA", (490, 602, 300, 90), MAVI)
        self.guvenli = Buton("GÜVENLİ", (300, 590, 300, 100), YESIL)
        self.tehlikeli = Buton("TEHLİKELİ", (680, 590, 300, 100), KIRMIZI)
        # Sağ alt köşe boş kalmalı: Netlify'ın rozeti orada durur (197x64 piksel) ve üstüne gelen dokunuşu alır.
        self.ipuclari = Buton("İPUÇLARINI GÖSTER", (880, 564, 360, 42), (150, 90, 30))
        self.devam = Buton("SONRAKİ KART >", (880, 610, 360, 46), MAVI)
        self.yeniden = Buton("YENİ OTURUM", (470, 580, 340, 100), MAVI)
        self.geri = Buton("< GERİ AL", (1090, 14, 170, 46), PANEL)
        self.sayac_alani = pygame.Rect(830, 14, 240, 46)

    # --- zaman ---

    def guncelle(self, gecen):
        if self.ekran_adi == "kart":
            self.sayac.guncelle(gecen)

    # --- dokunma ---

    def dokun(self, konum):
        if self.ekran_adi in OTURUM_EKRANLARI and self.oturum.geri_alinabilir and self.geri.tiklandi(konum):
            self._geri_al()
            return
        getattr(self, "_dokun_" + self.ekran_adi)(konum)

    def _geri_al(self):
        o = self.oturum
        onceki_kart = o.kart_sirasi
        o.geri_al()
        self.secili_alan = None
        self.ekran_adi = "son" if o.bitti else ("aciklama" if o.cevaplandi else "kart")
        if self.ekran_adi == "kart" and o.kart_sirasi != onceki_kart:
            self.sayac.sifirla()

    def _kart_ekranina_gec(self):
        self.secili_alan = None
        self.sayac.sifirla()
        self.ekran_adi = "son" if self.oturum.bitti else "kart"

    def _dokun_kurulum(self, konum):
        for sayi, buton in self.sayi_butonlari.items():
            if buton.tiklandi(konum):
                self.takim_sayisi = sayi
        for sure, buton in self.sure_butonlari.items():
            if buton.tiklandi(konum):
                self.sure = sure
        if self.basla.tiklandi(konum):
            adlar = [ad for ad, _ in TAKIMLAR[: self.takim_sayisi]]
            self.oturum = Oturum(self.paket["kartlar"], adlar)
            self.sayac = Sayac(self.sure)
            self._kart_ekranina_gec()

    def _secenek_alanlari(self):
        kart = self.oturum.kart
        return secenek_alanlari(len(kart["secenekler"]), kart["tur"])

    def _cevapla(self, cevap):
        self.oturum.cevapla(cevap)
        self.secili_alan = None
        self.ekran_adi = "aciklama"

    def _dokun_kart(self, konum):
        if self.sayac.acik and self.sayac_alani.collidepoint(konum):
            self.sayac.duraklat_devam()
            return
        if self.oturum.durum_karti:
            if self.ipucu.tiklandi(konum):
                self.oturum.ipucu_al()
                return
            for sira, rect in enumerate(self._secenek_alanlari()):
                if rect.collidepoint(konum):
                    self._cevapla(sira)
            return
        for buton, cevap in ((self.guvenli, "guvenli"), (self.tehlikeli, "tehlikeli")):
            if buton.tiklandi(konum):
                self._cevapla(cevap)

    def _dokun_aciklama(self, konum):
        if self.devam.tiklandi(konum):
            self.oturum.sonraki()
            self._kart_ekranina_gec()
            return
        if self.oturum.tehlike_avi and self.ipuclari.tiklandi(konum):
            self.oturum.ipuclarini_goster()
            self.secili_alan = None
            return
        acilan = self.oturum.bulunan_bayraklar | self.oturum.gosterilen_bayraklar
        for alan, rect in self.dokunulabilir.items():
            if rect.collidepoint(konum) and (self.oturum.bayrak_bul(alan) or alan in acilan):
                self.secili_alan = alan

    def _dokun_son(self, konum):
        if self.yeniden.tiklandi(konum):
            self.oturum = None
            self.ekran_adi = "kurulum"

    # --- çizim ---

    def ciz(self, ekran):
        ekran.fill(ARKA_PLAN)
        getattr(self, "_ciz_" + self.ekran_adi)(ekran)
        if self.ekran_adi in OTURUM_EKRANLARI and self.oturum.geri_alinabilir:
            self.geri.ciz(ekran, self.yazilar.kucuk)

    def _ciz_kurulum(self, ekran):
        y = self.yazilar
        ortala(ekran, "SİBER ODA · SINIF MODU", y.buyuk, 90, SARI)
        ortala(ekran, f"{self.paket['ad']}  ·  {len(self.paket['kartlar'])} kart", y.kucuk, 145, SOLUK)
        ortala(ekran, "Kaç takım?", y.orta, 225)
        for sayi, buton in self.sayi_butonlari.items():
            buton.ciz(ekran, y.buyuk, cerceve=SARI if sayi == self.takim_sayisi else None)
        x = (1280 - self.takim_sayisi * 250) // 2
        for ad, renk in TAKIMLAR[: self.takim_sayisi]:
            pygame.draw.rect(ekran, renk, (x + 10, 364, 230, 60), border_radius=14)
            etiket = y.kucuk.render(ad, True, TAKIM_YAZI_RENGI[ad])
            ekran.blit(etiket, etiket.get_rect(center=(x + 125, 394)))
            x += 250
        ortala(ekran, "Tartışma süresi (her kart için)", y.orta, 470)
        for sure, buton in self.sure_butonlari.items():
            buton.ciz(ekran, y.orta, cerceve=SARI if sure == self.sure else None)
        self.basla.ciz(ekran, y.orta)

    def _ciz_ust_bilgi(self, ekran, sayac_goster=False):
        y = self.yazilar
        x = 30
        for i, takim in enumerate(self.oturum.takimlar):
            etiket = y.kucuk.render(f"{takim['ad']}: {takim['puan']}", True, TAKIM_YAZI_RENGI[takim['ad']])
            kutu = etiket.get_rect(topleft=(x, 22)).inflate(24, 14)
            pygame.draw.rect(ekran, TAKIM_RENGI[takim['ad']], kutu, border_radius=10)
            if i == self.oturum.takim_sirasi:
                pygame.draw.rect(ekran, YAZI, kutu.inflate(8, 8), width=4, border_radius=12)
            ekran.blit(etiket, (x, 22))
            x += kutu.width + 24
        if sayac_goster and self.sayac.acik:
            renk = KIRMIZI if self.sayac.uyari else PANEL
            pygame.draw.rect(ekran, renk, self.sayac_alani, border_radius=12)
            metin = y.kucuk.render(self.sayac.metin, True, BEYAZ)
            ekran.blit(metin, metin.get_rect(center=self.sayac_alani.center))
        else:
            sira = y.kucuk.render(f"Kart {self.oturum.kart_sirasi + 1}/{len(self.oturum.kartlar)}", True, SOLUK)
            ekran.blit(sira, sira.get_rect(midright=(self.geri.rect.left - 20, self.geri.rect.centery)))

    def _karti_ciz(self, ekran):
        self.dokunulabilir = karti_ciz(
            ekran, self.oturum.kart, self.yazilar,
            self.oturum.bulunan_bayraklar, self.oturum.gosterilen_bayraklar,
        )

    def _secenekleri_ciz(self, ekran):
        o = self.oturum
        secenekler = o.kart["secenekler"]
        for sira, (secenek, rect) in enumerate(zip(secenekler, self._secenek_alanlari())):
            renk, yazi = PANEL, BEYAZ
            if o.cevaplandi:
                if sira == o.dogru_secenek:
                    renk = YESIL
                elif sira == o.secilen:
                    renk = KIRMIZI
                else:
                    renk, yazi = SONUK, SOLUK
            pygame.draw.rect(ekran, renk, rect, border_radius=16)
            satirlar = satirlara_bol(f"{HARFLER[sira]})  {secenek['metin']}", self.yazilar.kucuk, rect.width - 40)
            satirlar = satirlar[: rect.height // 30]
            ust = rect.centery - len(satirlar) * 15 + 4
            for i, satir in enumerate(satirlar):
                ekran.blit(self.yazilar.kucuk.render(satir, True, yazi), (rect.left + 20, ust + i * 30))

    def _ciz_kart(self, ekran):
        self._ciz_ust_bilgi(ekran, sayac_goster=True)
        self._karti_ciz(ekran)
        if self.oturum.durum_karti:
            self._secenekleri_ciz(ekran)
            if self.oturum.ipucu_alinabilir:
                self.ipucu.ciz(ekran, self.yazilar.kucuk)
            elif self.oturum.ipucu_acildi:
                metin = f"İpucu: {self.oturum.kart['ipucu']}"
                for i, satir in enumerate(satirlara_bol(metin, self.yazilar.kucuk, ACIKLAMA_GENISLIGI)[:3]):
                    ekran.blit(self.yazilar.kucuk.render(satir, True, TURUNCU), (140, 600 + i * 30))
        else:
            self.guvenli.ciz(ekran, self.yazilar.orta)
            self.tehlikeli.ciz(ekran, self.yazilar.orta)

    def _aciklama_metni(self):
        o = self.oturum
        if self.secili_alan:
            return o.bayrak(self.secili_alan)["aciklama"], SARI
        if o.tehlike_avi:
            return f"Şimdi tehlikeleri bulun: şüpheli yerlere dokunun! Kalan: {o.kalan_bayrak_sayisi} tehlike.", YAZI
        if o.tehlikeli_kart and not o.son_cevap_dogru:
            return "Turuncu çerçeveli yerler tehlikeli. Nedenini görmek için dokunun.", YAZI
        return o.kart["aciklama"], SARI

    def _sonuc_metni(self):
        o = self.oturum
        if o.durum_karti:
            if o.son_cevap_dogru:
                return f"DOĞRU!  ·  +{o.kart_puani} puan", YESIL
            return f"YANLIŞ  ·  Doğru seçenek: {HARFLER[o.dogru_secenek]}  ·  0 puan", KIRMIZI
        if not o.son_cevap_dogru:
            cevap = "TEHLİKELİ" if o.tehlikeli_kart else "GÜVENLİ"
            return f"YANLIŞ  ·  Doğru cevap: {cevap}  ·  0 puan", KIRMIZI
        if o.tehlikeli_kart:
            return f"DOĞRU, bu bir tuzak!  ·  Bu karttan: {o.kart_puani}/{KART_PUANI} puan", YESIL
        return f"DOĞRU, bu güvenli!  ·  +{KART_PUANI} puan", YESIL

    def _ciz_aciklama(self, ekran):
        y = self.yazilar
        self._ciz_ust_bilgi(ekran)
        self._karti_ciz(ekran)
        if self.oturum.durum_karti:
            self._secenekleri_ciz(ekran)
        sonuc, renk = self._sonuc_metni()
        ekran.blit(y.orta.render(sonuc, True, renk), (40, 572))
        metin, renk = self._aciklama_metni()
        for i, satir in enumerate(satirlara_bol(metin, y.kucuk, ACIKLAMA_GENISLIGI)[:3]):
            ekran.blit(y.kucuk.render(satir, True, renk), (40, 618 + i * 30))
        if self.oturum.tehlike_avi:
            self.ipuclari.ciz(ekran, y.kucuk)
        # Son kartta "sonraki kart" demek devamı var sandırır; sonuç ekranına geçtiği açık olsun.
        self.devam.metin = "BİTİR · SONUÇLAR >" if self.son_kart else "SONRAKİ KART >"
        self.devam.ciz(ekran, y.kucuk)

    @property
    def son_kart(self):
        return self.oturum.kart_sirasi == len(self.oturum.kartlar) - 1

    def _ciz_son(self, ekran):
        y = self.yazilar
        ortala(ekran, "OTURUM BİTTİ", y.buyuk, 140, SARI)
        for i, (derece, takim) in enumerate(self.oturum.siralama()):
            satir = pygame.Rect(390, 220 + i * 76, 500, 62)
            pygame.draw.rect(ekran, TAKIM_RENGI[takim["ad"]], satir, border_radius=14)
            metin = f"{derece}. {takim['ad']}  ·  {takim['puan']} puan"
            etiket = y.orta.render(metin, True, TAKIM_YAZI_RENGI[takim["ad"]])
            ekran.blit(etiket, etiket.get_rect(center=satir.center))
        self.yeniden.ciz(ekran, y.orta)


def hata_ciz(ekran, yazilar, mesaj):
    """Kart paketi bozuksa ya da beklenmeyen bir hata olursa oyun donmasın; öğretmen ekranda görsün."""
    ekran.fill(ARKA_PLAN)
    ortala(ekran, "Bir hata oluştu", yazilar.buyuk, 260, TURUNCU)
    for i, satir in enumerate(satirlara_bol(mesaj, yazilar.kucuk, 1100)[:4]):
        ortala(ekran, satir, yazilar.kucuk, 340 + i * 34)
