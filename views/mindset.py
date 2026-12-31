import streamlit as st
from services.energy import EnergyExhausted
import pandas as pd
import altair as alt

from services.calendar_pl import get_today

from services.database import (
    get_today_checkin,
    get_checkin_history,
    save_checkin,
    get_reflection,
    save_reflection,
    get_reflection_history,
    get_completed_challenges,
    complete_challenge
)

from services.tulpa import show_tulpa, set_tulpa_mood

from services.mindset import (
    get_daily_thought,
    get_daily_reflection,
    get_daily_mindset_challenge
)

from services.ai import analyze_checkins


from services.database import delete_checkin, delete_reflection
from services.favorites_ui import show_favorite_button

st.header("Spokój wewnętrzny i nastawienie")

st.caption("Myśl na dziś")
st.info(get_daily_thought())


MOODS = {
    1: "😞 Bardzo słabe",
    2: "🙁 Słabe",
    3: "😐 Neutralne",
    4: "🙂 Dobre",
    5: "😄 Bardzo dobre"
}

ACTIVITIES = [
    "Ruch lub spacer",
    "Gotowanie",
    "Nauka lub rozwijanie zainteresowań",
    "Praca lub studia",
    "Spotkanie z bliskimi",
    "Odpoczynek",
    "Czas na świeżym powietrzu",
    "Korzystanie z mediów społecznościowych",
    "Inne"
]


# ZAKŁADKI

tab_daily, tab_checkin, tab_journal, tab_analysis = st.tabs([
    "🌿 Chwila dla siebie",
    "☀️ Check-in",
    "📖 Dzienniki",
    "📊 Analiza"
])


# ZAKŁADKA 1 – CHWILA DLA SIEBIE

with tab_daily:

    left, right = st.columns(2)

    with left:
        st.markdown("#### Refleksja i wdzięczność")

        with st.container(height=440, border=False, key="panel_reflection"):

            question = get_daily_reflection()
            source_id = f"mindset:{get_today().isoformat()}"
            existing = get_reflection(source_id)

            show_favorite_button(
                category="reflection",
                title=question,
                key="favorite_daily_reflection"
            )

            with st.form("mindset_reflection_form"):
                st.write(question)

                reflection = st.text_area(
                    "Twoje przemyślenia",
                    value=existing or "",
                    height=100
                )

                st.caption("Pierwsza refleksja: +10 XP")

                if st.form_submit_button("Zapisz refleksję"):
                    if reflection.strip():

                        is_new = save_reflection(
                            source_id,
                            "Spokój wewnętrzny i nastawienie",
                            question,
                            reflection.strip()
                        )

                        set_tulpa_mood("thoughtful")

                        if is_new:
                            st.success("Zapisano! +10 XP")
                        else:
                            st.success("Zaktualizowano refleksję.")

                    else:
                        st.warning("Wprowadź swoje przemyślenia.")

    with right:
        st.markdown("#### Chwila wyciszenia")

        with st.container(height=440, border=False, key="panel_calm"):

            show_tulpa(width=245, mood="calm")

            st.write(get_daily_mindset_challenge())
            st.caption("🐾 +5 XP")

            if "mindset_daily" in get_completed_challenges():
                st.success("Wykonano")
            else:
                if st.button("Oznacz jako wykonane"):
                    complete_challenge("mindset_daily", 5)
                    set_tulpa_mood("calm")
                    st.rerun()

            st.page_link(
                "views/chat.py",
                label="Porozmawiaj z Tulpą",
                icon="💬"
            )


# ZAKŁADKA 2 – CODZIENNY CHECK-IN

with tab_checkin:

    left, right = st.columns([2, 1])

    today = get_today_checkin()

    with left:
        st.markdown("#### Codzienny check-in")

        if today:
            st.caption(
                "Dzisiejszy wpis jest zapisany. "
                "Możesz go zaktualizować."
            )

        with st.container(height=460, border=False, key="panel_checkin"):

            with st.form("daily_checkin"):

                mood = st.radio(
                    "Jak oceniasz swoje samopoczucie?",
                    options=list(MOODS),
                    format_func=lambda value: MOODS[value],
                    index=today["mood"] - 1 if today else None,
                    horizontal=True
                )

                activities = st.multiselect(
                    "Co dzisiaj robiłaś lub robiłeś?",
                    ACTIVITIES,
                    default=today["activities"] if today else []
                )

                notes = st.text_area(
                    "Dodatkowe przemyślenia (opcjonalnie)",
                    value=today["notes"] if today else "",
                    height=80
                )

                st.caption("Za pierwszy zapis w danym dniu: +5 XP")

                submitted = st.form_submit_button("Zapisz wpis")

    with right:
        st.markdown("#### Tulpa")

        with st.container(height=460, border=False, key="panel_checkin_tulpa"):

            if submitted and mood is not None:

                new_entry = save_checkin(
                    mood, activities, notes
                )

                # Usunięcie nieaktualnej analizy
                st.session_state.pop("checkin_analysis", None)

                if mood <= 2:
                    set_tulpa_mood("calm")
                    message = (
                        "Dziękuję, że się zatrzymujesz. "
                        "Daj sobie tyle przestrzeni, ile potrzebujesz."
                    )

                elif mood >= 4:
                    set_tulpa_mood("happy")
                    message = (
                        "Miło, że dzielisz się swoim dniem. "
                        "Ciesz się tym, co było dla Ciebie dobre."
                    )

                else:
                    set_tulpa_mood("thoughtful")
                    message = (
                        "Każdy dzień jest trochę inny. "
                        "Dobrze, że poświęcasz chwilę na refleksję."
                    )

                show_tulpa(width=285)
                st.write(message)

                st.success(
                    "Zapisano wpis! +5 XP"
                    if new_entry
                    else "Zaktualizowano wpis."
                )

            else:
                show_tulpa(width=285, mood="default")

                st.write(
                    "Zatrzymaj się na chwilę. "
                    "Jak się dzisiaj czujesz?"
                )

                if submitted:
                    st.warning("Wybierz samopoczucie.")


def visible_entries(rows, key):
    # Nie tworzymy setek formularzy usuwania przy otwieraniu widoku.
    per_page = 20
    pages = (len(rows) + per_page - 1) // per_page
    if pages <= 1:
        return rows
    page = st.selectbox("Strona dziennika", range(1, pages + 1), key=key)
    start = (page - 1) * per_page
    return rows[start:start + per_page]


# ZAKŁADKA 3 – DZIENNIKI

with tab_journal:

    left, right = st.columns(2)

    with left:
        st.markdown("#### Aktywność i samopoczucie")

        history = get_checkin_history()

        with st.container(height=400, border=False, key="panel_journal"):

            if not history:
                st.info("Tutaj pojawią się Twoje zapisane wpisy.")

            else:
                for entry in visible_entries(history, "checkins_page"):

                    with st.expander(
                        f'{entry["entry_date"]} — '
                        f'{MOODS[entry["mood"]]}'
                    ):

                        st.markdown("**Aktywności**")

                        st.write(
                            ", ".join(entry["activities"])
                            or "Nie dodano aktywności."
                        )

                        if entry["notes"]:
                            st.markdown("**Notatka**")
                            st.write(entry["notes"])


                        with st.popover("🗑️ Usuń wpis"):
                            st.warning("Czy na pewno chcesz usunąć ten wpis?")

                            if st.button(
                                "Potwierdź usunięcie",
                                key=f'delete_checkin_{entry["entry_date"]}'
                            ):
                                delete_checkin(entry["entry_date"])
                                st.session_state.pop("checkin_analysis", None)
                                st.rerun()


    with right:
        st.markdown("#### Dziennik refleksji")

        reflections = get_reflection_history()

        with st.container(height=400, border=False, key="panel_reflection_history"):

            if not reflections:
                st.info("Tutaj pojawią się Twoje zapisane refleksje.")

            else:
                for entry in visible_entries(reflections, "reflections_page"):

                    with st.expander(
                        f'{entry["reflection_date"]} — '
                        f'{entry["title"]}'
                    ):
                        st.caption(entry["section"])
                        st.write(entry["content"])

                        with st.popover("🗑️ Usuń refleksję"):
                            st.warning("Czy na pewno chcesz usunąć tę refleksję?")

                            if st.button(
                                "Potwierdź usunięcie",
                                key=f'delete_reflection_{entry["source_id"]}'
                            ):
                                delete_reflection(entry["source_id"])
                                st.rerun()


# ZAKŁADKA 4 – ANALIZA SAMOPOCZUCIA

with tab_analysis:

    left, right = st.columns(2)

    with left:
        st.markdown("#### Wykres samopoczucia")

        with st.container(height=400, border=False, key="panel_chart"):

            if history:

                chart_data = pd.DataFrame(history, columns=["entry_date", "mood"])

                chart_data["entry_date"] = pd.to_datetime(
                    chart_data["entry_date"]
                )

                chart_data = chart_data.sort_values("entry_date")

                chart_data = chart_data.rename(columns={
                    "entry_date": "Data",
                    "mood": "Samopoczucie"
                })

                chart = alt.Chart(chart_data).mark_line(
                    point=True,
                    color="#81B29A"
                ).encode(
                    x=alt.X("Data:T"),
                    y=alt.Y(
                        "Samopoczucie:Q",
                        scale=alt.Scale(domain=[1, 5]),
                        axis=alt.Axis(values=[1, 2, 3, 4, 5])
                    ),
                    tooltip=["Data:T", "Samopoczucie:Q"]
                ).properties(height=250)

                st.altair_chart(chart, width="stretch")

                st.caption("Samopoczucie w skali od 1 do 5.")

            else:
                st.info("Dodaj pierwszy wpis w dzienniku.")

    with right:
        st.markdown("#### Analiza z Tulpą")

        with st.container(height=400, border=False, key="panel_analysis"):

            st.caption(
                "Analiza obejmuje maksymalnie 14 ostatnich wpisów. "
                "Daty, oceny samopoczucia i aktywności zostaną "
                "przesłane do Gemini API."
            )

            if len(history) < 3:
                st.info("Dodaj przynajmniej 3 codzienne wpisy.")

            else:
                if st.button("Przeanalizuj moje samopoczucie"):

                    st.session_state.pop("checkin_analysis", None)

                    with st.spinner("Tulpa analizuje Twój dziennik..."):
                        try:
                            st.session_state["checkin_analysis"] = (
                                analyze_checkins(history)
                            )

                        except EnergyExhausted as error:
                            st.warning(str(error))
                        except Exception:
                            st.error(
                                "Nie udało się przeprowadzić analizy."
                            )

                if "checkin_analysis" in st.session_state:
                    st.write(st.session_state["checkin_analysis"])
