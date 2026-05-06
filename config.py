import os
from dotenv import load_dotenv

load_dotenv()

INFLUXDB_URL    = os.getenv("INFLUXDB_URL",    "https://us-east-1-1.aws.cloud2.influxdata.com")
INFLUXDB_TOKEN  = os.getenv("INFLUXDB_TOKEN",  "O6uA_KEwKKb1k7bM2bk43-hcLt2CvjTOdvfW2wfr8ZP1uU0ODEpEmCqfdtHLYkfwnqMoyh25S8lBHxeXhMQ8eg==")
INFLUXDB_ORG    = os.getenv("INFLUXDB_ORG",    "iot")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "iot_sensors")