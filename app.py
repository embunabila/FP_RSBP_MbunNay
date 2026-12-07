import os
import uuid

import streamlit as st
from owlready2 import get_ontology, sync_reasoner, OwlReadyInconsistentOntologyError

import queries as q

OWL_FILE = "ontology_full.owl"
LEVEL_COLOR = {"Strong": "green", "Medium": "orange", "Weak": "gray"}

st.set_page_config(page_title="Thesis Lab & Advisor Exploration", layout="wide")


@st.cache_resource
def load():
    onto = get_ontology("file://" + os.path.abspath(OWL_FILE)).load()
    status = ("ok", "HermiT reasoner ran successfully.")
    try:
        with onto:
            sync_reasoner(infer_property_values=True)
    except OwlReadyInconsistentOntologyError:
        status = ("error", "The ontology is INCONSISTENT. Check it in Protege.")
    except Exception as e:
        status = ("warn", f"Reasoner did not run ({type(e).__name__}); hierarchy is computed by the app instead.")
    return onto, status


if not os.path.exists(OWL_FILE):
    st.error(f"`{OWL_FILE}` not found. Run `python import_data.py` first.")
    st.stop()

onto, reasoner_status = load()

# widgets get id strings: Streamlit cannot copy ontology objects
FIELDS = {f.name: f for f in sorted(onto.ResearchField.instances(), key=q.label)}
LABS = {l.name: l for l in sorted(onto.Lab.instances(), key=q.label)}


def field_label(fid):
    return q.label(FIELDS[fid])


def lab_title(lab):
    abbr = lab.abbreviation[0] if lab.abbreviation else ""
    return f"{abbr} - {q.label(lab)}" if abbr and abbr != q.label(lab) else q.label(lab)


def md(text):
    for ch in "*_$`":
        text = text.replace(ch, "\\" + ch)
    return text


def badge(level):
    if hasattr(st, "badge"):
        st.badge(level, color=LEVEL_COLOR[level])
    else:
        st.markdown(f":{LEVEL_COLOR[level]}[**{level}**]")


def card(title, subtitle, level, reasons, shown=3):
    with st.container(border=True):
        left, right = st.columns([5, 1])
        left.markdown(f"**{md(title)}**")
        if subtitle:
            left.caption(subtitle)
        with right:
            badge(level)
        for r in reasons[:shown]:
            st.markdown(f"- {md(r)}")
        if len(reasons) > shown:
            with st.expander(f"{len(reasons) - shown} more reasons"):
                for r in reasons[shown:]:
                    st.markdown(f"- {md(r)}")


def topics_table(topics):
    rows = [{"Title": t.title[0] if t.title else q.label(t),
             "Year": t.year[0] if t.year else "unknown",
             "Source": t.sourceType[0] if t.sourceType else "-"} for t in topics]
    st.dataframe(rows, hide_index=True)


def dot_label(text):
    return text.replace('"', "'")


def reasoning_dot(chosen, labs, lecturers):
    lines = ['digraph G {', 'rankdir=LR; bgcolor="transparent";',
             'node [fontname="Helvetica", fontsize=11, style="filled,rounded", shape=box, color="#9fb3c8"];',
             'edge [fontname="Helvetica", fontsize=9, color="#7a8899", fontcolor="#55606e"];',
             '"student" [label="You (Student)", shape=ellipse, fillcolor="#fff4d6"];']
    nodes, edges = set(), set()

    def field_node(f, bold=False):
        if f.name not in nodes:
            nodes.add(f.name)
            pen = ', penwidth=2, color="#1d4e89"' if bold else ""
            lines.append(f'"{f.name}" [label="{dot_label(q.label(f))}", shape=ellipse, fillcolor="#eef3fa"{pen}];')

    def edge(a, b, lab, extra=""):
        if (a, b, lab) not in edges:
            edges.add((a, b, lab))
            lines.append(f'"{a}" -> "{b}" [label="{lab}"{extra}];')

    for f in chosen:
        field_node(f, bold=True)
        edge("student", f.name, "hasInterest")

    def add_path(path):
        for f in path:
            field_node(f)
        for a, b in zip(path, path[1:]):
            if b in a.subFieldOf:
                edge(a.name, b.name, "subFieldOf")
            else:
                edge(b.name, a.name, "subFieldOf")

    shown_labs = set()
    for d in labs:
        if not d.get("path"):
            continue
        add_path(d["path"])
        lab = d["lab"]
        shown_labs.add(lab)
        lines.append(f'"{lab.name}" [label="{dot_label(lab_title(lab))}\\n{d["level"]}", fillcolor="#1d4e89", fontcolor="white"];')
        edge(lab.name, d["path"][-1].name, "focusesOn")
    for d in lecturers:
        if not d.get("path"):
            continue
        add_path(d["path"])
        lec = d["lecturer"]
        lines.append(f'"{lec.name}" [label="{dot_label(q.label(lec))}\\n{d["level"]}", fillcolor="#dce8f5"];')
        edge(lec.name, d["path"][-1].name, "hasExperienceIn")
        if d["lab"] in shown_labs:
            edge(lec.name, d["lab"].name, "memberOf", ', style=dashed')
    lines.append("}")
    return "\n".join(lines)


def show_recommendation(chosen):
    res = q.recommend(onto, chosen)
    topics = q.example_topics(onto, chosen)
    strong = sum(d["level"] == "Strong" for d in res["labs"] + res["lecturers"])

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Matching labs", len(res["labs"]))
    m2.metric("Candidate advisors", len(res["lecturers"]))
    m3.metric("Strong matches", strong)
    m4.metric("Example topics", len(topics))

    if not res["labs"] and not res["lecturers"]:
        st.warning("No candidate lab or lecturer was found for this field in the knowledge base.")
        return

    with st.expander("Reasoning map (top 3 labs and top 5 advisors)", expanded=True):
        st.graphviz_chart(reasoning_dot(chosen, res["labs"][:3], res["lecturers"][:5]))

    left, right = st.columns(2)
    with left:
        st.subheader("Relevant labs")
        for d in res["labs"]:
            card(lab_title(d["lab"]), None, d["level"], d["reasons"])
    with right:
        st.subheader("Candidate advisors")
        for d in res["lecturers"]:
            lab = lab_title(d["lab"]) if d["lab"] else "lab unknown"
            card(q.label(d["lecturer"]), lab, d["level"], d["reasons"])

    if topics:
        st.subheader("Related example topics")
        topics_table(topics)


def current_student():
    # the person using the app is the Student; kept in memory only, never saved
    if "student_id" not in st.session_state:
        st.session_state.student_id = "Student_" + uuid.uuid4().hex[:8]
    sid = st.session_state.student_id
    with onto:
        student = onto[sid] or onto.Student(sid)
        student.hasName = ["You"]
    return student


INPUT_NOTE = "Your input is added to the ontology as a Student individual for this session only (not saved)."


with st.sidebar:
    st.markdown("### Thesis Exploration")
    st.caption("RSBP Final Project, Informatics ITS")
    kind, text = reasoner_status
    {"ok": st.success, "warn": st.warning, "error": st.error}[kind](text)
    st.markdown("**Match levels**")
    for level, desc in [("Strong", "Direct match with recent or recorded evidence"),
                        ("Medium", "Match through a parent field or sub-field, or only older evidence"),
                        ("Weak", "Only the lab focus matches; no lecturer evidence yet")]:
        badge(level)
        st.caption(desc)
    st.info("This system only gives recommendations. Advisor assignment still follows the official process.")

st.markdown(
    """<div style="background:linear-gradient(90deg,#1d4e89,#3b7dc4);padding:24px 28px;border-radius:12px;color:white;margin-bottom:8px">
    <div style="font-size:1.9rem;font-weight:700">Thesis Lab, Topic &amp; Advisor Exploration</div>
    <div style="opacity:.9;margin-top:6px">Find a lab and a prospective advisor for your thesis at ITS Informatics,
    with the reason behind every recommendation.</div></div>""",
    unsafe_allow_html=True,
)

tab_a, tab_b, tab_c = st.tabs(["A - I already have a topic", "B - I only have an interest", "C - I already chose a lab"])

with tab_a:
    title = st.text_input("Your thesis title / topic", key="title_a")
    chosen = st.multiselect("Which fields does this topic belong to?", list(FIELDS),
                            format_func=field_label, key="fields_a")
    st.caption(INPUT_NOTE)
    if st.button("Find labs and advisors", type="primary", key="go_a") and chosen:
        student = current_student()
        with onto:
            tid = "Topic_" + student.name
            topic = onto[tid] or onto.ThesisTopic(tid)
            topic.title = [title.strip() or "Untitled topic"]
            topic.relatedTo = [FIELDS[c] for c in chosen]
            student.proposes = [topic]
        show_recommendation(list(student.proposes[0].relatedTo))

with tab_b:
    chosen = st.multiselect("Choose your fields of interest", list(FIELDS),
                            format_func=field_label, key="fields_b")
    st.caption(INPUT_NOTE)
    if st.button("Find labs and advisors", type="primary", key="go_b") and chosen:
        student = current_student()
        with onto:
            student.hasInterest = [FIELDS[c] for c in chosen]
        show_recommendation(list(student.hasInterest))

with tab_c:
    lab = LABS[st.selectbox("Choose a lab", list(LABS), format_func=lambda i: lab_title(LABS[i]), key="lab_c")]
    p = q.lab_profile(onto, lab)

    with st.container(border=True):
        st.markdown(f"#### {md(lab_title(lab))}")
        if lab.description:
            st.caption(lab.description[0])

    m1, m2, m3 = st.columns(3)
    m1.metric("Focus fields", len(p["fields"]))
    m2.metric("Lecturers", len(p["lecturers"]))
    m3.metric("Example topics", len(p["topics"]))

    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.markdown("**Focus fields**")
            st.markdown("\n".join(f"- {md(q.label(f))}" for f in p["fields"]) or "_unknown_")
        with st.container(border=True):
            st.markdown("**Lecturers**")
            st.markdown("\n".join(f"- {md(q.label(d))}" for d in p["lecturers"]) or "_unknown_")
    with right:
        with st.container(border=True):
            st.markdown("**Advising process**")
            for pr in p["processes"]:
                st.markdown(md(pr.description[0]) if pr.description else q.label(pr))
        for u in p["unknown"]:
            st.info(u)

    st.subheader("Example topics")
    if p["topics"]:
        topics_table(p["topics"])
    else:
        st.caption("No example topics recorded for this lab's fields yet.")