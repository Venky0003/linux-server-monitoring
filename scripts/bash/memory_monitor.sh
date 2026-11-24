TOTAL_MEM=$(grep '^MemTotal:' /proc/meminfo | awk '{print $2}')
AVAILABLE_MEM=$(grep '^MemAvailable:' /proc/meminfo | awk '{print $2}')

echo "Total Memory: $TOTAL_MEM KB"
echo "Available Memory: $AVAILABLE_MEM KB"

USED_MEM=$((TOTAL_MEM - AVAILABLE_MEM))

MEM_USAGE=$(awk -v used="$USED_MEM" -v total="$TOTAL_MEM" \
'BEGIN {printf "%.2f", (used/total)*100}')

echo "Memory Usage: ${MEM_USAGE}%"
