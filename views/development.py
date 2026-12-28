import streamlit as st
from services.energy import EnergyExhausted
from services.database import (
    get_interests,
    save_interests,
    get_material_reflections,
    save_reflection
)
from services.discovery import (
    get_personalized_materials,
    get_other_materials
)
from services.tulpa import set_tulpa_mood, show_tulpa
from services.publications import get_latest_publications
from services.ai import summarize_publication, get_development_advice
from services.inspiration_chat import show_inspiration_chat


st.header("Rozwój i odkrywanie")

categories = [
    "Psychologia", "Filozofia", "Biologia", "Medycyna",
    "Astronomia", "Technologia", "Sztuczna inteligencja",
    "Historia", "Sztuka", "Literatura", "Kultura",
    "Nauki społeczne", "Ekologia", "Fizyka", "Matematyka"
]


# MOJE ZAINTERESOWANIA

interests = get_interests()
with st.expander("Moje zainteresowania", expanded=not interests):
    with st.form("interests_form"):
        selected_interests = st.multiselect(
            "Wybierz interesujące Cię dziedziny",
            categories,
            default=[name for name in interests if name in categories]
        )

        if st.form_submit_button("Zapisz"):
            save_interests(selected_interests)
            interests = selected_interests
            st.success("Zapisano zainteresowania.")


# WYŚWIETLANIE MATERIAŁÓW

def display_material(material, reflections):
    with st.container(border=True):

        st.caption(
            f'{material["category"]} · {material["source"]}'
        )

        st.markdown(f'**{material["title"]}**')
        if material.get("summary"):
            st.caption("Streszczenie materiału")
            st.write(material["summary"])
        else:
            st.caption(material["description"])
        st.markdown(f'[Czytaj więcej]({material["url"]})')

        source_id = material["url"]

        # Streszczanie publikacji
        if material.get("abstract"):
            summaries = st.session_state.setdefault(
                "publication_summaries", {}
            )

            if source_id not in summaries:
                if st.button(
                    "Streść publikację",
                    key=f"summary_{source_id}"
                ):
                    with st.spinner("Tulpa analizuje publikację..."):
                        try:
                            summaries[source_id] = summarize_publication(
                                material["title"],
                                material["abstract"]
                            )
                            if len(summaries) > 30:
                                del summaries[next(iter(summaries))]
                        except EnergyExhausted as error:
                            st.warning(str(error))
                        except Exception:
                            st.error("Nie udało się przygotować streszczenia.")

            if source_id in summaries:
                st.caption("Streszczenie abstraktu przez AI")
                st.info(summaries[source_id])

        elif "abstract" in material:
            st.caption("Brak dostępnego abstraktu.")

        # Aktywna refleksja
        existing = reflections.get(source_id)

        with st.expander("Aktywna refleksja"):
            with st.form(key=f"reflection_{source_id}"):
                reflection = st.text_area(
                    "Twoje przemyślenia",
                    value=existing or "",
                    height=80
                )

                st.caption("Pierwsza refleksja: +10 XP")

                if st.form_submit_button("Zapisz refleksję"):
                    if reflection.strip():
                        is_new = save_reflection(
                            source_id,
                            "Rozwój i odkrywanie",
                            material["title"],
                            reflection.strip()
                        )

                        set_tulpa_mood("thoughtful")

                        if is_new:
                            st.success("Zapisano! +10 XP")
                        else:
                            st.success("Zaktualizowano refleksję.")
                    else:
                        st.warning("Wprowadź swoje przemyślenia.")


# ZAKŁADKI

tulpa_column, content_column = st.columns([1, 3.8])

with tulpa_column:
    show_tulpa(width=340, mood="thoughtful")

with content_column:
    tab_materials, tab_publications, tab_inspirations = st.tabs([
        "📚 Materiały",
        "🔬 Publikacje naukowe",
        "✨ Inspiracje z Tulpą"
    ])


# ZAKŁADKA 1 – MATERIAŁY

with tab_materials:
    personalized = get_personalized_materials(interests)
    other_materials = get_other_materials(interests)
    saved = get_material_reflections([m["url"] for m in personalized + other_materials])

    left, right = st.columns(2)

    with left:
        st.markdown("#### Materiały dla Ciebie")

        with st.container(height=520, border=False, key="panel_materials"):

            if personalized:
                for material in personalized:
                    display_material(material, saved)
            else:
                st.info("Brak materiałów z wybranych dziedzin.")

    with right:
        st.markdown("#### Poszerzanie horyzontów")

        with st.container(height=520, border=False, key="panel_horizons"):

            if other_materials:
                for material in other_materials:
                    display_material(material, saved)
            else:
                st.info("Brak dodatkowych materiałów.")


# ZAKŁADKA 2 – PUBLIKACJE NAUKOWE

with tab_publications:

    category = st.selectbox(
        "Wybierz dziedzinę",
        categories
    )

    st.caption(
        "Publikacje z ostatnich 180 dni. "
        "Tytuły w językach oryginalnych."
    )

    if st.button("Znajdź nowe publikacje"):
        st.session_state.pop("latest_publications", None)
        st.session_state.pop("latest_publications_category", None)

        with st.spinner("Wyszukiwanie publikacji..."):
            try:
                st.session_state["latest_publications"] = (
                    get_latest_publications(category)
                )
                st.session_state["latest_publications_category"] = category

            except Exception:
                st.error(
                    "Nie udało się pobrać publikacji. "
                    "Spróbuj ponownie później."
                )

    if st.session_state.get("latest_publications_category") == category:

        publications = st.session_state.get(
            "latest_publications", []
        )

        if publications:
            saved = get_material_reflections([m["url"] for m in publications])
            with st.container(height=480, border=False, key="panel_publications"):
                columns = st.columns(2)

                for i, material in enumerate(publications):
                    with columns[i % 2]:
                        display_material(material, saved)

        else:
            st.info("Nie znaleziono publikacji dla tej dziedziny.")


# ZAKŁADKA 3 – INSPIRACJE Z TULPĄ
with tab_inspirations:
    show_inspiration_chat(
        section="development",
        title="Odkrywaj świat z Tulpą",
        question="Jakiej inspiracji potrzebujesz?",
        placeholder="Np. Chcę odkryć nowe hobby...",
        advisor=lambda conversation: get_development_advice(
            conversation,
            interests
        )
    )
