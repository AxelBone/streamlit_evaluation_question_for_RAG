import streamlit as st
import json
from datetime import datetime

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RAG · Benchmark Validator",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── STYLES ────────────────────────────────────────────────────────────────────
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght=300;400;500;600&family=DM+Mono:wght=400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background-color: #F7F5F0; }

section[data-testid="stSidebar"] {
    background-color: #EFEDE6;
    border-right: 1px solid #DDD9CF;
}
section[data-testid="stSidebar"] * { font-family: 'DM Sans', sans-serif; }

/* ── Card Container Styled ── */
.q-card-inner {
    background: #FFFFFF;
    border: 1px solid #E2DDD4;
    border-radius: 10px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.q-card-simple       { border-left: 5px solid #B8C8A8; }
.q-card-adversarial  { border-left: 5px solid #C8A8A8; }
.q-card-synonymia    { border-left: 5px solid #C8C0A8; }
.q-card-numerical    { border-left: 5px solid #A8C0C8; }
.q-card-tnm          { border-left: 5px solid #B8A8C8; }
.q-card-escat        { border-left: 5px solid #A8C8C0; }
.q-card-negation     { border-left: 5px solid #C8A8B8; }
.q-card-offtopic     { border-left: 5px solid #C8C8A8; }
.q-card-multihop     { border-left: 5px solid #A8B0C8; }
.q-card-summary      { border-left: 5px solid #C8B89A; }
.q-card-reasoning    { border-left: 5px solid #A8B8C8; }
.q-card-default      { border-left: 5px solid #D4CFC8; }

/* ── Typography ── */
.question-text {
    font-size: 1.18rem;
    font-weight: 500;
    color: #1C1A17;
    line-height: 1.65;
    margin: 0.8rem 0 1.2rem 0;
}
.answer-block {
    background: #F5F0E8;
    border: 1px solid #DDD5C4;
    border-radius: 7px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0 1rem 0;
    font-size: 0.97rem;
    color: #2C2A26;
    line-height: 1.6;
}
.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #9A9080;
    margin: 0.5rem 0 0.4rem 0;
}
.q-id {
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
    font-weight: 500;
    color: #9A8A70;
    letter-spacing: 0.06em;
}
.thin-divider {
    border: none;
    border-top: 1px solid #E2DDD4;
    margin: 1rem 0;
}

/* ── Context ── */
.context-block {
    background: #FAFAF7;
    border-left: 3px solid #C8B89A;
    border-radius: 0 6px 6px 0;
    padding: 0.7rem 1rem;
    margin: 0.4rem 0;
    font-family: 'DM Mono', monospace;
    font-size: 0.84rem;
    color: #3A3830;
    line-height: 1.55;
}
.context-absent {
    border-left-color: #E8A0A0;
    background: #FFF5F5;
    color: #8B4040;
}
.context-meta {
    font-size: 0.78rem;
    font-weight: 500;
    color: #7A7060;
    margin-bottom: 0.35rem;
    letter-spacing: 0.02em;
    text-transform: uppercase;
}

/* ── Badges ── */
.badge {
    display: inline-block;
    padding: 0.18rem 0.65rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
    letter-spacing: 0.03em;
    margin-right: 0.35rem;
    margin-bottom: 0.3rem;
}
.badge-simple       { background: #E2EDD8; color: #3E5A3E; border: 1px solid #B8C8A8; }
.badge-adversarial  { background: #EDD8D8; color: #6B3E3E; border: 1px solid #C8A8A8; }
.badge-synonymia    { background: #EDE8D8; color: #6B603E; border: 1px solid #C8C0A8; }
.badge-numerical    { background: #D8E8ED; color: #3E5560; border: 1px solid #A8C0C8; }
.badge-tnm          { background: #E5D8ED; color: #573E6B; border: 1px solid #B8A8C8; }
.badge-escat        { background: #D8EDE8; color: #3E6B60; border: 1px solid #A8C8C0; }
.badge-negation     { background: #EDD8E5; color: #6B3E57; border: 1px solid #C8A8B8; }
.badge-offtopic     { background: #EDEDD8; color: #606B3E; border: 1px solid #C8C8A8; }
.badge-multihop     { background: #D8DCed; color: #3E456B; border: 1px solid #A8B0C8; }
.badge-summary      { background: #EDE5D8; color: #6B5A3E; border: 1px solid #C8B89A; }
.badge-reasoning    { background: #D8E2ED; color: #3E4F6B; border: 1px solid #A8B8C8; }
.badge-setting      { background: #F0EBE0; color: #5A5040; border: 1px solid #D4CFC8; }
.badge-biomarker    { background: #EDE8F0; color: #4A3E5A; border: 1px solid #C4B8D0; }
.badge-subtype      { background: #E8F0ED; color: #3A5048; border: 1px solid #B0C8C0; }
.badge-bool-true    { background: #D8EDE0; color: #2E5E3E; border: 1px solid #A0C8B0; }
.badge-bool-false   { background: #EDEDED; color: #5A5A5A; border: 1px solid #C8C8C8; }

/* ── Metrics ── */
.metrics-row {
    display: flex;
    gap: 1.2rem;
    flex-wrap: wrap;
    margin: 0.8rem 0;
    padding: 0.7rem 1rem;
    background: #F2EFE8;
    border-radius: 7px;
    border: 1px solid #E0DAD0;
}
.metric-item { display: flex; flex-direction: column; align-items: center; }
.metric-value {
    font-family: 'DM Mono', monospace;
    font-size: 1.3rem;
    font-weight: 500;
    color: #2C2A26;
    line-height: 1;
}
.metric-label {
    font-size: 0.7rem;
    color: #8A8070;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.2rem;
}
.progress-info { font-size: 0.82rem; color: #7A7060; margin-bottom: 0.5rem; }

/* ── Overrides ── */
div[data-testid="stTextArea"] textarea {
    background-color: #FAFAF7;
    border: 1px solid #DDD9CF;
    border-radius: 6px;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    color: #2C2A26;
}
div[data-testid="stButton"] button {
    border-radius: 6px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    font-size: 0.88rem;
}
#MainMenu, footer, header { visibility: hidden; }
</style>
"""

# ── CATEGORY MAP ──────────────────────────────────────────────────────────────
CATEGORY_MAP = {
    "simple_request":        ("simple",      "Simple Request"),
    "adversarial_exclusion": ("adversarial", "Adversarial"),
    "synonymia":             ("synonymia",   "Synonymie"),
    "numerical_threshold":   ("numerical",   "Seuil Numérique"),
    "classification_tnm":    ("tnm",         "TNM"),
    "escat_proof":           ("escat",       "ESCAT"),
    "clinical_negation":     ("negation",    "Négation Clinique"),
    "off_topic":             ("offtopic",    "Hors-Sujet"),
    "multi_hop":             ("multihop",    "Multi-Hop"),
    "summary_question":      ("summary",     "Summary"),
    "reasoning_problem":     ("reasoning",   "Reasoning"),
}

def card_suffix(cat):
    return CATEGORY_MAP.get((cat or "").lower().strip(), ("default", ""))[0]

def badge_cat(cat):
    entry = CATEGORY_MAP.get((cat or "").lower().strip())
    if entry:
        suffix, label = entry
        return f'<span class="badge badge-{suffix}">{label}</span>'
    return f'<span class="badge badge-setting">{cat}</span>'

def badge_bool(label, value):
    cls = "badge-bool-true" if value else "badge-bool-false"
    icon = "✓" if value else "–"
    return f'<span class="badge {cls}">{icon} {label}</span>'

def validation_color(status):
    return {"approved": "#2E7D52", "rejected": "#B04040", "to_review": "#B07A20"}.get(status, "#7A7060")

def count_validated(questions):
    return sum(1 for q in questions if q.get("validation_status") in ("approved", "rejected", "to_review"))

# ── SAFE HTML RENDERER (Correction Problème 1) ────────────────────────────────
def render_html(html_str):
    """Nettoie les lignes de texte pour interdire le mode Code-Block involontaire de Markdown"""
    cleaned = "\n".join(line.strip() for line in html_str.split("\n"))
    st.markdown(cleaned, unsafe_allow_html=True)

# ── STATE SYNCHRONIZER (Correction Problème 2) ────────────────────────────────
def sync_state_to_questions():
    """Garantit l'intégration immédiate et systématique des commentaires en cours dans le JSON principal"""
    if "questions" in st.session_state and st.session_state.questions:
        for key, val in st.session_state.items():
            if key.startswith("comment_input_"):
                try:
                    q_idx = int(key.split("_")[-1])
                    if q_idx < len(st.session_state.questions):
                        st.session_state.questions[q_idx]["validation_comment"] = val
                except:
                    pass

# ── CALLBACKS ─────────────────────────────────────────────────────────────────
def on_jump_change():
    val = st.session_state.jump_input.strip().lstrip("Qq")
    if val:
        target_id = f"Q{val}"
        for i, q in enumerate(st.session_state.questions):
            if q.get("id") == target_id:
                st.session_state.current_idx = i
                st.session_state.sel_cat = "Toutes"
                st.session_state.sel_status = "Toutes"
                break
        st.session_state.jump_input = ""

def on_comment_change(index):
    key = f"comment_input_{index}"
    if key in st.session_state:
        st.session_state.questions[index]["validation_comment"] = st.session_state[key]

# ── SESSION INIT ──────────────────────────────────────────────────────────────
def init_state():
    for key, val in [
        ("questions", []),
        ("current_idx", 0),
        ("loaded", False),
    ]:
        if key not in st.session_state:
            st.session_state[key] = val

def filtered_indices():
    fc = st.session_state.get("sel_cat", "Toutes")
    fs = st.session_state.get("sel_status", "Toutes")
    out = []
    for i, q in enumerate(st.session_state.questions):
        cat_ok = (fc == "Toutes") or ((q.get("category") or "").lower().strip() == fc.lower().strip())
        vs = q.get("validation_status", "")
        status_ok = True
        if fs == "Validées":       status_ok = vs == "approved"
        elif fs == "Rejetées":     status_ok = vs == "rejected"
        elif fs == "À revoir":     status_ok = vs == "to_review"
        elif fs == "Non traitées": status_ok = vs not in ("approved", "rejected", "to_review")
        if cat_ok and status_ok:
            out.append(i)
    return out

# ── APP MAIN ──────────────────────────────────────────────────────────────────
def main():
    st.markdown(STYLE, unsafe_allow_html=True)
    init_state()
    
    # Étape critique : Synchronisation forcée des textes avant génération de la page
    sync_state_to_questions()

    # ── SIDEBAR ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### 🧬 RAG Validator")
        st.markdown("---")

        if not st.session_state.loaded:
            uploaded = st.file_uploader("Charger le fichier JSON", type=["json"], key="uploader")
            if uploaded:
                try:
                    raw = json.load(uploaded)
                    if isinstance(raw, list):
                        st.session_state.questions = raw
                    elif isinstance(raw, dict) and "questions" in raw:
                        st.session_state.questions = raw["questions"]
                    else:
                        st.error("Format JSON non reconnu.")
                        st.stop()
                    st.session_state.current_idx = 0
                    st.session_state.loaded = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Erreur de lecture : {e}")
        else:
            if st.button("↺ Changer de fichier", use_container_width=True):
                st.session_state.questions = []
                st.session_state.loaded = False
                st.session_state.current_idx = 0
                st.rerun()

        if not st.session_state.questions:
            st.info("Chargez un fichier JSON pour commencer.")
        else:
            total = len(st.session_state.questions)
            validated = count_validated(st.session_state.questions)
            st.markdown(f'<p class="progress-info">{validated} / {total} traitées</p>', unsafe_allow_html=True)
            st.progress(validated / total if total else 0)
            st.markdown("---")

            # Filtres
            st.markdown("**Filtres**")
            cat_options = [
                "Toutes", "simple_request", "adversarial_exclusion", "synonymia",
                "numerical_threshold", "classification_tnm", "escat_proof",
                "clinical_negation", "off_topic", "multi_hop",
                "summary_question", "reasoning_problem",
            ]
            cat_labels = {
                "Toutes": "Toutes",
                "simple_request": "Simple Request",
                "adversarial_exclusion": "Adversarial",
                "synonymia": "Synonymie",
                "numerical_threshold": "Seuil Numérique",
                "classification_tnm": "TNM",
                "escat_proof": "ESCAT",
                "clinical_negation": "Négation Clinique",
                "off_topic": "Hors-Sujet",
                "multi_hop": "Multi-Hop",
                "summary_question": "Summary",
                "reasoning_problem": "Reasoning",
            }
            st.selectbox(
                "Catégorie", cat_options,
                format_func=lambda x: cat_labels.get(x, x),
                key="sel_cat",
            )
            st.selectbox(
                "Statut",
                ["Toutes", "Non traitées", "Validées", "Rejetées", "À revoir"],
                key="sel_status",
            )
            st.markdown("---")

            # Navigation
            indices = filtered_indices()
            if indices:
                if st.session_state.current_idx not in indices:
                    st.session_state.current_idx = indices[0]
                pos = indices.index(st.session_state.current_idx)

                st.markdown("**Navigation**")
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("← Préc.", use_container_width=True):
                        if pos > 0:
                            st.session_state.current_idx = indices[pos - 1]
                            st.rerun()
                with c2:
                    if st.button("Suiv. →", use_container_width=True):
                        if pos < len(indices) - 1:
                            st.session_state.current_idx = indices[pos + 1]
                            st.rerun()

                st.markdown(f'<p class="progress-info" style="text-align:center">{pos+1} / {len(indices)}</p>', unsafe_allow_html=True)

                st.text_input(
                    "Aller à la question n°", 
                    placeholder="ex: 12 (puis Entrée)", 
                    key="jump_input", 
                    on_change=on_jump_change
                )
            else:
                st.warning("Aucune question ne correspond.")

            st.markdown("---")
            
            # Export JSON (Toujours parfaitement à jour grâce à sync_state_to_questions)
            export_data = json.dumps(st.session_state.questions, ensure_ascii=False, indent=2)
            st.download_button(
                label="⬇ Exporter JSON",
                data=export_data,
                file_name=f"benchmark_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                key="btn_download_json_stable",
                use_container_width=True,
            )

    # ── MAIN AREA ─────────────────────────────────────────────────────────────
    if not st.session_state.questions:
        st.markdown("""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
                    height:60vh;color:#9A9080;font-family:'DM Sans',sans-serif;">
            <div style="font-size:3rem;margin-bottom:1rem">🧬</div>
            <div style="font-size:1.1rem;font-weight:500">RAG Benchmark Validator</div>
            <div style="font-size:0.9rem;margin-top:0.5rem">Chargez un fichier JSON depuis la barre latérale.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    indices = filtered_indices()
    if not indices:
        st.warning("Aucune question ne correspond aux filtres sélectionnés.")
        return

    if st.session_state.current_idx not in indices:
        st.session_state.current_idx = indices[0]

    idx = st.session_state.current_idx
    q = st.session_state.questions[idx]
    cat = q.get("category", "")
    suffix = card_suffix(cat)

    # Construction HTML sécurisée (Correction Problème 1)
    qid = q.get("id", f"Q{idx+1}")
    badges = badge_cat(cat)
    setting = q.get("clinical_setting", "")
    if setting:
        badges += f'<span class="badge badge-setting">{setting}</span>'
    subtype = q.get("reasoning_subtype", "")
    if subtype:
        badges += f'<span class="badge badge-subtype">{subtype}</span>'
    pid = q.get("patient_profile_id")
    if pid:
        badges += f'<span class="badge badge-setting">👤 {pid}</span>'

    vs = q.get("validation_status", "")
    status_html = ""
    if vs:
        color = validation_color(vs)
        vlabel = {"approved": "✓ Validée", "rejected": "✗ Rejetée", "to_review": "⚠ À revoir"}.get(vs, vs)
        status_html = f'<div style="float:right;font-size:0.85rem;font-weight:600;color:{color};padding-top:0.3rem">{vlabel}</div>'

    bm = q.get("targeted_biomarkers") or []
    bm_html = "".join(f'<span class="badge badge-biomarker">{b}</span>' for b in bm)
    if bm_html:
        bm_html = f'<div style="margin:0.5rem 0">{bm_html}</div>'

    # Rendu sécurisé du bloc principal supérieur
    render_html(f"""
    <div class="q-card-inner q-card-{suffix}">
        {status_html}
        <span class="q-id">{qid}</span>
        <div style="margin-top:0.4rem">{badges}</div>
        {bm_html}
        <hr class="thin-divider">
        <p class="section-label">Question</p>
        <p class="question-text">{q.get("question_fr", "—")}</p>
    </div>
    """)

    with st.expander("🇬🇧 Version anglaise"):
        st.markdown(f'<p style="font-size:0.95rem;color:#4A4840;line-height:1.6">{q.get("question_eng", "—")}</p>', unsafe_allow_html=True)

    # Rendu sécurisé Vérité terrain
    render_html(f"""
    <div class="q-card-inner q-card-{suffix}">
        <p class="section-label">Vérité terrain</p>
        <div class="answer-block">{q.get("answer_fr", "—")}</div>
    </div>
    """)

    with st.expander("🇬🇧 Vérité terrain — version anglaise"):
        st.markdown(f'<div class="answer-block" style="background:#F0EBF5;border-color:#C8B8D8">{q.get("answer_eng", "—")}</div>', unsafe_allow_html=True)

    # Rendu sécurisé Sources et Métriques
    contexts_html = ""
    contexts = q.get("context") or []
    if contexts:
        for ctx in contexts:
            doc = ctx.get("document_name", "")
            page = ctx.get("page")
            section = ctx.get("section", "")
            text = ctx.get("text", "")
            is_absent = "ABSENT" in (doc or "").upper()
            cls = "context-block context-absent" if is_absent else "context-block"
            page_str = f" · p.{page}" if page else ""
            meta = f"{doc}{page_str}"
            if section and "ABSENT" not in (section or "").upper():
                meta += f" — {section}"
            contexts_html += f'<div class="{cls}"><div class="context-meta">{meta}</div>{text}</div>'

    nhop = q.get("nhop", "—")
    nary_q = q.get("nary_question", "—")
    nary_a = q.get("nary_answer", "—")
    src_layout = q.get("source_layout", "—")
    bool_badges = badge_bool("Négation", q.get("has_negation", False)) + badge_bool("Seuil numérique", q.get("has_numerical_threshold", False))

    render_html(f"""
    <div class="q-card-inner q-card-{suffix}">
        {"<p class='section-label'>Sources documentaires</p>" + contexts_html if contexts_html else ""}
        <p class="section-label">Métriques</p>
        <div class="metrics-row">
            <div class="metric-item"><span class="metric-value">{nhop}</span><span class="metric-label">n-hop</span></div>
            <div class="metric-item"><span class="metric-value">{nary_q}</span><span class="metric-label">n-ary Q</span></div>
            <div class="metric-item"><span class="metric-value">{nary_a}</span><span class="metric-label">n-ary A</span></div>
            <div class="metric-item"><span class="metric-value">{src_layout}</span><span class="metric-label">layout</span></div>
        </div>
        <div style="margin-top:0.5rem">{bool_badges}</div>
    </div>
    """)

    # ── ZONE INTERACTIVE VALIDATION ───────────────────────────────────────────
    st.markdown(f'<div class="q-card-inner q-card-{suffix}"><p class="section-label">Validation</p>', unsafe_allow_html=True)
    
    current_comment_value = q.get("validation_comment", "")
    st.text_area(
        "Commentaire",
        value=current_comment_value,
        placeholder="Ajouter une note, une correction ou une observation...",
        key=f"comment_input_{idx}",
        height=90,
        label_visibility="collapsed",
        on_change=on_comment_change,
        args=(idx,)
    )

    b1, b2, b3, _ = st.columns([1, 1, 1, 2])
    with b1:
        if st.button("✓ Valider", use_container_width=True, key=f"approve_{idx}"):
            st.session_state.questions[idx]["validation_status"] = "approved"
            # Sauvegarde de secours explicite du commentaire lié
            if f"comment_input_{idx}" in st.session_state:
                st.session_state.questions[idx]["validation_comment"] = st.session_state[f"comment_input_{idx}"]
            
            # Auto-avance
            idxs = filtered_indices()
            p = idxs.index(idx) if idx in idxs else 0
            if p < len(idxs) - 1:
                st.session_state.current_idx = idxs[p + 1]
            st.rerun()
            
    with b2:
        if st.button("⚠ À revoir", use_container_width=True, key=f"review_{idx}"):
            st.session_state.questions[idx]["validation_status"] = "to_review"
            if f"comment_input_{idx}" in st.session_state:
                st.session_state.questions[idx]["validation_comment"] = st.session_state[f"comment_input_{idx}"]
            st.rerun()
            
    with b3:
        if st.button("✗ Rejeter", use_container_width=True, key=f"reject_{idx}"):
            st.session_state.questions[idx]["validation_status"] = "rejected"
            if f"comment_input_{idx}" in st.session_state:
                st.session_state.questions[idx]["validation_comment"] = st.session_state[f"comment_input_{idx}"]
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()