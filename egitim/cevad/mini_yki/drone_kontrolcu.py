import math
import asyncio
from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan
from PyQt5.QtCore import QThread, pyqtSignal

# Başlangıç Konumu: Hacettepe Üniversitesi Beytepe Stadyumu
BASLANGIC_ENLEM = 39.87209
BASLANGIC_BOYLAM = 32.73219


class DroneKontrolcu(QThread):
    """Arka planda MAVSDK ile drone bağlantısını ve uçuş komutlarını yöneten sınıf."""

    durum_sinyali = pyqtSignal(str)
    irtifa_sinyali = pyqtSignal(float)
    batarya_sinyali = pyqtSignal(float)
    konum_sinyali = pyqtSignal(float, float)
    mod_sinyali = pyqtSignal(str)
    egim_sinyali = pyqtSignal(float, float, float)  # (roll, pitch, yaw)
    gorev_noktalari_sinyali = pyqtSignal(list)

    def __init__(self):
        super().__init__()
        self.loop = asyncio.new_event_loop()
        self.drone = None
        self.baglandi = False
        self.baglaniyor = False
        self.arm_edildi = False
        self.sim_ev_enlem = None
        self.sim_ev_boylam = None
        self.son_enlem = None
        self.son_boylam = None
        self.son_bagil_irtifa = 0.0
        self.ev_deniz_irtifasi = None

    def run(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def komut_gonder(self, async_gorev):
        asyncio.run_coroutine_threadsafe(async_gorev, self.loop)

    def durdur(self):
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.wait(1000)

    # --- KOORDİNAT DÖNÜŞÜMÜ (Simülasyon <-> Hacettepe Stadyumu, birebir metre ölçekli) ---
    def _sim_to_harita(self, sim_lat, sim_lon):
        kuzey_m = (sim_lat - self.sim_ev_enlem) * 111111.0
        dogu_m = (
            (sim_lon - self.sim_ev_boylam)
            * 111111.0
            * math.cos(math.radians(self.sim_ev_enlem))
        )
        harita_lat = BASLANGIC_ENLEM + (kuzey_m / 111111.0)
        harita_lon = BASLANGIC_BOYLAM + (
            dogu_m / (111111.0 * math.cos(math.radians(BASLANGIC_ENLEM)))
        )
        return harita_lat, harita_lon

    def _harita_to_sim(self, harita_lat, harita_lon):
        kuzey_m = (harita_lat - BASLANGIC_ENLEM) * 111111.0
        dogu_m = (
            (harita_lon - BASLANGIC_BOYLAM)
            * 111111.0
            * math.cos(math.radians(BASLANGIC_ENLEM))
        )
        sim_lat = self.sim_ev_enlem + (kuzey_m / 111111.0)
        sim_lon = self.sim_ev_boylam + (
            dogu_m / (111111.0 * math.cos(math.radians(self.sim_ev_enlem)))
        )
        return sim_lat, sim_lon

    # --- BAĞLANTI VE CANLI TELEMETRİ DİNLEYİCİLERİ ---
    async def baglan(self):
        if self.baglandi or self.baglaniyor:
            return

        self.baglaniyor = True
        self.durum_sinyali.emit("Durum: Simülasyona bağlanıyor (14540)...")

        try:
            self.drone = System()
            await self.drone.connect(system_address="udpin://0.0.0.0:14540")

            async for state in self.drone.core.connection_state():
                if state.is_connected:
                    self.baglandi = True
                    self.baglaniyor = False
                    self.durum_sinyali.emit("Durum: Drone Bağlandı! (Hacettepe Stadyumu)")
                    break

            self.loop.create_task(self.konum_dinle())
            self.loop.create_task(self.batarya_dinle())
            self.loop.create_task(self.mod_dinle())
            self.loop.create_task(self.arm_dinle())
            self.loop.create_task(self.egim_dinle())
            self.loop.create_task(self.gorev_ilerlemesi_dinle())
        except Exception as hata:
            self.baglaniyor = False
            self.durum_sinyali.emit(f"Durum: Bağlantı hatası ({hata})")

    async def konum_dinle(self):
        async for pos in self.drone.telemetry.position():
            if self.sim_ev_enlem is None:
                self.sim_ev_enlem = pos.latitude_deg
                self.sim_ev_boylam = pos.longitude_deg
            if self.ev_deniz_irtifasi is None:
                self.ev_deniz_irtifasi = pos.absolute_altitude_m - pos.relative_altitude_m

            harita_enlem, harita_boylam = self._sim_to_harita(
                pos.latitude_deg, pos.longitude_deg
            )
            self.son_enlem = harita_enlem
            self.son_boylam = harita_boylam
            self.son_bagil_irtifa = pos.relative_altitude_m

            self.irtifa_sinyali.emit(pos.relative_altitude_m)
            self.konum_sinyali.emit(harita_enlem, harita_boylam)

    async def batarya_dinle(self):
        async for bat in self.drone.telemetry.battery():
            self.batarya_sinyali.emit(bat.remaining_percent)

    async def mod_dinle(self):
        async for mod in self.drone.telemetry.flight_mode():
            self.mod_sinyali.emit(str(mod))

    async def arm_dinle(self):
        async for armed in self.drone.telemetry.armed():
            self.arm_edildi = armed

    async def egim_dinle(self):
        async for aci in self.drone.telemetry.attitude_euler():
            self.egim_sinyali.emit(aci.roll_deg, aci.pitch_deg, aci.yaw_deg)

    async def gorev_ilerlemesi_dinle(self):
        async for ilerleme in self.drone.mission.mission_progress():
            if ilerleme.total > 0:
                self.durum_sinyali.emit(
                    f"Durum: Görev uçuluyor ({ilerleme.current}/{ilerleme.total})"
                )

    # --- UÇUŞ KOMUTLARI ---
    async def arm(self):
        if not self.baglandi:
            self.durum_sinyali.emit("Durum: Önce drone'a bağlanın!")
            return
        try:
            self.durum_sinyali.emit("Durum: ARM yapılıyor...")
            await self.drone.action.arm()
            self.durum_sinyali.emit("Durum: Motorlar ARM edildi!")
        except Exception as hata:
            self.durum_sinyali.emit(f"Durum: ARM hatası ({hata})")

    async def kalk(self):
        if not self.baglandi:
            self.durum_sinyali.emit("Durum: Önce drone'a bağlanın!")
            return
        try:
            await self.drone.action.set_takeoff_altitude(5.0)
            if not self.arm_edildi:
                self.durum_sinyali.emit("Durum: ARM ediliyor...")
                await self.drone.action.arm()
            self.durum_sinyali.emit("Durum: Kalkış yapılıyor (5m)...")
            await self.drone.action.takeoff()
        except Exception as hata:
            self.durum_sinyali.emit(f"Durum: Kalkış hatası ({hata})")

    def _nokta_olustur(self, sim_enlem, sim_boylam, irtifa=10.0):
        return MissionItem(
            sim_enlem,
            sim_boylam,
            irtifa,
            5.0,
            True,
            float("nan"),
            float("nan"),
            MissionItem.CameraAction.NONE,
            float("nan"),
            float("nan"),
            2.0,
            float("nan"),
            0.0,
            MissionItem.VehicleAction.NONE,
        )

    async def gorevi_baslat(self, harita_koordinatlari, gorev_adi="Seçili Görev"):
        if not self.baglandi or self.son_enlem is None:
            self.durum_sinyali.emit("Durum: Önce bağlanın ve GPS konumu bekleyin!")
            return
        if not harita_koordinatlari:
            self.durum_sinyali.emit("Durum: Görevde hiç nokta yok!")
            return
        try:
            self.durum_sinyali.emit(
                f"Durum: '{gorev_adi}' yükleniyor ({len(harita_koordinatlari)} nokta)..."
            )
            self.gorev_noktalari_sinyali.emit(harita_koordinatlari)

            noktalar = []
            for h_lat, h_lon in harita_koordinatlari:
                s_lat, s_lon = self._harita_to_sim(h_lat, h_lon)
                noktalar.append(self._nokta_olustur(s_lat, s_lon, 10.0))

            plan = MissionPlan(noktalar)
            await self.drone.mission.set_return_to_launch_after_mission(True)
            await self.drone.mission.upload_mission(plan)

            if not self.arm_edildi:
                await self.drone.action.arm()

            await self.drone.mission.start_mission()
            self.durum_sinyali.emit(f"Durum: '{gorev_adi}' başladı!")
        except Exception as hata:
            self.durum_sinyali.emit(f"Durum: Görev hatası ({hata})")

    async def noktaya_git(self, hedef_enlem, hedef_boylam):
        if not self.baglandi or self.ev_deniz_irtifasi is None:
            self.durum_sinyali.emit("Durum: Navigasyon için önce drone'a bağlanın!")
            return
        try:
            sim_hedef_lat, sim_hedef_lon = self._harita_to_sim(hedef_enlem, hedef_boylam)
            ucus_yuksekligi = max(self.son_bagil_irtifa, 5.0)
            hedef_amsl = self.ev_deniz_irtifasi + ucus_yuksekligi
            self.durum_sinyali.emit(
                f"Durum: Noktaya gidiliyor ({hedef_enlem:.5f}, {hedef_boylam:.5f})"
            )
            await self.drone.action.goto_location(
                sim_hedef_lat, sim_hedef_lon, hedef_amsl, float("nan")
            )
        except Exception as hata:
            self.durum_sinyali.emit(f"Durum: Navigasyon hatası ({hata})")

    async def inis_yap(self):
        if not self.baglandi:
            self.durum_sinyali.emit("Durum: Önce drone'a bağlanın!")
            return
        try:
            self.durum_sinyali.emit("Durum: İniş yapılıyor...")
            await self.drone.action.land()
        except Exception as hata:
            self.durum_sinyali.emit(f"Durum: İniş hatası ({hata})")
