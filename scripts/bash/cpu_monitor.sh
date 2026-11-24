
#!/bin/bash

# Read the first CPU snapshot
CPU1=$(grep '^cpu ' /proc/stat)

# Wait for one second
sleep 1

# Read the second CPU snapshot
CPU2=$(grep '^cpu ' /proc/stat)

# Calculate total CPU time
TOTAL1=$(echo "$CPU1" | awk '{sum=0; for(i=2;i<=NF;i++) sum+=$i; print sum}')

TOTAL2=$(echo "$CPU2" | awk '{sum=0; for(i=2;i<=NF;i++) sum+=$i; print sum}')

# Calculate idle time (idle + iowait)
IDLE1=$(echo "$CPU1" | awk '{print $5+$6}')

IDLE2=$(echo "$CPU2" | awk '{print $5+$6}')

# Calculate differences
TOTAL_DIFF=$((TOTAL2 - TOTAL1))
IDLE_DIFF=$((IDLE2 - IDLE1))

# Calculate CPU utilization
CPU_USAGE=$(awk -v total="$TOTAL_DIFF" -v idle="$IDLE_DIFF" \
'BEGIN {
    if (total <= 0) {
        print "N/A"
    } else {
        printf "%.2f", ((total-idle)/total)*100
    }
}')

echo "CPU Usage: ${CPU_USAGE}%"

