import streamlit as st
from services.energy import EnergyExhausted
from services.calendar_pl import get_today
from services.database import (
    get_completed_challenges,
    complete_challenge,
    get_today_checkin,
    get_interests,
    get_daily_ai_challenges,
    save_daily_ai_challenges,
    get_daily_reflection_question,
    get_completed_weekly_challenges
)
from services.tulpa import show_tulpa, set_tulpa_mood
from services.mindset import get_daily_thought, get_daily_mindset_challenge
from services.discovery import get_personalized_materials, get_other_materials
from services.nutrition import get_daily_recipe
from services.activity import get_daily_activity
from services.sleep import get_daily_sleep_activity
from services.weekly import get_weekly_challenge, get_week_start, remaining_days_label
from services.ai import generate_daily_challenges
from services.database import get_user_profile
from services.favorites_ui import show_favorite_button

st.title("MyTulpa")

profile = get_user_profile()
tulpa_name = profile["tulpa_name"]

left, right = st.columns([1, 1])


# LEWA STRONA – MYŚL DNIA I TULPA

with left:

    # Myśl na dziś
    with st.container(key="panel_daily_thought"):
        st.caption("🌿 Myśl na dziś")
        st.markdown(f"*{get_daily_thought()}*")

    # Tulpa
    col1, col2, col3 = st.columns([1, 4, 1])

    with col2:
        show_tulpa(width=360)

    # Dymek wypowiedzi
    with st.container(key="tulpa_speech"):
        st.caption(tulpa_name)
        st.markdown("Cześć! Co dobrego zrobimy dzisiaj dla Ciebie?")


# PRAWA STRONA – CHECK-IN I WYZWANIA

with right:
    st.subheader("Codzienny check-in")

    if get_today_checkin():
        st.success("Dzisiejszy wpis jest już zapisany.")
        st.page_link("views/mindset.py", label="Otwórz dziennik")
    else:
        st.write("Jak się dzisiaj czujesz?")
        st.page_link("views/mindset.py", label="Zrób check-in")

    st.subheader("Dzisiejsze wyzwania")

    completed = get_completed_challenges()
    ai_challenges = get_daily_ai_challenges()

    # Domyślne wyzwania
    challenges = [
        ("walk", "Wybierz się na krótki spacer", 10),
        ("discover", "Dowiedz się czegoś nowego", 15),
        ("relax", "Odpocznij 10 minut bez telefonu", 10)
    ]

    # Wyzwania wygenerowane przez AI
    if isinstance(ai_challenges, list) and len(ai_challenges) == 3:
        challenges = [
            ("ai_daily_1", ai_challenges[0], 10),
            ("ai_daily_2", ai_challenges[1], 15),
            ("ai_daily_3", ai_challenges[2], 10)
        ]
        st.caption("Wyzwania dopasowane przez AI")

    else:
        already_started = any(
            challenge_id in completed
            for challenge_id, _, _ in challenges
        )

        if not already_started:
            if st.button(
                "✨ Dopasuj wyzwania do mnie",
                help="Zapisane zainteresowania zostaną przesłane do Gemini."
            ):
                with st.spinner("Tulpa przygotowuje wyzwania..."):
                    try:
                        generated = generate_daily_challenges(
                            get_interests()
                        )
                        save_daily_ai_challenges(generated)
                        st.rerun()

                    except EnergyExhausted as error:
                        st.warning(str(error))
                    except Exception:
                        st.error(
                            "Nie udało się wygenerować wyzwań. "
                            "Możesz wykonać domyślne."
                        )
        else:
            st.caption(
                "Nowy zestaw AI będzie można wygenerować jutro."
            )

    # Wyświetlanie wyzwań
    for challenge_id, title, points in challenges:

        with st.container(
            border=False,
            key=f"panel_challenge_{challenge_id}"
        ):
            description, action, favorite = st.columns(
                [4, 1.3, 0.6],
                vertical_alignment="center"
            )

            with description:
                st.markdown(f"{title} · **+{points} XP**")

            with action:
                if challenge_id in completed:
                    st.caption("✅ Wykonano")
                else:
                    if st.button("Zrobione", key=challenge_id):
                        complete_challenge(challenge_id, points)
                        set_tulpa_mood("happy")
                        st.rerun()

            with favorite:
                show_favorite_button(
                    category="daily",
                    title=title,
                    key=f"favorite_daily_{challenge_id}",
                    compact=True
                )



# ODKRYWAJ Z TULPĄ – aktualne propozycje z istniejących podstron
st.divider()
st.subheader("Odkrywaj z Tulpą")

today = get_today()
interests = get_interests()
materials = get_personalized_materials(interests) or get_other_materials(interests)

# Rotacja polecanego materiału bez dodatkowego zapytania do AI.
material = materials[today.toordinal() % len(materials)] if materials else None
reflection = get_daily_reflection_question()
week_start = get_week_start(today)
weekly_completed = get_completed_weekly_challenges(week_start)


def show_weekly_preview(category):
    challenge = get_weekly_challenge(category, today)
    st.caption("Wyzwanie tygodniowe · +25 XP")
    st.write(challenge["title"])
    if category in weekly_completed:
        st.caption("✅ Wykonano")
    else:
        st.caption(remaining_days_label(challenge))


second, third, fourth = st.columns(3)

_, first, fifth, _ = st.columns([0.5, 1, 1, 0.5])

with first:
    with st.container(border=False, key="panel_home_discovery"):
        st.markdown("#### 🔎 Rozwój i odkrywanie")
        if material:
            st.caption(material["category"])
            st.write(material["title"])
        else:
            st.write("Odkryj coś nowego.")
        st.page_link("views/development.py", label="Otwórz materiały")

with second:
    with st.container(border=False, key="panel_home_nutrition"):
        st.markdown("#### 🥗 Zdrowe odżywianie")
        st.caption("Przepis na dziś")
        st.write(get_daily_recipe()["title"])
        show_weekly_preview("nutrition")
        st.page_link("views/nutrition.py", label="Otwórz przepisy")

with third:
    with st.container(border=False, key="panel_home_activity"):
        st.markdown("#### 🏃 Aktywność fizyczna")
        st.caption("Aktywność na dziś")
        st.write(get_daily_activity()["title"])
        show_weekly_preview("activity")
        st.page_link("views/activity.py", label="Otwórz aktywności")


with fourth:
    with st.container(border=False, key="panel_home_sleep"):
        st.markdown("#### 🌙 Sen i odpoczynek")
        st.caption("Wieczorna inspiracja")
        st.write(get_daily_sleep_activity()["title"])
        show_weekly_preview("sleep")
        st.page_link("views/sleep.py", label="Otwórz odpoczynek")

with fifth:
    with st.container(border=False, key="panel_home_mindset"):
        st.markdown("#### 🧘 Spokój wewnętrzny i nastawienie")
        if reflection:
            st.caption("Dzisiejsze pytanie do refleksji")
            st.write(reflection)
        else:
            st.caption("Dzisiejsza chwila wyciszenia")
            st.write(get_daily_mindset_challenge())
        st.page_link("views/mindset.py", label="Otwórz refleksje")
