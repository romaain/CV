"""Generate graph.html (interactive CV graph) from cv-romain.jsonld.
Usage: python3 build_graph.py cv-romain.jsonld graph.html"""
import json, sys, re, html
src, out = sys.argv[1], sys.argv[2]
cv = json.load(open(src, encoding="utf-8"))
nodes, links, seen = [], [], set()
def node(id, label, type, info=""):
    if id not in seen:
        seen.add(id); nodes.append({"id": id, "label": label, "type": type, "info": info})
    return id
def link(a, b, rel): links.append({"source": a, "target": b, "rel": rel})

me = node("me", cv["name"], "Person", cv["jobTitle"])

# skills
skill_ids = {}
for s in cv["hasOccupation"]["skills"]:
    g = s["inDefinedTermSet"]
    gid = node("grp:" + g, re.sub(r"\s*\(.*\)", "", g), "SkillGroup", g)
    sid = node("skill:" + s["name"].lower(), s["name"], "Skill")
    skill_ids[s["name"]] = sid
    if not any(l["source"] == gid and l["target"] == sid for l in links):
        link(gid, sid, "includes")
for gid in [n["id"] for n in nodes if n["type"] == "SkillGroup"]:
    link(me, gid, "skills")

# roles (current + past), with organisations merged by name
roles = [(cv["worksFor"], cv["worksFor"]["worksFor"], True)] + [(r, r["alumniOf"], False) for r in cv["alumniOf"]]
def short(name): return name.split(" (")[0].split(",")[0]
for r, org, current in roles:
    edu = org["@type"] == "CollegeOrUniversity"
    span = f'{r["startDate"][:4]}–{r.get("endDate", "now")[:4] if r.get("endDate") else "now"}'
    rid = node("role:" + r["roleName"] + r["startDate"], f'{r["roleName"]} ({span})',
               "Education" if edu else "Role", r.get("description", ""))
    oid = node("org:" + short(org["name"]), short(org["name"]), "Organization", org["location"]["name"])
    link(me, rid, "studied" if edu else ("worksAs" if current else "worked as"))
    link(rid, oid, "at")
    # derived edges: skills mentioned in the role description
    text = " " + r.get("description", "").lower() + " "
    for name, sid in skill_ids.items():
        key = name.lower().split(" (")[0]
        if len(key) > 2 and re.search(r"(?<![a-z])" + re.escape(key) + r"(?![a-z])", text):
            link(rid, sid, "used")

for c in cv["hasCredential"]:
    if c.get("credentialCategory") == "certification":
        link(me, node("cred:" + c["name"], c["name"], "Credential",
                      c.get("recognizedBy", {}).get("name", "")), "certified")
for l in cv["knowsLanguage"]:
    link(me, node("lang:" + l["name"], f'{l["name"]} ({l["description"]})', "Language"), "speaks")
s = cv.get("seeks")
if s and not s.get("name", "").startswith("FILL IN"):
    sid = node("seeks", s["name"], "Seeks", s.get("description", ""))
    link(me, sid, "seeks")
    for a in s.get("areaServed", []):
        link(sid, node("place:" + a["name"], a["name"], "Place"), "in")

data = json.dumps({"nodes": nodes, "links": links}, ensure_ascii=False).replace("</", "<\\/")
title = html.escape(cv["name"])
page = open(__file__.replace("build_graph.py", "graph_template.html"), encoding="utf-8").read()
open(out, "w", encoding="utf-8").write(page.replace("__DATA__", data).replace("__NAME__", title))
print(f"wrote {out}: {len(nodes)} nodes, {len(links)} links")
