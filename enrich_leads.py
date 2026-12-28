#!/usr/bin/env python3
"""Enrich a CSV of company websites into an Instantly / Smartlead / Clay-ready outreach CSV.

Powered by Apify Actor: beloved_treeline/website-contact-tech-ai-lead-enricher
Docs & live tester: https://leads.tavonilo.com/?src=gh_gmaps_py
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from pathlib import Path

import httpx

ACTOR_SLUG = "beloved_treeline~website-contact-tech-ai-lead-enricher"


def load_domains(csv_path: Path, column: str) -> list[str]:
    domains: list[str] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"Empty CSV: {csv_path}")
        col = column if column in reader.fieldnames else reader.fieldnames[0]
        for row in reader:
            val = (row.get(col) or "").strip()
            if val:
                domains.append(val)
    return list(dict.fromkeys(domains))


def run_enrichment(
    token: str,
    domains: list[str],
    *,
    icp: str,
    enable_ai: bool,
    enable_fallback: bool,
    only_contact_bill: bool,
    max_pages: int,
) -> list[dict]:
    payload = {
        "websites": domains,
        "maxPagesPerSite": max_pages,
        "verifyMx": True,
        "detectTechnologies": True,
        "enableAiEnrichment": enable_ai,
        "skipAiWhenNoContact": True,
        "idealCustomerProfile": icp,
        "enableResidentialFallback": enable_fallback,
        "onlyChargeWhenContactFound": only_contact_bill,
        "maxConcurrency": 8,
    }
    with httpx.Client(timeout=60.0) as client:
        r = client.post(
            f"https://api.apify.com/v2/acts/{ACTOR_SLUG}/runs",
            params={"token": token, "memory": 512},
            json=payload,
        )
        r.raise_for_status()
        run = r.json()["data"]
        run_id = run["id"]
        print(f"Started Apify run {run_id} for {len(domains)} domains...", flush=True)

        while True:
            time.sleep(5)
            status_resp = client.get(f"https://api.apify.com/v2/actor-runs/{run_id}", params={"token": token})
            status_resp.raise_for_status()
            data = status_resp.json()["data"]
            st = data["status"]
            if st in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
                print(f"Run finished with status={st}", flush=True)
                if st != "SUCCEEDED":
                    raise RuntimeError(f"Apify run ended with status={st}")
                ds_id = data["defaultDatasetId"]
                items_resp = client.get(
                    f"https://api.apify.com/v2/datasets/{ds_id}/items",
                    params={"token": token, "clean": "true"},
                )
                items_resp.raise_for_status()
                return items_resp.json()


def export_outreach_csv(items: list[dict], out_path: Path, *, min_icp: int, require_email: bool) -> int:
    cols = [
        "email",
        "company_name",
        "website",
        "email_category",
        "email_provider",
        "mx_valid",
        "phone",
        "linkedin_url",
        "contact_page",
        "key_person_name",
        "key_person_title",
        "tech_stack",
        "icp_fit_score",
        "pricing_model",
        "icebreaker",
    ]
    written = 0
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for it in items:
            if it.get("status") != "enriched":
                continue
            email = it.get("bestOutreachEmail") or ""
            if require_email and not email:
                continue
            score = it.get("icpFitScore")
            if min_icp > 0 and isinstance(score, (int, float)) and score < min_icp:
                continue
            writer.writerow(
                {
                    "email": email,
                    "company_name": it.get("companyName") or it.get("domain") or "",
                    "website": it.get("finalUrl") or it.get("domain") or "",
                    "email_category": it.get("bestEmailCategory") or "",
                    "email_provider": it.get("emailProvider") or "",
                    "mx_valid": it.get("mxValid"),
                    "phone": it.get("bestPhone") or "",
                    "linkedin_url": it.get("linkedinUrl") or "",
                    "contact_page": it.get("contactPage") or "",
                    "key_person_name": it.get("bestPersonName") or "",
                    "key_person_title": it.get("bestPersonTitle") or "",
                    "tech_stack": ", ".join(it.get("techStack") or []),
                    "icp_fit_score": score if score is not None else "",
                    "pricing_model": it.get("pricingModelSignal") or "",
                    "icebreaker": it.get("coldEmailOpener") or "",
                }
            )
            written += 1
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Enrich company websites into cold-email-ready CSV via Apify.")
    parser.add_argument("--input", required=True, type=Path, help="Input CSV containing a website/domain column")
    parser.add_argument("--column", default="website", help="Column name containing domains/URLs (default: website)")
    parser.add_argument("--output", default=Path("outreach_ready.csv"), type=Path, help="Output CSV path")
    parser.add_argument("--icp", default="B2B SaaS, agencies, or ecommerce brands scaling outbound growth", help="Ideal Customer Profile for AI scoring")
    parser.add_argument("--min-icp-score", type=int, default=0, help="Filter out leads below this ICP score (0-100)")
    parser.add_argument("--max-pages", type=int, default=5, help="Max pages crawled per domain (1-12)")
    parser.add_argument("--enable-ai", action="store_true", help="Enable AI ICP score + cold email openers (+$0.002/site)")
    parser.add_argument("--enable-fallback", action="store_true", help="Enable auto residential IP WAF bypass (+$0.0025/recovered site)")
    parser.add_argument("--only-contact-bill", action="store_true", help="Only bill domains where an email or phone is found")
    parser.add_argument("--include-no-email", action="store_true", help="Keep rows that have phones/socials even without an email")
    args = parser.parse_args()

    token = (os.environ.get("APIFY_TOKEN") or "").strip()
    if not token:
        print("Error: set APIFY_TOKEN environment variable first.", file=sys.stderr)
        sys.exit(1)

    domains = load_domains(args.input, args.column)
    if not domains:
        print("No valid domains found in input CSV.", file=sys.stderr)
        sys.exit(1)

    items = run_enrichment(
        token,
        domains,
        icp=args.icp,
        enable_ai=args.enable_ai,
        enable_fallback=args.enable_fallback,
        only_contact_bill=args.only_contact_bill,
        max_pages=args.max_pages,
    )
    count = export_outreach_csv(
        items,
        args.output,
        min_icp=args.min_icp_score,
        require_email=not args.include_no_email,
    )
    print(f"Exported {count} clean outreach leads to {args.output}")


if __name__ == "__main__":
    main()
