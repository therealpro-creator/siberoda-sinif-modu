"""Tartışma sayacı: her kartta takımın düşünme süresi. Süre dolunca cevap vermez, yalnız uyarır;
kararı öğretmen verir. Sayaca dokunmak duraklatır / devam ettirir."""

SURE_SECENEKLERI = (0, 30, 60, 120)  # saniye; 0 = sayaç kapalı
UYARI_SURESI = 10  # son saniyeler kırmızı


class Sayac:
    def __init__(self, sure):
        self.sure = sure
        self.kalan = float(sure)
        self.duraklatildi = False

    @property
    def acik(self):
        return self.sure > 0

    @property
    def bitti(self):
        return self.acik and self.kalan <= 0

    @property
    def uyari(self):
        return self.acik and self.kalan <= UYARI_SURESI

    @property
    def metin(self):
        if self.bitti:
            return "SÜRE DOLDU"
        saniye = int(self.kalan + 0.999)  # 0,4 sn kala "0:01" görünsün, "0:00" değil
        return f"{saniye // 60}:{saniye % 60:02d}" + (" (durdu)" if self.duraklatildi else "")

    def sifirla(self):
        self.kalan = float(self.sure)
        self.duraklatildi = False

    def duraklat_devam(self):
        if self.acik and not self.bitti:
            self.duraklatildi = not self.duraklatildi

    def guncelle(self, gecen):
        if self.acik and not self.duraklatildi:
            self.kalan = max(0.0, self.kalan - gecen)
