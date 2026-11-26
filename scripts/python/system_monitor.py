#!/usr/bin/env python3

# for calculating cpu utilization
import time

# for disk usage
import shutil

# for processes calculation
import psutil

# for logging
import logging
from pathlib import Path

# For Failure Handling
import sys

# for os
import os

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[2]

# Log directory
LOG_DIR = PROJECT_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log file
LOG_FILE = LOG_DIR / "python_monitor.log"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)


# Disk usage threshold configuration
try:
    DISK_USAGE_THRESHOLD = float(
        os.getenv("DISK_USAGE_THRESHOLD", "80")
    )

    if not 0 <= DISK_USAGE_THRESHOLD <= 100:
        raise ValueError("Disk threshold must be between 0 and 100")

except ValueError:
    logging.exception("Invalid DISK_USAGE_THRESHOLD configuration")
    sys.exit(2)


def get_cpu_times():
    with open("/proc/stat", "r") as file:
        cpu_line = file.readline()

    cpu_values = cpu_line.split()[1:]

    cpu_times = [int(value) for value in cpu_values ]

    return cpu_times

def get_cpu_usage():
    try:
        cpu1 = get_cpu_times()

        if cpu1 is None:
            logging.error("First CPU metrics collection failed")
            return None

        time.sleep(1)

        cpu2 = get_cpu_times()

        if cpu2 is None:
            logging.error("Second CPU metrics collection failed")
            return None

        total1 = sum(cpu1)
        total2 = sum(cpu2)

        idle1 = cpu1[3] + cpu1[4]
        idle2 = cpu2[3] + cpu2[4]

        total_diff = total2 - total1
        idle_diff = idle2 - idle1

        if total_diff <= 0:
            logging.error("Invalid CPU counter difference")
            return None

        cpu_usage = ((total_diff - idle_diff) / total_diff) * 100

        logging.info(f"CPU usage: {cpu_usage:.2f}%")

        return round(cpu_usage, 2)

    except (OSError, IndexError, ValueError, TypeError):
        logging.exception("Failed to collect CPU usage")
        return None


def get_memory_usage():
    try:
        memory = {}

        with open("/proc/meminfo", "r") as file:
            for line in file:
                key, value = line.split(":", 1)
                memory[key] = int(value.strip().split()[0])

        total_memory = memory["MemTotal"]
        available_memory = memory["MemAvailable"]

        if total_memory <= 0:
            logging.error("Invalid total memory value")
            return None

        used_memory = total_memory - available_memory

        memory_usage = (used_memory / total_memory) * 100

        logging.info(f"Memory usage: {memory_usage:.2f}%")

        return round(memory_usage, 2)

    except (OSError, KeyError, ValueError, IndexError):
        logging.exception("Failed to collect memory usage")
        return None


def get_disk_usage():
    try:
        total, used, free = shutil.disk_usage("/")

        if total <= 0:
            logging.error("Invalid disk capacity")
            return None

        disk_usage = (used / total) * 100

        return {
            "total": round(total / (1024 ** 3), 2),
            "used": round(used / (1024 ** 3), 2),
            "free": round(free / (1024 ** 3), 2),
            "percentage": round(disk_usage, 2)
        }

    except OSError:
        logging.exception("Failed to collect disk usage")
        return None

def get_top_processes(sort_by="cpu", limit=10):

    try:
        if sort_by not in ("cpu", "memory"):
            raise ValueError("sort_by must be 'cpu' or 'memory'")

        processes = []

        for process in psutil.process_iter(
            ["pid", "name", "memory_percent"]
        ):
            try:
                process.cpu_percent()
                processes.append(process)

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        time.sleep(1)

        results = []

        for process in processes:
            try:
                info = {
                    "pid": process.pid,
                    "name": process.name(),
                    "cpu_percent": process.cpu_percent(),
                    "memory_percent": process.memory_percent()
                }

                results.append(info)

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        if sort_by == "cpu":
            results.sort(
                key=lambda p: p["cpu_percent"],
                reverse=True
            )
        else:
            results.sort(
                key=lambda p: p["memory_percent"],
                reverse=True
            )

        return results[:limit]

    except (psutil.Error, OSError, ValueError):
        logging.exception(
            f"Failed to collect top processes sorted by {sort_by}"
        )
        return None


def main():
    logging.info("Linux server monitoring started")

    failed_checks = []

    cpu_usage = get_cpu_usage()
    memory_usage = get_memory_usage()
    disk = get_disk_usage()

    # CPU monitoring
    if cpu_usage is None:
        print("CPU monitoring: UNAVAILABLE")
        failed_checks.append("CPU")
    else:
        print(f"CPU Usage: {cpu_usage}%")

    # Memory monitoring
    if memory_usage is None:
        print("Memory monitoring: UNAVAILABLE")
        failed_checks.append("Memory")
    else:
        print(f"Memory Usage: {memory_usage}%")


    # Disk monitoring
    if disk is None:
        failed_checks.append("Disk")
        print("Disk monitoring: UNAVAILABLE")
        logging.error("Disk monitoring skipped due to collection failure")

    else:
        print("\n===== DISK MONITORING =====")
        print(f"Total Space: {disk['total']} GB")
        print(f"Used Space: {disk['used']} GB")
        print(f"Free Space: {disk['free']} GB")
        print(f"Disk Usage: {disk['percentage']}%")

        # Disk usage threshold
        if disk["percentage"] >= DISK_USAGE_THRESHOLD:
            logging.warning(
                f"Disk usage above threshold: {disk['percentage']}%"
            )
            print(
                f"WARNING: Disk usage is above "
                f"{DISK_USAGE_THRESHOLD:g}%!"
            )
        else:
            logging.info("Disk usage is within normal limits")
            print("Disk usage is within normal limits.")

    # Process monitoring
    # Process monitoring - CPU
    cpu_processes = get_top_processes("cpu")

    if cpu_processes is None:
        failed_checks.append("CPU Process Monitoring")
        print("CPU process monitoring: UNAVAILABLE")
    else:
        for process in cpu_processes:
            message = (
                f"PID: {process['pid']} | "
                f"Name: {process['name']} | "
                f"CPU: {process['cpu_percent']}%"
            )

            print(message)
            logging.info(f"Top CPU Process: {message}")


    # Process monitoring - Memory
    print("\n===== TOP 10 MEMORY CONSUMING PROCESSES =====")

    memory_processes = get_top_processes("memory")

    if memory_processes is None:
        failed_checks.append("Memory Process Monitoring")
        print("Memory process monitoring: UNAVAILABLE")
    else:
        for process in memory_processes:
            message = (
                f"PID: {process['pid']} | "
                f"Name: {process['name']} | "
                f"Memory: {process['memory_percent']:.2f}%"
            )

            print(message)
            logging.info(f"Top Memory Process: {message}")


    if failed_checks:
        logging.error(
            f"Monitoring completed with failures: {', '.join(failed_checks)}"
        )
        print(f"\nMonitoring FAILED: {', '.join(failed_checks)}")
        sys.exit(1)

    logging.info("All monitoring checks completed successfully")
    print("\nMonitoring completed successfully")
    sys.exit(0)

if __name__ == "__main__":
    main()
