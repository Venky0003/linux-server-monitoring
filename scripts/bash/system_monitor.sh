
#!/bin/bash

# Linux Server Monitoring Project

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "================================================="
echo "        LINUX SERVER MONITORING"
echo "================================================="

echo ""
echo "========== CPU MONITORING =========="
"$SCRIPT_DIR/cpu_monitor.sh"

echo ""
echo "========== MEMORY MONITORING =========="
"$SCRIPT_DIR/memory_monitor.sh"

echo ""
echo "========== DISK MONITORING =========="
"$SCRIPT_DIR/disk_monitoring.sh"

echo ""
echo "========== PROCESS MONITORING =========="
"$SCRIPT_DIR/process_monitor.sh"

echo ""
echo "================================================="
echo "        MONITORING COMPLETED"
echo "================================================="

