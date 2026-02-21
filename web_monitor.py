from flask import Flask, jsonify, render_template
import psutil
import platform
try:
    import wmi
except ImportError:
    wmi = None

app = Flask(__name__)

THRESHOLD_TEMP = 70

def get_cpu_temperature():
    if platform.system() == "Windows" and wmi:
        try:
            w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
            sensors = w.Sensor()
            temps = [s.Value for s in sensors if s.SensorType == 'Temperature' and 'CPU' in s.Name]
            return max(temps) if temps else None
        except Exception:
            return None
    return None

def get_memory_usage():
    return psutil.virtual_memory().percent

def get_cpu_load():
    return psutil.cpu_percent(percpu=True), psutil.cpu_percent()

@app.route('/stats')
def stats():
    cpu_temp = get_cpu_temperature()
    mem_usage = get_memory_usage()
    load_per_core, total_load = get_cpu_load()

    return jsonify({
        "cpu_temp": cpu_temp,
        "memory_usage": mem_usage,
        "load_per_core": load_per_core,
        "total_load": total_load
    })

@app.route('/')
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
