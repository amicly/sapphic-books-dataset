#!/usr/bin/env python3
"""Check data/sapphic-books.csv and .json. Exit 1 on any error."""
import csv, json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(root / "data/sapphic-books.csv", newline="", encoding="utf-8")))
schema = json.load(open(root / "schema/book-schema.json", encoding="utf-8"))["items"]
errors, ids, books = [], set(), set()
if not rows:
    errors.append("no rows")
if rows != json.load(open(root / "data/sapphic-books.json", encoding="utf-8")):
    errors.append("CSV and JSON differ")
for r in rows:
    i = r.get("id", "?")
    if set(r) != set(schema["properties"]):
        errors.append(f"{i}: columns do not match the schema")
        continue
    errors += [f"{i}: missing {f}" for f in schema["required"] if not r[f].strip()]
    if not re.fullmatch(r"SBD-\d{4}", i) or i in ids:
        errors.append(f"{i}: bad or duplicate id")
    key = (r["title"].lower(), r["author"].lower())
    if key in books:
        errors.append(f"{i}: duplicate book")
    ids.add(i)
    books.add(key)
    if not r["lrr_review_url"].startswith("https://lesbianromancereads.com/"):
        errors.append(f"{i}: bad review URL")
    if r["publication_year"] and not re.fullmatch(r"(18|19|20)\d\d", r["publication_year"]):
        errors.append(f"{i}: bad year")
    if r["series_status"] not in ("series", "standalone", ""):
        errors.append(f"{i}: bad series_status")
    if r["heat_level_of_5"] and not re.fullmatch(r"[0-5](\.5)?", r["heat_level_of_5"]):
        errors.append(f"{i}: bad heat level")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", r["last_verified"]):
        errors.append(f"{i}: bad date")
print("\n".join(errors) or f"OK: {len(rows)} books passed")
sys.exit(1 if errors else 0)
