# AWS Centralized Monitoring & Incident Automation

An AWS-native CloudOps project demonstrating centralized infrastructure monitoring, application health detection, event-driven automation, and automated incident recovery.

## Project Overview

This project implements an automated monitoring and recovery workflow using AWS services.

An Amazon EC2 instance hosts an Nginx web server. The Amazon CloudWatch Agent collects system metrics and application logs, while CloudWatch alarms monitor infrastructure and application health.

When Nginx becomes unavailable, CloudWatch detects the failure and transitions the corresponding alarm to ALARM. Amazon EventBridge routes the alarm event to an AWS Lambda function, which uses AWS Systems Manager Run Command to restart Nginx automatically.

Amazon SNS distributes alarm and recovery notifications through email.

The project was validated through a controlled Nginx failure simulation, followed by successful automated recovery.

## Architecture

```mermaid
flowchart TD
    A[Amazon EC2 - Amazon Linux 2023] --> B[Nginx Web Server]
    A --> C[CloudWatch Agent]

    C --> D[CloudWatch Metrics]
    C --> E[CloudWatch Logs]

    D --> F[CloudWatch Alarms]
    F -->|ALARM / OK notifications| G[Amazon SNS]
    F -->|Nginx alarm enters ALARM| H[Amazon EventBridge]

    H --> I[AWS Lambda Remediation Function]
    I -->|SendCommand| J[AWS Systems Manager]
    J -->|Restart Nginx| A

    A -->|Recovery telemetry| C
    D -->|Healthy metric detected| F
```
## AWS Services Used

| AWS Service | Purpose |
|---|---|
| Amazon EC2 | Hosts the Nginx workload |
| Amazon VPC | Isolated project networking |
| Amazon CloudWatch Agent | Collects system metrics and Nginx logs |
| Amazon CloudWatch | Monitoring, metrics and alarm evaluation |
| Amazon SNS | Email notifications |
| Amazon EventBridge | Event-driven alarm routing |
| AWS Lambda | Automated remediation logic |
| AWS Systems Manager | Remote command execution and recovery |
| AWS IAM | Service roles and access control |

## Key Features

### Centralized Monitoring

The CloudWatch Agent collects system and application telemetry.

Monitored metrics include:

- Memory utilization
- Root filesystem utilization
- Nginx process count
- Nginx process CPU utilization
- Nginx process memory usage

Nginx access and error logs are forwarded to CloudWatch Logs.

### Automated Incident Detection

Four CloudWatch alarms monitor:

| Alarm | Threshold |
|---|---|
| High CPU | >= 80% |
| High memory | >= 80% |
| High disk | >= 80% |
| Nginx down | Process count < 1 |

All alarms publish ALARM and OK notifications through SNS.

The Nginx-down alarm additionally triggers automated remediation.

### Event-Driven Remediation

When the Nginx alarm enters ALARM:

1. EventBridge detects the alarm state change.
2. Lambda validates the alarm name and state.
3. Lambda submits an SSM Run Command request.
4. Systems Manager restarts Nginx.
5. Nginx service health is checked.
6. CloudWatch detects the recovered process.
7. The alarm returns to OK.

The remediation commands are:

```bash
systemctl restart nginx
systemctl is-active nginx
```
### Email Notifications

Amazon SNS delivers notifications when alarms enter ALARM and return to OK.

This provides visibility into both incident detection and recovery.

## Security Implementation

The project incorporates several AWS security practices:

- Dedicated project VPC and subnet.
- No inbound security group rules.
- No SSH access.
- Systems Manager for remote administration.
- IMDSv2 required on EC2.
- Encrypted EBS root volume.
- Restricted EC2 outbound access to TCP 443.
- Separate EC2 and Lambda IAM roles.
- Project-specific Lambda permissions for SSM remediation.
- No long-term AWS access keys stored on EC2.

## Incident Validation

A controlled Nginx failure simulation was performed to validate the complete automation workflow.

| Validation | Result |
|---|---|
| Nginx failure simulation | Successful |
| CloudWatch alarm detection | Successful |
| EventBridge invocation | Successful |
| Lambda execution | Successful |
| SSM remediation command | Successful |
| Nginx service recovery | Successful |
| HTTP health check | HTTP 200 |
| CloudWatch alarm recovery | OK |
| SNS alarm notification | Received |
| SNS recovery notification | Received |

**Final result:** Successful end-to-end incident detection and automated recovery.

Refer to `reports/incident-report.md` for the incident details and `public-evidence/validation-summary.md` for sanitized validation results.

## Repository Structure

```text
aws-centralized-monitoring-incident-automation/
|
|-- architecture/
|   |-- architecture.md
|
|
|-- evidence/                 # Local-only raw AWS evidence
|   |-- cloudwatch-alarms.json
|   |-- eventbridge-rule.json
|   |-- eventbridge-targets.json
|   |-- lambda-configuration.json
|   |-- lambda-execution-logs.txt
|   |-- nginx-alarm-history.json
|   |-- nginx-automated-recovery.json
|   |-- nginx-failure-test.json
|   |-- sns-subscription.json
|   |-- ssm-command-history.json
|
|
|-- lambda/
|   |-- handler.py
|
|-- public-evidence/          # Sanitized validation evidence
|-- reports/
|   |-- incident-report.md
|   |-- technical-report.md
|
|-- scripts/
|
|-- README.md

```
## Documentation

| Document | Description |
|---|---|
| [Architecture](architecture/architecture.md) | Architecture and system workflow |
| [Incident Report](reports/incident-report.md) | Controlled failure and recovery results |
| [Technical Report](reports/technical-report.md) | Infrastructure, monitoring and security configuration |

## Cost Considerations

The project uses a cost-conscious architecture:

- One t3.micro EC2 instance.
- One 8 GiB gp3 root volume.
- Seven-day CloudWatch log retention.
- No NAT Gateway.
- No load balancer.
- Event-driven Lambda execution.

AWS charges may apply for EC2, public IPv4, EBS, CloudWatch and other services.

Project resources are intended to be cleaned up after validation and documentation.

## Cleanup

Project-specific AWS cleanup is performed through a controlled process after publication. No cleanup scripts are included in this repository.

Only resources created specifically for this project should be removed.

Existing account infrastructure and unrelated AWS resources must remain untouched.

## Skills Demonstrated

- AWS infrastructure deployment
- Amazon VPC and network security
- EC2 administration
- CloudWatch metrics and log monitoring
- CloudWatch alarm configuration
- SNS notification integration
- EventBridge event routing
- AWS Lambda automation
- Systems Manager Run Command
- IAM role and permission configuration
- Incident detection and automated recovery
- Operational troubleshooting and validation

## Project Outcome

This project demonstrates how AWS-native services can be integrated to build an automated infrastructure monitoring and incident recovery solution.

It showcases practical CloudOps capabilities across monitoring, event-driven automation, security, troubleshooting and operational recovery.
