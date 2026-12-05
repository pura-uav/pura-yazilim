import asyncio
from mavsdk import System


async def run():
    drone = System()
    await drone.connect(system_address="udpin://0.0.0.0:14540")

    print("Drone baglantisi bekleniyor...", flush=True)
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Drone baglandi!", flush=True)
            break

    print("Konum/health kontrol ediliyor...", flush=True)
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Global ve home konumu hazir.", flush=True)
            break

    async for pos in drone.telemetry.position():
        print(
            f"Konum -> Enlem: {pos.latitude_deg:.6f}, "
            f"Boylam: {pos.longitude_deg:.6f}, "
            f"Yukseklik: {pos.relative_altitude_m:.2f} m",
            flush=True,
        )
        break

    print("-- Arm ediliyor", flush=True)
    await drone.action.arm()
    print("-- Arm basarili", flush=True)

    print("-- Kalkis yapiliyor", flush=True)
    await drone.action.takeoff()
    await asyncio.sleep(10)

    async for pos in drone.telemetry.position():
        print(f"Havada yukseklik: {pos.relative_altitude_m:.2f} m", flush=True)
        break

    print("-- Inis yapiliyor", flush=True)
    await drone.action.land()
    await asyncio.sleep(8)
    print("Gorev tamamlandi.", flush=True)


if __name__ == "__main__":
    asyncio.run(run())
