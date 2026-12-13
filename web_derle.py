"""Sınıf Modu'nu tarayıcı için derler: pygbag ile paketler, yükleme ekranını Türkçeleştirip büyütür,
sonra pygbag-selfhost ile Python ortamını sitenin kendisine koyar ve büyük dosyaları parçalara böler.

Kullanım (depo kökünden):  python -X utf8 web_derle.py
Çıktı: sinif_modu/build/web/  (bu klasörün içeriği siteye yüklenir)

Neden: okul ağlarında github.io çoğu zaman engelli; ev internetinde de uzun indirme yarıda kesilip
oyun "Yükleniyor" ekranında kalıyordu. pygbag-selfhost ikisini de çözer.
"""
import os
import subprocess
import sys

import pygbag_selfhost

KOK = os.path.dirname(os.path.abspath(__file__))
SAYFA = os.path.join(KOK, "sinif_modu", "build", "web", "index.html")

ARKA_PLAN = "#121826"  # oyunun arka planıyla aynı (arayuz.ARKA_PLAN)
YAZI = "#ebf0fa"

DEGISIKLIKLER = [
    ("<title>sinif_modu</title>", "<title>Siber Oda · Sınıf Modu</title>"),
    ('<div id="infobox">Loading, please wait ...</div>', '<div id="infobox">Yükleniyor, lütfen bekleyin...</div>'),
    # Gömülü Python kodu kutuya kendi İngilizce yazısını yazar ("Ready to start...", "installing ...").
    # Türkçesini Python'a vermek işe yaramadı: Python→sayfa köprüsü Türkçe harfleri bozuyor ("HazÄ±r"),
    # \u kaçışı da kurtarmadı. Bu yüzden Türkçe hiç köprüden geçmez: sayfadaki küçük bir betik kutuyu
    # izler, İngilizce yazı gelince yerine Türkçesini koyar (betik HTML'de, tarayıcı onu UTF-8 okur).
    ("</body>", """<script>
(function () {
    const kutu = document.getElementById("infobox");
    const cevir = () => {
        const metin = kutu.innerText;
        if (metin.startsWith("Ready to start")) {
            kutu.innerText = "Hazır! Başlamak için ekrana dokunun";
        } else if (metin.startsWith("installing ")) {
            kutu.innerText = "Yükleniyor: " + metin.slice("installing ".length);
        }
    };
    new MutationObserver(cevir).observe(kutu, {childList: true, characterData: true, subtree: true});
    cevir();
})();
</script>
</body>"""),
    ('<div class="emscripten" id="status">Downloading...</div>',
     '<div class="emscripten" id="status">İndiriliyor...</div>'),
    # Kutu yok: yazı doğrudan koyu arka planın üstünde, büyük ve açık renk.
    ("""            background: green;
            color: blue;
            font-weight: bold;
            padding: 12px 24px;""",
     f"""            background: transparent;
            color: {YAZI};
            font-weight: bold;
            font-size: 56px;
            text-align: center;
            max-width: 90vw;
            padding: 0;
            /* Şablonun JS'i kutuyu piksel hesabıyla konumlar; ilk karede ortalanmamış görünür. */
            left: 50% !important;
            top: 45% !important;
            transform: translate(-50%, -50%);"""),
    # "İndiriliyor" yazısı ortadaki mesajı tekrarlıyor: gizlenir, yalnız ilerleme çubuğu kalır.
    ("""            font-weight: bold;
            color: rgb(120, 120, 120);""",
     """            display: none !important;"""),
    ("""            height: 20px;
            width: 300px;""",
     """            height: 32px;
            width: 60vw;
            position: fixed;
            left: 20vw;
            top: 58%;"""),
    # Şablonun JS'i oyun açılınca sayfayı griye boyuyor (oyunun üstünde/altında gri şerit): !important ile ezilir.
    ("background-color:powderblue;", f"background-color:{ARKA_PLAN} !important;"),
]


def derle():
    ortam = dict(os.environ, PYTHONUTF8="1")
    subprocess.run([sys.executable, "-X", "utf8", "-m", "pygbag", "--build", "sinif_modu"], cwd=KOK, env=ortam, check=True)


def sayfayi_duzelt():
    with open(SAYFA, encoding="utf-8") as f:
        metin = f.read()
    for eski, yeni in DEGISIKLIKLER:
        adet = metin.count(eski)
        if adet != 1:
            raise SystemExit(f"Şablon beklenenden farklı ({adet} eşleşme): {eski[:60]!r}")
        metin = metin.replace(eski, yeni)
    with open(SAYFA, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)


if __name__ == "__main__":
    derle()
    sayfayi_duzelt()
    pygbag_selfhost.run(os.path.dirname(SAYFA), lang="tr")
    print(f"Hazır: {SAYFA}")
