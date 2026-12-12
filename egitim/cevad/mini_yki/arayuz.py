from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget,
    QPushButton,
    QLabel,
    QComboBox,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
)

try:
    from .drone_kontrolcu import DroneKontrolcu
    from .harita_paneli import HaritaPaneli
    from .yapay_ufuk import YapayUfukWidget
    from .gorevler import HAZIR_GOREVLER, OZEL_ROTA_ADI, metre_listesini_gps_yap
except ImportError:
    from drone_kontrolcu import DroneKontrolcu
    from harita_paneli import HaritaPaneli
    from yapay_ufuk import YapayUfukWidget
    from gorevler import HAZIR_GOREVLER, OZEL_ROTA_ADI, metre_listesini_gps_yap

# Drone henüz bağlanmadan önce haritanın ilk açılış merkezi (önizleme için)
VARSAYILAN_HARITA_MERKEZI = (39.87209, 32.73219)


class MiniYKI(QWidget):
    """Sol tarafta yapay ufuk, telemetri, görev seçici ve butonları; sağ tarafta Leaflet haritasını barındıran ana pencere."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cevad - Mini Yer İstasyonu")
        self.resize(1060, 700)

        self.ozel_gorev_noktalari = []  # Haritaya sağ tıklayarak eklenen noktalar
        self._ilk_gps_alindi = False

        # Arka plan drone kontrolcüsünü başlat
        self.kontrolcu = DroneKontrolcu()
        self.kontrolcu.start()

        # 1. Dairesel Su Terazisi / Yapay Ufuk & Pusula Göstergesi
        self.yapay_ufuk = YapayUfukWidget()

        # 2. Canlı Telemetri Etiketleri (QLabel)
        self.durum_label = QLabel("Durum: Bağlı Değil")
        self.durum_label.setObjectName("durumEtiketi")
        self.durum_label.setWordWrap(True)
        self.irtifa_label = QLabel("İrtifa: 0.0 m")
        self.batarya_label = QLabel("Batarya: %0")
        self.konum_label = QLabel("Konum: - , -")
        self.mod_label = QLabel("Uçuş Modu: -")

        # 3. Görev Seçici Açılır Menü (QComboBox)
        self.gorev_secici = QComboBox()
        self.gorev_secici.addItem("-- Görev Seçiniz --")
        for gorev_adi in HAZIR_GOREVLER:
            self.gorev_secici.addItem(gorev_adi)
        self.gorev_secici.addItem(OZEL_ROTA_ADI)

        # 4. Kontrol Butonları (QPushButton)
        self.baglan_btn = QPushButton("Bağlan")
        self.baglan_btn.setObjectName("baglanBtn")

        self.arm_btn = QPushButton("ARM")
        self.arm_btn.setObjectName("armBtn")

        self.kalk_btn = QPushButton("Kalk")
        self.kalk_btn.setObjectName("kalkBtn")

        self.gorev_btn = QPushButton("Seçili Görevi Başlat")
        self.gorev_btn.setObjectName("gorevBtn")

        self.temizle_btn = QPushButton("Temizle")
        self.temizle_btn.setObjectName("temizleBtn")
        self.temizle_btn.setFixedWidth(72)
        self.temizle_btn.setToolTip("Haritadaki görev rotasını temizle")

        self.in_btn = QPushButton("İn")
        self.in_btn.setObjectName("inBtn")

        self.ortofoto_btn = QPushButton("Ortofoto Yükle (.tif)")
        self.ortofoto_btn.setObjectName("ortofotoBtn")
        self.ortofoto_btn.setToolTip("WebODM'den çıkan GeoTIFF (.tif) haritasını Leaflet katmanı olarak ekler")

        # 5. Sağ Panel: Gerçek Leaflet Uydu & Sokak Haritası
        self.harita = HaritaPaneli()

        # 6. Buton ve Menü Bağlantıları
        self.baglan_btn.clicked.connect(self.baglan_tiklandi)
        self.arm_btn.clicked.connect(self.arm_tiklandi)
        self.kalk_btn.clicked.connect(self.kalk_tiklandi)
        self.gorev_btn.clicked.connect(self.gorev_tiklandi)
        self.temizle_btn.clicked.connect(self.rotayi_temizle)
        self.in_btn.clicked.connect(self.in_tiklandi)
        self.ortofoto_btn.clicked.connect(self.ortofoto_yukle_tiklandi)
        self.gorev_secici.currentTextChanged.connect(self.gorev_secimi_degisti)

        self.harita.nokta_tiklandi.connect(self.haritaya_tiklandi)
        self.harita.gorev_noktasi_eklendi.connect(self.ozel_nokta_eklendi)

        # 7. Drone -> Ekran Canlı Veri Bağlantıları
        self.kontrolcu.durum_sinyali.connect(self.durum_label.setText)
        self.kontrolcu.irtifa_sinyali.connect(
            lambda irtifa: self.irtifa_label.setText(f"İrtifa: {irtifa:.1f} m")
        )
        self.kontrolcu.batarya_sinyali.connect(
            lambda yuzde: self.batarya_label.setText(f"Batarya: %{yuzde:.0f}")
        )
        self.kontrolcu.konum_sinyali.connect(self.konum_geldi)
        self.kontrolcu.mod_sinyali.connect(
            lambda mod: self.mod_label.setText(f"Uçuş Modu: {mod}")
        )
        self.kontrolcu.egim_sinyali.connect(self.yapay_ufuk.acilari_guncelle)
        self.kontrolcu.gorev_noktalari_sinyali.connect(
            self.harita.gorev_noktalarini_ayarla
        )

        # 8. Sol Paneli Dikey Diz (QVBoxLayout)
        gorev_satiri = QHBoxLayout()
        gorev_satiri.setSpacing(6)
        gorev_satiri.addWidget(self.gorev_btn, stretch=1)
        gorev_satiri.addWidget(self.temizle_btn)

        sol_duzen = QVBoxLayout()
        sol_duzen.setSpacing(6)
        sol_duzen.addWidget(self.yapay_ufuk, alignment=Qt.AlignHCenter)
        sol_duzen.addWidget(self.durum_label)
        sol_duzen.addWidget(self.irtifa_label)
        sol_duzen.addWidget(self.batarya_label)
        sol_duzen.addWidget(self.konum_label)
        sol_duzen.addWidget(self.mod_label)
        sol_duzen.addSpacing(4)
        sol_duzen.addWidget(self.baglan_btn)
        sol_duzen.addWidget(self.arm_btn)
        sol_duzen.addWidget(self.kalk_btn)
        sol_duzen.addSpacing(4)
        sol_duzen.addWidget(self.gorev_secici)
        sol_duzen.addLayout(gorev_satiri)
        sol_duzen.addWidget(self.in_btn)
        sol_duzen.addWidget(self.ortofoto_btn)
        sol_duzen.addStretch()

        sol_panel = QWidget()
        sol_panel.setFixedWidth(285)
        sol_panel.setLayout(sol_duzen)

        # 9. Sol Panel + Sağda Haritayı Yan Yana Diz (QHBoxLayout)
        ana_duzen = QHBoxLayout()
        ana_duzen.setContentsMargins(10, 10, 10, 10)
        ana_duzen.setSpacing(10)
        ana_duzen.addWidget(sol_panel)
        ana_duzen.addWidget(self.harita, stretch=1)
        self.setLayout(ana_duzen)

        # Karbon-Antrasit yer istasyonu teması
        self.setStyleSheet("""
            QWidget {
                background-color: #14171c;
                color: #e5e7eb;
                font-size: 12.5px;
            }
            QLabel {
                background-color: #1e232b;
                padding: 7px 10px;
                border-radius: 6px;
                border: 1px solid #2e3642;
            }
            QLabel#durumEtiketi {
                border-left: 3px solid #10b981;
                color: #f8fafc;
                font-weight: bold;
            }
            QComboBox {
                background-color: #1e232b;
                color: #f8fafc;
                padding: 7px 10px;
                border-radius: 6px;
                border: 1px solid #475569;
                font-weight: bold;
            }
            QComboBox QAbstractItemView {
                background-color: #1e232b;
                color: #f8fafc;
                selection-background-color: #4f46e5;
            }
            QPushButton {
                color: #ffffff;
                font-weight: bold;
                padding: 8px;
                border-radius: 6px;
                border: none;
            }
            QPushButton#baglanBtn { background-color: #0d9488; }
            QPushButton#baglanBtn:hover { background-color: #0f766e; }

            QPushButton#armBtn { background-color: #d97706; }
            QPushButton#armBtn:hover { background-color: #b45309; }

            QPushButton#kalkBtn { background-color: #16a34a; }
            QPushButton#kalkBtn:hover { background-color: #15803d; }

            QPushButton#gorevBtn { background-color: #4f46e5; }
            QPushButton#gorevBtn:hover { background-color: #4338ca; }

            QPushButton#temizleBtn { background-color: #374151; }
            QPushButton#temizleBtn:hover { background-color: #4b5563; }

            QPushButton#inBtn { background-color: #dc2626; }
            QPushButton#inBtn:hover { background-color: #b91c1c; }

            QPushButton#ortofotoBtn { background-color: #0284c7; }
            QPushButton#ortofotoBtn:hover { background-color: #0369a1; }
        """)

    def _merkez_koordinat(self):
        if self.kontrolcu.son_enlem is not None:
            return self.kontrolcu.son_enlem, self.kontrolcu.son_boylam
        return VARSAYILAN_HARITA_MERKEZI

    def _secili_gorev_koordinatlari(self):
        secim = self.gorev_secici.currentText()
        if secim in HAZIR_GOREVLER:
            merkez_lat, merkez_lon = self._merkez_koordinat()
            return metre_listesini_gps_yap(merkez_lat, merkez_lon, HAZIR_GOREVLER[secim])
        if secim == OZEL_ROTA_ADI:
            return list(self.ozel_gorev_noktalari)
        return []

    def gorev_secimi_degisti(self, secim):
        if secim == "-- Görev Seçiniz --":
            self.harita.gorev_noktalarini_ayarla([])
        elif secim == OZEL_ROTA_ADI:
            self.harita.gorev_noktalarini_ayarla(self.ozel_gorev_noktalari)
            self.durum_label.setText(
                f"Durum: Özel rota modu ({len(self.ozel_gorev_noktalari)} nokta - Haritaya sağ tıklayın)"
            )
        else:
            koordinatlar = self._secili_gorev_koordinatlari()
            self.harita.gorev_noktalarini_ayarla(koordinatlar)
            self.durum_label.setText(f"Durum: '{secim}' haritada önizleniyor")

    def ozel_nokta_eklendi(self, enlem, boylam):
        self.ozel_gorev_noktalari.append((enlem, boylam))
        if self.gorev_secici.currentText() != OZEL_ROTA_ADI:
            self.gorev_secici.blockSignals(True)
            self.gorev_secici.setCurrentText(OZEL_ROTA_ADI)
            self.gorev_secici.blockSignals(False)
        self.harita.gorev_noktalarini_ayarla(self.ozel_gorev_noktalari)
        self.durum_label.setText(
            f"Durum: Özel rotaya {len(self.ozel_gorev_noktalari)}. nokta eklendi"
        )

    def rotayi_temizle(self):
        self.ozel_gorev_noktalari.clear()
        self.gorev_secici.setCurrentIndex(0)
        self.harita.gorev_noktalarini_ayarla([])
        self.durum_label.setText("Durum: Görev rotası temizlendi")

    def konum_geldi(self, enlem, boylam):
        self.konum_label.setText(f"Konum: {enlem:.5f}, {boylam:.5f}")
        self.harita.konumu_guncelle(enlem, boylam)
        if not self._ilk_gps_alindi:
            self._ilk_gps_alindi = True
            if self.gorev_secici.currentText() in HAZIR_GOREVLER:
                self.harita.gorev_noktalarini_ayarla(self._secili_gorev_koordinatlari())

    def baglan_tiklandi(self):
        self.kontrolcu.komut_gonder(self.kontrolcu.baglan())

    def arm_tiklandi(self):
        self.kontrolcu.komut_gonder(self.kontrolcu.arm())

    def kalk_tiklandi(self):
        self.kontrolcu.komut_gonder(self.kontrolcu.kalk())

    def gorev_tiklandi(self):
        secim = self.gorev_secici.currentText()
        if secim == "-- Görev Seçiniz --":
            self.durum_label.setText("Durum: Önce listeden bir görev seçin!")
            return
        koordinatlar = self._secili_gorev_koordinatlari()
        if not koordinatlar:
            self.durum_label.setText("Durum: Haritaya sağ tıklayarak görev noktası ekleyin!")
            return
        self.kontrolcu.komut_gonder(self.kontrolcu.gorevi_baslat(koordinatlar, secim))

    def in_tiklandi(self):
        self.kontrolcu.komut_gonder(self.kontrolcu.inis_yap())

    def ortofoto_yukle_tiklandi(self):
        dosya_yolu, _ = QFileDialog.getOpenFileName(
            self,
            "WebODM GeoTIFF Ortofoto Seç",
            "",
            "GeoTIFF Dosyaları (*.tif *.tiff)",
        )
        if not dosya_yolu:
            return
        try:
            self.harita.geotiff_yukle(dosya_yolu)
            self.durum_label.setText("Durum: Ortofoto katmanı haritaya eklendi!")
        except Exception as hata:
            self.durum_label.setText(f"Durum: Ortofoto hatası ({hata})")

    def haritaya_tiklandi(self, enlem, boylam):
        self.kontrolcu.komut_gonder(self.kontrolcu.noktaya_git(enlem, boylam))

    def closeEvent(self, event):
        self.kontrolcu.durdur()
        event.accept()
