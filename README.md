# CV as an ontology

My CV, modelled as a schema.org `Person` (JSON-LD) with ESCO-aligned skills.

- `cv-romain.jsonld`: the single source of truth
- `build.py`: generates `index.html` from it (`python3 build.py cv-romain.jsonld index.html`)
- `index.html`: the published page, with the JSON-LD embedded for search engines and AI assistants

Live: https://romaain.github.io/CV/
