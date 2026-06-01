# Zoho OAuth Setup

Use this only when live Zoho API reads or writes are needed. Planning, mapping, and review workflows can run without OAuth.

## Redirect URI

Zoho requires the redirect URI to match exactly. Use a stable HTTPS forwarding URL for regular use:

```text
https://<your-callback-domain>/oauth/zoho/callback
```

The local callback helper listens on:

```text
http://127.0.0.1:8765/oauth/zoho/callback
```

You can forward the HTTPS callback domain to the local listener with a reserved tunnel, reverse proxy, or trusted equivalent. Temporary tunnel URLs work for testing but must be updated in Zoho whenever they change.

## Zoho API Console

Create a Server-based app in Zoho API Console.

Save these values locally, not in the repo:

```powershell
$env:ZOHO_CLIENT_ID = "<client-id>"
$env:ZOHO_CLIENT_SECRET = "<client-secret>"
$env:ZOHO_REDIRECT_URI = "https://<your-callback-domain>/oauth/zoho/callback"
```

Choose the accounts server for your datacenter:

```powershell
$env:ZOHO_ACCOUNTS_URL = "https://accounts.zoho.com"
```

Examples include `.com`, `.eu`, `.in`, `.com.au`, and other Zoho datacenters. The app, account, and API domain must match the target account.

## Authorize

Generate a consent URL:

```powershell
python scripts\zoho_oauth.py auth-url
```

Run the local callback listener:

```powershell
python scripts\zoho_oauth.py callback --port 8765
```

Open the consent URL, approve access, and let Zoho redirect through your callback URL. The helper exchanges the code and stores token data at:

```text
~/.config/zoho-expert/zoho-tokens.json
```

## Verify

Show redacted token metadata:

```powershell
python scripts\zoho_api.py token-status
```

Run a read-only CRM org probe:

```powershell
python scripts\zoho_api.py request GET /crm/v2/org
```

## Security

Never commit client secrets, authorization codes, access tokens, refresh tokens, or callback URLs containing `code=`.
