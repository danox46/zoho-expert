# Lead Follow-Up Example

Use this as a starting brief for `lead-follow-up-operator`.

```text
We have a website form that creates Zoho Leads.

Goal:
- Make sure every new lead receives the scheduling link quickly.
- Make sure the owner sees new leads the same day.
- Review leads daily and flag people who did not schedule.

Known setup:
- Module: Leads
- Source: Website form
- Immediate email: Zoho Webform acknowledgement
- Booking link: <owner-provided calendar link>
- Owner timezone: <timezone>

Constraints:
- Do not send manual follow-up automatically.
- Draft follow-ups for approval.
- Do not activate workflows or write CRM changes until approved.

Please inspect the current setup, propose the smallest reliable loop, and give me the approval summary before changes.
```
