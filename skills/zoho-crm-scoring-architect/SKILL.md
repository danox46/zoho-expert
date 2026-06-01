---
name: zoho-crm-scoring-architect
description: "Design, validate, create, update, and verify Zoho CRM scoring rules with behavior-driven field and signal scoring. Use when the user asks for lead scoring, contact scoring, engagement scoring, intent scoring, score changes from forms/campaigns/visits/email/chat/activity, or scoring-rule automation in Zoho CRM."
---

# Zoho CRM Scoring Architect

Use this skill to build Zoho CRM scoring systems. Assume the target Zoho edition supports scoring rules unless API discovery proves otherwise. Focus on behavior and engagement signals first, then add fit/profile rules as supporting context.

Do not create, update, activate, or delete scoring rules without explicit owner approval for the exact scoring plan and payload.

## API Surface

Use Zoho CRM V8 scoring APIs:

- Create scoring rule:
  - `POST /crm/v8/settings/automation/scoring_rules`
- Read scoring rules:
  - `GET /crm/v8/settings/automation/scoring_rules`
  - `GET /crm/v8/settings/automation/scoring_rules/<rule_id>`
- Update scoring rule:
  - `PUT /crm/v8/settings/automation/scoring_rules/<rule_id>`
- Delete scoring rule:
  - `DELETE /crm/v8/settings/automation/scoring_rules/<rule_id>`

Use scopes:

- `ZohoCRM.settings.scoring_rules.READ`
- `ZohoCRM.settings.scoring_rules.CREATE`
- `ZohoCRM.settings.scoring_rules.UPDATE`
- `ZohoCRM.settings.scoring_rules.DELETE`
- or `ZohoCRM.settings.scoring_rules.ALL`

For signals, use Zoho signal metadata where available before building `signal_rules`. If signal metadata is unavailable, build a plan with unresolved signal references and pause.

## Discovery Workflow

1. Verify auth with `scripts/zoho_api.py token-status`.
2. Read target modules:
   - `GET /crm/v8/settings/modules`
   - Confirm `scoring_supported` for the target module.
3. Read fields and layouts:
   - `GET /crm/v8/settings/fields?module=<module_api_name>`
   - Use layouts if the user wants layout-specific scoring.
4. Read existing scoring rules:
   - `GET /crm/v8/settings/automation/scoring_rules?module=<module_api_name>`
5. Discover available behavior signals:
   - Prefer Zoho signal metadata APIs when available.
   - Look for signals from form fills, website visits, email opens/clicks/replies, campaign engagement, chat, calls, meetings, tasks, and other touchpoints connected to the CRM.
6. Check limits from the API response/docs: supported modules, active rule count, total rule count, criteria count, layout support, and score range.

## Scoring Design Principles

- Start with behavior:
  - form submitted
  - high-intent form submitted
  - pricing/contact/demo page visit
  - email reply
  - email click
  - meeting booked
  - inbound call
  - chat conversation started
  - campaign response
  - repeated visits in a short window
- Add negative behavior:
  - unsubscribed
  - bounced email
  - no activity for a long period
  - invalid phone/email
  - student/vendor/job-seeker if not target
- Add fit/profile rules second:
  - target country/region
  - target industry
  - target company size
  - role/title seniority
  - known budget/timeline/need fields
- Keep scores explainable. Prefer fewer, meaningful criteria over many tiny point adjustments.
- Use positive and negative scores in the `-100` to `100` range for each rule item.
- Avoid double-counting the same intent signal through both a field rule and a signal rule unless intentionally weighted.

## Plan Artifact

Create `scoring_plan.json` before any write:

```json
{
  "module": "Leads",
  "name": "Behavior-led lead score",
  "status": "draft",
  "strategy": "Prioritize actions that show buying intent; use profile fit as a modifier.",
  "score_bands": [
    { "label": "Hot", "min": 70, "routing": "Sales follow-up today" },
    { "label": "Warm", "min": 35, "routing": "Nurture and monitor" },
    { "label": "Cold", "min": 0, "routing": "Long-term nurture" }
  ],
  "field_rules": [
    {
      "name": "Submitted demo form",
      "score": 35,
      "criteria_summary": "Lead Source equals Demo Form",
      "api_criteria": {}
    }
  ],
  "signal_rules": [
    {
      "name": "Visited pricing page",
      "score": 20,
      "signal_summary": "Website visit signal for pricing page",
      "signal": { "namespace": "", "id": "" },
      "status": "unresolved"
    }
  ],
  "custom_fields": [
    {
      "field_label": "Engagement Score",
      "reference_field": { "api_name": "Score" }
    }
  ],
  "api_payload": {
    "scoring_rules": []
  }
}
```

Use `status: unresolved` for signal rules until Zoho signal namespace and ID are confirmed.

## Approval Contract

Before any `POST`, `PUT`, or `DELETE`, summarize:

```text
Ready to change Zoho scoring:
- Operation:
- Module:
- Rule name:
- Active after save:
- Layout scope:
- Field rules:
- Signal rules:
- Score bands:
- Custom score fields:
- Existing rule collision/limit risk:
- API endpoint:
- Live effect:

Please approve this exact scoring payload.
```

Only proceed after explicit approval.

## Creation And Update

- Use field rules for CRM-record values and signal rules for behavior/touchpoint events.
- Include either `field_rules`, `signal_rules`, or both. At least one is required.
- Use module and layout references from live metadata, not guessed IDs.
- Use field API names from live metadata.
- Do not create custom score fields automatically unless the user explicitly approves. Prefer mapping to existing score fields first.
- If Zoho rejects the payload due to edition limits or unavailable signals, report the limitation and revise the plan. Do not retry writes without a changed payload.

## Verification

After a successful write:

1. Fetch the scoring rule by ID or list rules for the module.
2. Confirm rule name, module, active status, field rules, signal rules, and custom score fields.
3. If safe and approved, create or update a clearly marked test lead/contact with behavior fields that should trigger the score.
4. Report the resulting score fields and any delay/async behavior Zoho documents or displays.

## Browser Fallback

Use the browser for:

- Visual inspection of scoring-rule UI when signal metadata is unavailable by API.
- Selecting or confirming layout-specific scope.
- Confirming resulting score display in a record.

Do not use browser fallback to bypass API errors that clearly state a feature is unavailable in the current edition.

