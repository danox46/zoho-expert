---
name: zoho-crm-workflow-operator
description: "Design, validate, create, update, deactivate, and verify Zoho CRM workflow rules and automation actions through the Zoho CRM API. Use when the user asks to create a workflow, automate CRM behavior, add task/email/webhook/field-update actions, inspect workflow rules, change automation triggers, or manage Zoho CRM workflow rules."
---

# Zoho CRM Workflow Operator

Use this skill for Zoho CRM workflow-rule work. Prefer the Zoho CRM API for discovery, dry-run planning, creation, updates, activation/deactivation, and verification. Use the browser only when the API cannot expose a setup surface or when the owner needs to visually confirm a configuration.

Workflow changes can create tasks, update records, send notifications, call webhooks, or change live CRM behavior. Do not create, update, activate, deactivate, or delete a workflow rule without explicit owner approval for the exact payload.

## API Surface

Use Zoho CRM V8 workflow APIs:

- Read workflow configuration metadata:
  - `GET /crm/v8/workflow_configurations?module=<module_api_name>`
- List workflow rules:
  - `GET /crm/v8/settings/automation/workflow_rules`
  - Add `module=<module_api_name>` and `include_inner_details=conditions,conditions.instant_actions,conditions.criteria_details,conditions.scheduled_actions` when details are needed.
- Create workflow rule:
  - `POST /crm/v8/settings/automation/workflow_rules`
- Update workflow rule:
  - `PUT /crm/v8/settings/automation/workflow_rules`
  - or `PUT /crm/v8/settings/automation/workflow_rules/<rule_id>`

Required scopes are normally:

- `ZohoCRM.settings.workflow_rules.READ` for discovery
- `ZohoCRM.settings.workflow_rules.CREATE` for creation
- `ZohoCRM.settings.workflow_rules.UPDATE` for updates/activation/deactivation
- `ZohoCRM.settings.workflow_rules.ALL` for full workflow-rule operation

If a token has broad `ZohoCRM.settings.ALL`, test discovery first. If Zoho returns `OAUTH_SCOPE_MISMATCH`, reauthorize with the granular workflow-rule scopes.

## Reusable Action APIs

Reusable workflow actions are API-manageable in v8. Do not default to the browser for these.

Use `ZohoCRM.settings.automation_actions.READ`, `CREATE`, `UPDATE`, `DELETE`, or `ALL` for reusable actions. Broad `ZohoCRM.settings.ALL` may also work; verify with a harmless GET first.

Field updates:

- `GET /crm/v8/settings/automation/field_updates`
- `GET /crm/v8/settings/automation/field_updates/<field_update_id>`
- `POST /crm/v8/settings/automation/field_updates`
- `PUT /crm/v8/settings/automation/field_updates/<field_update_id>`
- `DELETE /crm/v8/settings/automation/field_updates/<field_update_id>`
- Create before the workflow rule, then associate by ID with action type `field_updates`.

Email notifications:

- `GET /crm/v8/settings/automation/email_notifications`
- `GET /crm/v8/settings/automation/email_notifications/<email_notification_id>`
- `POST /crm/v8/settings/automation/email_notifications`
- `PUT /crm/v8/settings/automation/email_notifications/<email_notification_id>`
- `DELETE /crm/v8/settings/automation/email_notifications/<email_notification_id>`
- Requires a module, email template ID, sender/from details, and recipients. Use the browser only if choosing or preparing templates/sender identities cannot be resolved through API metadata.

Automation tasks:

- `GET /crm/v8/settings/automation/tasks`
- `GET /crm/v8/settings/automation/tasks/<task_id>`
- `POST /crm/v8/settings/automation/tasks`
- `PUT /crm/v8/settings/automation/tasks/<task_id>`
- `DELETE /crm/v8/settings/automation/tasks/<task_id>`
- Requires mapping fields from the target Tasks module. Read `GET /crm/v8/settings/fields?module=Tasks` before building the task action.

Webhooks:

- `GET /crm/v8/settings/automation/webhooks`
- `GET /crm/v8/settings/automation/webhooks/<webhook_id>`
- `POST /crm/v8/settings/automation/webhooks`
- `PUT /crm/v8/settings/automation/webhooks/<webhook_id>`
- `DELETE /crm/v8/settings/automation/webhooks`
- Requires endpoint URL, HTTP method, authentication shape, and merge-field parameters/body. Treat webhook creation as sensitive data transmission and require approval immediately before save.

## Discovery Workflow

1. Verify auth with `scripts/zoho_api.py token-status`.
2. Read target module metadata:
   - `GET /crm/v8/settings/modules`
   - `GET /crm/v8/settings/fields?module=<module_api_name>`
3. Read workflow capability metadata:
   - `GET /crm/v8/workflow_configurations?module=<module_api_name>`
4. List existing rules for collision checks:
   - `GET /crm/v8/settings/automation/workflow_rules?module=<module_api_name>`
5. If associating reusable actions, discover or create them first using the appropriate Zoho automation action APIs. Field updates, email notifications, tasks, and webhooks are associative actions: the workflow rule references their IDs.
6. For each reusable action, first search existing actions by module/name where the API supports filters. Reuse a matching action when it is semantically identical; otherwise plan a new action.
7. If an action API returns `NO_PERMISSION` with a message such as `feature not available in this edition`, stop and report the edition limitation. Do not try browser fallback for the same action unless the owner explicitly wants to inspect upgrade/settings screens.

## Planning Rules

Create a `workflow_plan.json` before any write. Include:

```json
{
  "operation": "create",
  "module": "Leads",
  "name": "New lead follow-up",
  "description": "Create follow-up task for new web leads",
  "status": "inactive",
  "execute_when": {
    "type": "create",
    "details": {
      "trigger_module": { "api_name": "Leads" }
    }
  },
  "criteria_summary": "Lead Source equals Web Download",
  "actions_summary": ["Create task for owner due in 1 day"],
  "reusable_actions": [
    {
      "operation": "create",
      "type": "tasks",
      "name": "New lead follow-up task",
      "endpoint": "/crm/v8/settings/automation/tasks",
      "status": "planned"
    }
  ],
  "api_payload": {
    "workflow_rules": []
  }
}
```

Default new workflows to inactive/draft-like when Zoho supports it, unless the user explicitly asks to activate immediately.

## Approval Contract

Before any `POST` or `PUT`, summarize:

```text
Ready to change Zoho workflow:
- Operation:
- Module:
- Rule name:
- Active after save:
- Trigger:
- Criteria:
- Instant actions:
- Scheduled actions:
- Reusable actions to create/update/reuse:
- Existing rule collision:
- API endpoint:
- Irreversible/live effect:

Please approve this exact workflow payload.
```

Only proceed after explicit approval. Approval for a general CRM project is not approval for a workflow write.

## Creation And Update

- Use `POST /settings/automation/workflow_rules` to create one workflow rule at a time.
- Use `PUT /settings/automation/workflow_rules/<rule_id>` to update a known rule.
- Create or reuse required action IDs before creating the workflow rule.
- Keep reusable action payloads separate from the final workflow-rule payload in `workflow_plan.json`.
- Keep the full request and redacted response in the run notes.
- If Zoho rejects a payload, use the returned error and `workflow_configurations` to revise the plan. Do not keep retrying writes without explaining the changed payload.
- If Zoho rejects an action because the feature is not available in the current edition, mark the workflow plan as blocked and recommend an edition/settings change or a different supported action type.
- Do not delete or deactivate existing workflows unless the user explicitly asks and approves the identified rule.

## Verification

After a successful write:

1. Fetch the rule by listing workflows with the module and name filter.
2. Confirm ID, status, trigger, criteria, and actions.
3. If the workflow is active and safe to test, create or edit a clearly marked test record only after approval.
4. Report workflow ID, status, verification result, and any follow-up setup needed.

## Browser Fallback

Use the browser for:

- Visual inspection when permissions or edition limitations block API metadata.
- Choosing email templates, sender identities, or other UI-only dependencies when API metadata is insufficient.
- Creating reusable action resources only after the relevant action API fails or lacks the needed surface.
- Confirming Zoho UI state after an API write.

Do not use browser fallback to bypass API errors that clearly say the feature is unavailable in the current Zoho edition.

Still prefer API for reusable actions and the workflow rule itself when possible.

