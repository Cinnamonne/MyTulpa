import streamlit as st


WALKING = "https://www.nhs.uk/live-well/exercise/walking-for-health/"
FLEXIBILITY = "https://www.nhs.uk/live-well/exercise/flexibility-exercises/"
STRENGTH = "https://www.nhs.uk/live-well/exercise/strength-exercises/"
SITTING = "https://www.nhs.uk/live-well/exercise/sitting-exercises/"
DANCE = "https://www.nhs.uk/live-well/exercise/aerobic-exercises/"


GUIDES = {
    # Codzienne aktywności
    "Spacer na świeżym powietrzu": (
        [
            "Spokojny spacer – 15 minut",
            "Stopniowo dostosuj tempo do samopoczucia"
        ],
        [("Poradnik spacerowania", WALKING)]
    ),

    "Chwila rozciągania": (
        [
            "Delikatne rozciąganie klatki piersiowej",
            "Unoszenie kolan w pozycji siedzącej",
            "Spokojne ruchy ramion"
        ],
        [
            ("Ćwiczenia rozciągające", FLEXIBILITY),
            ("Ćwiczenia w pozycji siedzącej", SITTING)
        ]
    ),

    "Ruch przy muzyce": (
        [
            "Swobodny taniec przy ulubionej muzyce",
            "Kroki w bok",
            "Spokojny marsz w miejscu"
        ],
        [("Instruktaże ruchowe i taneczne", DANCE)]
    ),

    # Wyzwania tygodniowe
    "Dłuższy spacer w swoim tempie": (
        [
            "Rozpocznij od spokojnego tempa",
            "Zaplanuj dłuższą trasę",
            "Rób przerwy w razie potrzeby"
        ],
        [("Poradnik spacerowania", WALKING)]
    ),

    "Pełniejsza sesja ruchu": (
        [
            "Krótka rozgrzewka",
            "Wstawanie z krzesła",
            "Pompki przy ścianie",
            "Wspięcia na palce",
            "Delikatne rozciąganie na zakończenie"
        ],
        [("Ćwiczenia wzmacniające", STRENGTH)]
    ),

    "Odkryj nową trasę": (
        [
            "Wybierz nowe miejsce na spacer",
            "Poświęć chwilę na obserwowanie otoczenia",
            "Dostosuj długość trasy do swoich możliwości"
        ],
        [("Poradnik spacerowania", WALKING)]
    ),

    "Połącz ruch i mobilność": (
        [
            "Spokojny marsz – kilka minut",
            "Unoszenie kolan w pozycji siedzącej",
            "Delikatne rozciąganie klatki piersiowej",
            "Wspięcia na palce"
        ],
        [
            ("Ćwiczenia mobilności", SITTING),
            ("Ćwiczenia rozciągające", FLEXIBILITY)
        ]
    )
}


def show_exercise_guide(title):

    guide = GUIDES.get(title)

    if not guide:
        return

    exercises, links = guide

    st.markdown("**Proponowane ćwiczenia:**")

    for exercise in exercises:
        st.markdown(f"- {exercise}")

    st.caption("Wybierz ćwiczenia odpowiednie do swoich możliwości.")

    st.markdown("**Instruktaże – NHS:**")

    for label, url in links:
        st.markdown(f"[{label}]({url})")