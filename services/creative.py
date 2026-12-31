import random

from services.ai import get_ai_response
from services.database import get_interests


# Propozycje awaryjne, gdy AI jest niedostępne
CREATIVE_ACTIVITIES = {
    "Rysowanie i malowanie": [
        "Narysuj spokojny krajobraz, korzystając z wyobraźni.",
        "Naszkicuj ulubiony przedmiot ze swojego otoczenia.",
        "Spróbuj przedstawić dzisiejszy nastrój za pomocą kolorów."
    ],
    "Wyobraźnia i twórcze pisanie": [
        "Wymyśl historię o tajemniczym ogrodzie.",
        "Opisz świat, w którym natura potrafi rozmawiać z ludźmi.",
        "Napisz krótkie opowiadanie inspirowane dowolnym wspomnieniem."
    ],
    "Filozofia i refleksja": [
        "Wybierz się na spokojny spacer i zastanów się, czym jest dla Ciebie szczęście.",
        "Zastanów się, co sprawia, że życie jest wartościowe.",
        "Rozważ, czym różni się wolność od niezależności."
    ],
    "Rękodzieło": [
        "Stwórz niewielką figurkę origami.",
        "Przygotuj kolaż z papieru i dostępnych materiałów.",
        "Zaprojektuj własną zakładkę do książki."
    ]
}


CREATIVE_CATEGORIES = [
    *CREATIVE_ACTIVITIES.keys(),
    "Zaskocz mnie"
]


def get_creative_inspiration(category):

    if category == "Zaskocz mnie":
        category = random.choice(list(CREATIVE_ACTIVITIES))

    try:
        interests = get_interests()

        prompt = f"""
        Zaproponuj jedną kreatywną aktywność wypoczynkową
        dla użytkownika aplikacji MyTulpa.

        Kategoria: {category}
        Zainteresowania: {", ".join(interests) or "Nie określono"}

        Aktywność powinna:
        - rozwijać kreatywność lub wyobraźnię,
        - sprawiać przyjemność,
        - zachęcać do spędzania czasu poza ekranem,
        - być możliwa do wykonania bez specjalistycznego sprzętu,
        - trwać około 5–20 minut,
        - nie powodować presji osiągania wyników.

        Podaj nazwę aktywności, orientacyjny czas
        oraz krótki i konkretny opis wykonania.

        Odpowiadaj po polsku.
        """

        return get_ai_response(prompt), True

    except Exception as error:
        print("Twórczy odpoczynek:", type(error).__name__)

        return random.choice(
            CREATIVE_ACTIVITIES[category]
        ), False