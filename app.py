"""
SME Digital Transformation Maturity Assessment Tool
====================================================
Run with:  streamlit run app.py
"""

import streamlit as st

from questions import DOMAINS, DOMAIN_ORDER, LIKERT_LABELS
from fuzzy_logic import (
    compute_domain_score, compute_maturity_score,
    classify, transition_cost,
)
from charts import radar_chart, bar_chart
from pdf_export import generate_pdf

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SME Digital Maturity Assessment",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# CSS – dark card style
# ---------------------------------------------------------------------------
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #0F1117; }
  [data-testid="block-container"]   { padding-top: 1.5rem; }

  .card {
    background: #1A1D27;
    border-radius: 10px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
    border-left: 4px solid #3498DB;
  }
  .card-green  { border-left-color: #27AE60; }
  .card-orange { border-left-color: #F39C12; }
  .card-red    { border-left-color: #E74C3C; }

  .score-big {
    font-size: 3.4rem;
    font-weight: 800;
    line-height: 1.1;
  }
  .tier-badge {
    display: inline-block;
    padding: .25rem .8rem;
    border-radius: 20px;
    font-size: .9rem;
    font-weight: 700;
    margin-top: .3rem;
  }
  .badge-green  { background:#1A3E27; color:#27AE60; }
  .badge-orange { background:#3E2F0A; color:#F39C12; }
  .badge-red    { background:#3E1010; color:#E74C3C; }

  h1, h2, h3 { color: #ECF0F1 !important; }
  p, label    { color: #BDC3C7 !important; }
  .stRadio > label { color: #ECF0F1 !important; }

  div[data-testid="stNumberInput"] input { background:#1A1D27; color:#ECF0F1; }
  div[data-testid="stTextInput"] input   { background:#1A1D27; color:#ECF0F1; }
  div[data-testid="stSelectbox"] *       { background:#1A1D27; color:#ECF0F1; }

  .stButton>button {
    background: linear-gradient(135deg, #3498DB, #2980B9);
    color: white;
    border: none;
    border-radius: 8px;
    padding: .55rem 1.6rem;
    font-weight: 700;
    font-size: 1rem;
    transition: opacity .2s;
  }
  .stButton>button:hover { opacity: .88; }

  .stProgress > div > div { background-color: #3498DB !important; }
  hr { border-color: #2C3E50 !important; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state bootstrap
# ---------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "intro"
if "answers" not in st.session_state:
    st.session_state.answers = {}
if "company_info" not in st.session_state:
    st.session_state.company_info = {}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

TIER_CSS = {
    "Digital Beginner":    ("card-red",    "badge-red",    "#E74C3C"),
    "Digital Transformer": ("card-orange", "badge-orange", "#F39C12"),
    "Digital Leader":      ("card-green",  "badge-green",  "#27AE60"),
}


def _nav(page: str):
    st.session_state.page = page
    st.rerun()


def _progress_bar():
    answered = len(st.session_state.answers)
    total    = sum(len(DOMAINS[d]["questions"]) for d in DOMAIN_ORDER)
    pct      = answered / total if total else 0
    st.progress(pct, text=f"{answered} / {total} questions answered")


# ===========================================================================
# PAGE: Intro / company info
# ===========================================================================

def page_intro():
    st.markdown("## 🔷 SME Digital Transformation Maturity Assessment")
    st.markdown(
        "This tool evaluates your organisation's digital maturity across five key domains "
        "using Trapezoidal Fuzzy Numbers and a weighted multicriteria framework "
        "_(Li, 2022)_. It takes about **5 minutes** to complete."
    )
    st.markdown("---")

    col1, col2 = st.columns([1.4, 1])

    with col1:
        st.markdown("### Company Information")

        company_name  = st.text_input("Company name", placeholder="Acme Corp")
        sector        = st.selectbox(
            "Industry sector",
            ["Manufacturing", "Retail / E-commerce", "Professional Services",
             "Healthcare", "Construction", "Technology / Software",
             "Logistics / Transport", "Hospitality / Tourism", "Other"],
        )
        employee_band = st.selectbox(
            "Number of employees",
            ["1–10", "11–50", "51–250", "250+"],
            index=1,
        )

        st.markdown("&nbsp;")
        if st.button("Start Assessment →", use_container_width=True):
            if not company_name.strip():
                st.error("Please enter your company name.")
            else:
                st.session_state.company_info = {
                    "name":          company_name.strip(),
                    "sector":        sector,
                    "employee_band": employee_band,
                }
                _nav("assessment")

    with col2:
        st.markdown("### What we measure")
        domain_info = [
            ("🎯", "Customer Value Creation", "25%"),
            ("📐", "Digital Strategy",        "15%"),
            ("⚙️", "Process Automation",      "20%"),
            ("🖥️", "IT System Support",       "25%"),
            ("🤝", "Internal Collaboration",  "15%"),
        ]
        for icon, name, w in domain_info:
            st.markdown(
                f'<div class="card" style="padding:.6rem 1rem;margin-bottom:.5rem;">'
                f'{icon} <b style="color:#ECF0F1">{name}</b>'
                f'<span style="float:right;color:#3498DB;font-weight:700">{w}</span></div>',
                unsafe_allow_html=True,
            )
        st.markdown(
            '<p style="font-size:.8rem;color:#8899AA">Weights per Li (2022)</p>',
            unsafe_allow_html=True,
        )


# ===========================================================================
# PAGE: Assessment questions
# ===========================================================================

def page_assessment():
    info = st.session_state.company_info
    st.markdown(f"## Assessment — {info['name']}")
    _progress_bar()
    st.markdown("---")

    for domain_id in DOMAIN_ORDER:
        domain = DOMAINS[domain_id]
        st.markdown(
            f'<div class="card">'
            f'<h3 style="margin:0 0 .2rem 0">{domain["icon"]} {domain["label"]}'
            f'<span style="float:right;color:#3498DB;font-size:.85rem">'
            f'Weight: {int(domain["weight"]*100)}%</span></h3>'
            f'<p style="font-size:.85rem;color:#8899AA;margin:0">{domain["description"]}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        for q in domain["questions"]:
            qid = q["id"]
            current = st.session_state.answers.get(qid, None)

            option_labels = [
                f"**{score}** — {text}"
                for score, text in q["options"].items()
            ]
            index = (current - 1) if current is not None else 0

            choice = st.radio(
                q["text"],
                options=option_labels,
                index=index,
                key=f"radio_{qid}",
            )
            # Extract integer score from selected label
            score_val = int(choice.split("**")[1])
            st.session_state.answers[qid] = score_val

        st.markdown("&nbsp;")

    st.markdown("---")
    col_back, _, col_next = st.columns([1, 3, 1])
    with col_back:
        if st.button("← Back"):
            _nav("intro")
    with col_next:
        total_q = sum(len(DOMAINS[d]["questions"]) for d in DOMAIN_ORDER)
        if len(st.session_state.answers) >= total_q:
            if st.button("View Results →", use_container_width=True):
                _nav("results")
        else:
            st.info("Answer all questions to continue.")


# ===========================================================================
# PAGE: Results
# ===========================================================================

def page_results():
    info    = st.session_state.company_info
    answers = st.session_state.answers

    # Compute
    domain_results = [
        compute_domain_score(did, DOMAINS[did], answers)
        for did in DOMAIN_ORDER
    ]
    overall_score  = compute_maturity_score(domain_results)
    classification = classify(overall_score)
    tc             = transition_cost(overall_score, classification, info["employee_band"])

    card_cls, badge_cls, tier_hex = TIER_CSS[classification]

    st.markdown(f"## Results — {info['name']}")
    st.markdown("---")

    # ---- Score hero -------------------------------------------------------
    col_score, col_meta = st.columns([1, 2])

    with col_score:
        st.markdown(
            f'<div class="card {card_cls}" style="text-align:center">'
            f'<div class="score-big" style="color:{tier_hex}">{overall_score:.2f}</div>'
            f'<div style="color:#8899AA;font-size:.9rem">out of 5.0</div>'
            f'<div class="tier-badge {badge_cls}">{classification}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col_meta:
        st.markdown(
            f'<div class="card">'
            f'<b style="color:#ECF0F1">Company:</b> {info["name"]}<br>'
            f'<b style="color:#ECF0F1">Sector:</b>  {info["sector"]}<br>'
            f'<b style="color:#ECF0F1">Size:</b>    {info["employee_band"]} employees<br>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if tc["cost"] is not None:
            st.markdown(
                f'<div class="card card-orange">'
                f'<b style="color:#ECF0F1">🚀 Transition Cost to {tc["next_tier"]}</b><br>'
                f'δ = {tc["delta"]}  |  c = {tc["coefficient_c"]}  |  '
                f'<b style="color:#F39C12">C = ½·{tc["coefficient_c"]}·{tc["delta"]}² = {tc["cost"]}</b><br>'
                f'<span style="font-size:.8rem;color:#8899AA">'
                f'Dimensionless index — multiply by your per-point budget for monetary estimate</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="card card-green">'
                '🏆 <b style="color:#27AE60">Digital Leader</b> — top tier reached!'
                '</div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # ---- Charts -----------------------------------------------------------
    r_fig = radar_chart(domain_results, overall_score, classification)
    b_fig = bar_chart(domain_results, classification)

    col_radar, col_bar = st.columns([1, 1.2])
    with col_radar:
        st.pyplot(r_fig, use_container_width=True)
    with col_bar:
        st.pyplot(b_fig, use_container_width=True)

    st.markdown("---")

    # ---- Domain table -----------------------------------------------------
    st.markdown("### Domain Breakdown")
    cols = st.columns(len(DOMAIN_ORDER))
    for col, dr in zip(cols, domain_results):
        domain_cfg   = DOMAINS[dr.domain_id]
        delta_colour = "#27AE60" if dr.scaled_score >= 3.5 else ("#F39C12" if dr.scaled_score >= 2 else "#E74C3C")
        col.markdown(
            f'<div class="card" style="text-align:center;padding:.8rem">'
            f'{domain_cfg["icon"]}<br>'
            f'<b style="font-size:.8rem;color:#8899AA">{dr.label}</b><br>'
            f'<b style="font-size:1.6rem;color:{delta_colour}">{dr.scaled_score:.2f}</b><br>'
            f'<span style="font-size:.75rem;color:#8899AA">weight {int(dr.weight*100)}%</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ---- Recommendations --------------------------------------------------
    st.markdown("### Strategic Recommendations")
    RECOMMENDATIONS = {
        "Digital Beginner": [
            "Appoint a digital transformation owner or steering committee.",
            "Conduct a full digital audit to identify the biggest process inefficiencies.",
            "Prioritise customer-facing quick wins (modern website, digital support).",
            "Invest in IT hygiene: cloud backup, endpoint security, basic CRM.",
            "Train all staff on core digital tools before attempting advanced automation.",
        ],
        "Digital Transformer": [
            "Formalise your digital roadmap with measurable quarterly milestones.",
            "Eliminate remaining data silos by integrating ERP, CRM, and collaboration tools.",
            "Pilot AI/ML use cases in at least one high-value process.",
            "Expand self-service analytics so every department accesses real-time KPIs.",
            "Build a digital talent pipeline through upskilling and targeted hiring.",
        ],
        "Digital Leader": [
            "Leverage your maturity to launch new data-driven revenue streams.",
            "Invest in AI ethics and responsible data governance frameworks.",
            "Mentor peers in your ecosystem; consider platform or marketplace strategies.",
            "Continuously benchmark against industry leaders and global best practices.",
            "Embed continuous-improvement rituals (OKRs, hackathons) to sustain leadership.",
        ],
    }
    for rec in RECOMMENDATIONS.get(classification, []):
        st.markdown(f"- {rec}")

    st.markdown("---")

    # ---- PDF download -----------------------------------------------------
    st.markdown("### Download Report")
    if st.button("📄 Generate PDF Report"):
        with st.spinner("Building PDF…"):
            r_fig2 = radar_chart(domain_results, overall_score, classification)
            b_fig2 = bar_chart(domain_results, classification)
            pdf_bytes = generate_pdf(
                company_name   = info["name"],
                sector         = info["sector"],
                employee_band  = info["employee_band"],
                overall_score  = overall_score,
                classification = classification,
                domain_results = domain_results,
                tc             = tc,
                radar_fig      = r_fig2,
                bar_fig        = b_fig2,
            )
        st.download_button(
            label     = "⬇ Download PDF",
            data      = pdf_bytes,
            file_name = f"digital_maturity_{info['name'].replace(' ', '_')}.pdf",
            mime      = "application/pdf",
        )

    st.markdown("&nbsp;")
    if st.button("← Start Over"):
        st.session_state.answers      = {}
        st.session_state.company_info = {}
        _nav("intro")


# ===========================================================================
# Router
# ===========================================================================

PAGE_MAP = {
    "intro":      page_intro,
    "assessment": page_assessment,
    "results":    page_results,
}

PAGE_MAP[st.session_state.page]()
