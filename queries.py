LEVEL_ORDER = {"Strong": 0, "Medium": 1, "Weak": 2}
RECENT = "portal 2025-26"


def label(ind):
    names = getattr(ind, "hasName", None) or []
    return names[0] if names else ind.name


def ancestors(field):
    seen, stack = [], list(field.subFieldOf)
    while stack:
        f = stack.pop()
        if f not in seen:
            seen.append(f)
            stack.extend(f.subFieldOf)
    return seen


def descendants(onto, field):
    return [f for f in onto.ResearchField.instances() if field in ancestors(f)]


def chain(field, parent):
    def walk(f, trail):
        if f == parent:
            return trail
        for p in f.subFieldOf:
            r = walk(p, trail + [p])
            if r:
                return r
        return None
    return walk(field, [field]) or [field, parent]


def path_text(field, parent):
    return " -> ".join(label(f) for f in chain(field, parent))


def _evidence(lecturer, field):
    out = []
    if field in lecturer.hasExpertise:
        out.append(("recorded", "officially recorded expertise"))
    for pub in lecturer.authorOf:
        if field in pub.discusses:
            src = pub.evidenceSource[0] if pub.evidenceSource else "unknown"
            title = pub.title[0] if pub.title else label(pub)
            out.append((src, f'publication "{title}" ({src})'))
    return out


def _better(current, new):
    if current is None:
        return new
    return min(current, new, key=LEVEL_ORDER.get)


def recommend(onto, fields):
    lecturers = {}
    for lec in onto.Lecturer.instances():
        best, reasons, path = None, [], None
        for f in fields:
            ev = _evidence(lec, f)
            if ev:
                strong = any(src in ("recorded", RECENT) for src, _ in ev)
                best = _better(best, "Strong" if strong else "Medium")
                reasons += [f"{label(f)}: {txt}" for _, txt in ev]
                path = path or [f]
                continue
            found = False
            for g in ancestors(f):
                ev = _evidence(lec, g)
                if ev:
                    best = _better(best, "Medium")
                    reasons.append(f"via parent field {path_text(f, g)}: {ev[0][1]}")
                    path = path or chain(f, g)
                    found = True
                    break
            if found:
                continue
            for g in descendants(onto, f):
                ev = _evidence(lec, g)
                if ev:
                    best = _better(best, "Medium")
                    reasons.append(f"via sub-field {path_text(g, f)}: {ev[0][1]}")
                    path = path or chain(g, f)[::-1]
                    break
        # lab membership alone is not evidence (test case T3)
        if best:
            lecturers[lec] = {"lecturer": lec, "lab": (lec.memberOf or [None])[0],
                              "level": best, "reasons": reasons, "path": path}

    labs = []
    for lab in onto.Lab.instances():
        best, reasons, path = None, [], None
        for f in fields:
            if f in lab.focusesOn:
                best = _better(best, "Strong")
                reasons.append(f"{label(lab)} focusesOn {label(f)} (direct)")
                path = path or [f]
                continue
            parents = [g for g in ancestors(f) if g in lab.focusesOn]
            subs = [g for g in descendants(onto, f) if g in lab.focusesOn]
            if parents:
                g = parents[0]
                best = _better(best, "Medium")
                reasons.append(f"{label(lab)} focusesOn {label(g)}; interest path {path_text(f, g)}")
                path = path or chain(f, g)
            elif subs:
                best = _better(best, "Medium")
                names = ", ".join(label(g) for g in subs[:3]) + (" ..." if len(subs) > 3 else "")
                reasons.append(f"{label(lab)} focusesOn sub-fields of {label(f)}: {names}")
                path = path or chain(subs[0], f)[::-1]
        if not best:
            continue
        members = [d for d in lecturers.values() if d["lab"] == lab]
        if not members:
            best = "Weak"
            reasons.append("no lecturer in this lab has evidence in this field yet")
        elif best == "Strong" and not any(m["level"] == "Strong" for m in members):
            best = "Medium"
            reasons.append("lecturer evidence is only from old data or a related field")
        else:
            reasons.append("supporting lecturers: " + ", ".join(label(m["lecturer"]) for m in members))
        labs.append({"lab": lab, "level": best, "reasons": reasons, "path": path})

    def by_level(d):
        return (LEVEL_ORDER[d["level"]], -len(d["reasons"]))

    return {"labs": sorted(labs, key=by_level),
            "lecturers": sorted(lecturers.values(), key=by_level)}


def example_topics(onto, fields):
    proposed = {t for s in onto.Student.instances() for t in s.proposes}
    out = []
    for t in onto.ThesisTopic.instances():
        if t in proposed:
            continue
        for f in t.relatedTo:
            if f in fields or any(a in fields for a in ancestors(f)):
                out.append(t)
                break
    return out


def lab_profile(onto, lab):
    fields = list(lab.focusesOn)
    unknown = []
    processes = list(lab.hasProcess)
    if not processes:
        unknown.append("Advising process for this lab: unknown")
    elif all(p.name == "Process_General" for p in processes):
        unknown.append("Lab-specific requirements, quotas, or extra steps: unknown (no data yet)")
    return {
        "fields": fields,
        "lecturers": [d for d in onto.Lecturer.instances() if lab in d.memberOf],
        "topics": example_topics(onto, fields),
        "processes": processes,
        "unknown": unknown,
    }