
from datetime import datetime

from flask import Blueprint, render_template, request

from app.aws_service import get_all_instances_with_metrics

main = Blueprint("main", __name__)

CPU_ALERT_THRESHOLD = 80


def get_cpu_value(instance):
    """Get CPU utilization from either supported metric key."""

    metrics = instance.get("metrics") or {}

    cpu = metrics.get("cpu_utilization")

    if cpu is None:
        cpu = metrics.get("cpu")

    return cpu


def find_high_cpu_alerts(instances):
    """Find instances exceeding the CPU threshold."""

    alerts = []

    for instance in instances:
        cpu = get_cpu_value(instance)

        if cpu is not None and cpu > CPU_ALERT_THRESHOLD:
            alerts.append({
                "instance_name": instance.get("name", "Unknown"),
                "instance_id": instance.get("instance_id", "Unknown"),
                "cpu": cpu,
                "message": "High CPU utilization detected"
            })

    return alerts


def create_test_instances():
    """Create simulated CPU values for alert testing."""

    test_values = [
        ("Test Server 40%", 40),
        ("Test Server 75%", 75),
        ("Test Server 85%", 85),
        ("Test Server 95%", 95)
    ]

    test_instances = []

    for index, (name, cpu) in enumerate(test_values, start=1):
        test_instances.append({
            "name": name,
            "instance_id": f"test-instance-{index}",
            "metrics": {
                "cpu_utilization": cpu
            }
        })

    return test_instances


@main.route("/")
def dashboard():

    instances = []
    error = None
    alerts = []

    test_mode = request.args.get("test_alerts") == "1"

    try:
        # Fetch actual AWS EC2 and CloudWatch information.
        instances = get_all_instances_with_metrics()

        # Generate alerts from actual AWS metrics.
        alerts = find_high_cpu_alerts(instances)

        # Add simulated alerts only in test mode.
        if test_mode:
            test_instances = create_test_instances()
            test_alerts = find_high_cpu_alerts(test_instances)
            alerts.extend(test_alerts)

    except Exception as e:
        error = str(e)

    # Instance statistics.
    total_instances = len(instances)

    running_instances = sum(
        1 for instance in instances
        if instance.get("state") == "running"
    )

    stopped_instances = sum(
        1 for instance in instances
        if instance.get("state") == "stopped"
    )

    # Prepare CloudWatch chart data.
    chart_data = []

    for instance in instances:
        history = instance.get("history") or {}

        chart_data.append({
            "instance_id": instance.get("instance_id"),
            "name": instance.get("name"),
            "state": instance.get("state"),
            "cpu": history.get("cpu") or [],
            "network_in": history.get("network_in") or [],
            "network_out": history.get("network_out") or []
        })

    # Record when this dashboard response was generated.
    last_updated = datetime.now().astimezone().strftime(
        "%d %b %Y, %I:%M:%S %p"
    )

    return render_template(
        "dashboard.html",
        instances=instances,
        total_instances=total_instances,
        running_instances=running_instances,
        stopped_instances=stopped_instances,
        chart_data=chart_data,
        alerts=alerts,
        cpu_alert_threshold=CPU_ALERT_THRESHOLD,
        error=error,
        test_mode=test_mode,
        last_updated=last_updated
    )
