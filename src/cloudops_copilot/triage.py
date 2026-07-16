"""Deterministic, explainable cloud-alert triage."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TriageResult:
    severity: str
    confidence: str
    summary: str
    matched_runbook: str
    recommended_actions: list[str]
    escalation: str


RUNBOOKS = {
    "high_latency": {
        "name": "High latency / saturation",
        "actions": [
            "Confirm the affected endpoint and compare p95 latency with the last healthy baseline.",
            "Check request volume, target health, CPU, memory, and downstream dependency latency.",
            "Review the most recent deployment and roll back only through the approved change process.",
        ],
        "escalation": "Escalate to the service owner and on-call platform engineer if latency persists for 15 minutes or customer impact expands.",
    },
    "error_rate": {
        "name": "Elevated application error rate",
        "actions": [
            "Validate the error-rate window and sample representative request IDs.",
            "Check application logs, dependency health, and the latest deployment diff.",
            "Apply documented mitigation or rollback through an approved change record.",
        ],
        "escalation": "Escalate to the service owner immediately when the error rate exceeds the customer-impact threshold.",
    },
    "resource_exhaustion": {
        "name": "Compute resource exhaustion",
        "actions": [
            "Confirm resource pressure across replicas and rule out a single unhealthy node.",
            "Inspect autoscaling events, queue depth, and recent workload changes.",
            "Use the approved scaling or traffic-shaping runbook; do not make unreviewed production changes.",
        ],
        "escalation": "Escalate to platform on-call if capacity cannot be restored within the service objective window.",
    },
}


def _alert_type(alert: dict[str, Any]) -> str:
    metric = str(alert.get("metric", "")).lower()
    if "latency" in metric or "duration" in metric:
        return "high_latency"
    if "error" in metric or "5xx" in metric:
        return "error_rate"
    return "resource_exhaustion"


def _severity(alert: dict[str, Any]) -> str:
    value = float(alert.get("observed_value", 0))
    threshold = max(float(alert.get("threshold", 1)), 1)
    ratio = value / threshold
    environment = str(alert.get("environment", "nonprod")).lower()
    if environment == "production" and ratio >= 2:
        return "SEV-1"
    if environment == "production" or ratio >= 1.5:
        return "SEV-2"
    return "SEV-3"


def triage_alert(alert: dict[str, Any]) -> TriageResult:
    """Return an explainable triage result for a validated structured alert."""
    required = {"service", "metric", "observed_value", "threshold", "environment"}
    missing = sorted(required.difference(alert))
    if missing:
        raise ValueError(f"Alert is missing required fields: {', '.join(missing)}")

    kind = _alert_type(alert)
    runbook = RUNBOOKS[kind]
    severity = _severity(alert)
    service = alert["service"]
    observed = alert["observed_value"]
    threshold = alert["threshold"]
    environment = alert["environment"]
    summary = (
        f"{service} reported {alert['metric']} of {observed} against a threshold of "
        f"{threshold} in {environment}. Matched {runbook['name']} runbook."
    )
    confidence = "high" if alert.get("source", "") in {"cloudwatch", "prometheus"} else "medium"
    return TriageResult(
        severity=severity,
        confidence=confidence,
        summary=summary,
        matched_runbook=runbook["name"],
        recommended_actions=runbook["actions"],
        escalation=runbook["escalation"],
    )


def render_incident_markdown(alert: dict[str, Any], result: TriageResult) -> str:
    actions = "\n".join(f"{index}. {action}" for index, action in enumerate(result.recommended_actions, 1))
    return f"""# {result.severity} incident brief: {alert['service']}

## Signal

{result.summary}

| Field | Value |
| --- | --- |
| Environment | {alert['environment']} |
| Metric | {alert['metric']} |
| Observed value | {alert['observed_value']} |
| Threshold | {alert['threshold']} |
| Source confidence | {result.confidence} |
| Matched runbook | {result.matched_runbook} |

## Recommended first actions

{actions}

## Escalation

{result.escalation}

> Generated from structured alert data. Review before taking production action.
"""

