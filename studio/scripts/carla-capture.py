"""Captures a short night drive from a running CARLA 0.9.x server: RGB, depth and semantic
segmentation frames from a chase camera behind a cab, in synchronous mode (every frame exact,
however slow the GPU).

Usage (CARLA server already running, client venv at C:/Users/marco/pub/carla/venv):
  C:/Users/marco/pub/carla/venv/Scripts/python studio/scripts/carla-capture.py <run-name>
      [--map Town01] [--car vehicle.ford.crown] [--frames 240] [--fps 24] [--size 832x480]
      [--sun -20] [--wet 60] [--fog 10]
Writes studio/outputs/last-fare/carla/<run-name>/{rgb,depth,seg}/NNNNNN.png.
"""
import argparse
import queue
import random
from pathlib import Path

import carla

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--map", default="Town01")
    ap.add_argument("--car", default="vehicle.ford.crown")
    ap.add_argument("--frames", type=int, default=240)
    ap.add_argument("--warmup", type=int, default=48, help="ticks skipped while the car pulls away")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--size", default="832x480")
    ap.add_argument("--sun", type=float, default=-20, help="sun altitude; below 0 is night")
    ap.add_argument("--wet", type=float, default=60)
    ap.add_argument("--fog", type=float, default=10)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    w, h = (int(v) for v in a.size.split("x"))
    out = ROOT / "studio" / "outputs" / "last-fare" / "carla" / a.run
    random.seed(a.seed)

    client = carla.Client("localhost", 2000)
    client.set_timeout(120.0)
    world = client.get_world()
    if not world.get_map().name.endswith(a.map):
        print(f"loading {a.map} ...")
        world = client.load_world(a.map)

    original = world.get_settings()
    settings = world.get_settings()
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 1.0 / a.fps
    world.apply_settings(settings)
    tm = client.get_trafficmanager(8000)
    tm.set_synchronous_mode(True)
    tm.set_random_device_seed(a.seed)

    world.set_weather(carla.WeatherParameters(
        sun_altitude_angle=a.sun, cloudiness=60, precipitation=0,
        precipitation_deposits=a.wet, wetness=a.wet, fog_density=a.fog, fog_distance=40))

    actors = []
    try:
        bp = world.get_blueprint_library()
        car_bp = bp.find(a.car)
        spawn = random.choice(world.get_map().get_spawn_points())
        car = world.spawn_actor(car_bp, spawn)
        actors.append(car)
        car.set_autopilot(True, tm.get_port())
        tm.update_vehicle_lights(car, True)
        tm.ignore_lights_percentage(car, 100)  # keep moving through red lights: we want motion
        car.set_light_state(carla.VehicleLightState(
            carla.VehicleLightState.Position | carla.VehicleLightState.LowBeam))

        chase = carla.Transform(carla.Location(x=-6.5, z=2.6), carla.Rotation(pitch=-12))
        queues = {}
        for kind, name in (("rgb", "sensor.camera.rgb"), ("depth", "sensor.camera.depth"),
                           ("seg", "sensor.camera.semantic_segmentation")):
            cbp = bp.find(name)
            cbp.set_attribute("image_size_x", str(w))
            cbp.set_attribute("image_size_y", str(h))
            cbp.set_attribute("fov", "70")
            cam = world.spawn_actor(cbp, chase, attach_to=car)
            actors.append(cam)
            q = queue.Queue()
            cam.listen(q.put)
            queues[kind] = q
            (out / kind).mkdir(parents=True, exist_ok=True)
        conv = {"rgb": carla.ColorConverter.Raw,
                "depth": carla.ColorConverter.LogarithmicDepth,
                "seg": carla.ColorConverter.CityScapesPalette}

        total = a.warmup + a.frames
        for i in range(total):
            frame = world.tick()
            for kind, q in queues.items():
                img = q.get(timeout=60)
                while img.frame < frame:
                    img = q.get(timeout=60)
                if i >= a.warmup:
                    img.save_to_disk(str(out / kind / f"{i - a.warmup:06d}.png"), conv[kind])
            if i % 24 == 0:
                print(f"tick {i}/{total}", flush=True)
        print(f"done: {a.frames} frames x 3 in {out}")
    finally:
        for act in actors:
            if isinstance(act, carla.Sensor):
                act.stop()
        client.apply_batch([carla.command.DestroyActor(x) for x in actors])
        tm.set_synchronous_mode(False)
        world.apply_settings(original)


if __name__ == "__main__":
    main()
