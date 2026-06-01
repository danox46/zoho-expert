---
name: lead-follow-up-operator
description: "Design, configure, monitor, and verify simple CRM lead follow-up loops across Zoho CRM and Codex automations. Use when the user asks for lead follow-up, stale lead checks, scheduling-email follow-up, CRM tasks after webform leads, daily lead review, booked/not-booked tracking, or deciding what Zoho should own versus what Codex should monitor."
---

# Lead Follow-Up Operator

Use this skill to keep a lead-generation loop simple, observable, and cheap.

Default architecture:

```text
Website form
-> Zoho Lead
-> Zoho webform acknowledgement email
-> Zoho task/status for the owner
-> Codex scheduled review for stale or unbooked leads
-> owner-approved follow-up
```

## Operating Rules

- Prefer Zoho CRM for the official record, immediate webform acknowledgement, lead status, and simple owner tasks.
- Prefer Codex automations for periodic review, summaries, data quality checks, and drafting follow-up actions that need judgment.
- Do not use Zoho One as the default answer. Recommend Zoho One only when the user needs a bundle of Zoho apps such as Campaigns, Bookings, Desk, SalesIQ, Projects, Analytics, or broader cross-app automation.
- Do not send customer-facing follow-up automatically from a Codex cron in V1. Draft or stage it and ask for approval unless the user has explicitly approved an automated send policy.
- Use the Zoho CRM API first for workflow/task/status discovery and writes. Use browser automation for UI-only setup or verification. Use a guided owner handoff only for narrow owner-only exceptions such as inbox verification or CAPTCHA.
- Before creating, activating, updating, or deleting a Zoho workflow, reusable action, CRM field, or recurring Codex automation, summarize the exact change and get explicit approval.

## Minimal Lead Status Model

Prefer these status values when customization is available:

- `Nuevo`
- `Consulta enviada`
- `Consulta agendada`
- `No agendo`
- `En conversacion`
- `No calificado`
- `Convertido`

If status customization is blocked or too heavy, use tags instead:

- `A&CO - Consulta enviada`
- `A&CO - Pendiente agendar`
- `A&CO - Agendado`
- `A&CO - No agendo`

## Zoho-Owned Setup

Use `zoho-crm-workflow-operator` for workflow and reusable action changes.
Use `zoho-settings-admin` when a prerequisite setting blocks the workflow.

For a first consulting lead loop:

1. Keep the website form writing to Zoho Leads.
2. Use the native Zoho Webform `Acknowledge Visitor` email for the immediate calendar link.
3. Add or verify one owner task action when supported:
   - Subject: `Revisar nuevo lead: ${Lead Name}`
   - Due: same day or next business day
   - Owner: lead owner
   - Description: review submission context, check whether they booked, and decide whether manual follow-up is needed.
4. Optionally update Lead Status to `Consulta enviada` if the edition and field setup allow it.

Edition limits matter. If Zoho reports that customer workflow emails, scheduled actions, functions, or advanced automation are unavailable in the current edition, do not bypass the limitation with browser automation. Switch that responsibility to Codex scheduled review or recommend a paid CRM tier only when it is the smallest reliable option.

## Codex Scheduled Review

Use Codex automations for the lightweight review loop, not as the system of record.

Default cadence:

- Daily at 9:00 AM in the owner's timezone.
- Review leads created in the last 7 to 14 days.
- Flag leads with a scheduling email sent but no booked/agendado signal after 24 to 48 hours.
- Summarize new leads, stale leads, messy submissions, duplicates, and suggested next actions.
- Draft a short follow-up message when useful, but do not send it automatically in V1.

Automation prompt should include:

- Zoho org or CRM context.
- Required credential names, without secret values.
- Lead module and fields/tags/statuses to inspect.
- Output format: concise owner summary plus proposed actions.
- Safety rule: no customer emails or CRM writes without explicit approval unless an automation-specific policy was already approved.

If the automation environment lacks Zoho refresh credentials, create the automation only as a proposal or leave it paused until secrets are configured.

## Discovery Checklist

Before setup:

- Confirm the active Zoho org and module: `Leads`.
- Confirm webform name and redirect.
- Confirm sender verification.
- Confirm whether the immediate scheduling email is configured through webform acknowledgement.
- Read fields for `Leads` and `Tasks`.
- Read workflow configuration and existing workflow rules for `Leads`.
- Check whether the current OAuth token has `ZohoCRM.settings.ALL`, workflow-rule scopes, module scopes, and user/org scopes.
- Check whether the runtime has the client credentials needed to refresh tokens.

## Approval Summary

Before a live change, present:

```text
Ready to configure lead follow-up:
- Zoho-owned changes:
- Codex automation changes:
- Customer-facing emails:
- CRM writes:
- Schedule:
- Expected effect:
- Known edition/permission limits:

Please approve this exact setup.
```

## Verification

After setup:

1. Run a labeled canary lead only after approval.
2. Verify the public form redirects to the thank-you page.
3. Verify exactly one matching Zoho Lead exists.
4. Verify the acknowledgement email arrives from the expected sender.
5. Verify the booking link opens.
6. Verify the owner task/status/tag exists when configured.
7. If a Codex automation was created, run or simulate one review and confirm it produces the expected summary without sending customer messages.

## Reference Defaults

Use these defaults for a first implementation unless the owner changes them:

- Lead source: website consultation or contact form
- Immediate email: Zoho Webform acknowledgement
- Booking link: owner-provided scheduling URL
- Daily review time: `09:00` in the owner's timezone


