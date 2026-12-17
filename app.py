"""
Board Settimanale Gatehouse — Streamlit App
============================================
Board settimanale con menu a tendina per Lead/AM e AA.
Assegnazione automatica con regole specifiche.
Invio email per giorno e fase.
"""

import streamlit as st
import pandas as pd
import json
from datetime import date, timedelta
import smtplib
import ssl
from email.mime.text import MIMEText
from pathlib import Path
import random

# ─── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Board Settimanale", page_icon="📋", layout="wide")

APP_DIR = Path(__file__).parent
SAVE_FILE = APP_DIR / "board_data.json"

# ─── Menu a tendina ──────────────────────────────────────────────────────────

OPZIONI_LEAD_AM = ["", "IN TURNO", "AM", "PM", "C", "RIPOSO", "OFF"]
OPZIONI_AA = ["", "OFF", "SUPPORTO", "RIPOSO", "YARD IB", "YARD OB", "GH IB", "GH OB"]

# ─── Personale ───────────────────────────────────────────────────────────────

TURNO_A = [
    {"nome": "Fiorentini, Stefano", "ruolo": "AA"},
    {"nome": "Zambianchi, Nicolo", "ruolo": "AA"},
    {"nome": "Cisse, Cheikh Niang", "ruolo": "AA"},
    {"nome": "Hounkpatin, Didier", "ruolo": "AA"},
    {"nome": "Bicoku, Bledi", "ruolo": "AA"},
    {"nome": "Toska, Kliton", "ruolo": "AA"},
    {"nome": "Gallano, Daniele", "ruolo": "AA"},
    {"nome": "Nemli, Youssef", "ruolo": "AA"},
    {"nome": "Ferrari, Maria", "ruolo": "AA"},
    {"nome": "Diatta, Eduard", "ruolo": "AA"},
]

TURNO_B = [
    {"nome": "Battach, Elmostafa", "ruolo": "AA"},
    {"nome": "Bisagni, Andrea", "ruolo": "AA"},
    {"nome": "Cavallini, Luca", "ruolo": "AA"},
    {"nome": "Atanasov, Jovan", "ruolo": "AA"},
    {"nome": "Atanasov, Goran", "ruolo": "AA"},
    {"nome": "Pre', Manuele", "ruolo": "AA"},
    {"nome": "Gerli, Manuela", "ruolo": "AA"},
    {"nome": "Fassoli, Alessandra", "ruolo": "AA"},
    {"nome": "Mikulas, Alexandru Edgar", "ruolo": "AA"},
    {"nome": "Scovenna, Daniele", "ruolo": "AA"},
    {"nome": "Castagna, Lucia", "ruolo": "AA"},
]

# Lead/AM
LEAD_AM_A = [
    {"nome": "AM: SIMONA VAGA", "ruolo": "AM"},
    {"nome": "LEAD A: DITMIR KUQI", "ruolo": "LEAD"},
    {"nome": "LEAD A: CLAUDIO MANZI", "ruolo": "LEAD"},
]

LEAD_AM_B = [
    {"nome": "LEAD B: MERLINI STEFANO", "ruolo": "LEAD"},
]

# ─── Email mapping ────────────────────────────────────────────────────────────
EMAIL_MAPPING = {
    "Fiorentini, Stefano": "steve6113@libero.it",
    "Cisse, Cheikh Niang": "cissecheikh2011@hotmail.it",
    "Hounkpatin, Didier": "hounkpatindidier94@gmail.com",
    "Zambianchi, Nicolo": "zambianchi.nicolo2@gmail.com",
    "Bicoku, Bledi": "bicokubledi@yahoo.com",
    "Toska, Kliton": "kliton2009@live.it",
    "Gallano, Daniele": "galano.daniele1989@libero.it",
    "Nemli, Youssef": "you_ho@hotmail.it",
    "Ferrari, Maria": "mariaclaudio72@gmail.com",
    "Diatta, Eduard": "assaled@yahoo.fr",
    "Battach, Elmostafa": "b.mediatore@gmail.com",
    "Bisagni, Andrea": "andreabisagni72@gmail.com",
    "Cavallini, Luca": "luelemma@gmail.com",
    "Pre', Manuele": "manuele.pre@outlook.it",
    "Atanasov, Jovan": "milanista456@gmail.com",
    "Atanasov, Goran": "goky96@live.it",
    "Gerli, Manuela": "manuela_gerli@yahoo.it",
    "Mikulas, Alexandru Edgar": "alex.gang@yahoo.it",
    "Fassoli, Alessandra": "alessandrafax@gmail.com",
    "Scovenna, Daniele": "scovedani@live.it",
    "Castagna, Lucia": "lucia_castagna88@alice.it",
    "LEAD A: CLAUDIO MANZI": "manzi@amazon.com",
}

# ─── Staffing richiesto ──────────────────────────────────────────────────────

STAFFING_A = {"GH IB": 1, "GH OB": 1, "YARD IB": 1, "YARD OB": 1}
STAFFING_B = {"GH IB": 1, "GH OB": 1, "YARD IB": 2, "YARD OB": 1}

GIORNI = ["DOM", "LUN", "MAR", "MER", "GIO", "VEN", "SAB"]

# ─── ITAR Shift Patterns ─────────────────────────────────────────────────────
# Mapping persona → codice ITAR (dalla foto del roster)
ITAR_MAPPING = {
    "Fiorentini, Stefano": "ITAR04",
    "Zambianchi, Nicolo": "ITAR04",
    "Cisse, Cheikh Niang": "ITAR02",
    "Hounkpatin, Didier": "ITAR03",
    "Toska, Kliton": "ITAR03",
    "Bicoku, Bledi": "ITAT11",
    "Nemli, Youssef": "ITAT12",
    "Gallano, Daniele": "ITAT12",
    "Ferrari, Maria": "ITAT13",
    "Diatta, Eduard": "ITAT13",
    "Battach, Elmostafa": "ITAR07",
    "Bisagni, Andrea": "ITAR08",
    "Cavallini, Luca": "ITAR09",
    "Atanasov, Jovan": "ITAR10",
    "Atanasov, Goran": "ITAR10",
    "Pre', Manuele": "ITAR10",
    "Gerli, Manuela": "ITAT16",
    "Fassoli, Alessandra": "ITAT17",
    "Mikulas, Alexandru Edgar": "ITAT17",
    "Scovenna, Daniele": "ITAT18",
    "Castagna, Lucia": "ITAT19",
    "LEAD B: MERLINI STEFANO": "ITAR07",
}

# Pattern: reali dal file turni (schedules_2026.json)
import json as _json
_schedules_path = Path(__file__).parent / "schedules_2026.json"
if _schedules_path.exists():
    with open(_schedules_path, "r") as _f:
        SCHEDULES_2026 = _json.load(_f)
else:
    SCHEDULES_2026 = {}

def get_rest_days_for_week(itar_code, week_dates_list):
    """Ritorna lista di indici (0=DOM,...,6=SAB) che sono RIPOSO per quella settimana."""
    sched = SCHEDULES_2026.get(itar_code, {})
    if not sched:
        return []
    rest_days = []
    for i, d in enumerate(week_dates_list):
        val = sched.get(d.isoformat(), 1)  # default = lavoro
        if val == 0:
            rest_days.append(i)
    return rest_days


# ─── Salvataggio / Caricamento ───────────────────────────────────────────────

def load_data():
    if SAVE_FILE.exists():
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_week_dates(ref_date=None):
    if ref_date is None:
        ref_date = date.today()
    # Domenica della settimana Amazon (DOM-SAB)
    # weekday(): 0=LUN,...,6=DOM
    days_since_sunday = (ref_date.weekday() + 1) % 7
    sunday = ref_date - timedelta(days=days_since_sunday)
    return [sunday + timedelta(days=i) for i in range(7)]


def get_week_number(ref_date=None):
    if ref_date is None:
        ref_date = date.today()
    return ref_date.isocalendar()[1]


# ─── CSS Minimalista ─────────────────────────────────────────────────────────

st.markdown("""
<style>
    .stApp { font-family: 'Segoe UI', sans-serif; }
    
    /* Selectbox compatti */
    div[data-baseweb="select"] { font-size: 0.78rem; }
    div[data-baseweb="select"] > div { min-height: 30px !important; padding: 2px 8px !important; }
    
    /* Righe più strette */
    div[data-testid="stHorizontalBlock"] { gap: 0.2rem; align-items: center; }
    
    /* Header turno */
    .shift-header {
        background-color: #495057;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.9rem;
        margin: 8px 0 4px 0;
    }
    
    .shift-header-a { background-color: #5a6c7d; }
    .shift-header-b { background-color: #6c757d; }
    
    /* Colori mansioni tenui */
    .badge {
        padding: 2px 8px;
        border-radius: 3px;
        font-size: 0.7rem;
        font-weight: 500;
        display: inline-block;
    }
    .badge-yard-ib { background: #d4edda; color: #155724; }
    .badge-yard-ob { background: #fff3cd; color: #856404; }
    .badge-gh-ib { background: #d1ecf1; color: #0c5460; }
    .badge-gh-ob { background: #e2d5f1; color: #4a235a; }
    .badge-supporto { background: #e2e3e5; color: #383d41; }
    .badge-riposo { background: #f8d7da; color: #721c24; }
    .badge-off { background: #f5f5f5; color: #6c757d; }
    
    /* Nome persona */
    .nome-persona {
        font-size: 0.8rem;
        padding: 4px 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    .nome-lead {
        font-weight: 600;
        color: #2c3e50;
    }
    
    /* Staffing box */
    .staffing-box {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 4px;
        padding: 8px 12px;
        margin: 4px 0;
    }
    
    .staffing-ok { border-left: 3px solid #28a745; }
    .staffing-warn { border-left: 3px solid #ffc107; }
    .staffing-bad { border-left: 3px solid #dc3545; }
</style>
""", unsafe_allow_html=True)


# ─── Session State ───────────────────────────────────────────────────────────

if "board" not in st.session_state:
    saved = load_data()
    st.session_state.board = saved.get("board", {})
    st.session_state.week_offset = saved.get("week_offset", 0)
    st.session_state.saved_weeks = saved.get("saved_weeks", {})


# ─── Funzioni Assegnazione Automatica ────────────────────────────────────────

def auto_assign_shift(board_key_prefix, wk, turno_list, staffing, rules=None):
    """
    Assegnazione automatica con regole specifiche per persona.
    rules = dict {nome_parziale: {ruoli_possibili, vincoli}}
    """
    nomi = [p["nome"] for p in turno_list]
    
    assignments = {}
    for n in nomi:
        assignments[n] = [""] * 7
    
    # Applica regole specifiche prima
    fixed_names = set()
    limited_names = {}  # {persona: {regola}} per persone con limitazioni (es. solo GH)
    if rules:
        for nome_key, rule in rules.items():
            persona = next((n for n in nomi if nome_key.lower() in n.lower()), None)
            if not persona:
                continue
            if rule["type"] == "rotation" and rule.get("min_yard", 0) == 0:
                # Persona limitata (solo certi ruoli, max N giorni)
                limited_names[persona] = rule
                fixed_names.add(persona)
                max_days = rule.get("max_days", 5)
                work_days = [d for d in range(7) if st.session_state.board.get(f"{board_key_prefix}_{persona}_{d}_{wk}", "") not in ("OFF", "RIPOSO")]
                gh_days = random.sample(work_days, min(max_days, len(work_days))) if work_days else []
                for day in range(7):
                    key = f"{board_key_prefix}_{persona}_{day}_{wk}"
                    existing = st.session_state.board.get(key, "")
                    if existing in ("OFF", "RIPOSO"):
                        assignments[persona][day] = existing
                    elif day in gh_days:
                        assignments[persona][day] = random.choice(rule["other_roles"])
                    else:
                        assignments[persona][day] = "SUPPORTO"
            else:
                fixed_names.add(persona)
                for day in range(7):
                    key = f"{board_key_prefix}_{persona}_{day}_{wk}"
                    existing = st.session_state.board.get(key, "")
                    if existing in ("OFF", "RIPOSO"):
                        assignments[persona][day] = existing
                    elif rule["type"] == "alternate":
                        assignments[persona][day] = rule["roles"][day % len(rule["roles"])]
                    elif rule["type"] == "fixed":
                        assignments[persona][day] = rule["role"]
                    elif rule["type"] == "rotation":
                        yard_days = random.sample(range(7), rule.get("min_yard", 2))
                        if day in yard_days:
                            assignments[persona][day] = random.choice(rule["yard_roles"])
                        else:
                            assignments[persona][day] = random.choice(rule["other_roles"])
    
    # Restanti: riempi staffing con rotazione
    available = [n for n in nomi if n not in fixed_names]
    ruoli_list = list(staffing.keys())
    
    for day in range(7):
        # Check chi ha già OFF/RIPOSO settato nel board (non disponibile)
        pre_set_off = set()
        for n in available:
            key = f"{board_key_prefix}_{n}_{day}_{wk}"
            existing = st.session_state.board.get(key, "")
            if existing in ("OFF", "RIPOSO"):
                pre_set_off.add(n)
                assignments[n][day] = existing  # mantieni come è
        
        # Conta cosa è già coperto dai fissi
        covered = {}
        for n in fixed_names:
            val = assignments[n][day]
            if val in staffing:
                covered[val] = covered.get(val, 0) + 1
        
        # Cosa manca
        needed = []
        for ruolo, count in staffing.items():
            need = count - covered.get(ruolo, 0)
            for _ in range(max(0, need)):
                needed.append(ruolo)
        
        # Rotazione giornaliera (escludi chi è OFF/RIPOSO)
        # Bilancia: chi ha più SUPPORTO accumulato viene messo prima per ruoli operativi
        pool = [n for n in available if n not in pre_set_off]
        
        # Conta quanti SUPPORTO ha già ciascuno questa settimana
        def count_supporto(nome):
            return sum(1 for d in range(day) if assignments[nome][d] == "SUPPORTO")
        
        # Ordina: chi ha più SUPPORTO va prima (prende ruolo operativo)
        pool_sorted = sorted(pool, key=lambda n: -count_supporto(n))
        day_available = [n for n in pool_sorted if not assignments[n][day]]
        
        idx = 0
        for ruolo in needed:
            if idx < len(day_available):
                assignments[day_available[idx]][day] = ruolo
                idx += 1
        
        # Chi rimane: SUPPORTO
        for n in day_available[idx:]:
            if not assignments[n][day]:
                assignments[n][day] = "SUPPORTO"
    
    # Salva nel session state (ma NON sovrascrivere OFF/RIPOSO già settati)
    for nome, mansioni in assignments.items():
        for day_idx, mansione in enumerate(mansioni):
            key = f"{board_key_prefix}_{nome}_{day_idx}_{wk}"
            existing = st.session_state.board.get(key, "")
            if existing in ("OFF", "RIPOSO"):
                continue  # Non toccare chi ha già riposo/off settato
            st.session_state.board[key] = mansione


# Regole specifiche
RULES_A = {
    "Fiorentini": {"type": "alternate", "roles": ["YARD IB", "YARD OB"]},
    "Ferrari": {"type": "rotation", "min_yard": 0, "yard_roles": [], "other_roles": ["GH IB", "GH OB"], "max_days": 2},
}

RULES_B = {
    "Gerli": {"type": "fixed", "role": "YARD IB"},
    "Fassoli": {"type": "fixed", "role": "GH IB"},
    "Mikulas": {"type": "rotation", "min_yard": 2, "yard_roles": ["YARD IB", "YARD OB"], "other_roles": ["GH OB", "SUPPORTO"]},
    "Castagna": {"type": "rotation", "min_yard": 2, "yard_roles": ["YARD IB", "YARD OB"], "other_roles": ["GH OB", "SUPPORTO"]},
}


def auto_assign_shift_a(board_key_prefix, wk):
    """Assegnazione automatica Turno A."""
    auto_assign_shift(board_key_prefix, wk, TURNO_A, STAFFING_A, RULES_A)


def auto_assign_shift_b(board_key_prefix, wk):
    """Assegnazione automatica Turno B."""
    auto_assign_shift(board_key_prefix, wk, TURNO_B, STAFFING_B, RULES_B)


# ─── Header ──────────────────────────────────────────────────────────────────

col_title, col_nav = st.columns([3, 1])

with col_title:
    st.markdown("## 📋 Board Settimanale")

with col_nav:
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("◀", help="Settimana precedente"):
            st.session_state.week_offset -= 1
            st.rerun()
    with c2:
        if st.button("Oggi"):
            st.session_state.week_offset = 0
            st.rerun()
    with c3:
        if st.button("▶", help="Settimana successiva"):
            st.session_state.week_offset += 1
            st.rerun()

ref = date.today() + timedelta(weeks=st.session_state.week_offset)
week_dates = get_week_dates(ref)
wk_num = get_week_number(ref)

# Auto-carica riposi ITAR se non ancora caricati per questa settimana
_itar_flag = f"_itar_loaded_{wk_num}"
if _itar_flag not in st.session_state:
    all_people = [(p, "A") for p in TURNO_A] + [(p, "B") for p in TURNO_B]
    for persona, tk in all_people:
        nome = persona["nome"]
        itar = ITAR_MAPPING.get(nome)
        if not itar:
            continue
        rest_days = get_rest_days_for_week(itar, week_dates)
        for day_idx in rest_days:
            k = f"aa_{tk}_{nome}_{day_idx}_{wk_num}"
            if k not in st.session_state.board or st.session_state.board[k] == "":
                st.session_state.board[k] = "RIPOSO"
    st.session_state[_itar_flag] = True

st.markdown(f"**WK{wk_num}** — {week_dates[0].strftime('%d/%m/%Y')} → {week_dates[6].strftime('%d/%m/%Y')}")


# ─── Funzione render board turno ─────────────────────────────────────────────

def render_board(turno_nome, personale, lead_am_list, staffing, turno_key):
    """Renderizza la board per un turno."""
    
    st.markdown(f"<div class='shift-header shift-header-{'a' if 'A' in turno_nome else 'b'}'>"
                f"{turno_nome}</div>", unsafe_allow_html=True)
    
    # ─── Header giorni ────────────────────────────────────────────────────
    cols = st.columns([2.5] + [1.3] * 7)
    with cols[0]:
        st.markdown("**Nome**")
    for i, d in enumerate(week_dates):
        with cols[1 + i]:
            giorno = GIORNI[i]
            st.markdown(f"**{giorno}**<br><span style='font-size:0.7rem;color:#6c757d;'>"
                       f"{d.strftime('%d/%m')}</span>", unsafe_allow_html=True)
    
    # ─── Lead/AM ──────────────────────────────────────────────────────────
    for lead in lead_am_list:
        cols = st.columns([2.5] + [1.3] * 7)
        with cols[0]:
            if lead["ruolo"] == "AM":
                st.markdown(f"<span class='nome-persona' style='font-weight:600;color:#880e4f;'>"
                           f"{lead['nome']}</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='nome-persona nome-lead'>{lead['nome']}</span>",
                           unsafe_allow_html=True)
        for day_idx in range(7):
            with cols[1 + day_idx]:
                data_key = f"lead_{turno_key}_{lead['nome']}_{day_idx}_{wk_num}"
                current = st.session_state.board.get(data_key, "")
                idx = OPZIONI_LEAD_AM.index(current) if current in OPZIONI_LEAD_AM else 0
                val = st.selectbox(
                    f"l_{lead['nome']}_{day_idx}_{turno_key}_{wk_num}",
                    OPZIONI_LEAD_AM, index=idx,
                    label_visibility="collapsed"
                )
                if val != current:
                    st.session_state.board[data_key] = val
    
    st.markdown("<hr style='margin:4px 0;border-color:#eee;'>", unsafe_allow_html=True)
    
    # ─── AA ───────────────────────────────────────────────────────────────
    for persona in personale:
        cols = st.columns([2.5] + [1.3] * 7)
        with cols[0]:
            st.markdown(f"<span class='nome-persona'>{persona['nome']}</span>",
                       unsafe_allow_html=True)
        for day_idx in range(7):
            with cols[1 + day_idx]:
                data_key = f"aa_{turno_key}_{persona['nome']}_{day_idx}_{wk_num}"
                current = st.session_state.board.get(data_key, "")
                idx = OPZIONI_AA.index(current) if current in OPZIONI_AA else 0
                val = st.selectbox(
                    f"a_{persona['nome']}_{day_idx}_{turno_key}_{wk_num}",
                    OPZIONI_AA, index=idx,
                    label_visibility="collapsed"
                )
                if val != current:
                    st.session_state.board[data_key] = val
    
    # ─── Staffing check ──────────────────────────────────────────────────
    with st.expander(f"📊 Staffing {turno_nome}", expanded=False):
        for day_idx in range(7):
            counts = {}
            for persona in personale:
                key = f"aa_{turno_key}_{persona['nome']}_{day_idx}_{wk_num}"
                val = st.session_state.board.get(key, "")
                if val and val not in ("OFF", "RIPOSO", "SUPPORTO", ""):
                    counts[val] = counts.get(val, 0) + 1
            
            day_label = f"{GIORNI[day_idx]} {week_dates[day_idx].strftime('%d/%m')}"
            status_parts = []
            all_ok = True
            for ruolo, target in staffing.items():
                actual = counts.get(ruolo, 0)
                icon = "✅" if actual >= target else "⚠️"
                if actual < target:
                    all_ok = False
                status_parts.append(f"{ruolo}: {actual}/{target} {icon}")
            
            css_class = "staffing-ok" if all_ok else "staffing-warn"
            st.markdown(
                f"<div class='staffing-box {css_class}'>"
                f"<b>{day_label}</b> — {' &nbsp;|&nbsp; '.join(status_parts)}"
                f"</div>", unsafe_allow_html=True
            )


# ─── Tabs ────────────────────────────────────────────────────────────────────

tab_board, tab_auto, tab_invio = st.tabs(["📋 Board", "🤖 Assegnazione Automatica", "📧 Invio Board"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB BOARD
# ═══════════════════════════════════════════════════════════════════════════════
with tab_board:
    
    # SHIFT A
    render_board(
        "SHIFT A — GATEHOUSE",
        TURNO_A,
        LEAD_AM_A,
        STAFFING_A,
        "A"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # SHIFT B
    render_board(
        "SHIFT B — GATEHOUSE",
        TURNO_B,
        LEAD_AM_B,
        STAFFING_B,
        "B"
    )
    
    # ─── Salva ────────────────────────────────────────────────────────────
    st.divider()
    if st.button("💾 Salva Board", type="primary"):
        save_data({
            "board": st.session_state.board,
            "week_offset": st.session_state.week_offset,
            "last_saved": date.today().isoformat(),
        })
        # Salva anche nella lista settimane salvate
        if "saved_weeks" not in st.session_state:
            st.session_state.saved_weeks = {}
        wk_key = f"Wk{wk_num}"
        st.session_state.saved_weeks[wk_key] = {
            k: v for k, v in st.session_state.board.items() if f"_{wk_num}" in k
        }
        save_data({
            "board": st.session_state.board,
            "week_offset": st.session_state.week_offset,
            "last_saved": date.today().isoformat(),
            "saved_weeks": st.session_state.saved_weeks,
        })
        st.success(f"✅ Board salvata! (Wk{wk_num})")
    
    # ─── Tabs settimane salvate ───────────────────────────────────────────
    saved = load_data()
    saved_weeks = saved.get("saved_weeks", {})
    if saved_weeks:
        st.divider()
        st.markdown("**📁 Settimane salvate:**")
        cols_weeks = st.columns(min(len(saved_weeks), 8))
        for idx, wk_label in enumerate(sorted(saved_weeks.keys(), key=lambda x: int(x.replace("Wk", "")))):
            with cols_weeks[idx % len(cols_weeks)]:
                if st.button(f"📋 {wk_label}", key=f"load_{wk_label}", use_container_width=True):
                    # Carica quella settimana
                    target_wk = int(wk_label.replace("Wk", ""))
                    current_wk = date.today().isocalendar()[1]
                    st.session_state.week_offset = target_wk - current_wk
                    st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# TAB ASSEGNAZIONE AUTOMATICA
# ═══════════════════════════════════════════════════════════════════════════════
with tab_auto:
    st.markdown("### 🤖 Assegnazione Automatica AA")
    
    st.markdown("""
    **Regole applicate:**
    
    **SHIFT A** (Staffing: 1 GH IB, 1 GH OB, 1 YARD IB, 1 YARD OB)
    - **Fiorentini**: alternata YARD IB e YARD OB
    - **Ferrari**: solo GH (IB o OB), max 2 giorni/settimana
    - Altri AA: rotazione su GH IB, GH OB, SUPPORTO o YARD per completare lo staffing
    
    **SHIFT B** (Staffing: 1 GH IB, 1 GH OB, 2 YARD IB, 1 YARD OB)
    - **Gerli**: SOLO YARD IB
    - **Fassoli**: SOLO GH IB
    - **Mikulas / Castagna**: Job rotation (almeno 2 gg YARD, resto GH/SUPPORTO)
    - Restanti: rotazione su ruoli mancanti
    """)
    
    st.divider()
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("**SHIFT A**")
        if st.button("🤖 Assegna Turno A", type="primary", use_container_width=True):
            auto_assign_shift_a("aa_A", wk_num)
            save_data({
                "board": st.session_state.board,
                "week_offset": st.session_state.week_offset,
                "last_saved": date.today().isoformat(),
            })
            st.success("✅ Turno A assegnato automaticamente!")
            st.rerun()
    
    with col_b:
        st.markdown("**SHIFT B**")
        if st.button("🤖 Assegna Turno B", type="primary", use_container_width=True):
            auto_assign_shift_b("aa_B", wk_num)
            save_data({
                "board": st.session_state.board,
                "week_offset": st.session_state.week_offset,
                "last_saved": date.today().isoformat(),
            })
            st.success("✅ Turno B assegnato automaticamente!")
            st.rerun()
    
    st.markdown("")
    
    st.divider()
    if st.button("🗑️ Resetta settimana corrente"):
        keys_to_remove = [k for k in st.session_state.board if f"_{wk_num}" in k]
        for k in keys_to_remove:
            del st.session_state.board[k]
        save_data({
            "board": st.session_state.board,
            "week_offset": st.session_state.week_offset,
        })
        st.success("✅ Settimana resettata!")
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# TAB INVIO BOARD
# ═══════════════════════════════════════════════════════════════════════════════
with tab_invio:
    st.markdown("### 📧 Invio Board / Mail")
    
    st.markdown("""
    Seleziona il giorno da inviare. 
    L'invio comunica a ciascun operatore la propria assegnazione.
    """)
    
    giorno_sel = st.selectbox(
        "📅 Giorno da inviare",
        options=list(range(7)),
        format_func=lambda i: f"{GIORNI[i]} {week_dates[i].strftime('%d/%m/%Y')}",
        key="invio_giorno"
    )
    
    st.divider()
    
    # Anteprima
    st.markdown(f"**Anteprima — {GIORNI[giorno_sel]} {week_dates[giorno_sel].strftime('%d/%m/%Y')}:**")
    
    preview_a = []
    preview_b = []
    
    for persona in TURNO_A:
        key = f"aa_A_{persona['nome']}_{giorno_sel}_{wk_num}"
        val = st.session_state.board.get(key, "")
        if val and val not in ("OFF", "RIPOSO"):
            preview_a.append({"Nome": persona["nome"], "Mansione": val})
    
    for persona in TURNO_B:
        key = f"aa_B_{persona['nome']}_{giorno_sel}_{wk_num}"
        val = st.session_state.board.get(key, "")
        if val and val not in ("OFF", "RIPOSO"):
            preview_b.append({"Nome": persona["nome"], "Mansione": val})
    
    col_prev_a, col_prev_b = st.columns(2)
    with col_prev_a:
        st.markdown("**Turno A:**")
        if preview_a:
            st.dataframe(pd.DataFrame(preview_a), hide_index=True, use_container_width=True)
        else:
            st.info("Nessuna assegnazione Turno A")
    with col_prev_b:
        st.markdown("**Turno B:**")
        if preview_b:
            st.dataframe(pd.DataFrame(preview_b), hide_index=True, use_container_width=True)
        else:
            st.info("Nessuna assegnazione Turno B")
    
    st.divider()
    
    def send_emails_smtp(turno_key, turno_list, lead_list, turno_label):
        """Invia email individuali tramite SMTP Gmail."""
        try:
            sender = st.secrets["email"]["sender"]
            password = st.secrets["email"]["password"]
        except KeyError:
            return 0, ["Email non configurate: aggiungi email.sender e email.password nei Secrets di Streamlit"]
        
        giorno_label = f"{GIORNI[giorno_sel]} {week_dates[giorno_sel].strftime('%d/%m/%Y')}"
        sent = 0
        errors = []
        try:
            recipients = []
            for lead in lead_list:
                nome = lead["nome"]
                key = f"lead_{turno_key}_{nome}_{giorno_sel}_{wk_num}"
                val = st.session_state.board.get(key, "")
                email = EMAIL_MAPPING.get(nome, "")
                if email and val not in ("OFF", "RIPOSO"):
                    mansione = val if val else "IN TURNO"
                    body_text = st.session_state.get(
                        "email_template",
                        "Ciao {nome},\n\nLa tua assegnazione per {giorno}:\n\n  Mansione: {mansione}\n\nBuon turno!\nBoard TOM - MXP5",
                    ).format(nome=nome, mansione=mansione, giorno=giorno_label)
                    recipients.append((email, body_text))

            for persona in turno_list:
                nome = persona["nome"]
                key = f"aa_{turno_key}_{nome}_{giorno_sel}_{wk_num}"
                val = st.session_state.board.get(key, "")
                email = EMAIL_MAPPING.get(nome, "")
                if email and val and val not in ("OFF", "RIPOSO"):
                    first_name = nome.split(",")[1].strip() if "," in nome else nome
                    body_text = st.session_state.get(
                        "email_template",
                        "Ciao {nome},\n\nLa tua assegnazione per {giorno}:\n\n  Mansione: {mansione}\n\nBuon turno!\nBoard TOM - MXP5",
                    ).format(nome=first_name, mansione=val, giorno=giorno_label)
                    recipients.append((email, body_text))

            server = None
            try:
                try:
                    server = smtplib.SMTP_SSL(
                        timeout=30,
                        context=ssl.create_default_context(),
                    )
                    server.connect("smtp.gmail.com", 465)
                except (OSError, smtplib.SMTPException):
                    if server is not None:
                        server.close()
                    server = smtplib.SMTP(timeout=30)
                    server.connect("smtp.gmail.com", 587)
                    server.starttls(context=ssl.create_default_context())

                server.login(sender, password)
                for email, body_text in recipients:
                    msg = MIMEText(body_text)
                    msg["Subject"] = f"Board Gatehouse - {giorno_label}"
                    msg["From"] = sender
                    msg["To"] = email
                    server.sendmail(sender, email, msg.as_string())
                    sent += 1
            finally:
                if server is not None:
                    server.close()
        except Exception as error:
            errors.append(str(error))
        
        return sent, errors
    
    col_inv_a, col_inv_b = st.columns(2)
    with col_inv_a:
        if st.button("📧 Invia Turno A", type="primary", use_container_width=True):
            with st.spinner("Invio email Turno A..."):
                n, errs = send_emails_smtp("A", TURNO_A, LEAD_AM_A, "Turno A")
            if errs:
                st.error(f"Errore: {errs[0]}")
            else:
                st.success(f"✅ {n} email individuali inviate — Turno A")
    with col_inv_b:
        if st.button("📧 Invia Turno B", type="primary", use_container_width=True):
            with st.spinner("Invio email Turno B..."):
                n, errs = send_emails_smtp("B", TURNO_B, LEAD_AM_B, "Turno B")
            if errs:
                st.error(f"Errore: {errs[0]}")
            else:
                st.success(f"✅ {n} email individuali inviate — Turno B")
    
    st.caption("📧 Le email vengono inviate individualmente a ciascun operatore con la propria mansione.")
    
    # ─── Personalizza testo email ─────────────────────────────────────────
    st.divider()
    st.markdown("### ✏️ Personalizza testo email")
    st.caption("Modifica il template dell'email. Usa {nome} per il nome, {mansione} per la mansione, {giorno} per il giorno.")
    
    previous_default_template = "Ciao {nome},\n\nLa tua assegnazione per {giorno}:\n\n  Mansione: {mansione}\n\nBuon turno!\nBoard Gatehouse - MXP5"
    default_template = "Ciao {nome},\n\nLa tua assegnazione per {giorno}:\n\n  Mansione: {mansione}\n\nBuon turno!\nBoard TOM - MXP5"
    
    if "email_template" not in st.session_state or st.session_state.email_template == previous_default_template:
        st.session_state.email_template = default_template
    
    st.session_state.email_template = st.text_area(
        "Template email",
        value=st.session_state.email_template,
        height=200,
        help="Variabili disponibili: {nome}, {mansione}, {giorno}"
    )
    
    if st.button("🔄 Ripristina default"):
        st.session_state.email_template = default_template
        st.rerun()
