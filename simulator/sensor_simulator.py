import time
import math
import random
import psutil
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import INFLUXDB_URL, INFLUXDB_TOKEN, INFLUXDB_ORG, INFLUXDB_BUCKET

_temperature = 25.0
_humidity    = 55.0

def read_temperature():
    global _temperature
    _temperature += random.uniform(-0.4, 0.4)
    _temperature  = max(15.0, min(45.0, _temperature))
    return round(_temperature, 2)

def read_humidity():
    global _humidity
    _humidity += random.uniform(-0.5, 0.5)
    _humidity  = max(20.0, min(95.0, _humidity))
    return round(_humidity, 2)

def read_aqi():
    t = time.time()
    base  = 100 + 60 * math.sin(t / 3600)
    noise = random.uniform(-10, 10)
    return round(max(0, base + noise), 2)

def read_cpu():
    return psutil.cpu_percent(interval=None)

def read_memory():
    return psutil.virtual_memory().percent

def get_client():
    return InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)

def write_readings(write_api, readings):
    point = (
        Point("sensor_data")
        .tag("location", "lab-1")
        .tag("device",   "pi-sensor-01")
        .field("temperature",  readings["temperature"])
        .field("humidity",     readings["humidity"])
        .field("aqi",          readings["aqi"])
        .field("cpu_usage",    readings["cpu_usage"])
        .field("memory_usage", readings["memory_usage"])
    )
    write_api.write(bucket=INFLUXDB_BUCKET, org=INFLUXDB_ORG, record=point)

def main(interval_seconds=5):
    print(f"[Simulator] Connecting to InfluxDB at {INFLUXDB_URL} ...")
    with get_client() as client:
        write_api = client.write_api(write_options=SYNCHRONOUS)
        print(f"[Simulator] Connected. Writing every {interval_seconds}s.\n")

        psutil.cpu_percent(interval=None)
        time.sleep(0.5)

        try:
            while True:
                readings = {
                    "temperature":  read_temperature(),
                    "humidity":     read_humidity(),
                    "aqi":          read_aqi(),  
                    "cpu_usage":    read_cpu(),
                    "memory_usage": read_memory(),
                }
                write_readings(write_api, readings)
                print(
                    f"[{time.strftime('%H:%M:%S')}] "
                    f"Temp={readings['temperature']}°C  "
                    f"Humidity={readings['humidity']}%  "
                    f"AQI={readings['aqi']}  "
                    f"CPU={readings['cpu_usage']}%  "
                    f"RAM={readings['memory_usage']}%"
                )
                time.sleep(interval_seconds)
        except KeyboardInterrupt:
            print("\n[Simulator] Stopped.")

if __name__ == "__main__":
    main(interval_seconds=5)