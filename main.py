import platform
import psutil
import tkinter as tk
from tkinter import ttk

try:
    import wmi
except ImportError:
    wmi = None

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
    mem = psutil.virtual_memory()
    return mem.percent

def get_cpu_load():
    return psutil.cpu_percent(percpu=True), psutil.cpu_percent()

def get_clock_speeds():
    if wmi:
        w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
        sensors = w.Sensor()
        return [s.Value for s in sensors if s.SensorType == "Clock" and "CPU Core" in s.Name]
    return []

def get_cpu_power():
    if wmi:
        w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
        sensors = w.Sensor()
        return [s.Value for s in sensors if s.SensorType == "Power" and "CPU" in s.Name]
    return []

class MonitorApp:
    def __init__(self, root):
        self.root = root
        root.title("CPU & Memory Monitor")
        root.geometry("600x500")
        root.configure(bg="#121212")  # Dark background

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel", background="#121212", foreground="#f0f0f0", font=("Segoe UI", 12))
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#00ffc6", background="#121212")
        style.configure("Warning.TLabel", font=("Segoe UI", 12, "bold"), foreground="#ff4f4f", background="#121212")
        style.configure("TProgressbar", troughcolor="#2a2a2a", bordercolor="#2a2a2a",
                        background="#00bfff", lightcolor="#00bfff", darkcolor="#0088cc")

        self.title_label = ttk.Label(root, text="🖥️ System Resource Monitor", style="Title.TLabel")
        self.title_label.pack(pady=15)

        #self.cpu_temp_label = ttk.Label(root, text="", style="TLabel")
        #self.cpu_temp_label.pack(pady=6)

        #self.mem_usage_label = ttk.Label(root, text="", style="TLabel")
        #self.mem_usage_label.pack(pady=(10, 2))

        #self.mem_progress = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate")
        #self.mem_progress.pack(pady=2)

        #self.clock_label = ttk.Label(root, text="", style="TLabel", wraplength=560)
        #self.clock_label.pack(pady=6)

        self.load_label = ttk.Label(root, text="", style="TLabel", wraplength=560)
        self.load_label.pack(pady=6)

        self.power_label = ttk.Label(root, text="", style="TLabel", wraplength=560)
        self.power_label.pack(pady=6)

        self.warning_label = ttk.Label(root, text="", style="Warning.TLabel", wraplength=560)
        self.warning_label.pack(pady=10)

        self.update_stats()

    def update_stats(self):
        cpu_temp = get_cpu_temperature()
        mem_usage = get_memory_usage()
        load_per_core, total_load = get_cpu_load()
        clock_speeds = get_clock_speeds()
        cpu_power = get_cpu_power()

        self.cpu_temp_label.config(
            text=f"🌡️ CPU Temperature: {cpu_temp:.1f}°C" if cpu_temp else "🌡️ CPU Temperature: N/A")
        self.mem_usage_label.config(text=f"🧠 Memory Usage: {mem_usage:.1f}%")
        self.mem_progress["value"] = mem_usage

        self.clock_label.config(
            text=f"⏱️ Clock Speeds: {', '.join([f'{c:.0f} MHz' for c in clock_speeds]) or 'N/A'}")

        self.load_label.config(
            text=f"⚙️ CPU Load:\n" +
                 "\n".join([f"   • Core {i+1}: {l:.1f}%" for i, l in enumerate(load_per_core)]) +
                 f"\n   • Total Load: {total_load:.1f}%")

        self.power_label.config(
            text=f"🔌 CPU Power: {', '.join([f'{p:.1f} W' for p in cpu_power]) or 'N/A'}")

        if cpu_temp and cpu_temp > THRESHOLD_TEMP:
            self.warning_label.config(text="⚠️ High CPU temperature! Consider cooling measures.")
        else:
            self.warning_label.config(text="")

        self.root.after(3000, self.update_stats)

def main():
    root = tk.Tk()
    app = MonitorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
