"""Smart Home Network Agent: UDP sensor input, TCP actuator commands, autonomous decisions."""
import json, socket, threading, time, random
from datetime import datetime
from flask import Flask, jsonify, render_template

app = Flask(__name__)
HOST = "127.0.0.1"
UDP_PORT = 5001
TCP_PORT = 5002

state = {
    "temperature": 24.0, "humidity": 50.0,
    "fan": "OFF", "dehumidifier": "OFF", "agent_enabled": True,
    "last_sensor": "Waiting for UDP sensor data...", "logs": [], "history": []
}
lock = threading.Lock()


def log(message):
    entry = {"time": datetime.now().strftime("%H:%M:%S"), "message": message}
    with lock:
        state["logs"].insert(0, entry)
        state["logs"] = state["logs"][:40]


def tcp_send_command(device, command):
    """Send a device command through TCP to the local actuator service."""
    payload = json.dumps({"device": device, "command": command}) + "\n"
    try:
        with socket.create_connection((HOST, TCP_PORT), timeout=2) as conn:
            conn.sendall(payload.encode("utf-8"))
        log(f"TCP command sent: {device} -> {command}")
    except OSError as exc:
        log(f"TCP command failed: {exc}")


def actuator_tcp_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, TCP_PORT))
    server.listen()
    log(f"TCP actuator server listening on {HOST}:{TCP_PORT}")
    while True:
        conn, _addr = server.accept()
        with conn:
            data = conn.recv(1024).decode("utf-8", errors="replace").strip()
            if not data:
                continue
            try:
                message = json.loads(data)
                device, command = message.get("device"), message.get("command")
                if device in ("fan", "dehumidifier") and command in ("ON", "OFF"):
                    with lock:
                        state[device] = command
                    log(f"Actuator received TCP command: {device} is now {command}")
                else:
                    log("Actuator rejected invalid TCP command")
            except json.JSONDecodeError:
                log("Actuator received malformed TCP data")


def udp_sensor_receiver():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, UDP_PORT))
    log(f"UDP sensor receiver listening on {HOST}:{UDP_PORT}")
    while True:
        data, addr = sock.recvfrom(1024)
        try:
            reading = json.loads(data.decode("utf-8"))
            temp, humidity = float(reading["temperature"]), float(reading["humidity"])
            with lock:
                state["temperature"] = temp
                state["humidity"] = humidity
                state["last_sensor"] = f"UDP packet from {addr[0]}:{addr[1]}"
                state["history"].append({"temperature": temp, "humidity": humidity, "time": datetime.now().strftime("%H:%M:%S")})
                state["history"] = state["history"][-20:]
            log(f"UDP sensor data received: {temp:.1f}°C, humidity {humidity:.1f}%")
        except (ValueError, KeyError, json.JSONDecodeError):
            log("UDP receiver ignored invalid sensor packet")


def sensor_simulator():
    """Simulated sensor sends telemetry via UDP every 3 seconds."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    temp, humidity = 24.0, 50.0
    while True:
        temp += random.uniform(-1.0, 1.2)
        humidity += random.uniform(-2.0, 2.5)
        temp = max(18.0, min(34.0, temp))
        humidity = max(30.0, min(85.0, humidity))
        packet = json.dumps({"temperature": round(temp, 1), "humidity": round(humidity, 1)})
        sock.sendto(packet.encode("utf-8"), (HOST, UDP_PORT))
        time.sleep(3)


def autonomous_agent():
    """Rule-based autonomous agent: observes UDP readings, decides, and acts over TCP."""
    while True:
        time.sleep(2)
        with lock:
            temp, humidity, enabled = state["temperature"], state["humidity"], state["agent_enabled"]
            fan, dehumidifier = state["fan"], state["dehumidifier"]
        if not enabled:
            continue
        # Fan uses a small hysteresis band to avoid rapid ON/OFF switching.
        desired_fan = "ON" if temp >= 28 else ("OFF" if temp <= 25 else fan)
        desired_dehumidifier = "ON" if humidity >= 70 else ("OFF" if humidity <= 60 else dehumidifier)
        if desired_fan != fan:
            log(f"Agent decision: temperature {temp:.1f}°C -> fan {desired_fan}")
            tcp_send_command("fan", desired_fan)
        if desired_dehumidifier != dehumidifier:
            log(f"Agent decision: humidity {humidity:.1f}% -> dehumidifier {desired_dehumidifier}")
            tcp_send_command("dehumidifier", desired_dehumidifier)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/state")
def api_state():
    with lock:
        return jsonify(state)


@app.route("/api/agent/toggle", methods=["POST"])
def toggle_agent():
    with lock:
        state["agent_enabled"] = not state["agent_enabled"]
        enabled = state["agent_enabled"]
    log(f"Autonomous agent {'enabled' if enabled else 'paused'} by dashboard user")
    return jsonify({"agent_enabled": enabled})


def start_background_services():
    services = [actuator_tcp_server, udp_sensor_receiver, sensor_simulator, autonomous_agent]
    for service in services:
        threading.Thread(target=service, daemon=True).start()


if __name__ == "__main__":
    start_background_services()
    # Flask development server is sufficient for this classroom demonstration.
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
