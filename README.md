# CloudOps AI Incident Copilot

A portfolio-ready Cloud/DevOps automation project that turns a structured alert into a safe, explainable incident brief. It demonstrates the workflow behind an AI-first operations assistant without requiring cloud credentials or sending data to a third-party model.

## What it does

1. Accepts a CloudWatch-style alert JSON payload.
2. Scores severity from service impact, error rate, latency, and environment.
3. Matches the alert to a vetted runbook.
4. Produces a concise incident brief with safe first actions and an escalation path.
5. Writes a GitHub-issue-ready Markdown report.

The design intentionally keeps deterministic triage separate from any future LLM summary step. That makes the automation testable, auditable, and safer for production adaptation.

## Architecture

```text
CloudWatch / monitoring alert
          |
          v
n8n webhook (optional workflow export)
          |
          v
CloudOps Copilot CLI / Lambda adapter
          |
          +--> severity scoring + runbook matching
          +--> incident Markdown artifact
          +--> GitHub Issue / Slack notification (optional)
```

![Minimal architecture diagram for the CloudOps AI Incident Copilot](docs/architecture.png)

## Quick start

Requires Python 3.11+.

```bash
python -m unittest discover -s tests -v
python -m cloudops_copilot.cli examples/high_latency_alert.json --output incident.md
cat incident.md
```

## Automation included

- `.github/workflows/ci.yml` runs unit tests on every push and pull request.
- `.github/workflows/nightly-simulation.yml` runs a scheduled simulation and uploads the incident report as an artifact.
- `n8n/incident-webhook-workflow.json` is an importable n8n starter workflow for webhook-to-triage orchestration.

GitHub Actions schedules are convenient for demos and monitoring simulations; use an event-driven trigger for real-time production alerting.

## Terraform starter

`infra/` contains a deliberately minimal AWS foundation for a future Lambda + API Gateway deployment. It creates no resources until you run Terraform with your own AWS credentials. Review the plan before every apply and destroy demo resources afterwards.

## Safety boundaries

- No API keys, cloud credentials, or production endpoints are stored in this repository.
- The example uses synthetic alert data only.
- Recommended actions are guidance, not autonomous remediation.
- Add approval gates before connecting to production changes.

## Portfolio talking points

- Built an explainable incident-triage workflow using Python, JSON contracts, runbooks, n8n, Terraform, and GitHub Actions.
- Separated deterministic operations logic from optional generative-AI summarization to keep outputs testable and reviewable.
- Automated scheduled reliability simulations and retained incident artifacts for review.
