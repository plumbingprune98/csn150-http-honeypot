# csn150-http-honeypot
CSN 150 final project - Python HTTP honeypot hosted on a Raspberry Pi.

# CSN 150 – Python HTTP Honeypot

## Project Overview

This project is a custom HTTP honeypot developed for a CSN 150 final project. It runs on a Raspberry Pi 4 using Python and simulates a company employee login portal.

The purpose of the honeypot is to observe HTTP requests and record activity that may indicate suspicious behavior. A separate web dashboard displays the collected information in an organized format.

This is a low-interaction honeypot designed for educational and cybersecurity research purposes.

## Hardware and Software

**Hardware**
- Raspberry Pi 4 Model B
- 8 GB RAM
- 128 GB microSD card

**Software**
- Raspberry Pi OS Lite 64-bit
- Python 3
- Custom Python HTTP server
- JSON event logging
- HTML, CSS, and JavaScript dashboard

## Project Features

### HTTP Honeypot
- Simulates a fake company employee portal.
- Listens for HTTP requests.
- Records visitor IP addresses.
- Records timestamps and source ports.
- Records HTTP methods and requested paths.
- Records browser user-agent information.
- Stores events in a JSON log file.
- Does not read or store submitted passwords or POST request bodies.

### Monitoring Dashboard
- Displays total HTTP requests.
- Displays unique visitor IP addresses.
- Counts GET and POST requests.
- Shows the most frequently requested paths.
- Displays the 50 most recent events.
- Automatically refreshes every three seconds.

## Project Architecture

The project has two main components:

1. **Honeypot:** Receives HTTP requests and records request metadata.
2. **Dashboard:** Reads the JSON event log and presents statistics through a web interface.

```text
             HTTP Request
                  |
                  v
        +-------------------+
        |   Python HTTP     |
        |     Honeypot      |
        |    Port 8081      |
        +-------------------+
                  |
                  v
        +-------------------+
        |    JSON Event     |
        |       Log         |
        +-------------------+
                  |
                  v
        +-------------------+
        | Python Dashboard  |
        |    Port 8082      |
        +-------------------+
                  |
                  v
          Web Browser
```

## Repository Structure

```text
csn150-http-honeypot/
│
├── honeypot.py
├── dashboard.py
├── README.md
├── requirements.txt
├── .gitignore
│
└── logs/
    └── .gitkeep
```

## Installation

### 1. Update the Raspberry Pi

```bash
sudo apt update
sudo apt upgrade -y
```

### 2. Install Python

```bash
sudo apt install python3 python3-venv -y
```

### 3. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/csn150-http-honeypot.git
cd csn150-http-honeypot
```

Replace `YOUR-USERNAME` with your GitHub username.

### 4. Create the Log Directory

```bash
mkdir -p logs
```

No third-party Python packages are required for the supplied implementation.

## Running the Project

The supplied code defaults to loopback addresses for safety. This means the services are accessible locally on the Raspberry Pi.

### Start the Honeypot

```bash
python3 honeypot.py
```

Default address:

```text
http://127.0.0.1:8081
```

### Start the Dashboard

Open a second terminal and run:

```bash
python3 dashboard.py
```

Default address:

```text
http://127.0.0.1:8082
```

### Access the Dashboard Remotely

For private access from a Windows computer, an SSH tunnel can be used:

```powershell
ssh -L 8082:127.0.0.1:8082 honeypot@192.168.0.43
```

Then open:

```text
http://127.0.0.1:8082
```

The SSH connection must remain open while using the tunnel.

## Event Logging

Events are stored in:

```text
logs/events.json
```

Each line represents one recorded request.

Example:

```json
{
  "timestamp": "2026-12-19T18:30:00-05:00",
  "source_ip": "192.168.0.19",
  "source_port": 35019,
  "method": "GET",
  "path": "/",
  "user_agent": "curl/8.13.0"
}
```

The event information allows the project to identify request patterns and examine activity directed at the simulated web portal.

## Testing

A local request can be generated with:

```bash
curl http://127.0.0.1:8081/
```

To test another path:

```bash
curl http://127.0.0.1:8081/admin
```

To inspect the event log:

```bash
cat logs/events.json
```

## Security Considerations

- This project is intended for controlled educational environments.
- The dashboard should remain private and should not be exposed directly to the public internet.
- SSH tunneling is recommended for remote dashboard access.
- The honeypot records request metadata rather than submitted passwords.
- Event logs may contain visitor IP addresses and should be handled responsibly.
- Do not commit real visitor logs, credentials, private keys, or other sensitive information to GitHub.

## Project Limitations

This is a low-interaction HTTP honeypot. It does not provide a complete operating system or a real company authentication system.

User-agent information is supplied by the requesting client and can be modified or spoofed. IP addresses also do not independently identify a person.

## Project Purpose

This project demonstrates practical concepts in:

- Network security
- HTTP request handling
- Python programming
- Event logging
- Cybersecurity monitoring
- Honeypot architecture
- Basic data visualization

## Author

CSN 150 Final Project

## License

This project was developed for educational purposes.
