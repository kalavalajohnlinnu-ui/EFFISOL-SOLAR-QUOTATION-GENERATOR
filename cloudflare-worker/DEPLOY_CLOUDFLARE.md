# Cloudflare Worker + D1 Deployment & Zero Trust Runbook

## 1. Create & Initialize D1 Database
```bash
cd cloudflare-worker
npx wrangler d1 create effisol-db
# Paste the returned database_id into wrangler.toml
npx wrangler d1 execute effisol-db --remote --file=./schema.sql
```

## 2. Stage Static Assets into `./public`
Copy these production files into `cloudflare-worker/public/`:
- `index.html`, `style.css`, `script1.js`, `telemetry.js`, `security_ui.js`
- `admin.html`, `admin.css`, `admin.js`
- `template_pdf.js`, `template_offgrid_pdf.js`, `template_hybrid_pdf.js`, `pdf-lib.min.js`
- `effisol_logo_new.png`, `effisol_logo_tight_rgba.png`, `robots.txt`, `sitemap.xml`

## 3. Configure Cloudflare Zero Trust Access
1. **Staff Access Application (`quotes.yourco.com`):**
   - Identity Provider: Google Workspace / Microsoft 365 (with enforced 2FA/Passkeys, company emails only).
   - Policy: Allow Sales Staff Group + `Country == India`.
   - Session Duration: `12 hours`.
   - Copy the **Application Audience (AUD) Tag** into `wrangler.toml` (`CF_ACCESS_AUD`).
2. **Owner Admin Application (`quotes.yourco.com/admin.html` and `quotes.yourco.com/api/admin/*`):**
   - Policy: Allow Owner email(s) only + Hardware Key / Passkey + Managed Device posture (if available).
   - Session Duration: `2 hours`.
   - Copy its **AUD Tag** into `wrangler.toml` (`CF_ACCESS_ADMIN_AUD`).

## 4. Deploy Worker
```bash
npx wrangler deploy
```

## 5. DNS & Domain Hygiene (`quotes.yourco.com`)
- Add `TXT @ "v=spf1 -all"` (on `quotes` subdomain so apex mail isn't affected).
- Add `MX quotes 0 .` (null MX).
- Add `TXT _dmarc.quotes "v=DMARC1; p=reject; sp=reject;"`.
- Enable **DNSSEC** + **Certificate Transparency Alerts** + **Passkey/Hardware Key** on Cloudflare & Registrar accounts.
- Delete old Netlify site/deploys and any dangling CNAMEs.
