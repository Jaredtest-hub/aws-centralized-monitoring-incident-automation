# Incident Report — Automated Nginx Recovery

## 1. Incident Summary

A controlled application failure was introduced on the project's Amazon EC2 instance by stopping the Nginx service.

The monitoring and incident automation workflow successfully detected the failure, generated an alarm notification, and automatically restored the service through AWS Lambda and Systems Manager Run Command.

**Final outcome:** Successful automated recovery.

## 2. Incident Details

| Item | Result |
|---|---|
| Affected workload | Nginx web server |
| Infrastructure | Amazon EC2 — Amazon Linux 2023 |
| Detection service | Amazon CloudWatch |
| Alarm | Nginx-down alarm |
| Event routing | Amazon EventBridge |
| Automation | AWS Lambda |
| Recovery mechanism | AWS Systems Manager Run Command |
| Notification | Amazon SNS email |
| Final service status | Active |
| HTTP health check | 200 OK |
| Final alarm state | OK |

## 3. Failure Simulation

The Nginx service was deliberately stopped using Systems Manager Run Command.

The failure simulation command completed successfully and returned the Nginx service state as inactive.

This created a controlled application failure without requiring SSH access or manually modifying the EC2 instance.

## 4. Detection and Alerting

The CloudWatch Agent continued collecting Nginx process metrics.

The Nginx process-count metric dropped below the configured alarm threshold.

The CloudWatch alarm evaluated two consecutive periods and transitioned to ALARM.

Amazon SNS distributed the alarm notification through the confirmed email subscription.

## 5. Automated Remediation

Amazon EventBridge detected the Nginx alarm state transition and invoked the configured Lambda function.

The Lambda function validated the alarm name and state before submitting an AWS Systems Manager Run Command request.

The remediation command executed:

```bash
systemctl restart nginx
systemctl is-active nginx

## 6. Recovery Validation

The recovery was verified using Systems Manager Run Command.

Observed results:

| Validation | Result |
|---|---|
| Remediation command | Success |
| Nginx service state | active |
| HTTP response | 200 |
| CloudWatch alarm | OK |
| SNS recovery notification | Received |

The Nginx service returned to an active state and the web server responded successfully with HTTP status 200.

After healthy process metrics were collected, the CloudWatch alarm returned to OK.

A recovery notification was also received through Amazon SNS.

## 7. Incident Timeline

| Event | Recorded time |
|---|---|
| Nginx alarm transitioned to ALARM | 29 December 2026, 14:54 MYT |
| EventBridge invoked Lambda | 29 December 2026, approximately 14:54 MYT |
| SSM remediation command submitted | Following Lambda invocation |
| Nginx service recovered | Following successful SSM execution |
| CloudWatch alarm returned to OK | After healthy metrics were received |

## 8. Evidence

The following files preserve the AWS execution outputs:

- `../evidence/nginx-failure-test.json`
- `../evidence/nginx-alarm-history.json`
- `../evidence/lambda-execution-logs.txt`
- `../evidence/nginx-automated-recovery.json`
- `../evidence/ssm-command-history.json`
- `../evidence/cloudwatch-alarms.json`
- `../evidence/eventbridge-rule.json`
- `../evidence/eventbridge-targets.json`
- `../evidence/sns-subscription.json`

## 9. Conclusion

The controlled incident test successfully demonstrated an end-to-end AWS incident detection and automated recovery workflow.

The solution detected an application failure, generated notifications, invoked a serverless remediation function, restarted the affected service remotely, and verified successful recovery.

This validates the integration between Amazon CloudWatch, Amazon EventBridge, AWS Lambda, AWS Systems Manager, Amazon SNS and Amazon EC2.
