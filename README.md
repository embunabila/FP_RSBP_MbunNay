# Thesis Lab, Topic & Advisor Exploration

Final Project, Knowledge Representation and Knowledge-Based Systems (RSBP)
Department of Informatics, Institut Teknologi Sepuluh Nopember

| Name | Student ID |
|---|---|
| Embun Nabila Rasendriya A. Z. | 5025241009 |
| Almira Nayla Felisitha | 5025241014 |

## About

Informatics students start their final thesis from different situations: some already have a topic, some only have a field of interest, and some have already chosen a lab. Information about labs, lecturers, and research topics is spread across many pages.

This knowledge-based system recommends relevant **labs** and **prospective advisors**, explains **why** each one is recommended, and shows missing information as **unknown** instead of guessing it. It supports three scenarios:

- **A.** The student already has a topic
- **B.** The student only has a field of interest
- **C.** The student has already chosen a lab

The system only gives recommendations. Advisor assignment still follows the official department process.

## Knowledge Representation

- **Ontology (OWL 2)**, designed in Protégé: labs, lecturers, research fields, publications, thesis topics, advising process, and students.
- **Rules (First-Order Logic)**, implemented in Python, decide which labs and lecturers become candidates and how strong the match is.

Reasoning used:

| Reasoning | How |
|---|---|
| Field hierarchy | `subFieldOf` is transitive, so an interest in *Knowledge Graph* reaches a lab that focuses on *Knowledge Engineering* |
| Expertise from publications | `hasExperienceIn` is inferred by the property chain `authorOf o discusses` |
| Match level | **Strong**: direct match with recent or recorded evidence. **Medium**: match through a parent field or sub-field, or only older evidence. **Weak**: only the lab focus matches |
| Open World Assumption | Data that is not recorded is shown as unknown, not as "no" |

The person using the app is added to the ontology as a temporary `Student` individual (`hasInterest`, `proposes`), and recommendations are read from those relations.

## Data

8 labs, 24 lecturers (3 per lab), 67 research fields, 161 publications, and 14 example thesis topics, collected on 24 November 2026 from the ITS Informatics website, the department staff handbook, the Scholar ITS portal, and the ITS Repository.

## Files

| File | Description |
|---|---|
| `schema_v2.owl` | Ontology schema (classes and properties) |
| `RSBP_knowledge_base_data.xlsx` | Source data |
| `import_data.py` | Builds `ontology_full.owl` from the schema and the spreadsheet |
| `ontology_full.owl` | Full ontology (schema + individuals) |
| `queries.py` | Recommendation rules |
| `app.py` | Streamlit web app |

## How to Run

Requirements: Python 3.10+ and Java (for the HermiT reasoner).

```bash
pip install -r requirements.txt
python import_data.py
python -m streamlit run app.py
```