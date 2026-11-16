# n8n workflows

Exported n8n workflows, stored as JSON so they are version-controlled. n8n handles triggers,
schedules and app connections. All model-based decisions are delegated to the agent API.

## Workflows

| File | Trigger | Description |
| --- | --- | --- |
| `01-intake` | Schedule, every 4 h | Reads Gmail job alerts and Greenhouse / Lever boards, extracts JDs, POSTs to `/jobs` |
| `02-review-notify` | Webhook from agent API | Sends a Telegram message with fit score, top gaps and Approve / Skip buttons |
| `03-approval` | Telegram callback | Resumes the agent run, sends the email via Gmail, logs to Google Sheets, sets a follow-up date |
| `04-follow-up` | Schedule, daily | Sends reminders for applications past `follow_up_at` |
| `05-ai-agent-prototype` | Manual | v1 matcher built with n8n's AI Agent node, kept for comparison with the LangGraph version |

Every request to the agent API includes the `X-Webhook-Secret` header.

## Export and import

The n8n UI runs at http://localhost:5678. Workflows are exported to and imported from
`n8n/workflows/`:

```bash
# export
docker compose exec n8n n8n export:workflow --all --separate --output=/workflows/

# import
docker compose exec n8n n8n import:workflow --separate --input=/workflows/
```

Credentials are not included in exports and must be created in each environment.
