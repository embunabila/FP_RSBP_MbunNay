# Thesis Lab, Topic & Advisor Exploration (RSBP Final Project)

A knowledge-based system that recommends labs and prospective thesis advisors in the ITS Informatics Department, with the reason behind each recommendation.

## Files

| File | What it is |
|---|---|
| `schema_v2.owl` | Ontology schema (classes and properties only). Edited in Protégé |
| `RSBP_knowledge_base_data.xlsx` | Source data |
| `import_data.py` | Builds `ontology_full.owl` from the schema + spreadsheet |
| `ontology_full.owl` | Schema + all individuals. Generated, never edit by hand |
| `queries.py` | Recommendation logic (the rules) |
| `app.py` | Streamlit web app |

## How to run

Requirements: Python 3.10+, Java (for the HermiT reasoner).

```bash
pip install owlready2 streamlit openpyxl
python import_data.py              # re-run whenever the schema or spreadsheet changes
python -m streamlit run app.py
```

The sidebar shows the reasoner status:
- `HermiT reasoner ran successfully.`: everything is fine
- `Reasoner did not run (...)`: Java was not found; the app still works, but inferences come only from `queries.py`
- `Warning: the ontology is INCONSISTENT`: some data conflicts with the schema; open `ontology_full.owl` in Protégé and run the reasoner to see why

## Ontology

Namespace: `http://example.org/rsbp#`

| Property | Characteristic | Purpose |
|---|---|---|
| `subFieldOf` | Transitive | Field hierarchy (rule R1) |
| `writtenBy` / `authorOf` | Inverse of each other | Only one direction needs to be filled in |
| `hasExperienceIn` | Property chain `authorOf o discusses` | Lecturer expertise inferred from publications (rule R4). Never fill in by hand |

Naming notes:
- The display-name property is `hasName`, not `name`, because `.name` in owlready2 already holds the IRI local name.
- `sourceUrl` is `xsd:string`. In schema v1 it was `xsd:anyURI`, which made the ontology inconsistent because owlready2 stores Python strings as `xsd:string`.
- `evidenceSource` must be exactly one of `recorded`, `portal 2025-26`, `handbook 2021`.
- The seven classes are disjoint, so the reasoner catches import mistakes such as one individual being both a Lab and a Lecturer.

## Import script (`import_data.py`)

| Ontology element | Source |
|---|---|
| `ResearchField` + `subFieldOf` | sheet `ResearchField` |
| `Lab` | sheet `Lab` |
| `Lecturer` + `memberOf`, `hasExpertise` | sheet `Lecturer`, only rows with `use_in_ontology = yes` (24 lecturers) |
| `Lab.focusesOn` | sheet `Lab_focusesOn` |
| `AdvisingProcess` | sheet `AdvisingProcess` (`Process_General`, linked to every lab) |
| `Publication`, evidence `handbook 2021` | sheet `Lecturer_evidence`, rows of type *publication topic* (courses are skipped) |
| `Publication`, evidence `portal 2025-26` | sheet `ExampleTopic`, rows of type *lecturer publication* |
| `ThesisTopic` | sheet `ExampleTopic`, all other rows |
| `Student` | `DEMO_STUDENTS` in the script (fictional, one per scenario A, B, C) |

Unknown `field_id`s and publications without a selected lecturer are skipped and printed as warnings.

## Recommendation logic (`queries.py`)

`queries.py` is the contract between the app and the reasoning part. Function names, parameters, and the shape of the returned dicts must not change. Function bodies may be rewritten (e.g. with SPARQL).

| Function | Input | Output |
|---|---|---|
| `recommend(onto, fields)` | list of `ResearchField` individuals | `{"labs": [{lab, level, reasons}], "lecturers": [{lecturer, lab, level, reasons}]}` |
| `example_topics(onto, fields)` | list of fields | `ThesisTopic`s related to the fields or their sub-fields |
| `lab_profile(onto, lab)` | one `Lab` | `{fields, lecturers, topics, processes, unknown}` |

Match levels:

| Level | Condition |
|---|---|
| Strong | Field matches directly, with recent (`portal 2025-26`) or `recorded` evidence |
| Medium | Matches through a parent field or a sub-field, or evidence only from `handbook 2021` |
| Weak | Only the lab focus matches; no lecturer in that lab has evidence |

Rules applied:
- A lecturer is recommended only with evidence of expertise; lab membership alone is not enough (test T3).
- A lecturer from another lab is still recommended if they have evidence (test T4).
- Matching goes up the hierarchy (parent fields) and down (sub-fields), so every one of the 67 fields returns at least one lab or lecturer.
- The field hierarchy is also computed in Python, so results stay correct even if the reasoner cannot run.
- Missing data is shown as unknown, not as "no" (Open World Assumption, test T6). Every lab currently only has the general advising process, so lab-specific requirements are shown as unknown.
- Results are sorted by level, then by number of supporting reasons.

## App (`app.py`)

Three scenarios: A (has a topic), B (has an interest), C (has chosen a lab). Widgets use id strings, because Streamlit copies widget options and ontology objects cannot be copied (this caused a `RecursionError`).

## Known data issues

- In sheet `ExampleTopic`, the 71 lecturer publications reuse the lecturer's full field list for every title, so a publication can appear to discuss a field it does not. Lecturer-level recommendations are still correct; the publication shown as the reason may not match. Fix: map fields per title.
- Only 14 example topics (past theses, lab research, lab IP) are available, so many fields have no example topic.
- None of the 24 selected lecturers has officially recorded expertise (`hasExpertise`); only the PKT lab page lists it, for lecturers not in the selection.