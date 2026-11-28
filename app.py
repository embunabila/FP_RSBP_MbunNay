import os

import streamlit as st
from owlready2 import get_ontology, sync_reasoner, OwlReadyInconsistentOntologyError

import queries as q

OWL_FILE = "ontology_full.owl"
LEVEL_TEXT = {
    "Strong": "Strong match",
    "Medium": "Medium match",
    "Weak": "Weak match",
}

st.set_page_config(page_title="Thesis Lab & Advisor Exploration", layout="wide")


@st.cache_resource
def load():
    onto = get_ontology("file://" + os.path.abspath(OWL_FILE)).load()
    note = "HermiT reasoner ran successfully."
    try:
        with onto:
            sync_reasoner(infer_property_values=True)
    except OwlReadyInconsistentOntologyError:
        note = "Warning: the ontology is INCONSISTENT. Check it in Protege."
    except Exception as e:
        note = f"Reasoner did not run ({type(e).__name__}); hierarchy is computed by the app instead."
    return onto, note


if not os.path.exists(OWL_FILE):
    st.error(f"`{OWL_FILE}` not found. Ask Nayla for an early version (1-2 labs is enough).")
    st.stop()

onto, reasoner_note = load()
# widgets get id strings: Streamlit cannot copy ontology objects
FIELDS = {f.name: f for f in sorted(onto.ResearchField.instances(), key=q.label)}
LABS = {l.name: l for l in sorted(onto.Lab.instances(), key=q.label)}


def field_label(fid):
    return q.label(FIELDS[fid])


def lab_label(lid):
    return q.label(LABS[lid])

st.sidebar.title("Thesis Exploration")
st.sidebar.caption(reasoner_note)
scenario = st.sidebar.radio(
    "Where are you now?",
    ["A - I already have a topic", "B - I only have an interest", "C - I already chose a lab"],
)
students = list(onto.Student.instances())
demo = None
if students and not scenario.startswith("C"):
    choice = st.sidebar.selectbox("Use a demo student?", ["(none)"] + [q.label(s) for s in students])
    demo = next((s for s in students if q.label(s) == choice), None)
st.sidebar.info("This system only gives recommendations. "
                "Advisor assignment still follows the official process.")

st.title("Thesis Lab, Topic & Advisor Exploration")
with st.expander("What do the match levels mean?"):
    st.markdown(
        "- **Strong**: the field matches directly, with recent (portal 2025-26) or recorded evidence\n"
        "- **Medium**: matches through a parent field or a sub-field, or evidence only from the 2021 handbook\n"
        "- **Weak**: only the lab focus matches; no evidence from its lecturers yet"
    )


def show_recommendation(chosen):
    res = q.recommend(onto, chosen)
    if not res["labs"] and not res["lecturers"]:
        st.warning("No candidate lab or lecturer was found for this field in the knowledge base.")
        return
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Relevant labs")
        for d in res["labs"]:
            with st.expander(f"[{LEVEL_TEXT[d['level']]}] {q.label(d['lab'])}"):
                for r in d["reasons"]:
                    st.markdown(f"- {r}")
    with col2:
        st.subheader("Candidate advisors")
        for d in res["lecturers"]:
            lab = q.label(d["lab"]) if d["lab"] else "lab unknown"
            with st.expander(f"[{LEVEL_TEXT[d['level']]}] {q.label(d['lecturer'])} ({lab})"):
                for r in d["reasons"]:
                    st.markdown(f"- {r}")
    topics = q.example_topics(onto, chosen)
    if topics:
        st.subheader("Related example topics")
        for t in topics[:15]:
            title = t.title[0] if t.title else q.label(t)
            year = t.year[0] if t.year else "year unknown"
            st.markdown(f"- {title} ({year})")


if scenario.startswith("A"):
    st.header("A - I already have a topic")
    proposed = demo.proposes[0] if demo and demo.proposes else None
    default_title = (proposed.title[0] if proposed.title else q.label(proposed)) if proposed else ""
    st.text_input("Your thesis title / topic", value=default_title)
    default = [f.name for f in proposed.relatedTo if f.name in FIELDS] if proposed else []
    chosen = st.multiselect("Which fields does this topic belong to?", list(FIELDS),
                            default=default, format_func=field_label)
    if st.button("Find labs and advisors", type="primary") and chosen:
        show_recommendation([FIELDS[c] for c in chosen])

elif scenario.startswith("B"):
    st.header("B - I only have an interest")
    default = [f.name for f in demo.hasInterest if f.name in FIELDS] if demo else []
    chosen = st.multiselect("Choose your fields of interest", list(FIELDS),
                            default=default, format_func=field_label)
    if st.button("Find labs and advisors", type="primary") and chosen:
        show_recommendation([FIELDS[c] for c in chosen])

else:
    st.header("C - I already chose a lab")
    lab = LABS[st.selectbox("Choose a lab", list(LABS), format_func=lab_label)]
    p = q.lab_profile(onto, lab)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Focus fields")
        st.markdown("\n".join(f"- {q.label(f)}" for f in p["fields"]) or "_unknown_")
        st.subheader("Lecturers")
        st.markdown("\n".join(f"- {q.label(d)}" for d in p["lecturers"]) or "_unknown_")
    with c2:
        st.subheader("Advising process")
        for pr in p["processes"]:
            st.markdown(pr.description[0] if pr.description else q.label(pr))
        for u in p["unknown"]:
            st.info(u)
    st.subheader("Example topics")
    for t in p["topics"][:15]:
        st.markdown(f"- {t.title[0] if t.title else q.label(t)}")