# Cloud-Based VM Resource Monitoring System

A Python and Flask-based cloud monitoring dashboard that retrieves Amazon EC2 instance information and monitors resource metrics using AWS CloudWatch.

## Project Overview

The Cloud-Based VM Resource Monitoring System provides a centralized dashboard to view AWS EC2 instance information, monitor resource utilization, and identify high CPU usage through alerts.

The application uses **Boto3** to communicate with AWS services and **Flask** to display monitoring information through a web dashboard.

## Features

- **EC2 Instance Monitoring:** View EC2 instance names, IDs, types, states, and IP addresses.
- **CPU Monitoring:** Retrieve CPU utilization metrics from AWS CloudWatch.
- **Network Monitoring:** Retrieve network input and output metrics.

## Screenshots

Below are screenshots of the Cloud-Based VM Resource Monitoring System.

### Dashboard and Monitoring

![Dashboard Screenshot 1](screenshots/Screenshot%202026-12-29%20162848.png)

![Dashboard Screenshot 2](screenshots/Screenshot%202026-12-29%20163003.png)

![Dashboard Screenshot 3](screenshots/Screenshot%202026-12-29%20163136.png)

### CPU Monitoring and Alerts

![CPU Monitoring Screenshot 1](screenshots/Screenshot%202026-12-29%20170432.png)

![CPU Monitoring Screenshot 2](screenshots/Screenshot%202026-12-29%20170450.png)

![CPU Monitoring Screenshot 3](screenshots/Screenshot%202026-12-29%20170502.png)