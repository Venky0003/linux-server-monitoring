#!/bin/bash

echo "===== TOP 10 CPU CONSUMING PROCESSES ====="
ps aux --sort=-%cpu | head -10

echo ""
echo "===== TOP 10 MEMORY CONSUMING PROCESSES ====="
ps aux --sort=-%mem | head -10
