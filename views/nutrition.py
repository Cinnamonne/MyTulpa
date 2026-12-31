import streamlit as st
from services.weekly_ui import show_weekly_challenge
from services.nutrition import get_daily_recipe, get_daily_tip
from services.ai import get_nutrition_advice
from services.tulpa import show_tulpa

from services.inspiration_chat import show_inspiration_chat
from services.favorites_ui import show_favorite_button


st.header("Zdrowe odżywianie")

recipe = get_daily_recipe()
tip = get_daily_tip()


# ZAKŁADKI

tulpa_column, content_column = st.columns([1.2, 3])

with tulpa_column:
    show_tulpa(width=370)

with content_column:
    tab_daily, tab_inspirations, tab_weekly = st.tabs([
        "🥗 Przepis i wiedza",
        "✨ Kulinarne inspiracje",
        "🏆 Wyzwanie tygodniowe"
    ])


# ZAKŁADKA 1 – PRZEPIS I WIEDZA

with tab_daily:

    left, right = st.columns(2)

    with left:
        st.markdown("#### Przepis na dziś")

        with st.container(height=400, border=False, key="panel_recipe"):
            st.markdown(f'**{recipe["title"]}**')
            st.caption(f'⏱️ {recipe["time"]}')

            st.markdown("**Składniki:**")

            st.markdown(
                "\n".join(
                    f"- {ingredient}"
                    for ingredient in recipe["ingredients"]
                )
            )

            st.markdown("**Przygotowanie:**")
            st.write(recipe["preparation"])

            show_favorite_button(
                category="recipe",
                title=recipe["title"],
                content=(
                        f'Czas: {recipe["time"]}\n\n'
                        "**Składniki:**\n"
                        + "\n".join(f"- {item}" for item in recipe["ingredients"])
                        + "\n\n**Przygotowanie:**\n"
                        + recipe["preparation"]
                ),
                key="favorite_daily_recipe"
            )


    with right:
        st.markdown("#### Czy wiesz, że...?")

        with st.container(height=400, border=False, key="panel_nutrition_tip"):
            st.markdown(f'**{tip["title"]}**')
            st.write(tip["description"])
            st.markdown(f'[Źródło – WHO]({tip["url"]})')


# ZAKŁADKA 2 – KULINARNE INSPIRACJE
with tab_inspirations:
    show_inspiration_chat(
        section="nutrition",
        title="Kulinarne inspiracje z Tulpą",
        question="W czym Tulpa może Ci pomóc?",
        placeholder="Np. Chcę przygotować zdrowy obiad...",
        advisor=get_nutrition_advice
    )


# WYZWANIE TYGODNIOWE
with tab_weekly:
    show_weekly_challenge("nutrition")
