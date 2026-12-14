"""Reads the public contribution calendar for one GitHub user and writes gh.json for the portfolio's activity grid.
Runs once a day from .github/workflows/contributions.yml. Uses only the Python standard library."""
import json, re, sys, urllib.request, datetime as dt

USER = "maan-iitd2"
URL = f"https://github.com/users/{USER}/contributions"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-contributions-updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def parse(html):
    dates = {}
    for td in re.findall(r"<td\b[^>]*>", html):
        d = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', td)
        i = re.search(r'\bid="([^"]+)"', td)
        if d and i:
            dates[i.group(1)] = d.group(1)
    counts = {}
    for target, text in re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"\s*(No|[\d,]+) contributions?", text)
        if target in dates and m:
            counts[dates[target]] = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
    return counts

def main():
    counts = parse(fetch(URL))
    if len(counts) < 300:
        sys.exit(f"Only read {len(counts)} days from the calendar, so gh.json was left as it was.")
    days_sorted = sorted(counts)
    start = dt.date.fromisoformat(days_sorted[0])
    end = dt.date.fromisoformat(days_sorted[-1])
    days = [counts.get(str(start + dt.timedelta(n)), 0) for n in range((end - start).days + 1)]
    updated = dt.date.today()
    out = {"start": str(start), "days": days, "updated": f"{updated.day} {updated.strftime('%b %Y')}"}
    with open("gh.json", "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"{sum(days)} contributions on {sum(1 for x in days if x)} days, {start} to {end}")

if __name__ == "__main__":
    main()
