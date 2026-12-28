# Google Maps to Cold Email Pipeline (MX-Verified Emails + Tech Stack + AI Icebreakers)

Turn raw company domains from **Google Maps Scraper**, **Apollo**, or your CRM into **Instantly / Smartlead / HubSpot-ready cold email CSVs** for **~$1–$3 per 1,000 leads** — without paying $349–$800/mo for Clay enrichment waterfalls.

- **Try 3 domains free right now (no signup):** [https://leads.tavonilo.com/?src=gh_gmaps_top](https://leads.tavonilo.com/?src=gh_gmaps_top)
- **Run bulk on Apify Store ($5 free monthly credits):** [Website Contact, Email, Tech Stack & AI Lead Enricher](https://leads.tavonilo.com/go/apify?src=gh_gmaps_top)

---

## Why This Pipeline Beats Generic Contact Scrapers

Most website email scrapers dump every regex match they see — including `privacy@`, `abuse@`, `legal@`, `gov@`, `sentry@wixpress.com`, and third-party regulator mailboxes. Sending cold emails to those traps destroys your domain reputation in days.

This pipeline runs on **`beloved_treeline/website-contact-tech-ai-lead-enricher`**:
- **0% compliance/junk traps:** Automatically strips `privacy@`, `abuse@`, `security@`, `legal@`, `noreply@`, and third-party legal-page regulator emails.
- **Live DNS MX verification + mail provider tagging:** Know whether a prospect runs `Google Workspace`, `Microsoft 365`, `Zoho`, or `Proton` before sending.
- **Cloudflare email decoder:** Decodes `/cdn-cgi/l/email-protection` (`data-cfemail`) XOR hashes automatically.
- **110+ Tech Stack (HTML + DNS TXT):** Uncovers hidden backend SaaS (`HubSpot`, `Salesforce`, `Klaviyo`, `SendGrid`, `Postmark`, `Shopify`, `Meta Pixel`, `OneTrust`) at `$0` extra.
- **Optional AI ICP Score (0–100) + Peer Cold Email Opener (`+$0.002/site`):** Automatically skipped when no contact is found so you never pay for uncontactable openers.
- **Dead / unreachable domains are always `$0`.**

---

## Quickstart (Python CLI)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Apify API token
Get a free Apify account ($5/mo free credits included) via [this link](https://leads.tavonilo.com/go/apify?src=gh_gmaps_cli), then export your token:
```bash
export APIFY_TOKEN="apify_api_YOUR_TOKEN"
```

### 3. Enrich any CSV of domains -> Instantly / Smartlead CSV
```bash
python enrich_leads.py \
  --input sample_domains.csv \
  --output ready_for_instantly.csv \
  --icp "B2B SaaS or DTC ecommerce brands scaling outbound sales and paid acquisition" \
  --min-icp-score 60 \
  --enable-ai
```

Output columns (ready for 1-click import into **Instantly**, **Smartlead**, **Clay**, or **HubSpot**):
`email, first_name_or_company, company_name, website, email_category, email_provider, mx_valid, phone, linkedin_url, contact_page, key_person_name, key_person_title, tech_stack, icp_fit_score, pricing_model, icebreaker`

---

## One-Click n8n Automation Template

Import [`n8n_workflow_google_maps_to_instantly.json`](./n8n_workflow_google_maps_to_instantly.json) directly into **n8n**:
1. Reads raw company domains from a Google Sheet (or Webhook from Google Maps Scraper).
2. Calls the Apify Lead Enricher Actor synchronously via HTTP Request.
3. Filters strictly to **`mxValid == true`** + **`bestOutreachEmail != null`** + **`icpFitScore >= 65`**.
4. Writes clean outreach-ready rows (with personalized `coldEmailOpener`) into your Instantly / Google Sheets campaign tab.

---

## Cost Breakdown (1,000 Domains)

| Mode | Price / 1,000 Reachable Sites | Dead Domains |
|---|---:|---:|
| Contact + MX + Phones + Socials + 110+ Tech Stack | **$1.00** | **$0** |
| + Optional AI ICP Score + Cold Email Openers | **+$2.00** (`$3.00` total) | **$0** |
| + Optional Residential IP WAF Bypass (only on 403/WAF sites) | **+$0.0025 / recovered site** | **$0** |

Test 3 domains live before running a bulk job: **[https://leads.tavonilo.com/?src=gh_gmaps_bottom](https://leads.tavonilo.com/?src=gh_gmaps_bottom)**
