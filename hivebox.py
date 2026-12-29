"""Endpoint: /version and Endpoint: /temperature"""
import os
import json
import datetime as dt
import requests
import valkey
from flask import Flask
from prometheus_flask_exporter import PrometheusMetrics
from project import VERSION

app = Flask(__name__)
metrics = PrometheusMetrics(app)

SENSEBOX_IDS = os.getenv("SENSEBOX_IDS" , default="5eba5fbad46fb8001b799786,"
"5c21ff8f919bf8001adf2488,"
"5ade1acf223bd80019a1011c").split(",")

valkey_host = os.getenv("VALKEY_HOST", default="localhost")
client = valkey.Valkey(host=valkey_host, port=6379, decode_responses=True)

@app.route("/version")
def print_version():
    """Return the version of the app"""

    return {"version":VERSION}

@app.route("/temperature")
def avg_temp():
    """ Return current average temperature based on all senseBox data and Ensure that 
    the data is no older than 1 hour. """
    cached = client.get("avg_fresh_sensors:status")
    if cached is not None:
        return  json.loads(cached)
    # fetch and compute avg_fresh_sensors and status
    fresh_sensors = []
    for sensebox_id in SENSEBOX_IDS:
        try:
            r = requests.get("https://api.opensensemap.org/boxes/" + sensebox_id, timeout=20)
        except requests.RequestException:
            continue
        data = r.json()
        for sensor in data['sensors']:
            if sensor.get('title') == 'Temperatur':
                time_now = dt.datetime.now(tz=dt.UTC)
                current_sensor_reading = sensor['lastMeasurement']['createdAt']
                reading = time_now - (dt.datetime.fromisoformat(current_sensor_reading))
                if reading < dt.timedelta(hours=1):
                    fresh_sensors.append(float(sensor['lastMeasurement']['value']))
    if fresh_sensors:
        sum_fresh_sensors = sum(fresh_sensors)
        len_fresh_sensors = len(fresh_sensors)
        avg_fresh_sensors = sum_fresh_sensors / len_fresh_sensors
        int_temperature = int(avg_fresh_sensors)
        status = ""
        if int_temperature >= 37:
            status = "Too Hot"
        elif  37 > int_temperature > 10:
            status = "Good"
        elif int_temperature <= 10:
            status = "Too Cold"
        result = {"temperature":avg_fresh_sensors, "status":status}
        client.set("avg_fresh_sensors:status", json.dumps(result), ex=300)
        return result
    return {"temperature":"No fresh temperature data available"}
