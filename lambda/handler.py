import boto3
import json
import os

ssm = boto3.client("ssm")

def lambda_handler(event, context):
    detail = event.get("detail", {})
    alarm_name = detail.get("alarmName")
    alarm_state = detail.get("state", {}).get("value")

    expected_alarm = os.environ["TARGET_ALARM"]
    instance_id = os.environ["INSTANCE_ID"]

    print(json.dumps(event))

    if alarm_name != expected_alarm:
        print(f"Ignored unrelated alarm: {alarm_name}")
        return {"status": "ignored", "reason": "Unrelated alarm"}

    if alarm_state != "ALARM":
        print(f"Ignored alarm state: {alarm_state}")
        return {"status": "ignored", "reason": "Alarm is not in ALARM state"}

    response = ssm.send_command(
        InstanceIds=[instance_id],
        DocumentName="AWS-RunShellScript",
        Comment="Automated Nginx recovery - AWS Monitoring Project",
        Parameters={
            "commands": [
                "set -e",
                "systemctl restart nginx",
                "systemctl is-active nginx"
            ]
        },
        TimeoutSeconds=60
    )

    command_id = response["Command"]["CommandId"]

    print(f"SSM remediation command submitted: {command_id}")

    return {
        "status": "submitted",
        "instance_id": instance_id,
        "command_id": command_id
    }