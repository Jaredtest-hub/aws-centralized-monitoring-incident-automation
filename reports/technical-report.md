# Technical Report — AWS Centralized Monitoring & Incident Automation

## 1. Introduction

This document describes the technical implementation of the AWS Centralized Monitoring and Incident Automation project.

The solution combines AWS infrastructure monitoring, centralized log collection, event-driven automation, and automated application recovery.

The project was deployed in the Asia Pacific (Sydney) AWS region (`ap-southeast-2`).

## 2. Infrastructure Configuration

### Amazon VPC

A dedicated VPC was created to isolate the monitoring project infrastructure.

| Component | Configuration |
|---|---|
| VPC | Dedicated project VPC |
| CIDR block | Dedicated private VPC CIDR |
| Subnet | Public subnet |
| Subnet CIDR | Dedicated public subnet CIDR |
| Availability Zone | ap-southeast-2a |
| Internet Gateway | Attached |
| Route table | Dedicated project route table |
| Default route | 0.0.0.0/0 through Internet Gateway |

### Network Security Group

The EC2 security group was configured with restrictive network access.

| Direction | Protocol | Port | Configuration |
|---|---|---|---|
| Inbound | All | All | No inbound rules |
| Outbound | TCP | 443 | Allowed to 0.0.0.0/0 |

No SSH access was configured. Remote administration was performed through AWS Systems Manager.

### Amazon EC2

| Component | Configuration |
|---|---|
| Operating system | Amazon Linux 2023 |
| Instance type | t3.micro |
| Root volume | 8 GiB gp3 |
| Volume encryption | Enabled |
| Metadata service | IMDSv2 required |
| Workload | Nginx web server |
| Remote management | AWS Systems Manager |

The instance hosted a lightweight Nginx application used to validate monitoring and automated recovery.

## 3. CloudWatch Agent Configuration

The Amazon CloudWatch Agent was installed and configured on the EC2 instance.

The agent collected system-level and application-level telemetry at 60-second intervals.

### Custom Metrics

| Metric | Description |
|---|---|
| mem_used_percent | Memory utilization |
| disk_used_percent | Root filesystem utilization |
| procstat_lookup_pid_count | Nginx process count |
| procstat_cpu_usage | Nginx process CPU utilization |
| procstat_memory_rss | Nginx process memory usage |

Custom metrics were published under:

`Jared/Monitoring`

### Log Collection

The CloudWatch Agent collected the following Nginx log files:

| Log file | CloudWatch Log Group |
|---|---|
| /var/log/nginx/access.log | /aws/ec2/jared-monitoring-2026/nginx-access |
| /var/log/nginx/error.log | /aws/ec2/jared-monitoring-2026/nginx-error |

Log retention was configured for seven days.

## 4. CloudWatch Alarm Configuration

Four CloudWatch alarms were created to monitor infrastructure and application health.

| Alarm | Metric | Threshold | Evaluation |
|---|---|---|---|
| High CPU | CPUUtilization | >= 80% | 2 periods |
| High memory | mem_used_percent | >= 80% | 2 periods |
| High disk | disk_used_percent | >= 80% | 2 periods |
| Nginx down | procstat_lookup_pid_count | < 1 | 2 periods |

The CPU, memory and disk alarms provide monitoring and email notifications.

The Nginx-down alarm additionally triggers the automated remediation workflow through EventBridge.

All four alarms publish ALARM and OK notifications to the project's SNS topic.

## 5. Amazon SNS Configuration

A dedicated SNS topic was created for project monitoring notifications.

| Setting | Configuration |
|---|---|
| Topic type | Standard |
| Subscription protocol | Email |
| Subscription status | Confirmed |
| Notifications | ALARM and OK |

The email subscription was confirmed successfully.

Both failure and recovery notifications were received during the controlled incident test.

## 6. EventBridge Configuration

An Amazon EventBridge rule was created to detect CloudWatch alarm state changes.

The rule filters events using:

- Source: `aws.cloudwatch`
- Detail type: `CloudWatch Alarm State Change`
- Alarm name: Nginx-down alarm
- State: `ALARM`

The configured Lambda function is invoked only when the specified Nginx alarm enters the ALARM state.

This prevents unrelated CloudWatch alarms and recovery events from triggering remediation.

## 7. AWS Lambda Configuration

A Python 3.12 Lambda function was deployed to handle automated Nginx recovery.

| Setting | Configuration |
|---|---|
| Runtime | Python 3.12 |
| Memory | 128 MB |
| Timeout | 60 seconds |
| Trigger | Amazon EventBridge |
| Target | Designated EC2 instance |
| Remediation method | Systems Manager Run Command |

### Remediation Logic

The Lambda function performs the following operations:

1. Receives the CloudWatch alarm state-change event.
2. Checks that the event relates to the designated Nginx alarm.
3. Confirms that the alarm state is ALARM.
4. Submits an SSM Run Command request.
5. Requests a restart of the Nginx service.
6. Logs the submitted command ID for tracking.

The remediation commands are:

```bash
systemctl restart nginx
systemctl is-active nginx

## 8. AWS Systems Manager Configuration

AWS Systems Manager was used for remote instance management and remediation.

The EC2 instance registered successfully as a managed node.

Systems Manager Run Command was used to:

- Install and configure the Nginx workload.
- Install and configure the CloudWatch Agent.
- Simulate an Nginx service failure.
- Restart Nginx automatically through Lambda.
- Validate the service state after recovery.

No SSH connection or inbound management port was required.

## 9. IAM and Access Control

Separate IAM roles were created for the EC2 instance and Lambda function.

### EC2 Instance Role

Attached managed policies:

- AmazonSSMManagedInstanceCore
- CloudWatchAgentServerPolicy

The role provides the permissions required for Systems Manager management and CloudWatch Agent telemetry delivery.

### Lambda Execution Role

Attached managed policy:

- AWSLambdaBasicExecutionRole

Additional inline policy:

- Project-specific permission for `ssm:SendCommand`.
- Restricted to the designated EC2 instance and approved Systems Manager command document.

### Security Principles

The implementation follows these principles:

- Separate execution roles for different AWS services.
- Least-privilege permissions for remediation.
- No long-term AWS credentials stored on EC2.
- No inbound SSH access.
- IMDSv2 enforcement.
- Encrypted EBS storage.
- Restricted EC2 outbound network access.

## 10. End-to-End Validation

A controlled Nginx failure simulation was performed to validate the complete monitoring and recovery workflow.

| Test | Expected result | Actual result |
|---|---|---|
| Stop Nginx | Service becomes inactive | Success |
| CloudWatch detection | Alarm enters ALARM | Success |
| EventBridge integration | Lambda invoked | Success |
| Lambda execution | SSM command submitted | Success |
| SSM remediation | Nginx restarted | Success |
| Service validation | Nginx active | Success |
| HTTP health check | HTTP 200 | Success |
| Alarm recovery | Alarm returns to OK | Success |
| SNS notification | Failure and recovery emails received | Success |

All controlled incident validation steps completed successfully.

## 11. Cost Considerations

The project was designed to minimize unnecessary AWS infrastructure costs.

Cost-conscious decisions included:

- One t3.micro EC2 instance.
- One 8 GiB gp3 root volume.
- Seven-day CloudWatch log retention.
- No NAT Gateway.
- No Application Load Balancer.
- No additional EC2 instances.
- Event-driven Lambda execution instead of a continuously running automation server.

The project still incurs charges for resources such as EC2, public IPv4, EBS, CloudWatch and other applicable AWS services.

All project resources are scheduled for cleanup after evidence preservation and repository publication.

## 12. Limitations and Future Improvements

Potential improvements include:

- Adding automated recovery for selected infrastructure alarms.
- Integrating incident notifications with Microsoft Teams or Slack.
- Implementing recovery escalation when automated remediation fails.
- Adding dashboards for centralized operational visibility.
- Introducing anomaly detection for workload metrics.
- Expanding monitoring to multiple EC2 instances.
- Implementing Terraform-based infrastructure deployment.

## 13. Conclusion

This project demonstrates the integration of AWS monitoring, centralized logging, event-driven automation and automated incident recovery.

It provides practical experience with Amazon EC2, Amazon VPC, Amazon CloudWatch, Amazon SNS, Amazon EventBridge, AWS Lambda, AWS Systems Manager and IAM.

The successful controlled failure test validates the end-to-end incident detection and remediation workflow.

The implementation demonstrates practical CloudOps capabilities, infrastructure monitoring, operational troubleshooting, security configuration and automated recovery.