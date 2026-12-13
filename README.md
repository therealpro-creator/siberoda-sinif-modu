# Siber Oda · Sınıf Modu

Akıllı tahtada, bütün sınıfın takım hâlinde oynadığı bir **siber güvenlik etkinliği**.
Kurulum gerekmez: tahtanın tarayıcısında açılır, dokunarak oynanır.

**Oyna:** https://siberoda-sinif.netlify.app

Lise öğrencileri için 12 kart: sahte giriş sayfaları, giriş kayıtlarından ele geçirilen hesabı
bulma, şifre kırma bulmacaları, dosyanın içine bakıp kılık değiştirmiş programı yakalama ve
birbirine bağlı üç adımlık bir siber olay. Bütün kişiler, adresler ve olaylar hayalidir;
içerik yalnız savunma amaçlıdır.

## Nasıl oynanır

1. Öğretmen sınıfı 2-4 takıma ayırır, isterse kart başına süre seçer (30 / 60 / 120 sn).
2. Sırası gelen takım kartı tartışır, tahtaya dokunarak cevap verir.
3. Tehlikeli kartta takım, tehlikeleri tek tek bulup dokundukça puan alır.
4. Bulmacada ipucu alınabilir; ipucu alan takım o karttan 10 yerine 5 puan alır.
5. Yanlış dokunuş **GERİ AL** ile düzeltilir.

## Okul ağında ve yavaş internette

Okul ağlarında github.io çoğu zaman engelli olduğu için oyunun Python ortamı da sitenin kendi
içinde durur. Büyük dosyalar küçük parçalar hâlinde iner, kopan parça yeniden denenir. Bunu
[pygbag-selfhost](https://github.com/therealpro-creator/pygbag-selfhost) yapar.

## Geliştirme

```sh
python -m venv .venv
.venv/Scripts/pip install -r requirements-web.txt      # Linux/Mac: .venv/bin/pip
.venv/Scripts/python sinif_modu/main.py                # masaüstünde oyna
.venv/Scripts/python tests/test_sinif_modu.py          # testler
.venv/Scripts/python -X utf8 web_derle.py              # tarayıcı sürümü: sinif_modu/build/web
```

Kartlar `sinif_modu/kartlar.json` dosyasında; biçimi `sinif_modu/kart_paketi.py` başında
anlatılıyor ve oyun açılırken doğrulanıyor. Yeni kart önerisi için issue açabilirsin.

## Lisans

Kod MIT, kart metinleri [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): kaynak
göstererek kullanabilir, değiştirebilir, okulunda oynatabilirsin.

---

*English:* A touch-friendly cyber-security quiz game for classroom smart boards, played by
2-4 teams. Runs in the browser (pygame + pygbag). Content is in Turkish.
