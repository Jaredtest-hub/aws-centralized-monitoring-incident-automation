# Project Validation Evidence

## AWS Centralized Monitoring & Incident Automation

**AWS Region:** ap-southeast-2
**Operating System:** Amazon Linux 2023
**EC2 Instance Type:** t3.micro
**Monitoring Namespace:** Jared/Monitoring

## 1. Infrastructure Validation

| Component | Validation Result |
|---|---|
| Dedicated VPC | Created successfully |
| Public subnet | Created successfully |
| Internet Gateway | Attached successfully |
| EC2 security group | No inbound rules |
| EC2 instance | Running |
| EBS root volume | 8 GiB gp3, encrypted |
| Systems Manager | Online |
| SSH access | Not required |

## 2. Monitoring Validation

| Monitoring Component | Result |
|---|---|
| CloudWatch Agent | Running |
| Memory metrics | Received |
| Disk metrics | Received |
| Nginx process metrics | Received |
| Nginx access logs | Ingested |
| Nginx error logs | Configured |
| CloudWatch log retention | 7 days |
| CloudWatch alarms | 4 created |

## 3. Notification Validation

| Component | Result |
|---|---|
| SNS topic | Created |
| Email subscription | Confirmed |
| ALARM notification | Received |
| OK notification | Received |

## 4. Automated Remediation Validation

A controlled Nginx failure simulation was performed.

| Test Step | Result |
|---|---|
| Stop Nginx service | Successful |
| Nginx process alarm | Entered ALARM |
| EventBridge rule | Triggered |
| Lambda function | Executed |
| SSM Run Command | Successful |
| Nginx restart | Successful |
| Nginx service status | Active |
| HTTP health check | HTTP 200 |
| CloudWatch alarm | Returned to OK |

## 5. Final Outcome

The end-to-end monitoring and automated remediation workflow was successfully validated.

The project demonstrated:

- Infrastructure monitoring through CloudWatch.
- Centralized application log collection.
- Alarm-based incident detection.
- SNS email notifications.
- EventBridge event routing.
- Lambda-based remediation.
- Systems Manager remote command execution.
- Automated Nginx recovery.

## Security Notice

This public evidence summary intentionally excludes AWS account IDs, resource ARNs, instance IDs, public IP addresses, email addresses and other private operational identifiers.

Original AWS execution evidence is retained separately in the local project workspace.