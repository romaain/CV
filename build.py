"""Generate index.html from cv-romain.jsonld (single source of truth).
Usage: python3 build.py cv-romain.jsonld index.html"""
import json, sys, html, collections
src, out = sys.argv[1], sys.argv[2]
cv = json.load(open(src, encoding="utf-8"))
e = html.escape

def ym(d):
    if not d: return "present"
    y, m = d.split("-")[:2]
    return f"{m}/{y}"

skills = collections.OrderedDict()
for s in cv["hasOccupation"]["skills"]:
    skills.setdefault(s["inDefinedTermSet"], []).append(s["name"])

jobs = [{"title": cv["worksFor"]["roleName"], "org": cv["worksFor"]["worksFor"]["name"],
         "place": cv["worksFor"]["worksFor"]["location"]["name"], "start": cv["worksFor"]["startDate"],
         "end": None, "desc": cv["worksFor"]["description"]}]
edu = []
for r in cv["alumniOf"]:
    o = r["alumniOf"]
    item = {"title": r["roleName"], "org": o["name"], "place": o["location"]["name"],
            "start": r["startDate"], "end": r.get("endDate"), "desc": r.get("description", "")}
    (edu if o["@type"] == "CollegeOrUniversity" else jobs).append(item)

def entries(items):
    return "\n".join(
        f'<article class="entry"><div class="when">{ym(i["start"])} – {ym(i["end"])}</div>'
        f'<div><h3>{e(i["title"])}</h3><p class="org">{e(i["org"])} · {e(i["place"])}</p>'
        f'<p>{e(i["desc"])}</p></div></article>' for i in items)

skill_html = "\n".join(
    f'<div class="skillgroup"><h3>{e(g)}</h3><ul class="chips">' +
    "".join(f"<li>{e(n)}</li>" for n in names) + "</ul></div>" for g, names in skills.items())
creds = "".join(f"<li>{e(c['name'])}</li>" for c in cv["hasCredential"] if c.get("credentialCategory") == "certification")
langs = " · ".join(f"{e(l['name'])} ({e(l['description'])})" for l in cv["knowsLanguage"])
links = " · ".join(f'<a href="{e(u)}">{e(u.split("//")[-1])}</a>' for u in cv.get("sameAs", []))
seeks = cv.get("seeks", {})
seeks_html = "" if seeks.get("name", "").startswith("FILL IN") else \
    f'<section><h2>Looking for</h2><p>{e(seeks.get("description", ""))}</p></section>'

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(cv["name"])} · {e(cv["jobTitle"])}</title>
<meta name="description" content="{e(cv["description"])}">
<script type="application/ld+json">
{json.dumps(cv, ensure_ascii=False, indent=2).replace("</", "<\\/")}
</script>
<style>
:root {{ --bg:#fbfbfa; --fg:#1d2329; --muted:#5f6b76; --accent:#2c3e50; --chip:#e8edf2; --line:#e3e6e9; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#14181c; --fg:#e6e9ec; --muted:#9aa6b1; --accent:#9fc1e0; --chip:#22303d; --line:#2a323a; }}
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:820px; margin:0 auto; padding:48px 16px 64px; }}
header h1 {{ margin:0; font-size:2.2rem; color:var(--accent); letter-spacing:-0.01em; }}
header .role {{ font-size:1.15rem; margin:4px 0 8px; }}
header .meta {{ color:var(--muted); font-size:.92rem; }}
a {{ color:var(--accent); }}
.lead {{ font-size:1.05rem; margin:28px 0 8px; }}
h2 {{ font-size:.8rem; text-transform:uppercase; letter-spacing:.12em; color:var(--muted);
      border-bottom:1px solid var(--line); padding-bottom:6px; margin:40px 0 16px; }}
h3 {{ font-size:1rem; margin:0 0 2px; }}
.skillgroup {{ margin-bottom:14px; }}
.skillgroup h3 {{ font-size:.9rem; font-weight:600; margin-bottom:6px; }}
.chips {{ list-style:none; padding:0; margin:0; display:flex; flex-wrap:wrap; gap:6px; }}
.chips li {{ background:var(--chip); color:var(--accent); border-radius:4px; padding:2px 8px; font-size:.85rem; }}
.entry {{ display:grid; grid-template-columns:130px 1fr; gap:16px; margin-bottom:22px; }}
.when {{ color:var(--muted); font-size:.85rem; padding-top:2px; font-variant-numeric:tabular-nums; }}
.org {{ color:var(--muted); font-size:.9rem; margin:0 0 6px; }}
.entry p {{ margin:0 0 4px; }}
ul.plain {{ padding-left:18px; margin:0; }}
footer {{ margin-top:48px; color:var(--muted); font-size:.82rem; }}
@media (max-width:600px) {{ .entry {{ grid-template-columns:1fr; gap:2px; }} header h1 {{ font-size:1.8rem; }} }}
</style>
</head>
<body>
<main>
<header>
  <h1>{e(cv["name"])}</h1>
  <div class="role">{e(cv["jobTitle"])}</div>
  <div class="meta">{e(cv["address"]["addressLocality"])}, Germany · {links}</div>
</header>
<p class="lead">{e(cv["description"])}</p>
{seeks_html}
<section><h2>Skills</h2>{skill_html}</section>
<section><h2>Experience</h2>{entries(jobs)}</section>
<section><h2>Education</h2>{entries(edu)}</section>
<section><h2>Certifications</h2><ul class="plain">{creds}</ul></section>
<section><h2>Languages</h2><p>{langs}</p></section>
<footer>This page is generated from a schema.org ontology of my CV, embedded as JSON-LD in the page source.</footer>
</main>
</body>
</html>
"""
open(out, "w", encoding="utf-8").write(page)
print("wrote", out)
