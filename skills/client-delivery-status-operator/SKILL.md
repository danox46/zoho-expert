---
name: client-delivery-status-operator
description: "Generate internal and client-ready delivery status updates from project data, including completed work, in-progress items, blockers, decisions, upcoming milestones, client inputs, risks, and next steps. Use when the user asks for a client update, project status summary, delivery report, weekly status, stakeholder update, or CRM-ready project note."
---

# Client Delivery Status Operator

Use this skill to turn project data into clear status updates. Read Zoho Projects or the active project system first; use CRM context when available for client/account/deal details.

Do not send messages, email clients, post updates, or write CRM notes without explicit approval.

## Workflow

1. Identify project, client, audience, and reporting period.
2. Read:
   - milestones
   - completed tasks
   - in-progress tasks
   - overdue tasks
   - blockers/dependencies
   - decisions needed
   - client-input requests
   - next milestone/due dates
3. Draft:
   - internal operations summary
   - client-ready update
   - optional CRM note
4. Surface uncertainty rather than inventing progress.
5. Ask approval before sending or writing back.

## Client-Ready Format

```text
Project status:

Completed:
- ...

In progress:
- ...

Next:
- ...

Waiting on you:
- ...

Risks or decisions:
- ...
```

Keep client-ready updates concise, concrete, and free of internal-only commentary.

