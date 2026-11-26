
#!/bin/bash

# Linux Server Monitoring Project

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROJECT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_DIR="$PROJECT_DIR/logs"

mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/system_monitor.log"

# Display output on terminal and append it to log file
exec > >(tee -a "$LOG_FILE") 2>&1

#Making this change so when failure is occured no success
FAILED_CHECKS=0


run_check() {
    local script="$1"
    local name="$2"

    echo ""
    echo "========== $name =========="

    if "$SCRIPT_DIR/$script"; then
	    echo "STATUS: $name Completed Successfully"
    else
	    local exit_code=$?
	    echo "ERROR: $name failed with exit code $exit_code"
	    FAILED_CHECKS=$(( FAILED_CHECKS + 1))
    fi
}


echo "================================================="
echo "        LINUX SERVER MONITORING"
echo "================================================="

echo ""
echo "Execution Time: $(date '+%Y-%m-%d %H:%M:%S %Z')"

#echo ""
#echo "========== CPU MONITORING =========="
#"$SCRIPT_DIR/cpu_monitor.sh"

#echo ""
#echo "========== MEMORY MONITORING =========="
#"$SCRIPT_DIR/memory_monitor.sh"

#echo ""
#echo "========== DISK MONITORING =========="
#"$SCRIPT_DIR/disk_monitoring.sh"

#echo ""
#echo "========== PROCESS MONITORING =========="
#"$SCRIPT_DIR/process_monitor.sh"


run_check "cpu_monitor.sh" "CPU MONITORING"
run_check "memory_monitor.sh" "MEMORY MONITORING"
run_check "disk_monitoring.sh" "DISK MONITORING"
run_check "process_monitor.sh" "PROCESS MONITORING"


echo ""
echo "================================================="

if [ "$FAILED_CHECKS" -eq 0 ]; then
    echo "ALL MONITORING CHECKS COMPLETED SUCCESSFULLY"
    echo "================================================="
    exit 0
else
    echo "MONITORING COMPLETED WITH $FAILED_CHECKS FAILURE(S)"
    echo "================================================="
    exit 1
fi
