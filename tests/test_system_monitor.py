import importlib.util
from pathlib import Path
import pytest

# Load the monitoring script as a Python module
PROJECT_DIR = Path(__file__).resolve().parents[1]
SCRIPT_PATH = PROJECT_DIR / "scripts/python/system_monitor.py"

spec = importlib.util.spec_from_file_location(
    "system_monitor", SCRIPT_PATH
)

system_monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(system_monitor)


def test_get_disk_usage(monkeypatch):

    # Mock disk values: total, used, free
    def mock_disk_usage(path):
        return (100 * 1024**3, 75 * 1024**3, 25 * 1024**3)

    monkeypatch.setattr(
        system_monitor.shutil,
        "disk_usage",
        mock_disk_usage
    )

    result = system_monitor.get_disk_usage()

    assert result["total"] == 100.0
    assert result["used"] == 75.0
    assert result["free"] == 25.0
    assert result["percentage"] == 75.0

#Test 2 — Disk monitoring failure handling

def test_get_disk_usage_failure(monkeypatch):

    def mock_disk_usage(path):
        raise OSError("Disk unavailable")

    monkeypatch.setattr(
        system_monitor.shutil,
        "disk_usage",
        mock_disk_usage
    )

    result = system_monitor.get_disk_usage()

    assert result is None

# Test 3 — Invalid disk capacity

def test_get_disk_usage_zero_capacity(monkeypatch):

    def mock_disk_usage(path):
        return (0, 0, 0)

    monkeypatch.setattr(
        system_monitor.shutil,
        "disk_usage",
        mock_disk_usage
    )

    result = system_monitor.get_disk_usage()

    assert result is None

# Test 4 — CPU monitoring

def test_get_cpu_usage(monkeypatch):

    cpu_snapshots = [
        [100, 0, 0, 50, 50],
        [150, 0, 0, 100, 50]
    ]

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_times",
        lambda: cpu_snapshots.pop(0)
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_cpu_usage()

    assert result == 50.0

# Test 5 — CPU monitoring failure
def test_get_cpu_usage_failure(monkeypatch):

    def mock_cpu_times():
        raise OSError("Unable to read /proc/stat")

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_times",
        mock_cpu_times
    )

    result = system_monitor.get_cpu_usage()

    assert result is None

#Test 6 — Memory usage calculation

def test_get_memory_usage(monkeypatch, tmp_path):

    meminfo_file = tmp_path / "meminfo"

    meminfo_file.write_text(
        "MemTotal:       100000 kB\n"
        "MemAvailable:    25000 kB\n"
    )

    original_open = open

    def mock_open(*args, **kwargs):
        return original_open(meminfo_file, "r")

    monkeypatch.setattr(
        "builtins.open",
        mock_open
    )

    result = system_monitor.get_memory_usage()

    assert result == 75.0


# Test 7 Memory monitoring failure
def test_get_memory_usage_failure(monkeypatch):

    def mock_open(*args, **kwargs):
        raise OSError("Unable to read memory information")

    monkeypatch.setattr(
        "builtins.open",
        mock_open
    )

    result = system_monitor.get_memory_usage()

    assert result is None

# Test 8 — Process monitoring
def test_get_top_processes_cpu(monkeypatch):

    class MockProcess:
        def __init__(self, pid, name, cpu, memory):
            self.pid = pid
            self.info = {"name": name}
            self.cpu = cpu
            self.memory = memory

        def cpu_percent(self):
            return self.cpu

        def memory_percent(self):
            return self.memory

        def name(self):
            return self.info["name"]

    processes = [
        MockProcess(101, "process-a", 20.0, 10.0),
        MockProcess(102, "process-b", 60.0, 15.0),
        MockProcess(103, "process-c", 40.0, 5.0)
    ]

    monkeypatch.setattr(
        system_monitor.psutil,
        "process_iter",
        lambda attrs: processes
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_top_processes("cpu", limit=3)

    assert len(result) == 3
    assert result[0]["pid"] == 102
    assert result[1]["pid"] == 103
    assert result[2]["pid"] == 101

# Test 9 — Process sorting by memory
def test_get_top_processes_memory(monkeypatch):

    class MockProcess:
        def __init__(self, pid, name, cpu, memory):
            self.pid = pid
            self._name = name
            self.cpu = cpu
            self.memory = memory

        def cpu_percent(self):
            return self.cpu

        def memory_percent(self):
            return self.memory

        def name(self):
            return self._name

    processes = [
        MockProcess(101, "process-a", 20.0, 10.0),
        MockProcess(102, "process-b", 60.0, 30.0),
        MockProcess(103, "process-c", 40.0, 20.0)
    ]

    monkeypatch.setattr(
        system_monitor.psutil,
        "process_iter",
        lambda attrs: processes
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_top_processes("memory", limit=3)

    assert len(result) == 3
    assert result[0]["pid"] == 102
    assert result[1]["pid"] == 103
    assert result[2]["pid"] == 101


# Test 10 — Invalid process sorting option

def test_get_top_processes_invalid_sort(monkeypatch):

    result = system_monitor.get_top_processes("network")

    assert result is None

# Test 11 — Process monitoring failure
# Now we'll test what happens if psutil cannot retrieve process information.
def test_get_top_processes_failure(monkeypatch):

    def mock_process_iter(*args, **kwargs):
        raise system_monitor.psutil.Error("Process access failed")

    monkeypatch.setattr(
        system_monitor.psutil,
        "process_iter",
        mock_process_iter
    )

    result = system_monitor.get_top_processes("cpu")

    assert result is None

# Test 12: Limit the number of returned processes
# We need to verify that get_top_processes() respects its limit argument.

def test_get_top_processes_limit(monkeypatch):
    class MockProcess:
        def __init__(self, pid):
            self.pid = pid

        def cpu_percent(self):
            return float(self.pid)

        def memory_percent(self):
            return 10.0

        def name(self):
            return f"process-{self.pid}"

    processes = [MockProcess(pid) for pid in range(1, 6)]

    monkeypatch.setattr(
        system_monitor.psutil,
        "process_iter",
        lambda attrs: processes
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_top_processes("cpu", limit=3)

    assert len(result) == 3
    assert result[0]["pid"] == 5
    assert result[1]["pid"] == 4
    assert result[2]["pid"] == 3


# Test 13 — Verify process limit defaults
#Your function has a default limit of 10:
# def get_top_processes(sort_by="cpu", limit=10): in main

def test_get_top_processes_default_limit(monkeypatch):

    class MockProcess:
        def __init__(self, pid):
            self.pid = pid

        def cpu_percent(self):
            return float(self.pid)

        def memory_percent(self):
            return 5.0

        def name(self):
            return f"process-{self.pid}"

    processes = [MockProcess(pid) for pid in range(1, 16)]

    monkeypatch.setattr(
        system_monitor.psutil,
        "process_iter",
        lambda attrs: processes
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_top_processes()

    assert len(result) == 10

# Test 14 — CPU usage with zero time difference
# This checks an edge case: if CPU counters don't change between snapshots, the function should return None rather than divide by zero.

def test_get_cpu_usage_zero_difference(monkeypatch):

    snapshots = [
        [100, 0, 0, 50, 50],
        [100, 0, 0, 50, 50]
    ]

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_times",
        lambda: snapshots.pop(0)
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_cpu_usage()

    assert result is None

# Test 15 — Memory usage with zero total memory
# This verifies that the function safely handles invalid memory data instead of dividing by zero.

def test_get_memory_usage_zero_total(monkeypatch, tmp_path):

    meminfo = tmp_path / "meminfo"
    meminfo.write_text(
        "MemTotal: 0 kB\n"
        "MemAvailable: 0 kB\n"
    )

    original_open = open

    def mock_open(path, *args, **kwargs):
        if path == "/proc/meminfo":
            return original_open(meminfo, *args, **kwargs)
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", mock_open)

    result = system_monitor.get_memory_usage()

    assert result is None

# Test 16 — Memory file missing or unreadable
# Let's verify that the script handles a missing /proc/meminfo file safely.

def test_get_memory_usage_file_missing(monkeypatch):

    def mock_open(*args, **kwargs):
        raise FileNotFoundError("Simulated missing meminfo")

    monkeypatch.setattr("builtins.open", mock_open)

    result = system_monitor.get_memory_usage()

    assert result is None


# Test 17 — CPU metrics unavailable.
# This simulates a situation where the CPU statistics cannot be read. The function should return None safely instead of crashing.

def test_get_cpu_usage_unavailable(monkeypatch):

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_times",
        lambda: None
    )

    result = system_monitor.get_cpu_usage()

    assert result is None


# Test 18 — Missing MemAvailable field
# This checks whether memory monitoring handles incomplete /proc/meminfo data.

def test_get_memory_usage_missing_available(monkeypatch, tmp_path):

    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal: 100000 kB\n")

    original_open = open

    def mock_open(path, *args, **kwargs):
        if path == "/proc/meminfo":
            return original_open(meminfo, *args, **kwargs)
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", mock_open)

    result = system_monitor.get_memory_usage()

    assert result is None

# Test 19 — Process disappears during monitoring
# In production, a process may terminate while the monitoring script is collecting its CPU or memory usage. We need to ensure this doesn't crash the monitoring function.

def test_get_top_processes_process_disappears(monkeypatch):

    class MockProcess:
        def __init__(self, pid):
            self.pid = pid

        def cpu_percent(self):
            raise system_monitor.psutil.NoSuchProcess(
                self.pid
            )

        def memory_percent(self):
            return 10.0

        def name(self):
            return "test-process"

    processes = [MockProcess(100)]

    monkeypatch.setattr(
        system_monitor.psutil,
        "process_iter",
        lambda attrs: processes
    )

    monkeypatch.setattr(
        system_monitor.time,
        "sleep",
        lambda seconds: None
    )

    result = system_monitor.get_top_processes()

    assert result == []

# Test 20 — Disk monitoring failure
# Let's verify that disk monitoring handles an inaccessible filesystem safely.

def test_get_disk_usage_permission_error(monkeypatch):

    def mock_disk_usage(path):
        raise PermissionError("Permission denied")

    monkeypatch.setattr(
        system_monitor.shutil,
        "disk_usage",
        mock_disk_usage
    )

    result = system_monitor.get_disk_usage()

    assert result is None

# Test 21 the main execution workflow
# We'll start with the most important scenario: all monitoring checks succeed.

def test_main_success(monkeypatch, capsys):

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_usage",
        lambda: 25.0
    )

    monkeypatch.setattr(
        system_monitor,
        "get_memory_usage",
        lambda: 40.0
    )

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: {
            "total": 100,
            "used": 30,
            "free": 70,
            "percentage": 30
        }
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 0

    output = capsys.readouterr().out

    assert "CPU Usage: 25.0%" in output
    assert "Memory Usage: 40.0%" in output
    assert "Disk usage is within normal limits." in output
    assert "Monitoring completed successfully" in output

# Test 22 — CPU monitoring failure
# Now let's test whether the main workflow continues when CPU monitoring fails and exits with code 1

def test_main_cpu_failure(monkeypatch, capsys):

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_usage",
        lambda: None
    )

    monkeypatch.setattr(
        system_monitor,
        "get_memory_usage",
        lambda: 40.0
    )

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: {
            "total": 100,
            "used": 30,
            "free": 70,
            "percentage": 30
        }
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 1

    output = capsys.readouterr().out

    assert "CPU monitoring: UNAVAILABLE" in output
    assert "Memory Usage: 40.0%" in output
    assert "Monitoring FAILED: CPU" in output

# Test 23 — Disk monitoring failure
# Let's verify that a disk failure is recorded while the other monitoring checks continue.

def test_main_disk_failure(monkeypatch, capsys):

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_usage",
        lambda: 25.0
    )

    monkeypatch.setattr(
        system_monitor,
        "get_memory_usage",
        lambda: 40.0
    )

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: None
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 1

    output = capsys.readouterr().out

    assert "CPU Usage: 25.0%" in output
    assert "Memory Usage: 40.0%" in output
    assert "Disk monitoring: UNAVAILABLE" in output
    assert "Monitoring FAILED: Disk" in output

# Test 24 — Memory monitoring failure
# Let's verify that a memory collection failure is handled correctly.

def test_main_memory_failure(monkeypatch, capsys):

    monkeypatch.setattr(
        system_monitor,
        "get_cpu_usage",
        lambda: 25.0
    )

    monkeypatch.setattr(
        system_monitor,
        "get_memory_usage",
        lambda: None
    )

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: {
            "total": 100,
            "used": 30,
            "free": 70,
            "percentage": 30
        }
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 1

    output = capsys.readouterr().out

    assert "Memory monitoring: UNAVAILABLE" in output
    assert "CPU Usage: 25.0%" in output
    assert "Monitoring FAILED: Memory" in output

# Test 25 — CPU process monitoring failure
# We haven't yet verified that main() correctly handles its failure and exits with code 1. the below check does it
def test_main_cpu_process_failure(monkeypatch, capsys):

    monkeypatch.setattr(system_monitor, "get_cpu_usage", lambda: 25.0)
    monkeypatch.setattr(system_monitor, "get_memory_usage", lambda: 40.0)

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: {
            "total": 100,
            "used": 30,
            "free": 70,
            "percentage": 30
        }
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: None if sort_by == "cpu" else []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 1

    output = capsys.readouterr().out

    assert "CPU process monitoring: UNAVAILABLE" in output
    assert "Monitoring FAILED: CPU Process Monitoring" in output

# Test 26 — Memory process monitoring failure
# This is the final process-monitoring scenario. It checks whether the main workflow handles memory process collection failure independently.

def test_main_memory_process_failure(monkeypatch, capsys):

    monkeypatch.setattr(system_monitor, "get_cpu_usage", lambda: 25.0)
    monkeypatch.setattr(system_monitor, "get_memory_usage", lambda: 40.0)

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: {
            "total": 100,
            "used": 30,
            "free": 70,
            "percentage": 30
        }
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: None if sort_by == "memory" else []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 1

    output = capsys.readouterr().out

    assert "Memory process monitoring: UNAVAILABLE" in output
    assert "Monitoring FAILED: Memory Process Monitoring" in output

# Test 27 — High disk usage warning
# Let's cover the disk threshold warning branch.
def test_main_disk_usage_above_threshold(monkeypatch, capsys):

    monkeypatch.setattr(system_monitor, "DISK_USAGE_THRESHOLD", 80)

    monkeypatch.setattr(system_monitor, "get_cpu_usage", lambda: 25.0)
    monkeypatch.setattr(system_monitor, "get_memory_usage", lambda: 40.0)

    monkeypatch.setattr(
        system_monitor,
        "get_disk_usage",
        lambda: {
            "total": 100,
            "used": 90,
            "free": 10,
            "percentage": 90
        }
    )

    monkeypatch.setattr(
        system_monitor,
        "get_top_processes",
        lambda sort_by: []
    )

    with pytest.raises(SystemExit) as exc:
        system_monitor.main()

    assert exc.value.code == 0

    output = capsys.readouterr().out

    assert "WARNING: Disk usage is above 80%!" in output
    assert "Monitoring completed successfully" in output
