
# milestone_quiz.py
# Streamlit app: 200-item board-style quiz split into four 50-item modules (50 items each).
# Single file; no external JSON needed. Balanced answer rotation across A/B/C/D.
# Ready for Streamlit Cloud or local use.

import streamlit as st
from dataclasses import dataclass
from typing import List, Dict
import random

@dataclass
class Question:
    id: int
    stem: str
    choices: List[str]
    answer: int   # 0=A, 1=B, 2=C, 3=D
    tags: List[str]
    source: str

SOURCE = "Pediatric Board Exam Style Question Bank"

def rotate_choices(choices: List[str], correct_index: int, target_letter_index: int):
    """Rotate choices so the correct answer lands at target_letter_index (0=A..3=D)."""
    shift = (correct_index - target_letter_index) % 4
    rotated = choices[shift:] + choices[:shift]
    new_correct = (correct_index - shift) % 4
    return rotated, new_correct

def month_label(mo: float) -> str:
    if mo < 12:
        return f"{int(mo)} months" if mo == int(mo) else f"{mo:.1f} months"
    yrs = mo/12.0
    return f"{int(yrs)} years" if yrs == int(yrs) else f"{yrs:.1f} years"

def milestone_age_q(qid: int, skill: str, correct_age_mo: float, distractors_mo: List[float], target_letter_index: int):
    stem = f"At what age does a child typically {skill}?"
    base = [month_label(x) for x in distractors_mo]
    corr = month_label(correct_age_mo)
    if corr not in base:
        base[0] = corr
    correct_index = base.index(corr)
    final_choices, new_correct = rotate_choices(base, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["milestones"], SOURCE)

def immunization_school_entry_q(qid: int, target_letter_index: int):
    stem = "A 4–6-year-old is due for school-entry vaccines. Which set is correct?"
    choices = [
        "MMR #2, DTaP #5, IPV #4",
        "Hep A #2, Hib booster, PCV13 booster",
        "Varicella #3, HPV #1",
        "Tdap, Hep B booster",
    ]
    correct_index = 0
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["immunization"], SOURCE)

def immunization_contra_q(qid: int, target_letter_index: int):
    stem = "Which vaccine is contraindicated in a severely immunocompromised child?"
    choices = ["IPV", "Hepatitis B", "MMR", "DTaP"]
    correct_index = 2  # MMR (live)
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["immunization"], SOURCE)

def mmr_outbreak_timing_q(qid: int, target_letter_index: int):
    stem = "A child received MMR at 9 months due to an outbreak. When should routine doses be given next?"
    choices = [
        "At 12 months and again at 4–6 years",
        "At 15 months only",
        "At 2 years only",
        "No further doses required",
    ]
    correct_index = 0
    final_choices, new_correct = rotate_choices(choices, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["immunization"], SOURCE)

def amox_dose_q(qid: int, weight_kg: float, target_letter_index: int):
    dose = 90  # mg/kg/day
    divisions = 2
    total = int(round(weight_kg * dose))
    stem = (f"A {weight_kg:.1f}-kg child requires amoxicillin at {dose} mg/kg/day "
            f"in {divisions} divided doses. What is the total daily dose?")
    options = [int(total*0.5), total, int(total*0.83), int(total*1.11)]
    labels = [f"{v} mg" for v in options]
    correct_index = labels.index(f"{total} mg")
    final_choices, new_correct = rotate_choices(labels, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["computation", "pharmacology"], SOURCE)

def weight_growth_q(qid: int, birth_wt: float, months: int, target_letter_index: int):
    if months <= 5:
        expected = round(birth_wt * 2, 1)
        stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~doubles) is:"
    else:
        expected = round(birth_wt * 3, 1)
        stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~triples by 12 mo) is:"
    vals = [round(expected + d, 1) for d in (-1.5, 0.0, 1.0, -0.7)]
    labels = [f"{v} kg" for v in vals]
    correct_index = vals.index(expected)
    final_choices, new_correct = rotate_choices(labels, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["computation", "growth"], SOURCE)

def corrected_age_q(qid: int, ga_weeks: int, chrono_months: float, target_letter_index: int):
    prem_w = 40 - ga_weeks
    corrected = round((chrono_months - prem_w/4.0)*2)/2
    opts = [corrected, corrected-0.5, corrected+0.5, max(0.5, corrected-1.0)]
    labels = [month_label(x) for x in opts]
    correct_index = labels.index(month_label(corrected))
    stem = (f"Infant born at {ga_weeks} weeks’ gestation is now {month_label(chrono_months)} (chronological). "
            f"Corrected age is closest to:")
    final_choices, new_correct = rotate_choices(labels, correct_index, target_letter_index)
    return Question(qid, stem, final_choices, new_correct, ["computation", "growth"], SOURCE)

# ------------------------------
# Build exactly 200 items
# ------------------------------

QUESTIONS: List[Question] = []
qid = 1

# A) Milestones — 20 skills x 4 rotations = 80
skills = [
    ("achieve a social smile", 2, [1, 2, 4, 6]),
    ("coo", 2, [1, 2, 3, 6]),
    ("roll front to back", 4, [2, 4, 6, 8]),
    ("roll back to front", 5, [4, 5, 6, 9]),
    ("sit without support", 6, [4, 6, 9, 12]),
    ("pull to stand", 9, [6, 9, 12, 15]),
    ("cruise along furniture", 10, [8, 10, 12, 15]),
    ("walk independently", 13, [9, 12, 13, 18]),
    ("run", 18, [12, 15, 18, 24]),
    ("use a pincer grasp", 10, [6, 9, 10, 12]),
    ("scribble spontaneously", 18, [12, 15, 18, 24]),
    ("stack a 6-cube tower", 24, [18, 24, 30, 36]),
    ("copy a circle", 36, [24, 36, 42, 48]),
    ("copy a cross", 42, [36, 42, 48, 54]),
    ("copy a square", 48, [36, 42, 48, 60]),
    ("copy a triangle", 60, [48, 54, 60, 72]),
    ("ride a tricycle", 36, [24, 36, 48, 60]),
    ("hop on one foot", 48, [36, 48, 54, 60]),
    ("skip", 60, [48, 54, 60, 72]),
    ("show stranger anxiety", 7, [4, 7, 12, 18]),
]
for i in range(80):
    skill, corr, distractors = skills[i % len(skills)]
    QUESTIONS.append(milestone_age_q(qid, skill, corr, distractors, i % 4))
    qid += 1

# B) Immunization — (40 + 40 + 20) = 100
for i in range(40):
    QUESTIONS.append(immunization_school_entry_q(qid, i % 4)); qid += 1
for i in range(40):
    QUESTIONS.append(immunization_contra_q(qid, i % 4)); qid += 1
for i in range(20):
    QUESTIONS.append(mmr_outbreak_timing_q(qid, i % 4)); qid += 1

# C) Computations — 20 items
weights = [10.0, 11.5, 12.0, 13.0, 14.0, 15.5, 16.0, 18.0]
for i, w in enumerate(weights[:8]):  # 8 amox
    QUESTIONS.append(amox_dose_q(qid, w, i % 4)); qid += 1

# weight growth 8
bw_list = [2.8, 3.0, 3.2, 3.4]
months_list = [4, 5, 12, 12]  # two double, two triple
idx = 0
for bw in bw_list:
    for m in months_list:
        QUESTIONS.append(weight_growth_q(qid, bw, m, idx % 4)); qid += 1; idx += 1

# corrected age 4
ga_list = [28, 30, 32, 34]
chrono_list = [4, 6, 9, 12]
for i, (ga, cm) in enumerate(zip(ga_list, chrono_list)):
    QUESTIONS.append(corrected_age_q(qid, ga, cm, i % 4)); qid += 1

# Ensure length is exactly 200
if len(QUESTIONS) != 200:
    # backfill with extra milestone variants if ever short
    needed = 200 - len(QUESTIONS)
    for i in range(needed):
        QUESTIONS.append(milestone_age_q(qid, "point to share interest", 18, [12, 15, 18, 24], i % 4))
        qid += 1

# ------------------------------
# Modules (4 x 50) + All
# ------------------------------
MODULES: Dict[str, List[Question]] = {
    "Module 1 (Q1–50)": QUESTIONS[:50],
    "Module 2 (Q51–100)": QUESTIONS[50:100],
    "Module 3 (Q101–150)": QUESTIONS[100:150],
    "Module 4 (Q151–200)": QUESTIONS[150:200],
    "All (200 items)": QUESTIONS
}

# ------------------------------
# UI helpers
# ------------------------------
def init_state():
    if "module" not in st.session_state:
        st.session_state.module = "Module 1 (Q1–50)"
    if "order" not in st.session_state:
        st.session_state.order = list(range(len(MODULES[st.session_state.module])))
    if "current" not in st.session_state:
        st.session_state.current = 0
    if "correct" not in st.session_state:
        st.session_state.correct = 0
    if "attempted" not in st.session_state:
        st.session_state.attempted = 0
    if "answered" not in st.session_state:
        st.session_state.answered = {}
    if "missed" not in st.session_state:
        st.session_state.missed = {}
    if "review_mode" not in st.session_state:
        st.session_state.review_mode = False
    if "shuffle" not in st.session_state:
        st.session_state.shuffle = False

def reset_quiz():
    bank = MODULES[st.session_state.module]
    st.session_state.order = list(range(len(bank)))
    if st.session_state.shuffle:
        random.shuffle(st.session_state.order)
    st.session_state.current = 0
    st.session_state.correct = 0
    st.session_state.attempted = 0
    st.session_state.answered = {}
    st.session_state.missed = {}
    st.session_state.review_mode = False

def current_question() -> Question:
    bank = MODULES[st.session_state.module]
    idx = st.session_state.order[st.session_state.current]
    return bank[idx]

def apply_style():
    st.markdown(
        """
        <style>
        div.block-container {max-width: 900px;}
        .stButton>button {border-radius: 10px; padding: 0.6rem 1rem;}
        .pill {display:inline-block; padding: 2px 8px; border-radius: 999px; background: #f1f5f9; margin-right:6px; font-size:.8rem;}
        @media (prefers-color-scheme: dark) { .pill { background: #111827; color: #e5e7eb; } }
        </style>
        """,
        unsafe_allow_html=True
    )

def sidebar_controls():
    with st.sidebar:
        st.header("Settings")
        module = st.selectbox("Module", list(MODULES.keys()), index=list(MODULES.keys()).index(st.session_state.module))
        if module != st.session_state.module:
            st.session_state.module = module
            reset_quiz()

        st.session_state.shuffle = st.checkbox("Shuffle questions", value=st.session_state.shuffle)
        if st.button("Restart"):
            reset_quiz()

        st.divider()
        ratio = f"{st.session_state.correct}/{st.session_state.attempted}" if st.session_state.attempted else "0/0"
        st.metric("Score", ratio)

        if st.session_state.missed:
            if st.button("Review missed"):
                st.session_state.review_mode = True

def run_question():
    q = current_question()
    st.subheader(f"Question {st.session_state.current + 1} of {len(MODULES[st.session_state.module])}")
    st.progress((st.session_state.current + 1) / len(MODULES[st.session_state.module]))
    st.write(q.stem)
    if q.tags:
        st.markdown(" ".join([f"<span class='pill'>{t}</span>" for t in q.tags]), unsafe_allow_html=True)

    key = f"choice_{q.id}"
    choice = st.radio("Select one answer", q.choices, index=None, key=key)

    if st.button("Submit", use_container_width=True):
        if choice is None:
            st.warning("Please choose an answer.")
            return
        if q.id in st.session_state.answered:
            st.info("Already answered. Use Next to move on.")
            return

        selected = q.choices.index(choice)
        st.session_state.answered[q.id] = selected
        st.session_state.attempted += 1
        if selected == q.answer:
            st.session_state.correct += 1
            st.success("✅ Correct")
        else:
            st.session_state.missed[q.id] = q
            st.error(f"❌ Incorrect. Correct answer: **{q.choices[q.answer]}**")

        with st.expander("Explanation / Source"):
            st.write("Derived from common boards-style facts in pediatrics (milestones, immunization schedules, dosing, growth).")
            st.caption(f"Source: {q.source}")

    cols = st.columns(2)
    with cols[0]:
        if st.session_state.current > 0 and st.button("◀️ Previous"):
            st.session_state.current -= 1
    with cols[1]:
        if st.session_state.current < len(MODULES[st.session_state.module]) - 1 and st.button("Next ▶️"):
            st.session_state.current += 1

def review_missed():
    st.subheader("Review missed items")
    if not st.session_state.missed:
        st.info("Nothing to review yet.")
        return
    for q in st.session_state.missed.values():
        st.markdown("---")
        st.write(f"**{q.stem}**")
        st.write(f"✅ **Answer:** {q.choices[q.answer]}")
        st.caption(f"Tags: {', '.join(q.tags)} • Source: {q.source}")

def main():
    st.set_page_config(page_title="Milestone Quiz (200 items)", page_icon="🩺", layout="centered")
    apply_style()
    init_state()

    st.title("Milestone Quiz")
    st.caption("Single Best Answer • Instant feedback • 200 items • Split into four 50-item modules")
    sidebar_controls()

    if st.session_state.review_mode:
        review_missed()
    else:
        run_question()

if __name__ == "__main__":
    main()
