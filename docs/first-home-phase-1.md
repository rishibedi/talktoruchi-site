# Your First Home GTA: Phase 1

Static pages under `/first-home/`. No framework, CMS or backend. Source of the HTML is `scripts/build_first_home.py`
(`python3 scripts/build_first_home.py`); the generated files are committed.

Note: `docs/first-home-blueprint.md` was not in the repo when this was built. Copy comes from the build brief only.

## Go-live checklist
1. Set `webhookUrl` in `first-home/config.js` (the only place). Webhook must reply 2xx with JSON `{"ok": true}`, and allow CORS from talktoruchi.ca. Anything else shows an error and fires no analytics event.
2. Optional: set `gaMeasurementId` in the same file.
3. Replace every highlighted placeholder (brokerage name, Ruchi's registered name, dates, guide file, FAQ fee wording, privacy details). They live at the top of the generator.
4. After brokerage and tax sign-off, set `DRAFT = False` in the generator and rebuild (removes noindex and the draft banner).

## Form payload (JSON)
form_type (guide | consult | workshop), name, email, phone, city, budget, property_type, timeline, preapproval_status, project, message,
email_consent, sms_consent (separate, default false), consent_text_version, submitted_at, page, landing_page, referrer,
utm_source, utm_medium, utm_campaign, utm_term, utm_content (first touch in the browser session).
Do not send this to `/webhook/lead` (WF01): it starts the VIP drip. Use a separate workflow.

## projects.json: optional fields for the campaign
`permission_to_advertise` (boolean, must be `true`), `last_verified` (YYYY-MM-DD, within 7 days), `source`, `deposit` (existing field),
`occupancy`, `construction_status`, `price_rebate_treatment`. A project appears on `/first-home/projects` only with permission and a fresh
`last_verified`; sold-out and ended projects are hidden; empty fields are not shown. No existing project has these fields yet, so the page is empty until they are added.
The existing `/projects` page ignores the new fields and is unchanged.
