# Security

Do not commit Zoho credentials or local OAuth artifacts.

Never publish:

- `ZOHO_CLIENT_ID`
- `ZOHO_CLIENT_SECRET`
- access tokens
- refresh tokens
- authorization codes
- local callback URLs containing `code=`
- customer exports or CRM records

Recommended local storage:

```text
~/.config/zoho-expert/zoho-tokens.json
```

If a token or authorization code is accidentally committed, revoke the connected app grant in Zoho Accounts, rotate the client secret if needed, and remove the secret from git history before publishing.
