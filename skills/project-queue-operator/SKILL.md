---
name: project-queue-operator
description: "Inspect, prioritize, and update an active project delivery queue across Zoho Projects or another project system. Use when the user asks what projects need attention, wants a delivery queue, asks for overdue tasks, blockers, next actions, workload priorities, project triage, or operational follow-up."
---

# Project Queue Operator

Use this skill for day-to-day delivery operations. Prefer API reads for projects, milestones, task lists, tasks, owners, due dates, status, and blockers. Use browser verification only when API coverage is insufficient.

Do not change assignments, statuses, due dates, priorities, or project scope without explicit owner approval for the exact changes.

## Queue Workflow

1. Read active projects and open tasks.
2. Classify:
   - overdue
   - due soon
   - blocked
   - waiting on client
   - unassigned
   - at risk
   - healthy
3. Prioritize:
   - client-impacting blockers
   - deadlines
   - dependencies holding up other work
   - revenue/launch critical tasks
4. Propose a queue update plan.
5. Apply approved task/project updates and verify.

## Output

```text
Delivery queue:
- Urgent:
- Due soon:
- Blocked:
- Waiting on client:
- Unassigned:
- Healthy:
- Proposed updates:
- Approval needed:
```

