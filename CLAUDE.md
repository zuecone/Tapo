# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python-based data collector for TP-Link Tapo P110 smart plugs. Monitors energy usage and power consumption from local network devices, saving data in JSON/CSV format for analysis.

## Key Commands

### Setup
```bash
# Install uv if needed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Configure credentials
cp .env.example .env
# Edit .env with credentials and device IPs
```

### Running
```bash
# One-time collection
uv run python tapo_collector.py
# or: uv run tapo-collect

# Continuous scheduled collection
uv run python tapo_scheduler.py
# or: uv run tapo-schedule

# Background execution
nohup uv run python tapo_scheduler.py > tapo_collector.log 2>&1 &
```

## Architecture

### Core Components

**tapo_collector.py**: Main data collection module
- `TapoDataCollector` class handles authentication and data retrieval
- Async/await pattern for concurrent multi-device polling
- Uses the `tapo` library (Rust-based Python bindings) for P110 API access
- Collects: current power (mW), daily/monthly energy (Wh), runtime (min), device status

**tapo_scheduler.py**: Scheduling wrapper
- Uses `schedule` library for interval-based collection
- Configurable via `COLLECTION_INTERVAL_MINUTES` in .env
- Runs `TapoDataCollector.collect_and_save()` on schedule

### Data Flow
1. Load credentials and device IPs from .env
2. For each device: `ApiClient` → authenticate → `client.p110(ip)` → device handle
3. Async gather: `get_device_info()`, `get_energy_usage()`, `get_current_power()`
4. Aggregate results into timestamped dictionary
5. Save to `data/tapo_data_YYYYMMDD_HHMMSS.json`

### Configuration
- `.env`: Credentials (TAPO_USERNAME, TAPO_PASSWORD), device IPs (comma-separated), collection interval, output directory
- Device IPs must be on same local network as laptop
- Data output directory defaults to `./data/`
