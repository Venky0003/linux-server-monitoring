# Linux Server Monitoring & Python Automation

A hands-on DevOps/SRE project for monitoring Linux server health, automating system checks, collecting metrics, visualizing performance and sending threshold-based email alerts.

## Project Overview

This project implements a Linux server monitoring solution using Bash, Python, Prometheus, Node Exporter, Grafana and Alertmanager.

It monitors CPU, memory, disk utilization and running processes. Python and Bash scripts perform system checks, Cron schedules automated execution, Logrotate manages logs, and Prometheus collects infrastructure metrics for visualization and alerting.

## Architecture

```mermaid
flowchart TB
    A[Linux Server / WSL] --> B[Bash Monitoring Scripts]
    A --> C[Python Monitoring Script]
    B --> D[Monitoring Logs]
    C --> D
    E[Cron Scheduler] --> C
    D --> F[Logrotate]
    A --> G[Node Exporter]
    G --> H[Prometheus]
    H --> I[Grafana Dashboard]
    H --> J[Alert Rules]
    J --> K[Alertmanager]
    K --> L[Gmail Notifications]
```

## Technology Stack

| Category | Tools |
|---|---|
| Operating System | Linux / Ubuntu |
| Scripting | Bash, Python |
| Python Library | psutil |
| Scheduling | Cron |
| Log Management | Logrotate |
| Metrics Exporting | Node Exporter |
| Metrics Collection | Prometheus |
| Visualization | Grafana |
| Alerting | Alertmanager |
| Containerization | Docker, Docker Compose |
| Testing | Pytest, pytest-cov |
| Version Control | Git, GitHub |

## Project Features

- CPU utilization monitoring.
- Memory utilization monitoring.
- Disk utilization monitoring.
- Top CPU- and memory-consuming processes.
- Bash-based system monitoring.
- Python-based monitoring and exception handling.
- Configurable disk usage threshold.
- Automated execution using Cron.
- Log management and rotation using Logrotate.
- Prometheus metrics collection.
- Grafana dashboard with CPU, memory, disk and Node Exporter status panels.
- Threshold-based CPU, memory and disk alerts.
- Gmail notifications through Alertmanager.
- Python unit testing and code coverage.

## Repository Structure

```text
linux-server-monitoring/
│
├── config/
├── logs/
│
├── monitoring/
│   ├── alertmanager/
│   │   └── alertmanager.yml.example
│   │
│   ├── grafana/
│   │
│   └── prometheus/
│       ├── prometheus.yml
│       └── alert_rules.yml
│
├── scripts/
│   ├── bash/
│   │   ├── cpu_monitor.sh
│   │   ├── memory_monitor.sh
│   │   ├── disk_monitoring.sh
│   │   ├── process_monitor.sh
│   │   └── system_monitor.sh
│   │
│   └── python/
│       └── system_monitor.py
│
├── tests/
│   └── test_system_monitor.py
│
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- Ubuntu/Linux environment.
- Python 3.
- Git.
- Docker Desktop with Docker Compose or Docker Engine.
- Node Exporter.
- Internet connectivity for downloading dependencies and container images.

## Local Setup

Clone the repository:

```bash
git clone https://github.com/Venky0003/linux-server-monitoring.git

cd linux-server-monitoring
```

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running Bash Monitoring

Give execution permission:

```bash
chmod +x scripts/bash/*.sh
```

Run the main monitoring script:

```bash
./scripts/bash/system_monitor.sh
```

The script executes:

1. CPU monitoring.
2. Memory monitoring.
3. Disk monitoring.
4. Process monitoring.

It displays the results and writes output to the monitoring log.

The script returns exit code `0` when all checks pass and `1` when one or more checks fail.

## Running Python Monitoring

Execute:

```bash
python scripts/python/system_monitor.py
```

The Python implementation collects CPU, memory, disk and process information.

Disk usage threshold can be configured using:

```bash
DISK_USAGE_THRESHOLD=80 \
python scripts/python/system_monitor.py
```

The default disk threshold is 80%.

## Automated Scheduling Using Cron

Start Cron:

```bash
sudo service cron start
```

Edit the user's crontab:

```bash
crontab -e
```

Example: execute Python monitoring every five minutes.

```cron
*/5 * * * * /absolute/path/to/linux-server-monitoring/.venv/bin/python /absolute/path/to/linux-server-monitoring/scripts/python/system_monitor.py
```

Check scheduled jobs:

```bash
crontab -l
```

## Log Management Using Logrotate

Logrotate is configured to manage the Bash monitoring log.

Example configuration:

```text
daily
rotate 7
compress
delaycompress
missingok
notifempty
```

The configuration also uses appropriate ownership and permissions when creating rotated log files.

Check the configuration:

```bash
sudo logrotate -d /etc/logrotate.d/linux-server-monitoring
```

## Prometheus and Node Exporter

Node Exporter exposes Linux system metrics on port `9100`.

Prometheus scrapes metrics from Node Exporter every 15 seconds.

Prometheus configuration:

```yaml
scrape_configs:
  - job_name: "node-exporter"
    static_configs:
      - targets: ["host.docker.internal:9100"]
```

For this local WSL setup, Node Exporter runs natively in Ubuntu while Prometheus runs in Docker.

Start the local Node Exporter binary:

```bash
./node_exporter
```

Prometheus UI:

http://localhost:9090

Node Exporter metrics:

http://localhost:9100/metrics

## Grafana Dashboard

Grafana provides a centralized dashboard for infrastructure monitoring.

Dashboard: Linux Server Monitoring Dashboard

Panels:

1. CPU Utilization (%)
2. Memory Utilization (%)
3. Disk Utilization (%)
4. Node Exporter Status

Grafana UI:

http://localhost:3000

The Grafana Prometheus data source uses the Docker service name:

```text
http://prometheus:9090
```

## Alerting Using Prometheus and Alertmanager

Prometheus evaluates the following threshold-based alerts:

| Alert | Threshold | Duration |
|---|---:|---:|
| HighCPUUsage | Above 80% | 5 minutes |
| HighMemoryUsage | Above 80% | 5 minutes |
| HighDiskUsage | Above 80% | 5 minutes |

When an alert fires, Prometheus forwards it to Alertmanager.

Alertmanager handles notification grouping and sends email notifications through Gmail SMTP.

Alertmanager UI:

http://localhost:9093

### Gmail SMTP Configuration

Create your local configuration from the example:

```bash
cp monitoring/alertmanager/alertmanager.yml.example \
   monitoring/alertmanager/alertmanager.yml
```

Configure your email address and Gmail App Password file locally.

The password file is mounted into the Alertmanager container at:

```text
/run/secrets/gmail_app_password
```

Never commit the actual configuration containing personal email details or the Gmail App Password. Keep credentials outside Git.

## Docker Compose

The monitoring stack includes:

- Prometheus
- Grafana
- Alertmanager

Validate the Compose configuration:

```bash
docker compose config -q
```

Start the monitoring stack:

```bash
docker compose up -d
```

Check container status:

```bash
docker compose ps
```

Stop the stack:

```bash
docker compose down
```

## Unit Testing and Code Coverage

The Python monitoring implementation includes unit tests for system metric collection, exception handling, process monitoring and the main execution workflow.

Run tests:

```bash
pytest -v
```

Run tests with coverage:

```bash
pytest --cov=system_monitor --cov-report=term-missing -v
```

Current validation results:

- 27 tests passed.
- 88% code coverage.

## Troubleshooting

| Issue | Troubleshooting |
|---|---|
| Node Exporter target DOWN | Check whether Node Exporter is running and port 9100 is accessible |
| Prometheus target DOWN | Check scrape configuration and target connectivity |
| Grafana cannot connect to Prometheus | Use `http://prometheus:9090` as the Docker-network data source URL |
| Alertmanager email failure | Check SMTP configuration, App Password file and container file permissions |
| Python dependency errors | Activate the virtual environment and install requirements |
| Cron not executing | Check Cron service status and use absolute executable and script paths |
| Docker containers not starting | Check `docker compose logs` and container status |

## Security Considerations

- Do not commit passwords, tokens or application credentials.
- Keep the actual Alertmanager configuration out of Git.
- Use `.gitignore` for secrets, logs, virtual environments and generated files.
- Restrict monitoring ports in production environments.
- Apply least-privilege access to infrastructure resources.

## Future Enhancements

- Deploy the monitoring solution on AWS EC2.
- Configure Node Exporter as a systemd service.
- Use Terraform for infrastructure provisioning.
- Configure AWS CloudWatch integration.
- Add centralized monitoring for multiple EC2 instances.
- Improve alerting and operational automation.

## Project Status

**Local monitoring implementation and integration validation completed.**

AWS deployment and multi-server monitoring are planned as the next phase.

## Author

**Venky0003**

GitHub: https://github.com/Venky0003
