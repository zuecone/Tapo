#!/usr/bin/env python3
"""
Tapo P110 Energy Data Collector

This script connects to Tapo P110 smart plugs and collects energy usage data.
"""

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from dotenv import load_dotenv
from tapo import ApiClient


class TapoDataCollector:
    """Collector for Tapo P110 energy monitoring data."""

    def __init__(self, username: str, password: str, device_ips: List[str], output_dir: str = "./data"):
        """
        Initialize the Tapo data collector.

        Args:
            username: Tapo account email
            password: Tapo account password
            device_ips: List of device IP addresses
            output_dir: Directory to store collected data
        """
        self.username = username
        self.password = password
        self.device_ips = device_ips
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    async def get_device_info(self, device_ip: str) -> Dict[str, Any]:
        """
        Get device information and energy data from a single P110 plug.

        Args:
            device_ip: IP address of the device

        Returns:
            Dictionary containing device info and energy data
        """
        try:
            # Create API client and connect to device
            client = ApiClient(self.username, self.password)
            device = await client.p110(device_ip)

            # Get device info
            device_info = await device.get_device_info()

            # Get energy usage data
            energy_data = await device.get_energy_usage()

            # Get current power consumption
            current_power = await device.get_current_power()

            return {
                "timestamp": datetime.now().isoformat(),
                "device_ip": device_ip,
                "device_info": {
                    "nickname": device_info.nickname,
                    "model": device_info.model,
                    "device_id": device_info.device_id,
                    "mac": device_info.mac,
                    "is_on": device_info.device_on,
                    "signal_level": device_info.signal_level,
                },
                "energy_usage": {
                    "today_energy": energy_data.today_energy,  # Wh
                    "month_energy": energy_data.month_energy,  # Wh
                    "today_runtime": energy_data.today_runtime,  # minutes
                    "month_runtime": energy_data.month_runtime,  # minutes
                },
                "current_power": {
                    "current_power": current_power.current_power,  # milliwatts (mW)
                },
                "status": "success"
            }

        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "device_ip": device_ip,
                "status": "error",
                "error": str(e)
            }

    async def collect_all_devices(self) -> List[Dict[str, Any]]:
        """
        Collect data from all configured devices.

        Returns:
            List of dictionaries containing data from each device
        """
        tasks = [self.get_device_info(ip) for ip in self.device_ips]
        results = await asyncio.gather(*tasks)
        return results

    def save_data(self, data: List[Dict[str, Any]], format: str = "json"):
        """
        Save collected data to file.

        Args:
            data: List of device data dictionaries
            format: Output format ('json' or 'csv')
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format == "json":
            filename = self.output_dir / f"tapo_data_{timestamp}.json"
            with open(filename, "w") as f:
                json.dump(data, f, indent=2)
            print(f"Data saved to {filename}")

        elif format == "csv":
            import csv
            filename = self.output_dir / f"tapo_data_{timestamp}.csv"

            # Flatten the nested structure for CSV
            flattened_data = []
            for device_data in data:
                if device_data["status"] == "success":
                    flat = {
                        "timestamp": device_data["timestamp"],
                        "device_ip": device_data["device_ip"],
                        "nickname": device_data["device_info"]["nickname"],
                        "model": device_data["device_info"]["model"],
                        "is_on": device_data["device_info"]["is_on"],
                        "current_power_mw": device_data["current_power"]["current_power"],
                        "current_power_w": device_data["current_power"]["current_power"] / 1000,
                        "today_energy_wh": device_data["energy_usage"]["today_energy"],
                        "month_energy_wh": device_data["energy_usage"]["month_energy"],
                        "today_runtime_min": device_data["energy_usage"]["today_runtime"],
                        "month_runtime_min": device_data["energy_usage"]["month_runtime"],
                    }
                    flattened_data.append(flat)

            if flattened_data:
                with open(filename, "w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=flattened_data[0].keys())
                    writer.writeheader()
                    writer.writerows(flattened_data)
                print(f"Data saved to {filename}")

    async def collect_and_save(self, format: str = "json"):
        """
        Collect data from all devices and save to file.

        Args:
            format: Output format ('json' or 'csv')
        """
        print(f"Collecting data from {len(self.device_ips)} device(s)...")
        data = await self.collect_all_devices()

        # Print summary
        for device_data in data:
            if device_data["status"] == "success":
                info = device_data["device_info"]
                power = device_data["current_power"]["current_power"] / 1000  # Convert to watts
                energy = device_data["energy_usage"]["today_energy"]
                print(f"  {info['nickname']} ({device_data['device_ip']}): "
                      f"{power:.1f}W current, {energy}Wh today")
            else:
                print(f"  {device_data['device_ip']}: Error - {device_data['error']}")

        self.save_data(data, format)


def main():
    """Main entry point."""
    # Load environment variables
    load_dotenv()

    username = os.getenv("TAPO_USERNAME")
    password = os.getenv("TAPO_PASSWORD")
    device_ips_str = os.getenv("TAPO_DEVICE_IPS", "")
    output_dir = os.getenv("DATA_OUTPUT_DIR", "./data")

    if not username or not password:
        print("Error: TAPO_USERNAME and TAPO_PASSWORD must be set in .env file")
        print("Copy .env.example to .env and fill in your credentials")
        return

    if not device_ips_str:
        print("Error: TAPO_DEVICE_IPS must be set in .env file")
        print("Example: TAPO_DEVICE_IPS=192.168.1.100,192.168.1.101")
        return

    # Parse device IPs
    device_ips = [ip.strip() for ip in device_ips_str.split(",") if ip.strip()]

    if not device_ips:
        print("Error: No valid device IPs found in TAPO_DEVICE_IPS")
        return

    # Create collector and run
    collector = TapoDataCollector(username, password, device_ips, output_dir)

    # Run the async collection
    asyncio.run(collector.collect_and_save(format="json"))


if __name__ == "__main__":
    main()
