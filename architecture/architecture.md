# AWS Centralized Monitoring & Incident Automation

## 1. Project Overview

This project implements a centralized monitoring and automated incident recovery solution using AWS native services.

An Amazon EC2 instance hosts an Nginx web server. The CloudWatch Agent collects system and application telemetry, while Amazon CloudWatch monitors key metrics and evaluates alarm conditions.

When the Nginx process becomes unavailable, CloudWatch changes the corresponding alarm state to ALARM. Amazon EventBridge detects this transition and invokes an AWS Lambda function. Lambda then uses AWS Systems Manager Run Command to restart Nginx on the affected EC2 instance.

Amazon SNS distributes alarm notifications by email.

## 2. Architecture Diagram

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

## 3. AWS Services

| Service | Purpose |
|---|---|
| Amazon EC2 | Hosts the Nginx test workload |
| Amazon VPC | Provides isolated project networking |
| Amazon CloudWatch Agent | Collects memory, disk, process metrics and Nginx logs |
| Amazon CloudWatch | Stores telemetry and evaluates monitoring alarms |
| Amazon SNS | Sends alarm notifications through email |
| Amazon EventBridge | Detects the Nginx alarm state transition |
| AWS Lambda | Executes the automated remediation workflow |
| AWS Systems Manager | Executes the Nginx restart command remotely |
| AWS IAM | Controls permissions for EC2 and Lambda |

## 4. Monitoring Configuration

The CloudWatch Agent publishes custom metrics under the namespace `Jared/Monitoring`.

Monitored metrics include:

- Memory utilization (`mem_used_percent`)
- Root filesystem utilization (`disk_used_percent`)
- Nginx process count (`procstat_lookup_pid_count`)
- Nginx process CPU utilization
- Nginx process memory usage

The agent also forwards:

- Nginx access logs
- Nginx error logs

CloudWatch log groups use a seven-day retention period.

Four CloudWatch alarms monitor the workload:

| Alarm | Condition | Purpose |
|---|---|---|
| High CPU | CPU utilization >= 80% | Detect high CPU usage |
| High memory | Memory utilization >= 80% | Detect high memory usage |
| High disk | Disk utilization >= 80% | Detect high disk usage |
| Nginx down | Nginx process count < 1 | Detect Nginx process failure |

All four alarms publish ALARM and OK notifications to the project SNS topic.

Only the Nginx-down alarm triggers automated remediation. The other alarms provide monitoring and notification.

## 5. Incident Automation Workflow

1. Nginx runs on the EC2 instance.
2. The CloudWatch Agent continuously publishes process metrics.
3. Nginx is deliberately stopped to simulate an application failure.
4. CloudWatch detects that the Nginx process count is below the configured threshold.
5. The Nginx-down alarm transitions to ALARM.
6. SNS sends an alarm notification.
7. EventBridge matches the Nginx alarm state-change event.
8. EventBridge invokes the Lambda remediation function.
9. Lambda submits an AWS Systems Manager Run Command request.
10. Systems Manager executes the Nginx restart command on the EC2 instance.
11. Nginx becomes active and returns HTTP 200.
12. CloudWatch receives healthy process metrics and the alarm returns to OK.
13. SNS sends the recovery notification.

## 6. Security Design

### Network Security

- Dedicated project VPC and public subnet.
- No inbound security group rules.
- No SSH access.
- Systems Manager Session Manager and Run Command are used for remote management.
- EC2 security group outbound access is restricted to TCP 443.
- IMDSv2 is enforced.
- Root EBS volume encryption is enabled.

### Identity and Access Management

Separate IAM roles are used for EC2 and Lambda.

The EC2 instance role uses:

- AmazonSSMManagedInstanceCore
- CloudWatchAgentServerPolicy

The Lambda execution role uses:

- AWSLambdaBasicExecutionRole
- A project-specific inline policy allowing Systems Manager Run Command against the designated EC2 instance and approved command document.

The Lambda function validates the alarm name and state before submitting a remediation command.

No long-term AWS access keys are stored on the EC2 instance.

## 7. Cost-conscious Design

The lab uses a small EC2 instance, a single encrypted 8 GiB gp3 root volume, and a seven-day CloudWatch log retention period.

No NAT Gateway or load balancer is deployed.

The public subnet and public IPv4 address allow outbound connectivity for the lab without introducing NAT Gateway charges. The security group has no inbound rules.

AWS charges may still apply for EC2, public IPv4, EBS, CloudWatch, and other services. The resources are intended to be removed after project validation and documentation.

## 8. Project Validation

The project was tested through a controlled Nginx failure simulation.

Validation results:

- CloudWatch detected the missing Nginx process.
- The Nginx alarm transitioned to ALARM.
- EventBridge invoked the Lambda function.
- Lambda successfully submitted an SSM remediation command.
- Systems Manager successfully restarted Nginx.
- Nginx returned an active service state.
- The local HTTP health check returned status 200.
- The CloudWatch alarm subsequently returned to OK.
- SNS delivered both alarm and recovery notifications.

See the `../evidence/` directory for captured AWS command outputs and validation records.

## 9. Project Outcome

This project demonstrates an AWS-native monitoring and incident automation workflow using CloudWatch, EventBridge, Lambda, Systems Manager, SNS, EC2 and IAM.

It demonstrates infrastructure monitoring, log collection, alarm-based event detection, least-privilege service integration, remote command execution, automated recovery, and post-incident validation.
