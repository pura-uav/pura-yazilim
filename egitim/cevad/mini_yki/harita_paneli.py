import os
import json
from PyQt5.QtCore import QUrl, pyqtSignal
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings


class HaritaPaneli(QWidget):
    """Leaflet uydu/sokak haritasını gösteren ve tıklanan noktayı Python'a ileten sınıf."""

    nokta_tiklandi = pyqtSignal(float, float)       # Sol tık: anında git (enlem, boylam)
    gorev_noktasi_eklendi = pyqtSignal(float, float)  # Sağ tık: özel rotaya ekle (enlem, boylam)

    def __init__(self):
        super().__init__()
        self.setMinimumSize(520, 460)
        self.sayfa_hazir = False
        self.bekleyen_konum = None
        self.bekleyen_gorev = None

        self.tarayici = QWebEngineView()
        # Yerel harita.html dosyasının internetten Leaflet ve uydu karolarını çekebilmesi için izin ver
        ayarlar = self.tarayici.settings()
        ayarlar.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
        ayarlar.setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)

        self.tarayici.loadFinished.connect(self._yukleme_tamamlandi)
        self.tarayici.titleChanged.connect(self._baslik_mesaji_yakala)

        html_yolu = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harita.html")
        self.tarayici.load(QUrl.fromLocalFile(html_yolu))

        duzen = QVBoxLayout()
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.addWidget(self.tarayici)
        self.setLayout(duzen)

    def _yukleme_tamamlandi(self, basarili):
        self.sayfa_hazir = basarili
        if basarili:
            if self.bekleyen_konum is not None:
                self.konumu_guncelle(*self.bekleyen_konum)
            if self.bekleyen_gorev is not None:
                self.gorev_noktalarini_ayarla(self.bekleyen_gorev)

    def _baslik_mesaji_yakala(self, yeni_baslik):
        # harita.html içinde sol tıkta GOTO:..., sağ tıkta WP_ADD:... gönderilir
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
