# Smart Home Network Agent

A classroom demonstration of a small autonomous smart-home agent using both UDP and TCP in its backend.

## Features
- UDP sensor telemetry: simulated temperature and humidity are sent every 3 seconds.
- TCP actuator control: the agent sends fan and dehumidifier ON/OFF commands over TCP.
- Autonomous decision loop: monitors readings and makes device decisions using transparent threshold rules.
- Web dashboard: live values, activity log, and agent pause/resume control.

## Requirements
- Python 3.9 or newer
- pip

## Setup and run
1. Download or clone this project.
2. Open a terminal in the project folder.
3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run:
   ```bash
   python app.py
   ```
5. Open http://127.0.0.1:5000 in your browser.
6. To stop, click the terminal and press Ctrl+C.

## TCP and UDP roles
- UDP on `127.0.0.1:5001`: sensor simulator sends JSON readings to the sensor receiver. UDP is connectionless and lightweight; this demo does not implement retransmission for missing sensor packets.
- TCP on `127.0.0.1:5002`: agent sends JSON device commands to the actuator server. TCP establishes a connection and provides reliable, ordered delivery of bytes.
- Web dashboard on `127.0.0.1:5000`: Flask HTTP server.

## Agent rules
- Fan turns ON at temperature >= 28°C and turns OFF at <= 25°C.
- Dehumidifier turns ON at humidity >= 70% and turns OFF at <= 60%.
- In the intermediate ranges, it keeps the current device state to avoid rapid switching.
- Agent can be paused/resumed from the dashboard.

## Architecture
Sensor simulator --UDP--> sensor receiver --> autonomous agent --TCP--> actuator server --> dashboard state

## Project limitations
This is a simulated smart-home environment. It does not control physical appliances. The decision policy is a transparent rule-based autonomous agent, not a large language model. Agentic AI was used as a development partner to help design, write, debug, and document the application; the system's autonomous behavior is implemented locally in Python.
