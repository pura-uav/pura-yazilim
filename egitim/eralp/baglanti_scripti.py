import asyncio
from mavsdk import System


async def baglanti():
    #Drone bağlantı doğrulaması
    drone = System()
    await drone.connect(system_address="udpin://0.0.0.0:14540")

    print("Drone bekleniyor")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Drone'a bağlandı")
            break
    #Drone konum doğrulaması    
    print("Drone GPS bilgisi bekleniyor")        
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok :
            print("Drone uçuşa hazır")
            break
    #Drone kalkış ve inişte 10 saniyelik veri alımı
    print("10 metreye kalkış yapılıyor")
    await drone.action.set_takeoff_altitude(10.0)
    await drone.action.arm()
    await drone.action.takeoff()

    for saniye in range(1,11):
        async for bat in drone.telemetry.battery():
            batarya=bat.remaining_percent
            break
        async for pos in drone.telemetry.position():
            irtifa=pos.relative_altitude_m
            enlem=pos.latitude_deg
            boylam=pos.longitude_deg
            break
        print(f"""Drone kalan batarya={batarya}
    Drone enlem={enlem:.6f}
    Drone boylam={boylam:.6f}
    Drone irtifa={irtifa:.2f}""")
        await asyncio.sleep(1)   

    print("İniş yapılıyor")
    await drone.action.land() 

    while True:
        async for bat in drone.telemetry.battery():
            batarya=bat.remaining_percent
            break
        async for pos in drone.telemetry.position():
            irtifa=pos.relative_altitude_m
            enlem=pos.latitude_deg
            boylam=pos.longitude_deg
            break
        print(f"""Drone kalan batarya={batarya}
    Drone enlem={enlem:.6f}
    Drone boylam={boylam:.6f}
    Drone irtifa={irtifa:.2f}""")
        await asyncio.sleep(1)

        async for durum in drone.telemetry.in_air():
            havada=durum
            break

        if not havada:
            print("Drone yere indi")
            break
               

        
   

if __name__ == "__main__":
    asyncio.run(baglanti())
