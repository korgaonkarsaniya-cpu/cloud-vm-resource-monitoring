
import os
from datetime import datetime, timedelta, timezone

import boto3
from dotenv import load_dotenv
from botocore.exceptions import ClientError, BotoCoreError

# Load project environment variables
load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_PROFILE = os.getenv("AWS_PROFILE")

# Use AWS CLI credentials locally.
# On EC2, this can use an attached IAM role.
session = boto3.Session(
    profile_name=AWS_PROFILE if AWS_PROFILE else None,
    region_name=AWS_REGION
)

ec2_client = session.client("ec2")
cloudwatch_client = session.client("cloudwatch")


def get_ec2_instances():
    """Fetch EC2 instances from AWS."""

    instances = []

    try:
        paginator = ec2_client.get_paginator("describe_instances")

        for page in paginator.paginate():
            for reservation in page.get("Reservations", []):
                for instance in reservation.get("Instances", []):

                    name = "Unnamed"

                    for tag in instance.get("Tags", []):
                        if tag["Key"] == "Name":
                            name = tag["Value"]
                            break

                    instances.append({
                        "instance_id": instance["InstanceId"],
                        "name": name,
                        "state": instance["State"]["Name"],
                        "instance_type": instance["InstanceType"],
                        "public_ip": instance.get(
                            "PublicIpAddress", "Not available"
                        ),
                        "private_ip": instance.get(
                            "PrivateIpAddress", "Not available"
                        ),
                        "launch_time": instance.get("LaunchTime")
                    })

        return instances

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Unable to fetch EC2 instances: {error}"
        )


def get_metric_value(instance_id, metric_name, statistic):
    """Fetch the latest CloudWatch metric value."""

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(hours=3)

    try:
        response = cloudwatch_client.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName=metric_name,
            Dimensions=[
                {
                    "Name": "InstanceId",
                    "Value": instance_id
                }
            ],
            StartTime=start_time,
            EndTime=end_time,
            Period=300,
            Statistics=[statistic]
        )

        datapoints = response.get("Datapoints", [])

        if not datapoints:
            return None

        latest = max(
            datapoints,
            key=lambda item: item["Timestamp"]
        )

        return round(latest[statistic], 2)

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Unable to fetch {metric_name} for {instance_id}: {error}"
        )


def get_instance_metrics(instance_id, instance_state):
    """Fetch current CPU and network metrics."""

    if instance_state != "running":
        return {
            "cpu_utilization": None,
            "network_in": None,
            "network_out": None,
            "message": "Instance is stopped. Current metrics are unavailable."
        }

    cpu = get_metric_value(
        instance_id,
        "CPUUtilization",
        "Average"
    )

    network_in = get_metric_value(
        instance_id,
        "NetworkIn",
        "Sum"
    )

    network_out = get_metric_value(
        instance_id,
        "NetworkOut",
        "Sum"
    )

    message = None

    if cpu is None and network_in is None and network_out is None:
        message = "No recent CloudWatch metrics are available."

    return {
        "cpu_utilization": cpu,
        "network_in": network_in,
        "network_out": network_out,
        "message": message
    }


def get_metric_history(instance_id, metric_name, statistic, hours=6):
    """
    Fetch historical CloudWatch datapoints.

    This also retrieves historical data for stopped instances,
    if CloudWatch has datapoints from when they were running.
    """

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(hours=hours)

    try:
        response = cloudwatch_client.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName=metric_name,
            Dimensions=[
                {
                    "Name": "InstanceId",
                    "Value": instance_id
                }
            ],
            StartTime=start_time,
            EndTime=end_time,
            Period=300,
            Statistics=[statistic]
        )

        datapoints = response.get("Datapoints", [])

        # Sort data from oldest to newest
        datapoints.sort(
            key=lambda item: item["Timestamp"]
        )

        history = []

        for point in datapoints:
            history.append({
                "timestamp": point["Timestamp"].isoformat(),
                "value": round(point[statistic], 2)
            })

        return history

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Unable to fetch historical {metric_name} "
            f"for {instance_id}: {error}"
        )


def get_instance_metric_history(instance_id):
    """Fetch CPU, Network In and Network Out history."""

    return {
        "cpu": get_metric_history(
            instance_id,
            "CPUUtilization",
            "Average"
        ),
        "network_in": get_metric_history(
            instance_id,
            "NetworkIn",
            "Sum"
        ),
        "network_out": get_metric_history(
            instance_id,
            "NetworkOut",
            "Sum"
        )
    }


def get_all_instances_with_metrics():
    """Fetch EC2 instances, current metrics and historical metrics."""

    instances = get_ec2_instances()

    for instance in instances:

        instance_id = instance["instance_id"]
        state = instance["state"]

        instance["metrics"] = get_instance_metrics(
            instance_id,
            state
        )

        # Historical metrics are fetched even for stopped instances.
        instance["history"] = get_instance_metric_history(
            instance_id
        )

    return instances
