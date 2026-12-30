import time

import streamlit as st

from services.database import init_db, get_user_profile
from services.tulpa import get_bond_name

from services.energy import show_energy
from services.auth import require_login, logout


import base64
from pathlib import Path
from io import BytesIO
from PIL import Image



st.set_page_config(
    page_title="MyTulpa",
    page_icon="🌿",
    layout="wide"
)




@st.cache_data(show_spinner=False)
def get_background():
    path = Path(__file__).parent / "assets/background.png"

    with Image.open(path) as image:
        image.thumbnail((1600, 900))

        with BytesIO() as buffer:
            image.convert("RGB").save(
                buffer, format="WEBP", quality=85
            )

            return "data:image/webp;base64," + base64.b64encode(
                buffer.getvalue()
            ).decode("ascii")




st.html("""
<style>

[data-testid="stAppViewContainer"] {
    background-image: url("/app/static/background.png");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}

[data-testid="stHeader"] {
    background-color: transparent;
}

[data-testid="stMain"] {
    background-color: transparent;
}


/* Menu boczne */
[data-testid="stSidebar"] {
    background: linear-gradient(
        160deg,
        #24382D,
        #101E17
    );
    border-right: 3px solid rgba(201, 180, 130, 0.25);
}

/* Elementy nawigacji */
[data-testid="stSidebarNavLink"] {
    border-radius: 8px;
    transition: background-color 0.2s ease;
}

/* Najechanie kursorem */
[data-testid="stSidebarNavLink"]:hover {
    background-color: rgba(135, 185, 154, 0.15);
}

/* Aktualnie wybrany ekran */
[data-testid="stSidebarNavLink"][aria-current="page"] {
    background-color: rgba(135, 185, 154, 0.22);
    color: #E4CE9A;
}


/* Przyciski */
[data-testid="stButton"] > button,
[data-testid="stFormSubmitButton"] > button {
    background-color: #293E32;
    color: #E9EEE6;
    border: 3px solid rgba(201, 180, 130, 0.4);
    border-radius: 10px;
    transition: all 0.2s ease;
}

/* Najechanie kursorem na przycisk */
[data-testid="stButton"] > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #3A5243;
    border-color: #D1BA85;
    color: #F0DBA8;
}

/* Formularze */
[data-testid="stForm"] {
    background-color: rgba(25, 40, 32, 0.8);
    border-radius: 12px;
    border-color: rgba(201, 180, 130, 0.25);
}

/* Rozwijane sekcje */
[data-testid="stExpander"] details {
    background-color: rgba(25, 40, 32, 0.75);
    border-radius: 10px;
    border-color: rgba(201, 180, 130, 0.25);
}

/* Aktywna zakładka */
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #E4CE9A;
}


/* Panele z treścią */
[class*="st-key-panel_"] {
    background-color: rgba(25, 40, 32, 0.85);
    border: 3px solid rgba(201, 180, 130, 0.35);
    border-radius: 14px;
    padding: 12px;
    box-sizing: border-box;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}


/* Wyśrodkowanie grafiki na ekranie Moja Tulpa */
.st-key-center_tulpa [data-testid="stImage"] {
    display: flex;
    flex-direction: column;
    align-items: center;
}
.st-key-center_tulpa [data-testid="stImage"] img {
    margin-left: auto;
    margin-right: auto;
}

/* Wyśrodkowane statystyki na ekranie Moja Tulpa */
.st-key-panel_profile {
    text-align: center;
}
.st-key-panel_profile [data-testid="stMetric"] {
    text-align: center;
    align-items: center;
}
.st-key-panel_profile [data-testid="stMetricLabel"] {
    justify-content: center;
    width: 100%;
}
.st-key-panel_profile [data-testid="stMetricValue"] {
    width: 100%;
    text-align: center;
}
.st-key-panel_profile [data-testid="stHeading"] {
    text-align: center;
}


/* Dymek wypowiedzi Tulpy */
[class*="st-key-tulpa_speech"] {
    position: relative;
    background-color: #293E32;
    border: 3px solid rgba(201, 180, 130, 0.5);
    border-radius: 20px;
    padding: 12px 20px;
    text-align: center;
}

[class*="st-key-tulpa_speech"]::before {
    content: "";
    position: absolute;
    top: -12px;
    left: calc(50% - 10px);
    width: 18px;
    height: 18px;
    background-color: #293E32;
    border-top: 3px solid rgba(201, 180, 130, 0.5);
    border-left: 3px solid rgba(201, 180, 130, 0.5);
    transform: rotate(45deg);
}

/* Myśl na dziś */
.st-key-panel_daily_thought {
    text-align: center;
    font-style: italic;
}


/* Kompaktowe kafelki dzisiejszych wyzwań */
[class*="st-key-panel_challenge_"] {
    padding: 5px 12px;
    border-radius: 10px;
}

[class*="st-key-panel_challenge_"] [data-testid="stVerticalBlock"] {
    gap: 0.2rem;
}


</style>


""".replace("/app/static/background.png", get_background()))



user = require_login()
if st.session_state.get("_profile_ready") != str(user.id):
    init_db()
    st.session_state["_profile_ready"] = str(user.id)


# Definicja ekranów aplikacji
pages = [
    st.Page("views/home.py", title="Strona główna", icon="🏠"),
    st.Page("views/chat.py", title="Rozmowa z Tulpą", icon="💬"),
    st.Page("views/development.py", title="Rozwój i odkrywanie", icon="🔎"),
    st.Page("views/nutrition.py", title="Zdrowe odżywianie", icon="🥗"),
    st.Page("views/activity.py", title="Aktywność fizyczna", icon="🏃"),
    st.Page("views/sleep.py", title="Sen i odpoczynek", icon="🌙"),
    st.Page("views/mindset.py", title="Spokój wewnętrzny i nastawienie", icon="🧘"),
    st.Page("views/my_tulpa.py", title="Moja Tulpa", icon="🐾")
]

navigation = st.navigation(pages)


def show_sidebar_profile():
    profile = get_user_profile()
    xp = profile["experience_points"]
    level = xp // 100 + 1
    progress = xp % 100

    st.markdown("### 🌿 MyTulpa")
    st.markdown(f"**Poziom więzi: {level}**")
    st.caption(get_bond_name(level))
    st.progress(progress / 100)
    st.caption(f"{progress}/100 XP do kolejnego poziomu")
    st.markdown(f"🐾 **Łącznie: {xp} XP**")
    show_energy()


def reset_reminder():
    st.session_state["next_break"] = (
        time.monotonic() + st.session_state["break_interval"] * 60
    )
    st.session_state["reminder_shown"] = False


def reminder_title(due):
    # Tylko stałe napisy. Nie przekazujemy do skryptu danych użytkownika.
    if due:
        st.html(
            '<script>document.title = "🔔 MyTulpa – czas na przerwę!";</script>',
            unsafe_allow_javascript=True,
        )
    else:
        st.html(
            """<script>
            if (document.title.startsWith("🔔 MyTulpa")) {
                document.title = "MyTulpa";
            }
            </script>""",
            unsafe_allow_javascript=True,
        )


@st.fragment(run_every="5s")
def check_reminder():
    # Fragment działa tylko przy włączonym przypomnieniu, bez bazy i grafik.
    due = time.monotonic() >= st.session_state["next_break"]
    if due:
        if not st.session_state.get("reminder_shown", False):
            st.toast(
                "Czas na krótką przerwę! Wstań i poruszaj się.",
                icon="🌿",
                duration="long",
            )
            st.session_state["reminder_shown"] = True
        st.warning("🌿 Czas na przerwę!")
        st.button("Rozumiem", on_click=reset_reminder)
        reminder_title(True)
    elif st.session_state.pop("_reset_title", False):
        reminder_title(False)
    st.session_state["_reset_title"] = due


def show_reminders():
    with st.expander("🔔 Przypomnienia"):
        enabled = st.toggle(
            "Przypominaj o przerwach", key="break_reminder_enabled"
        )
        interval = st.selectbox(
            "Przypominaj co", [1, 15, 30, 45, 60], index=2,
            format_func=lambda value: f"{value} min",
            key="break_minutes", disabled=not enabled,
        )

    if enabled:
        if ("next_break" not in st.session_state
                or st.session_state.get("break_interval") != interval):
            st.session_state["break_interval"] = interval
            reset_reminder()
        check_reminder()
    else:
        st.session_state.pop("next_break", None)
        st.session_state.pop("reminder_shown", None)
        if st.session_state.pop("_reset_title", False):
            reminder_title(False)


with st.sidebar:
    profile_slot = st.container()
    st.divider()
    show_reminders()
    st.divider()
    st.caption(f"Zalogowano jako: {user.email}")
    if st.button("Wyloguj się", width="stretch"):
        logout()

navigation.run()

# Odczyt po akcjach użytkownika, np. po zapisie refleksji lub odpowiedzi AI.
with profile_slot:
    show_sidebar_profile()
