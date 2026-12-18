"""Manual Jooble India import. Requires a regional key and permission to store records."""
import argparse
from datetime import datetime, timezone
from getpass import getpass
import json
import re
import sys
from urllib.parse import urlsplit, quote

import requests
from bs4 import BeautifulSoup

from app.database import SessionLocal
from app.models import Company, Job, Skill
from app.ml.skills_extractor import extract_skills
from app.utils.salary import parse_inr_salary

SOURCE = "Jooble India"
DEFAULT_TERMS = ("software developer", "data analyst", "fresher", "internship", "QA engineer", "AI engineer")


def normalize_listing(record):
    if not isinstance(record, dict):
        return None
    title = str(record.get("title") or "").strip()
    company = str(record.get("company") or "").strip()
    location = str(record.get("location") or "").strip()
    url = str(record.get("link") or "").strip()
    try:
        parsed = urlsplit(url)
        valid_url = parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError:
        return None
    if not title or not company or not location or not valid_url or len(url) > 1000:
        return None
    description = BeautifulSoup(str(record.get("snippet") or ""), "html.parser").get_text(" ", strip=True)
    salary_text = str(record.get("salary") or "").strip()[:250]
    salary = parse_inr_salary(salary_text)
    if salary_text:
        description = (description + "\nSource salary text: " + salary_text).strip()
    return {
        "title": title[:255], "company": company[:255], "location": location[:255],
        "source_url": url, "description": description[:20000] or title[:255],
        "job_type": str(record.get("type") or "").strip()[:100] or None,
        "salary": salary,
    }


def fetch(key, city, term):
    endpoint = "https://in.jooble.org/api/" + quote(key, safe="")
    try:
        response = requests.post(endpoint, json={"keywords": term, "location": city, "page": "1"}, timeout=(10, 35), allow_redirects=False)
    except requests.RequestException:
        raise RuntimeError("Provider network request failed; check connection and try later.") from None
    if response.status_code != 200:
        raise RuntimeError(f"Provider returned HTTP {response.status_code}; check regional key, quota or provider response.")
    try:
        payload = response.json()
    except ValueError:
        raise RuntimeError("Provider response was not valid JSON.") from None
    if not isinstance(payload, dict) or not isinstance(payload.get("jobs"), list):
        raise RuntimeError("Unexpected provider response format.")
    return payload["jobs"]


def save_records(records):
    counts = {"received": len(records), "added": 0, "updated": 0, "skipped": 0, "salary_disclosed": 0}
    with SessionLocal() as db:
        try:
            for raw in records:
                item = normalize_listing(raw)
                if item is None:
                    counts["skipped"] += 1
                    continue
                job = db.query(Job).filter_by(source_url=item["source_url"]).first()
                if job is not None and job.source != SOURCE:
                    counts["skipped"] += 1
                    continue
                company = db.query(Company).filter_by(name=item["company"]).first()
                if company is None:
                    company = Company(name=item["company"])
                    db.add(company)
                    db.flush()
                if job is None:
                    job = Job(source_url=item["source_url"], source=SOURCE, title=item["title"],
                              description=item["description"], company_id=company.id)
                    db.add(job)
                    counts["added"] += 1
                else:
                    counts["updated"] += 1
                job.title = item["title"]
                job.description = item["description"]
                job.company_id = company.id
                job.location = item["location"]
                job.job_type = item["job_type"]
                job.is_active = True
                # Provider 'updated' is not a posting date. Remote status is not supplied.
                job.updated_at = datetime.now(timezone.utc)
                fields = item["salary"] or {"salary_min": None, "salary_max": None, "currency": None, "salary_period": None}
                for name, value in fields.items():
                    setattr(job, name, value)
                counts["salary_disclosed"] += int(item["salary"] is not None)
                skills = []
                for name in extract_skills(item["title"] + " " + item["description"])["skills"]:
                    skill = db.query(Skill).filter_by(name=name).first()
                    if skill is None:
                        skill = Skill(name=name, category="Detected")
                        db.add(skill)
                        db.flush()
                    skills.append(skill)
                job.skills = skills
                db.flush()
            db.commit()
        except Exception:
            db.rollback()
            raise
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", default="Bengaluru")
    parser.add_argument("--keywords", action="append")
    parser.add_argument("--confirm-storage", action="store_true",
                        help="Confirm your provider access permits storing and processing listings.")
    parser.add_argument("--preview", action="store_true", help="Fetch count only; do not write database records.")
    args = parser.parse_args()
    if not args.preview and not args.confirm_storage:
        parser.error("Import requires --confirm-storage after checking API terms; use --preview to test access.")
    if not sys.stdin.isatty():
        parser.error("Run interactively without -T so the key can be entered privately.")
    key = getpass("Jooble India API key (hidden): ").strip()
    if not key or len(key) > 256 or not re.fullmatch(r"[A-Za-z0-9_\-]+", key):
        parser.error("Invalid key format.")
    terms = args.keywords or list(DEFAULT_TERMS)
    if len(terms) > 10:
        parser.error("At most 10 queries per run.")
    totals = {"received": 0, "added": 0, "updated": 0, "skipped": 0, "salary_disclosed": 0}
    try:
        for term in terms:
            records = fetch(key, args.city, term)
            if args.preview:
                print(json.dumps({"query": term, "received": len(records), "preview": True}))
                continue
            result = save_records(records)
            for name, value in result.items():
                totals[name] += value
            print(json.dumps({"query": term, **result}), flush=True)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Import stopped ({type(exc).__name__}); completed query batches were retained.", file=sys.stderr)
        return 1
    finally:
        if not args.preview:
            print(json.dumps({"source": SOURCE, "city_query": args.city, **totals}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
