from html import escape
from pathlib import Path
import pandas as pd
import streamlit as st
import reasoning

st.set_page_config(page_title="UniGuide AI", page_icon="🎓", layout="wide")

LOGICS = {
    "Classical Logic": ("🧠", reasoning.run_classical, "Uses facts and predefined logical rules to determine student eligibility and accessible specialties."),
    "Default Logic": ("🔀", reasoning.run_default, "Uses default assumptions and exceptions to reason when complete information is not available."),
    "Fuzzy Logic": ("🎚️", reasoning.run_fuzzy, "Evaluates the degree of compatibility between a student profile and each specialty using fuzzy sets and membership degrees."),
}
LEVELS = {"programming_level": "Programming", "data_analysis_level": "Data analysis",
          "domain_knowledge_level": "Domain knowledge", "problem_solving_level": "Problem solving"}
INTERESTS = {"interest_AI": "Artificial intelligence", "interest_software": "Software",
             "interest_cybersecurity": "Cybersecurity"}

st.markdown("""<style>
.stApp{background:#fff;color:#14264a}
.block-container{max-width:1100px;padding-top:3.5rem}
h1,h2,h3{color:#0b2a5b!important;letter-spacing:-.02em}
.nav{display:flex;flex-wrap:wrap;gap:24px;align-items:center;border-bottom:1px solid #dbe7f7;padding:12px 0}
.nav a{color:#14264a!important;text-decoration:none}
.nav .logo{font-weight:800;font-size:1.3rem;margin-right:auto}
.nav .cta,.hero .cta{background:#0b2a5b;color:#fff!important;padding:10px 20px;border-radius:8px;text-decoration:none}
.hero{display:flex;flex-wrap:wrap;gap:32px;align-items:center;padding:48px 32px;margin:20px 0;border-radius:20px;background:linear-gradient(120deg,#eaf3ff,#fff)}
.hero>div{flex:1 1 360px}.hero h1{font-size:2.8rem;line-height:1.15}.hero svg{flex:0 1 300px;max-width:100%}
.info{border:1px solid #dbe7f7;border-radius:12px;padding:12px 16px;margin-bottom:10px}
.info span{display:block;color:#5b6b88;font-size:.85rem}
.stButton button{background:#0b2a5b;color:#fff;border:0;border-radius:8px;width:100%}
.stButton button:hover{background:#2f6fd0;color:#fff}
h2{border-bottom:2px solid #dbe7f7;padding-bottom:8px;margin-top:32px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:12px 0}
.grid .info{margin:0}
.head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;background:#0b2a5b;color:#fff;border-radius:12px;padding:18px 24px;margin-top:12px}
.head b{font-size:1.35rem}
.badge{display:inline-block;border-radius:99px;padding:5px 14px;font-weight:700;font-size:.9rem;margin:2px 4px 2px 0}
.ok{background:#e3f6ea;color:#14663a}.no{background:#fdecec;color:#9b1c1c}.na{background:#eef2f8;color:#44546f}
.bar{margin:10px 0}.bar div{display:flex;justify-content:space-between;gap:12px;font-size:.95rem}
.bar i{display:block;height:9px;background:#e6eefb;border-radius:9px;overflow:hidden;margin-top:4px}
.bar u{display:block;height:100%;background:#2f6fd0}
.pick{background:#0b2a5b;border-radius:16px;padding:28px 20px;margin:14px 0;text-align:center}
.pick span{display:block;color:#cfe0fb}.pick b{display:block;font-size:2.6rem;line-height:1.2;color:#fff}
.wrap{overflow-x:auto}.cmp{width:100%;border-collapse:collapse}
.cmp th,.cmp td{border:1px solid #dbe7f7;padding:10px 14px;text-align:left;vertical-align:top}
.cmp thead th{background:#0b2a5b;color:#fff}.cmp tbody th{background:#eaf3ff}
</style>
<div class="nav"><span class="logo">🎓 UniGuide AI</span><a href="#home">Home</a><a href="#about">About</a>
<a href="#specialties">Specialties</a><a href="#how">How It Works</a><a class="cta" href="#profile">Start Orientation</a></div>
<div class="hero" id="home"><div><h1>Discover the University Path That Fits You.</h1>
<p>An intelligent university orientation system that analyzes student profiles and recommends the most suitable academic specialty using three knowledge representation and reasoning approaches.</p>
<a class="cta" href="#profile">Start Your Orientation</a></div>
<svg viewBox="0 0 300 220" role="img" aria-label="Graduation cap linked to three reasoning paths">
<path d="M150 100 60 180M150 100v80M150 100l90 80" stroke="#8db8ee" stroke-width="3"/>
<g fill="#2f6fd0"><circle cx="60" cy="180" r="18"/><circle cx="150" cy="180" r="18"/><circle cx="240" cy="180" r="18"/></g>
<path d="M150 25 250 70 150 115 50 70Z" fill="#0b2a5b"/><path d="M250 70v55" stroke="#0b2a5b" stroke-width="5"/></svg></div>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    path = Path(__file__).with_name("dataset_orientation_RCR.csv")
    return pd.read_csv(path, encoding="utf-8-sig", dtype={"profile_id": str},
                       na_values=["valeur manquante"])

def show(value, suffix=""):
    return "Not available" if pd.isna(value) else f"{value:g}{suffix}" if isinstance(value, float) else f"{value}{suffix}"

def info(label, value):
    return f'<div class="info"><span>{escape(label)}</span><b>{escape(str(value))}</b></div>'

def card(label, value):
    st.markdown(info(label, value), unsafe_allow_html=True)

def html(content):
    st.markdown(content, unsafe_allow_html=True)

def bar(label, percent, text):
    width = 0 if pd.isna(percent) else min(max(float(percent), 0), 100)
    return f'<div class="bar"><div><span>{escape(label)}</span><b>{escape(text)}</b></div><i><u style="width:{width}%"></u></i></div>'

# The fuzzy module writes its reasons in French
FRENCH = {"interet + notes suffisantes": "Declared interest, with sufficient grades",
          "orientation selon les notes": "oriented by grades", "aucun interet": "No declared interest",
          "score faible en": "Low score in", "Sans decision": "No decision", "valeur manquante": "missing value",
          "condition CGPA ou backlog non satisfaite": "the CGPA or backlog condition is not satisfied",
          "Non eligible": "Not eligible"}

WORDS = {"Faible": "Low", "Moyen": "Medium", "Eleve": "High"}
VARIABLES = {"academic_score_100": "Academic score", "programming_level": "Programming",
             "data_analysis_level": "Data analysis", "problem_solving_level": "Problem solving",
             "domain_knowledge_level": "Domain knowledge"}

def table(headers, lines):
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in line) + "</tr>" for line in lines)
    html(f'<div class="wrap"><table class="cmp"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')

def fuzzy_details(result):
    st.markdown("### How the result was computed")
    st.write("Each grade is turned into membership degrees (fuzzification). A rule's strength is the minimum of "
             "its conditions (AND). The outputs are combined by maximum (Mamdani), and the centroid gives the score.")
    for item in result["details"]:
        with st.expander(f"{item['name']}: score {item['score']:.2f} / 100", expanded=True):
            st.markdown("**1. Fuzzification**")
            table(["Variable", "Value", "Membership degrees"],
                  [(VARIABLES[v], f"{x:g}", ", ".join(f"{WORDS[k]} {d:.2f}" for k, d in degrees.items() if d > 0))
                   for v, x, degrees in item["inputs"]])
            st.caption(f"Declared interest: {'Yes' if item['interest'] else 'No'}")
            st.markdown(f"**2. Applied rules ({len(item['rules'])})**")
            lines = []
            for number, strength, conditions, conclusion in item["rules"]:
                parts = [f"{VARIABLES[v]} is " + " or ".join(WORDS[l] for l in (lab if isinstance(lab, tuple) else (lab,)))
                         for v, lab in conditions.items()]
                lines.append((f"R{number}", f"{strength:.2f}", "IF " + " AND ".join(parts), WORDS[conclusion]))
            table(["Rule", "Strength", "Conditions", "Then compatibility is"], lines)
            st.markdown(f"**3. Defuzzified score: {item['score']:.2f} / 100**")
    st.markdown("### Final decision")
    st.write(f"Only eligible students receive a recommendation. Among the specialties the student is interested in, those scoring at least {result['threshold']} "
             "are kept and the highest one wins. If none qualifies, the highest score of all decides.")

@st.cache_data
def fuzzy_overview():
    import flou
    import consulter
    data = flou.lire_dataset(Path(__file__).with_name("dataset_orientation_RCR.csv"))
    picks = []
    for _, row in data.iterrows():
        scores = {} if flou.valeurs_manquantes(row) else {sp: flou.calculate_compatibility(row, sp) for sp in flou.SPECIALTIES}
        picks.append(consulter.decider(row, scores)[0])
    totals = pd.Series(picks).value_counts().reindex(list(flou.SPECIALTIES) + ["Non eligible", "Sans decision"], fill_value=0)
    missing = data[flou.VARIABLES_REQUISES].isna().sum()
    return totals.rename({"Sans decision": "No decision", "Non eligible": "Not eligible"}), missing[missing > 0]

@st.dialog("Fuzzy logic figures", width="large")
def fuzzy_figures():
    import flou
    import matplotlib.pyplot as plt
    st.markdown("### Membership functions")
    fig, axis = plt.subplots(figsize=(10, 3.5))
    for (name, points), color in zip(flou.FUZZY_SETS.items(), ["red", "orange", "green"]):
        axis.plot(flou.UNIVERSE, flou.trapezoidal_mf(flou.UNIVERSE, *points), label=WORDS[name], color=color, linewidth=2)
    axis.set_xlabel("Value (0 to 100)")
    axis.set_ylabel("Membership degree")
    axis.set_ylim(0, 1.15)
    axis.grid(alpha=0.3)
    axis.legend(loc="upper center", ncol=3)
    st.pyplot(fig)
    plt.close(fig)

    totals, missing = fuzzy_overview()
    st.markdown(f"### Results for all {totals.sum()} records")
    fig, axis = plt.subplots(figsize=(10, 3.5))
    axis.bar_label(axis.bar(totals.index, totals.values, color="#2f6fd0"))
    axis.set_ylabel("Number of students")
    axis.margins(y=0.15)
    st.pyplot(fig)
    plt.close(fig)
    if len(missing):
        st.caption("Records with a missing value, by variable: "
                   + ", ".join(f"{VARIABLES.get(v, v)}: {n}" for v, n in missing.items()))

def english(text):
    for french, translation in FRENCH.items():
        text = text.replace(french, translation)
    return text

df = load_data()

st.header("Find Your Student Profile", anchor="profile")
st.write("Enter your university registration number to retrieve your academic information and start the orientation process.")
with st.form("search"):
    matricule = st.text_input("Enter your Matricule", placeholder="Example: 101406").strip()
    if st.form_submit_button("Search Student"):
        st.session_state.update(matricule=matricule, results={})

student = None
matricule = st.session_state.get("matricule")
if matricule is not None:
    matches = df[df.profile_id == matricule].drop_duplicates()
    if matches.empty:
        st.error(f"No student found with matricule “{matricule}”. Check the number and search again.")
    else:
        index = 0
        if len(matches) > 1:
            st.warning("This matricule appears in several different records. Choose the one to analyze.")
            index = st.selectbox("Record", range(len(matches)), format_func=lambda i: f"Record {i + 1}: {show(matches.iloc[i].current_field)}, CGPA {show(matches.iloc[i].cgpa)}")
        row = matches.iloc[index]
        student = {k: (None if pd.isna(v) else v) for k, v in row.to_dict().items()}

if student:
    status, style = {1: ("Eligible", "ok"), 0: ("Not eligible", "no")}.get(row.access_eligible, ("Not available", "na"))
    html(f'<div class="head"><b>Student {escape(matricule)}</b><span class="badge {style}">Dataset access: {status}</span></div>')
    fields = [("Current field", show(row.current_field)), ("CGPA", show(row.cgpa, " / 10")),
              ("Academic score", show(row.academic_score_100, " / 100")), ("Attendance", show(row.attendance_score, " / 100")),
              ("Backlogs", show(row.backlog_count)), ("Career interest", show(row.career_interest)),
              ("Industry interest", show(row.industry_interest))]
    html('<div class="grid">' + "".join(info(label, value) for label, value in fields) + "</div>")
    st.caption(show(row.eligibility_rule_note))
    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("**Skills**")
        html("".join(bar(label, row[key], show(row[key], " / 100")) for key, label in LEVELS.items()))
    with right.container(border=True):
        st.markdown("**Interests**")
        for key, label in INTERESTS.items():
            answer, style = {1: ("Yes", "ok"), 0: ("No", "na")}.get(row[key], ("Not available", "na"))
            html(f'<div class="info">{label} <span class="badge {style}" style="display:inline-block">{answer}</span></div>')

st.header("Three reasoning approaches", anchor="specialties")
results = st.session_state.setdefault("results", {})
for col, (name, (icon, run, text)) in zip(st.columns(3), LOGICS.items()):
    with col.container(border=True):
        st.subheader(f"{icon} {name}")
        st.write(text)
        if st.button(f"Run {name}", disabled=student is None):
            try:
                results[(name, index)] = run(student)
            except reasoning.NotConnected as error:
                st.info(f"Not connected yet: link {error} in reasoning.py.")
            except Exception as error:
                st.error(f"{name} failed: {error}")
if student is None:
    st.caption("Search for a student to enable these buttons.")

done = {name: results[(name, index)] for name in LOGICS if student and (name, index) in results}
if done:
    st.header("Results")
    for tab, (name, result) in zip(st.tabs([f"{LOGICS[n][0]} {n}" for n in done]), done.items()):
        with tab:
            pick = result.get("recommended")
            html(f'<div class="pick"><span>Recommended specialty</span><b>{escape(pick or "No recommendation")}</b></div>')
            if "eligible" in result:
                html('<span class="badge ok">Eligible</span>' if result["eligible"] else '<span class="badge no">Not eligible</span>')
            if "accessible" in result:
                card("Accessible specialties", ", ".join(map(str, result["accessible"])))
            if result.get("scores"):
                st.markdown("**Compatibility scores**")
                ranked = sorted(result["scores"].items(), key=lambda item: item[1], reverse=True)
                html("".join(bar(sp, degree * 100, f"{degree:.0%}") for sp, degree in ranked))
            if "explanation" in result:
                card("Explanation", english(result["explanation"]))
            if "rules" in result:
                st.markdown(f"### Applied rules ({len(result['rules'])})")
                table(["#", "Rule"], enumerate(result["rules"], 1))
            if name == "Fuzzy Logic":
                if "details" in result:
                    fuzzy_details(result)
                else:
                    st.info("No rules were applied: this profile is incomplete.")
                if st.button("Show fuzzy figures", key="figures"):
                    fuzzy_figures()

st.header("Compare the Three Reasoning Approaches", anchor="compare")
def cell(name, key):
    if name not in done:
        return "Not executed yet"
    value = done[name].get(key)
    if value is None:
        return "Not provided"
    if key == "eligible":
        return "Eligible" if value else "Not eligible"
    if key == "scores":
        return ", ".join(f"{s}: {d:.0%}" for s, d in value.items())
    if key == "explanation":
        return english(value)
    return ", ".join(map(str, value)) if isinstance(value, (list, tuple, set)) else str(value)

rows = {"Eligibility": "eligible", "Recommended specialty": "recommended", "Accessible specialties": "accessible",
        "Justification": "explanation", "Compatibility scores": "scores"}
head = "".join(f"<th>{name}</th>" for name in LOGICS)
body = "".join(f"<tr><th>{label}</th>" + "".join(f"<td>{escape(cell(name, key))}</td>" for name in LOGICS) + "</tr>"
               for label, key in rows.items())
html(f'<div class="wrap"><table class="cmp"><thead><tr><th>Criterion</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')
picks = {name: r["recommended"] for name, r in done.items() if r.get("recommended")}
if len(picks) > 1:
    st.write("The executed approaches recommend the same specialty." if len(set(picks.values())) == 1
             else "Recommendations differ: " + "; ".join(f"{n}: {p}" for n, p in picks.items()) + ".")
st.write("Conclusions can differ because classical logic needs facts that satisfy its rules, default logic may assume "
         "a conclusion until an exception blocks it, and fuzzy logic measures degrees of fit instead of yes or no.")

st.header("About", anchor="about")
st.write("The objective of UniGuide AI is to assist students in choosing an appropriate academic specialty by applying different knowledge representation and reasoning techniques.")
st.header("How It Works", anchor="how")
steps = [("Student identification", "Enter the matricule."), ("Profile analysis", "Retrieve academic information."),
         ("Intelligent reasoning", "Execute the three approaches."), ("Results and comparison", "Analyze and compare recommendations.")]
for number, (col, (title, text)) in enumerate(zip(st.columns(4), steps), 1):
    with col:
        card(f"{number}. {title}", text)
