import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from influxdb_client import InfluxDBClient
from config import INFLUXDB_URL, INFLUXDB_TOKEN, INFLUXDB_ORG, INFLUXDB_BUCKET

def get_client():
    return InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)

QUERY_LAST_10MIN = f"""
from(bucket: "{INFLUXDB_BUCKET}")
  |> range(start: -10m)
  |> filter(fn: (r) => r._measurement == "sensor_data")
"""

QUERY_AVG_TEMP = f"""
from(bucket: "{INFLUXDB_BUCKET}")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "sensor_data" and r._field == "temperature")
  |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
"""

QUERY_MAX_AQI = f"""
from(bucket: "{INFLUXDB_BUCKET}")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "sensor_data" and r._field == "aqi")
  |> max()
"""

QUERY_HIGH_CPU = f"""
from(bucket: "{INFLUXDB_BUCKET}")
  |> range(start: -30m)
  |> filter(fn: (r) => r._measurement == "sensor_data" and r._field == "cpu_usage")
  |> filter(fn: (r) => r._value > 80.0)
"""

QUERY_LATEST = f"""
from(bucket: "{INFLUXDB_BUCKET}")
  |> range(start: -5m)
  |> filter(fn: (r) => r._measurement == "sensor_data")
  |> last()
"""

def run_query(client, label, flux_query):
    print(f"\n{'='*55}")
    print(f"  {label}")
    print(f"{'='*55}")
    tables = client.query_api().query(flux_query, org=INFLUXDB_ORG)
    if not tables:
        print("  (no data returned)")
        return
    for table in tables:
        for record in table.records:
            print(f"  {record.get_time()}  |  {record.get_field()}: {record.get_value()}")

def main():
    with get_client() as client:
        run_query(client, "Last 10 min — all fields",         QUERY_LAST_10MIN)
        run_query(client, "Avg temperature per minute (1h)",  QUERY_AVG_TEMP)
        run_query(client, "Max AQI in last hour",             QUERY_MAX_AQI)
        run_query(client, "High CPU alerts (>80%) — 30 min", QUERY_HIGH_CPU)
        run_query(client, "Latest single reading",            QUERY_LATEST)

if __name__ == "__main__":
    main()