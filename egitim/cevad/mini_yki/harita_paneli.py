import os
import re
import json
import math
from PIL import Image
from PyQt5.QtCore import QUrl, pyqtSignal
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings

Image.MAX_IMAGE_PIXELS = None


def _utm_to_wgs84(easting, northing, zone_number, northern=True):
    """UTM metre koordinatlarını harici kütüphane gerektirmeden WGS84 (enlem, boylam) derecesine çevirir."""
    a = 6378137.0
    e = 0.081819190842622
    e1sq = 0.006739496742276434
    k0 = 0.9996
    x = easting - 500000.0
    y = northing if northern else northing - 10000000.0
    m = y / k0
    mu = m / (a * (1.0 - e**2 / 4.0 - 3.0 * e**4 / 64.0 - 5.0 * e**6 / 256.0))
    e1 = (1.0 - math.sqrt(1.0 - e**2)) / (1.0 + math.sqrt(1.0 - e**2))
    fp = (
        mu
        + (3.0 * e1 / 2.0 - 27.0 * e1**3 / 32.0) * math.sin(2.0 * mu)
        + (21.0 * e1**2 / 16.0 - 55.0 * e1**4 / 32.0) * math.sin(4.0 * mu)
        + (151.0 * e1**3 / 96.0) * math.sin(6.0 * mu)
        + (1097.0 * e1**4 / 512.0) * math.sin(8.0 * mu)
    )
    c1 = e1sq * (math.cos(fp) ** 2)
    t1 = math.tan(fp) ** 2
    r1 = a * (1.0 - e**2) / ((1.0 - (e * math.sin(fp)) ** 2) ** 1.5)
    n1 = a / math.sqrt(1.0 - (e * math.sin(fp)) ** 2)
    d = x / (n1 * k0)
    lat = fp - (n1 * math.tan(fp) / r1) * (
        d**2 / 2.0
        - (5.0 + 3.0 * t1 + 10.0 * c1 - 4.0 * c1**2 - 9.0 * e1sq) * d**4 / 24.0
        + (61.0 + 90.0 * t1 + 298.0 * c1 + 45.0 * t1**2 - 3.0 * c1**2 - 252.0 * e1sq)
        * d**6
        / 720.0
    )
    lon_origin = (zone_number - 1) * 6 - 180 + 3
    lon = math.radians(lon_origin) + (
        d
        - (1.0 + 2.0 * t1 + c1) * d**3 / 6.0
        + (5.0 - 2.0 * c1 + 28.0 * t1 - 3.0 * c1**2 + 8.0 * e1sq + 24.0 * t1**2)
        * d**5
        / 120.0
    ) / math.cos(fp)
    return math.degrees(lat), math.degrees(lon)


class HaritaPaneli(QWidget):
    """Leaflet uydu/sokak haritasını ve WebODM ortofoto katmanını gösteren sınıf."""

    nokta_tiklandi = pyqtSignal(float, float)         # Sol tık: anında git
    gorev_noktasi_eklendi = pyqtSignal(float, float)  # Sağ tık: özel rotaya ekle

    def __init__(self):
        super().__init__()
        self.setMinimumSize(520, 460)
        self.sayfa_hazir = False
        self.bekleyen_konum = None
        self.bekleyen_gorev = None
        self.bekleyen_ortofoto = None

        self.klasor = os.path.dirname(os.path.abspath(__file__))
        self.katman_klasoru = os.path.join(self.klasor, "katmanlar")

        self.tarayici = QWebEngineView()
        ayarlar = self.tarayici.settings()
        ayarlar.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
        ayarlar.setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)

        self.tarayici.loadFinished.connect(self._yukleme_tamamlandi)
        self.tarayici.titleChanged.connect(self._baslik_mesaji_yakala)

        html_yolu = os.path.join(self.klasor, "harita.html")
        self.tarayici.load(QUrl.fromLocalFile(html_yolu))

        duzen = QVBoxLayout()
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.addWidget(self.tarayici)
        self.setLayout(duzen)

        self._varsayilan_ortofoto_kontrol_et()

    def _varsayilan_ortofoto_kontrol_et(self):
        png_yolu = os.path.join(self.katman_klasoru, "varsayilan_ortofoto.png")
        json_yolu = os.path.join(self.katman_klasoru, "varsayilan_ortofoto.json")
        if os.path.exists(png_yolu) and os.path.exists(json_yolu):
            try:
                with open(json_yolu, "r", encoding="utf-8") as f:
                    veri = json.load(f)
                self.ortofoto_goster(png_yolu, veri["bounds"], odaklan=False)
            except Exception:
                pass

    def _yukleme_tamamlandi(self, basarili):
        self.sayfa_hazir = basarili
        if basarili:
            if self.bekleyen_ortofoto is not None:
                self.ortofoto_goster(*self.bekleyen_ortofoto)
            if self.bekleyen_konum is not None:
                self.konumu_guncelle(*self.bekleyen_konum)
            if self.bekleyen_gorev is not None:
                self.gorev_noktalarini_ayarla(self.bekleyen_gorev)

    def _baslik_mesaji_yakala(self, yeni_baslik):
        if yeni_baslik.startswith("GOTO:") or yeni_baslik.startswith("WP_ADD:"):
            try:
                parcalar = yeni_baslik.split(":")
                komut = parcalar[0]
                enlem_str, boylam_str = parcalar[1].split(",")
                lat, lon = float(enlem_str), float(boylam_str)
                if komut == "GOTO":
                    self.nokta_tiklandi.emit(lat, lon)
                else:
                    self.gorev_noktasi_eklendi.emit(lat, lon)
            except ValueError:
                pass

    def konumu_guncelle(self, enlem, boylam):
        self.bekleyen_konum = (enlem, boylam)
        if self.sayfa_hazir:
            self.tarayici.page().runJavaScript(f"konumuGuncelle({enlem}, {boylam});")

    def gorev_noktalarini_ayarla(self, noktalar):
        self.bekleyen_gorev = noktalar
        if self.sayfa_hazir:
            liste_json = json.dumps([[lat, lon] for lat, lon in noktalar])
            self.tarayici.page().runJavaScript(f"gorevRotasiCiz({liste_json});")

    def ortofoto_goster(self, png_yolu, sinirlar, odaklan=True):
        self.bekleyen_ortofoto = (png_yolu, sinirlar, odaklan)
        if self.sayfa_hazir:
            dosya_url = QUrl.fromLocalFile(os.path.abspath(png_yolu)).toString()
            sinir_json = json.dumps(sinirlar)
            odak_js = "true" if odaklan else "false"
            self.tarayici.page().runJavaScript(
                f"ortofotoKatmaniEkle({json.dumps(dosya_url)}, {sinir_json}, {odak_js});"
            )

    def geotiff_yukle(self, tif_yolu):
        """WebODM'den çıkan GeoTIFF (.tif) dosyasının GPS koordinatlarını okuyup Leaflet katmanı yapar."""
        im = Image.open(tif_yolu)
        w, h = im.size
        tags = im.tag_v2

        if 33550 not in tags or 33922 not in tags:
            raise ValueError("Seçilen TIFF dosyasında GeoTIFF koordinat etiketi bulunamadı.")

        dx, dy = float(tags[33550][0]), float(tags[33550][1])
        tie = tags[33922]
        sol_x, ust_y = float(tie[3]), float(tie[4])
        sag_x = sol_x + (w * dx)
        alt_y = ust_y - (h * dy)

        crs_metni = str(tags.get(34737, ""))
        utm_eslesme = re.search(r"UTM zone (\d+)([NS])", crs_metni, re.IGNORECASE)
        if utm_eslesme:
            zone = int(utm_eslesme.group(1))
            kuzey_mi = utm_eslesme.group(2).upper() == "N"
            guney, bati = _utm_to_wgs84(sol_x, alt_y, zone, kuzey_mi)
            kuzey, dogu = _utm_to_wgs84(sag_x, ust_y, zone, kuzey_mi)
        else:
            # Doğrudan WGS84 derece ise
            guney, bati, kuzey, dogu = alt_y, sol_x, ust_y, sag_x

        os.makedirs(self.katman_klasoru, exist_ok=True)
        hedef_png = os.path.join(self.katman_klasoru, "yuklenen_ortofoto.png")
        hedef_genislik = min(w, 2048)
        hedef_yukseklik = max(1, int(h * hedef_genislik / w))
        onizleme = im.resize((hedef_genislik, hedef_yukseklik), Image.LANCZOS)
        onizleme.save(hedef_png)

        sinirlar = [[guney, bati], [kuzey, dogu]]
        self.ortofoto_goster(hedef_png, sinirlar, odaklan=True)
        return sinirlar


    def ortofoto_goster(self, png_yolu, sinirlar, odaklan=True):
        self.bekleyen_ortofoto = (png_yolu, sinirlar, odaklan)
        if self.sayfa_hazir:
            dosya_url = QUrl.fromLocalFile(os.path.abspath(png_yolu)).toString()
            sinir_json = json.dumps(sinirlar)
            odak_js = "true" if odaklan else "false"
            self.tarayici.page().runJavaScript(
                f"ortofotoKatmaniEkle({json.dumps(dosya_url)}, {sinir_json}, {odak_js});"
            )

    def geotiff_yukle(self, tif_yolu):
        """WebODM'den çıkan GeoTIFF (.tif) dosyasının GPS koordinatlarını okuyup Leaflet katmanı yapar."""
        im = Image.open(tif_yolu)
        w, h = im.size
        tags = im.tag_v2

        if 33550 not in tags or 33922 not in tags:
            raise ValueError("Seçilen TIFF dosyasında GeoTIFF koordinat etiketi bulunamadı.")

        dx, dy = float(tags[33550][0]), float(tags[33550][1])
        tie = tags[33922]
        sol_x, ust_y = float(tie[3]), float(tie[4])
        sag_x = sol_x + (w * dx)
        alt_y = ust_y - (h * dy)

        crs_metni = str(tags.get(34737, ""))
        utm_eslesme = re.search(r"UTM zone (\d+)([NS])", crs_metni, re.IGNORECASE)
        if utm_eslesme:
            zone = int(utm_eslesme.group(1))
            kuzey_mi = utm_eslesme.group(2).upper() == "N"
            guney, bati = _utm_to_wgs84(sol_x, alt_y, zone, kuzey_mi)
            kuzey, dogu = _utm_to_wgs84(sag_x, ust_y, zone, kuzey_mi)
        else:
            # Doğrudan WGS84 derece ise
            guney, bati, kuzey, dogu = alt_y, sol_x, ust_y, sag_x

        os.makedirs(self.katman_klasoru, exist_ok=True)
        hedef_png = os.path.join(self.katman_klasoru, "yuklenen_ortofoto.png")
        hedef_genislik = min(w, 2048)
        hedef_yukseklik = max(1, int(h * hedef_genislik / w))
        onizleme = im.resize((hedef_genislik, hedef_yukseklik), Image.LANCZOS)
        onizleme.save(hedef_png)

        sinirlar = [[guney, bati], [kuzey, dogu]]
        self.ortofoto_goster(hedef_png, sinirlar, odaklan=True)
        return sinirlar