#!/usr/bin/env python3
"""
Tapo P110 Scheduled Data Collector

This script runs the Tapo data collector at regular intervals.
"""

import asyncio
import os
import schedule
import time
from dotenv import load_dotenv

from tapo_collector import TapoDataCollector


def run_collection(collector: TapoDataCollector):
    """Run a single collection cycle."""
    try:
        asyncio.run(collector.collect_and_save(format="json"))
    except Exception as e:
        print(f"Error during collection: {e}")


def main():
    """Main entry point for scheduled collection."""
    # Load environment variables
    load_dotenv()

    username = os.getenv("TAPO_USERNAME")
    password = os.getenv("TAPO_PASSWORD")
    device_ips_str = os.getenv("TAPO_DEVICE_IPS", "")
    output_dir = os.getenv("DATA_OUTPUT_DIR", "./data")
    interval_minutes = int(os.getenv("COLLECTION_INTERVAL_MINUTES", "5"))

    if not username or not password:
        print("Error: TAPO_USERNAME and TAPO_PASSWORD must be set in .env file")
        return

    if not device_ips_str:
        print("Error: TAPO_DEVICE_IPS must be set in .env file")
        return

    # Parse device IPs
    device_ips = [ip.strip() for ip in device_ips_str.split(",") if ip.strip()]

    if not device_ips:
        print("Error: No valid device IPs found in TAPO_DEVICE_IPS")
        return

    # Create collector
    collector = TapoDataCollector(username, password, device_ips, output_dir)

    print(f"Starting Tapo data collection scheduler")
    print(f"Collecting data every {interval_minutes} minute(s)")
    print(f"Monitoring {len(device_ips)} device(s)")
    print(f"Output directory: {output_dir}")
    print(f"Press Ctrl+C to stop\n")

    # Run immediately on startup
    print("Running initial collection...")
    run_collection(collector)
    print()

    # Schedule regular collections
    schedule.every(interval_minutes).minutes.do(run_collection, collector)

    # Run the scheduler
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping scheduler...")


if __name__ == "__main__":
    main()
