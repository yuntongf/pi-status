from flask import Flask, render_template, jsonify
import psutil
import socket
import platform

app = Flask(__name__)

def get_cpu_temperature():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            temp_str = f.readline()
        return round(int(temp_str) / 1000, 1)
    except:
        return "N/A"

def get_cpu_usage():
    return psutil.cpu_percent(interval=1)

def get_per_core_usage():
    return psutil.cpu_percent(percpu=True, interval=1)

def get_ram_info():
    mem = psutil.virtual_memory()
    return {
        'total': round(mem.total / (1024 ** 3), 2),
        'used': round(mem.used / (1024 ** 3), 2),
        'percent': mem.percent
    }

def get_disk_info():
    disk = psutil.disk_usage('/')
    return {
        'total': round(disk.total / (1024 ** 3), 2),
        'used': round(disk.used / (1024 ** 3), 2),
        'percent': disk.percent
    }

def get_cpu_frequency():
    try:
        freq = psutil.cpu_freq()
        return {
            'current': round(freq.current, 2),
            'min': round(freq.min, 2),
            'max': round(freq.max, 2)
        }
    except:
        return {
            'current': "N/A",
            'min': "N/A",
            'max': "N/A"
        }

def getIP():
    ip_dict = {}
    try:
        for iface_name, iface_addrs in psutil.net_if_addrs().items():
            for addr in iface_addrs:
                if addr.family == socket.AF_INET:
                    ip_dict[iface_name] = addr.address
    except:
        pass
    return ip_dict

def get_hostname():
    return platform.node()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status')
def status():
    cpu_temp = get_cpu_temperature()
    cpu_usage = get_cpu_usage()
    cpu_per_core = get_per_core_usage()
    cpu_freq = get_cpu_frequency()
    hostname = get_hostname()

    ram_info = get_ram_info()
    disk_info = get_disk_info()
    IPs = getIP()

    return jsonify({
        'hostname': hostname,
        'cpu_temp': cpu_temp,
        'cpu_usage': cpu_usage,
        'cpu_per_core': cpu_per_core,
        'cpu_freq': cpu_freq,
        'ram': ram_info,
        'disk': disk_info,
        'ips': {
            'wlan0': IPs.get('wlan0'),
            'eth0': IPs.get('eth0')
        }
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=80)
