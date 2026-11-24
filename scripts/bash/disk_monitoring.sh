#!/bin/bash

DISK_USAGE=$(df -P / | awk 'NR==2 {print $5}')
AVAILABLE_SPACE=$(df -hP / | awk 'NR==2 {print $4}')
TOTAL_SPACE=$(df -hP / | awk 'NR==2 {print $2}')

echo "Disk Usage: $DISK_USAGE"
echo "Available Space: $AVAILABLE_SPACE"
echo "Total Space: $TOTAL_SPACE"

# Disk usage threshold alert

THRESHOLD=80
DISK_PERCENT=${DISK_USAGE%\%}

if [ "$DISK_PERCENT" -ge "$THRESHOLD" ]; then
    echo "WARNING: Disk usage is above ${THRESHOLD}%!"
else
    echo "Disk usage is within normal limits."
fi
