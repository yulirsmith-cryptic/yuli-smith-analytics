"""Rebuild the working text of every comment on docket HHS-ONC-2026-0001.

Source text: public comments published by regulations.gov, as exported through the
regulations.gov API and stored in a public GitHub repo (see data/README.md).
Only the official fields (comment box, attachment text, organization, dates) are used.
The other project's own codes and labels are ignored.
"""
import hashlib, html, json, pathlib, re, urllib.request

COMMIT = "d395753995c0cf8db50807a15d97f335b2bf9a79"
URL = f"https://raw.githubusercontent.com/24rahul/HHS-RFI/{COMMIT}/output/all_comments_with_codes.json"
CACHE = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw" / "comments.json"


def download():
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL) as r:
            CACHE.write_bytes(r.read())
    return json.loads(CACHE.read_text())


def clean(s):
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"--- Page \d+ ---", " ", s)          # page markers from PDF extraction
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)      # words split across lines
    return re.sub(r"\s+", " ", s).strip()


def load(verbose=True):
    """Return a list of dicts, one per unique comment with readable text."""
    rows, seen = [], {}
    raw = download()
    dropped = {"duplicate": [], "no_text": []}
    for x in sorted(raw, key=lambda r: r["data"]["id"]):
        a, cid = x["data"]["attributes"], x["data"]["id"]
        parts = [clean(a.get("comment"))]
        parts += [clean(x[k]) for k in sorted(x) if k.startswith("fullText")]
        text = " ".join(p for p in parts if p)
        if re.fullmatch(r"(see attached( file\(s\))?\.?)?", text.strip(), re.I):
            dropped["no_text"].append(cid); continue
        key = hashlib.sha1(re.sub(r"\W+", "", text.lower()).encode()).hexdigest()
        if key in seen:
            dropped["duplicate"].append((cid, seen[key])); continue
        seen[key] = cid
        rows.append(dict(id=cid, organization=(a.get("organization") or "").strip(),
                         posted=a["postedDate"][:10], text=text, words=len(text.split())))
    if verbose:
        print(f"{len(raw)} submissions, {len(dropped['duplicate'])} exact duplicates, "
              f"{len(dropped['no_text'])} with no readable text, {len(rows)} analyzed")
        print("dropped:", dropped)
    return rows
