# Tapo P110 Data Collector

A Python-based data collector for TP-Link Tapo P110 smart plugs that monitors energy usage and power consumption.

## Features

- Connects to multiple Tapo P110 smart plugs on your local network
- Collects real-time power consumption data
- Tracks daily and monthly energy usage
- Saves data in JSON or CSV format
- Supports scheduled automatic data collection
- Async/await for efficient multi-device monitoring

## Prerequisites

- Python 3.9 or higher
- [uv](https://docs.astral.sh/uv/) - Fast Python package installer
- Tapo P110 smart plug(s) connected to your local network
- TP-Link Tapo account credentials
- Your laptop and smart plugs must be on the same network

## Installation

1. Install `uv` if you don't have it:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Clone or navigate to this repository:
```bash
cd /Users/henrymcc/GitHub/Tapo
```

3. Install dependencies with `uv`:
```bash
uv sync
```

This will automatically create a virtual environment and install all dependencies.

4. Copy the example environment file and configure it:
```bash
cp .env.example .env
```

5. Edit `.env` and add your credentials:
```bash
TAPO_USERNAME=your-tapo-email@example.com
TAPO_PASSWORD=your-tapo-password
TAPO_DEVICE_IPS=192.168.1.100,192.168.1.101
COLLECTION_INTERVAL_MINUTES=5
DATA_OUTPUT_DIR=./data
```

## Finding Your Device IP Addresses

You need to find the local IP addresses of your Tapo P110 plugs. Here are a few methods:

### Method 1: Using the Tapo App
1. Open the Tapo app on your phone
2. Tap on each device
3. Tap the settings gear icon
4. Look for "Device Info" or similar
5. Find the IP address listed there

### Method 2: Using Your Router
1. Log into your router's admin interface
2. Look for "Connected Devices" or "DHCP Clients"
3. Find devices with names like "Tapo_Plug" or the custom names you gave them
4. Note their IP addresses

### Method 3: Network Scan (macOS)
```bash
# Install nmap if you don't have it
brew install nmap

# Scan your network (adjust subnet if needed)
nmap -sn 192.168.1.0/24
```

## Usage

### One-Time Data Collection

To collect data once and save it:

```bash
uv run python tapo_collector.py
# or use the convenience command:
uv run tapo-collect
```

This will:
- Connect to all configured devices
- Collect current power consumption and energy data
- Save the data to a timestamped JSON file in the `data/` directory
- Display a summary in the console

### Scheduled Data Collection

To continuously collect data at regular intervals:

```bash
uv run python tapo_scheduler.py
# or use the convenience command:
uv run tapo-schedule
```

This will:
- Run an initial data collection immediately
- Schedule collections every N minutes (configured in `.env`)
- Continue running until you press Ctrl+C
- Save each collection to a separate timestamped file

## Data Format

### JSON Output

Each collection creates a JSON file with the following structure:

```json
[
  {
    "timestamp": "2025-11-07T10:30:00",
    "device_ip": "192.168.1.100",
    "device_info": {
      "nickname": "Living Room Lamp",
      "model": "P110",
      "device_id": "...",
      "mac": "...",
      "is_on": true,
      "signal_level": 3
    },
    "energy_usage": {
      "today_energy": 250,      // Watt-hours today
      "month_energy": 5000,     // Watt-hours this month
      "today_runtime": 120,     // Minutes on today
      "month_runtime": 2400     // Minutes on this month
    },
    "current_power": {
      "current_power": 15000    // Milliwatts (15W)
    },
    "status": "success"
  }
]
```

### CSV Output

To save in CSV format instead, modify the script call:

```python
asyncio.run(collector.collect_and_save(format="csv"))
```

## Running in the Background

### macOS/Linux

To run the scheduler in the background and keep it running:

```bash
# Run with nohup
nohup uv run python tapo_scheduler.py > tapo_collector.log 2>&1 &

# Check if it's running
ps aux | grep tapo_scheduler

# View the log
tail -f tapo_collector.log

# Stop it
pkill -f tapo_scheduler.py
```

### Using screen (persistent session)

```bash
# Start a screen session
screen -S tapo

# Run the scheduler
uv run python tapo_scheduler.py

# Detach from screen: Press Ctrl+A, then D
# Reattach later: screen -r tapo
# Stop: Reattach and press Ctrl+C
```

## Data Analysis

The collected data can be analyzed using Python, Excel, or any tool that reads JSON/CSV. Here's a quick example:

```python
import json
import glob

# Read all collected data files
data_files = glob.glob("data/tapo_data_*.json")
for file in data_files:
    with open(file) as f:
        data = json.load(f)
        for device in data:
            if device["status"] == "success":
                power_w = device["current_power"]["current_power"] / 1000
                print(f"{device['timestamp']}: {device['device_info']['nickname']} - {power_w}W")
```

## Troubleshooting

### Authentication Errors

If you get authentication errors:
- Verify your credentials in `.env` are correct
- Make sure you're using your Tapo account email and password
- Try logging out and back into the Tapo app to verify credentials work

### Connection Errors

If devices can't be reached:
- Verify the IP addresses are correct
- Ensure your laptop is on the same network as the plugs
- Check if the devices respond to ping: `ping 192.168.1.100`
- Make sure your firewall isn't blocking connections

### Import Errors

If you get import errors:
- Run `uv sync` to ensure all dependencies are installed
- Verify Python version is 3.9 or higher: `python --version`
- Try running with `uv run` prefix to ensure correct environment

## License

This is a personal utility script. Use at your own discretion.
