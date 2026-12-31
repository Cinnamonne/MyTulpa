import streamlit as st
from services.weekly_ui import show_weekly_challenge
from services.sleep import get_daily_sleep_activity, get_daily_sleep_tip
from services.database import get_completed_challenges, complete_challenge
from services.tulpa import set_tulpa_mood, show_tulpa
from services.ai import get_sleep_advice
from services.inspiration_chat import show_inspiration_chat
from services.creative import (
    CREATIVE_CATEGORIES,
    get_creative_inspiration
)

from services.favorites_ui import show_favorite_button




st.header("Sen i odpoczynek")

activity = get_daily_sleep_activity()
tip = get_daily_sleep_tip()
completed = get_completed_challenges()


# ZAKŁADKI

tab_daily, tab_creative, tab_support, tab_weekly = st.tabs([
    "🌙 Sen i regeneracja",
    "🎨 Twórczy odpoczynek",
    "✨ Wsparcie Tulpy",
    "🏆 Wyzwanie tygodniowe"
])


# ZAKŁADKA 1 – SEN I REGENERACJA

with tab_daily:

    left, right = st.columns(2)

    with left:
        st.markdown("#### Wieczorna inspiracja")

        with st.container(height=460, border=False, key="panel_sleep"):
            st.markdown(f'**{activity["title"]}**')
            st.write(activity["description"])
            st.caption("🐾 +10 XP")
            show_favorite_button(
                category="sleep",
                title=activity["title"],
                content=activity["description"],
                key="favorite_daily_sleep"
            )


            if "sleep_daily" in completed:
                st.success("Wykonano")
            else:
                if st.button("Oznacz jako wykonane"):
                    complete_challenge("sleep_daily", 10)
                    set_tulpa_mood("sleeping")
                    st.rerun()

            st.divider()

            st.markdown("#### Czy wiesz, że...?")
            st.write(tip)

            st.markdown(
                "[Źródło – CDC](https://www.cdc.gov/sleep/about/)"
            )

    with right:
        st.markdown("#### Chwila dla siebie")

        with st.container(height=460, border=False, key="panel_rest"):
            # Na tym ekranie Tulpa zawsze odpoczywa.
            show_tulpa(width=320, mood="sleeping")

            st.info(
                "Pamiętaj, że odpoczynek jest ważną "
                "częścią dbania o siebie."
            )





# ZAKŁADKA – TWÓRCZY ODPOCZYNEK

with tab_creative:

    st.subheader("Twórczy odpoczynek")

    st.write(
        "Rozbudź wyobraźnię i znajdź przyjemność "
        "w kreatywnym spędzaniu czasu."
    )

    category = st.selectbox(
        "Na co masz dzisiaj ochotę?",
        CREATIVE_CATEGORIES,
        key="creative_category"
    )

    if "creative_results" not in st.session_state:
        st.session_state["creative_results"] = {}

    if st.button(
        "✨ Zainspiruj mnie",
        key="generate_creative",
        help="Gemini wykorzysta Twoje zapisane zainteresowania."
    ):
        with st.spinner("Tulpa szuka inspiracji..."):

            inspiration, generated_by_ai = get_creative_inspiration(
                category
            )

            st.session_state["creative_results"][category] = (
                inspiration,
                generated_by_ai
            )

    result = st.session_state["creative_results"].get(category)

    if result:
        inspiration, generated_by_ai = result

        with st.container(key="panel_creative_inspiration"):

            st.markdown("#### 🌿 Twoja inspiracja")

            st.markdown(inspiration)
            show_favorite_button(
                category="creative",
                title=category,
                content=inspiration,
                key="favorite_creative"
            )

            if generated_by_ai:
                st.caption("Inspiracja przygotowana przez AI")
            else:
                st.caption("Inspiracja z gotowej listy")




# ZAKŁADKA 2 – WSPARCIE TULPY
with tab_support:
    show_inspiration_chat(
        section="sleep",
        title="Zadbaj o odpoczynek z Tulpą",
        question="Co utrudnia Ci sen lub odpoczynek?",
        placeholder="Np. Mam trudności z wyciszeniem...",
        advisor=get_sleep_advice
    )


# WYZWANIE TYGODNIOWE
with tab_weekly:
    show_weekly_challenge("sleep")
