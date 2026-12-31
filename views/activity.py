import streamlit as st
from services.weekly_ui import show_weekly_challenge
from services.activity import get_daily_activity
from services.database import get_completed_challenges, complete_challenge
from services.tulpa import show_tulpa, set_tulpa_mood
from services.ai import get_activity_advice
from services.inspiration_chat import show_inspiration_chat
from services.exercise_guides import show_exercise_guide
from services.favorites_ui import show_favorite_button

st.header("Aktywność fizyczna")

activity = get_daily_activity()
completed = get_completed_challenges()


# ZAKŁADKI

tulpa_column, content_column = st.columns([1.2, 3])

with tulpa_column:
    show_tulpa(width=370)

with content_column:
    tab_daily, tab_motivation, tab_weekly = st.tabs([
        "🏃 Aktywność na dziś",
        "✨ Motywacja z Tulpą",
        "🏆 Wyzwanie tygodniowe"
    ])

# ZAKŁADKA 1 – AKTYWNOŚĆ NA DZIŚ

with tab_daily:

    left, right = st.columns(2)

    with left:
        st.markdown("#### Aktywność na dziś")

        with st.container(height=460, border=False, key="panel_activity"):
            st.markdown(f'**{activity["title"]}**')
            st.write(activity["description"])
            show_exercise_guide(activity["title"])

            with st.expander("Brakuje Ci motywacji?"):
                st.write(activity["alternative"])
                st.info("Pamiętaj, że małe kroki również się liczą.")

            st.caption("🐾 +10 XP")

            show_favorite_button(
                category="activity",
                title=activity["title"],
                content=(
                        activity["description"]
                        + "\n\n**Alternatywa:**\n"
                        + activity["alternative"]
                ),
                key="favorite_daily_activity"
            )

            if "activity_daily" in completed:
                st.success("Wykonano")
            else:
                if st.button("Oznacz jako wykonane"):
                    complete_challenge("activity_daily", 10)
                    set_tulpa_mood("happy")
                    st.rerun()

    with right:
        st.markdown("#### Pamiętaj o ruchu")

        with st.container(height=460, border=False, key="panel_movement"):

            st.info(
                "Spędzasz dużo czasu w pozycji siedzącej? "
                "Zrób krótką przerwę i poruszaj się."
            )

            st.caption(
                "Nawet lekka aktywność może przynosić "
                "korzyści zdrowotne."
            )

            st.markdown(
                "[Źródło – WHO]"
                "(https://www.who.int/publications/i/item/9789240015128)"
            )


# ZAKŁADKA 2 – MOTYWACJA Z TULPĄ
with tab_motivation:
    show_inspiration_chat(
        section="activity",
        title="Tulpa pomoże Ci zacząć",
        question="Co utrudnia Ci dzisiaj aktywność?",
        placeholder="Np. Chcę poprawić mobilność...",
        advisor=get_activity_advice
    )


# WYZWANIE TYGODNIOWE
with tab_weekly:
    show_weekly_challenge("activity")
