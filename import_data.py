import os
import sys

import openpyxl

SCHEMA_FILE = "schema_v2.owl"
DATA_FILE = "RSBP_knowledge_base_data.xlsx"
OUTPUT_FILE = "ontology_full.owl"

HANDBOOK = "handbook 2021"
PORTAL = "portal 2025-26"

# field with no lab, lecturer, or parent: used for test case T7 (no match)
EXTRA_FIELDS = [
    {"id": "QuantumComputing", "name": "Quantum Computing", "parents": []},
]


def split_ids(cell):
    if cell is None:
        return []
    out = [x.strip() for x in str(cell).split(",")]
    return [x for x in out if x and x.lower() not in ("unknown", "not found")]


def rows(wb, sheet):
    ws = wb[sheet]
    header = [c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if any(v is not None for v in r):
            yield dict(zip(header, r))


def read_data(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    kb = {"fields": [], "labs": [], "lecturers": [], "focuses": [],
          "process": None, "publications": [], "topics": [], "warnings": []}

    for r in rows(wb, "ResearchField"):
        kb["fields"].append({"id": r["field_id"], "name": r["name_en"],
                             "parents": split_ids(r["subFieldOf"])})
    kb["fields"] += EXTRA_FIELDS
    field_ids = {f["id"] for f in kb["fields"]}

    def check_fields(ids, where):
        ok = [f for f in ids if f in field_ids]
        for f in set(ids) - field_ids:
            kb["warnings"].append(f"unknown field_id '{f}' in {where}, skipped")
        return ok

    for r in rows(wb, "Lab"):
        kb["labs"].append({"id": r["lab_id"], "name": r["name"], "abbr": r["abbreviation"],
                           "focus_text": r["stated_focus"], "url": r["source_url"]})
    lab_ids = {l["id"] for l in kb["labs"]}

    for r in rows(wb, "Lecturer"):
        if str(r["use_in_ontology (suggested)"]).strip().lower() != "yes":
            continue
        kb["lecturers"].append({
            "id": r["lecturer_id"], "name": r["name"], "lab": r["memberOf"],
            "expertise": check_fields(split_ids(r["hasExpertise (recorded)"]), r["lecturer_id"]),
            "url": r["profile_url"]})
    lec_ids = {l["id"] for l in kb["lecturers"]}

    for r in rows(wb, "Lab_focusesOn"):
        if r["lab_id"] in lab_ids:
            for f in check_fields([r["focusesOn (field_id)"]], "Lab_focusesOn"):
                kb["focuses"].append((r["lab_id"], f))

    for r in rows(wb, "AdvisingProcess"):
        if r["id"] == "Process_General":
            kb["process"] = {"id": "Process_General", "description": r["description"]}

    n = 0
    for r in rows(wb, "Lecturer_evidence"):
        if r["lecturer_id"] not in lec_ids or r["evidence_type"] != "publication topic":
            continue
        n += 1
        kb["publications"].append({
            "id": f"Pub_H_{n:03d}", "title": r["evidence (from handbook)"], "year": None,
            "authors": [r["lecturer_id"]], "source": HANDBOOK, "url": r["source_url"],
            "fields": check_fields(split_ids(r["discusses (field_id) — team mapping"]), f"Lecturer_evidence row {n}")})

    for r in rows(wb, "ExampleTopic"):
        fields = check_fields(split_ids(r["relatedTo (field_id) — team mapping"]), r["topic_id"])
        year = int(r["year"]) if r["year"] and str(r["year"]).isdigit() else None
        if str(r["source_type"]).startswith("lecturer publication"):
            authors = [a for a in split_ids(r["relatedLecturer"]) if a in lec_ids]
            if not authors:
                kb["warnings"].append(f"{r['topic_id']}: no selected lecturer, skipped")
                continue
            kb["publications"].append({
                "id": f"Pub_{r['topic_id']}", "title": r["title"], "year": year,
                "authors": authors, "source": PORTAL, "url": r["source_url"], "fields": fields})
        else:
            kb["topics"].append({"id": r["topic_id"], "title": r["title"], "year": year,
                                 "type": r["source_type"], "url": r["source_url"], "fields": fields})
    return kb


def build(kb, schema_path, out_path):
    from owlready2 import get_ontology

    onto = get_ontology("file://" + os.path.abspath(schema_path)).load()
    F, L, D = {}, {}, {}

    with onto:
        for f in kb["fields"]:
            F[f["id"]] = onto.ResearchField(f["id"])
            F[f["id"]].hasName = [f["name"]]
        for f in kb["fields"]:
            F[f["id"]].subFieldOf = [F[p] for p in f["parents"] if p in F]

        proc = None
        if kb["process"]:
            proc = onto.AdvisingProcess(kb["process"]["id"])
            proc.description = [kb["process"]["description"]]

        for l in kb["labs"]:
            lab = L[l["id"]] = onto.Lab(l["id"])
            lab.hasName = [l["name"]]
            lab.abbreviation = [l["abbr"]]
            lab.description = [l["focus_text"]]
            lab.sourceUrl = [l["url"]]
            if proc:
                lab.hasProcess = [proc]
        for lab_id, field_id in kb["focuses"]:
            L[lab_id].focusesOn.append(F[field_id])

        for d in kb["lecturers"]:
            lec = D[d["id"]] = onto.Lecturer(d["id"])
            lec.hasName = [d["name"]]
            if d["lab"] in L:
                lec.memberOf = [L[d["lab"]]]
            lec.hasExpertise = [F[x] for x in d["expertise"]]
            if d["url"]:
                lec.sourceUrl = [d["url"]]

        for p in kb["publications"]:
            pub = onto.Publication(p["id"])
            pub.title = [p["title"]]
            pub.evidenceSource = [p["source"]]
            pub.discusses = [F[x] for x in p["fields"]]
            pub.writtenBy = [D[a] for a in p["authors"]]
            if p["year"]:
                pub.year = [p["year"]]
            if p["url"]:
                pub.sourceUrl = [p["url"]]

        for t in kb["topics"]:
            top = onto.ThesisTopic(t["id"])
            top.title = [t["title"]]
            top.sourceType = [t["type"]]
            top.relatedTo = [F[x] for x in t["fields"]]
            if t["year"]:
                top.year = [t["year"]]
            if t["url"]:
                top.sourceUrl = [t["url"]]

    onto.save(file=out_path, format="rdfxml")
    return onto


def summary(kb):
    pubs_h = sum(p["source"] == HANDBOOK for p in kb["publications"])
    pubs_p = sum(p["source"] == PORTAL for p in kb["publications"])
    print(f"ResearchField : {len(kb['fields'])}  (incl. {len(EXTRA_FIELDS)} test field for T7)")
    print(f"Lab           : {len(kb['labs'])}  (focusesOn links: {len(kb['focuses'])})")
    print(f"Lecturer      : {len(kb['lecturers'])}")
    print(f"Publication   : {pubs_h + pubs_p}  ({pubs_h} handbook 2021, {pubs_p} portal 2025-26)")
    print(f"ThesisTopic   : {len(kb['topics'])} examples")
    for w in kb["warnings"]:
        print("WARNING:", w)


if __name__ == "__main__":
    for f in (SCHEMA_FILE, DATA_FILE):
        if not os.path.exists(f):
            sys.exit(f"File not found: {f} (put it in the same folder as this script)")
    kb = read_data(DATA_FILE)
    summary(kb)
    build(kb, SCHEMA_FILE, OUTPUT_FILE)
    print(f"Saved {OUTPUT_FILE}")