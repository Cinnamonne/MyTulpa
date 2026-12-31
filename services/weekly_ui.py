import streamlit as st

from services.database import (
    get_completed_weekly_challenges,
    complete_weekly_challenge
)
from services.tulpa import set_tulpa_mood
from services.weekly import get_weekly_challenge, remaining_days_label
from services.exercise_guides import show_exercise_guide
from services.favorites_ui import show_favorite_button


def show_weekly_challenge(category):

    challenge = get_weekly_challenge(category)
    completed = get_completed_weekly_challenges(
        challenge["week_start"]
    )

    with st.container(border=False, key=f"panel_weekly_{category}"):

        st.markdown(f'#### {challenge["title"]}')

        st.caption(
            f'{challenge["week_start"]:%d.%m.%Y} – '
            f'{challenge["week_end"]:%d.%m.%Y} · 🐾 +{challenge["xp"]} XP'
        )

        st.info(remaining_days_label(challenge))

        if category == "nutrition":

            st.caption(f'⏱️ {challenge["time"]} · 2 porcje')

            ingredients, preparation = st.columns(2)

            ingredients_text = "\n".join(
                f"- {item}" for item in challenge["ingredients"]
            )

            preparation_text = "\n".join(
                f"{i}. {step}"
                for i, step in enumerate(challenge["steps"], 1)
            )

            with ingredients:
                st.markdown("**Składniki**")
                st.markdown(ingredients_text)

            with preparation:
                st.markdown("**Przygotowanie**")
                st.markdown(preparation_text)

            favorite_content = (
                f'Czas: {challenge["time"]}\n\n'
                f"**Składniki:**\n{ingredients_text}\n\n"
                f"**Przygotowanie:**\n{preparation_text}"
            )

        else:

            st.write(challenge["description"])

            if category == "activity":
                show_exercise_guide(challenge["title"])

            with st.expander("Dopasuj wyzwanie do siebie"):
                st.write(challenge["alternative"])

            favorite_content = (
                challenge["description"]
                + "\n\n**Alternatywa:**\n"
                + challenge["alternative"]
            )

        # Zapisywanie do ulubionych
        show_favorite_button(
            category="weekly",
            title=challenge["title"],
            content=favorite_content,
            key=f"favorite_weekly_{category}"
        )

        # Ukończenie wyzwania
        if category in completed:
            st.success("Wyzwanie tygodniowe wykonane!")

        elif st.button(
            "Oznacz wyzwanie jako wykonane",
            key=f"weekly_done_{category}"
        ):
            if complete_weekly_challenge(
                category, challenge["week_start"]
            ):
                set_tulpa_mood("happy")

            st.rerun()