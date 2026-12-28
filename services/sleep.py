from services.calendar_pl import get_today

SLEEP_ACTIVITIES = [
    {
        "title": "Wieczór bez ekranu",
        "description": "Spróbuj odłożyć telefon 30 minut przed snem."
    },
    {
        "title": "Przygotuj się do odpoczynku",
        "description": "Zadbaj o ciszę i komfortową temperaturę w sypialni."
    },
    {
        "title": "Chwila wyciszenia",
        "description": "Poświęć kilka minut na spokojną muzykę lub czytanie książki."
    },

    {
        "title": "Chwila relaksu twarzy",
        "description": (
            "Poświęć kilka minut na rozluźnienie "
            "czoła, policzków i szczęki. "
            "Oddychaj spokojnie i unikaj mocnego uciskania twarzy."
        )
    }
]

SLEEP_TIPS = [
    "Regularne godziny zasypiania i wstawania sprzyjają dobrym nawykom snu.",
    "Odpowiednia ilość snu wspiera pamięć i koncentrację.",
    "Cisza i komfortowa temperatura w sypialni mogą ułatwiać odpoczynek."
]


def get_daily_sleep_activity():
    return SLEEP_ACTIVITIES[get_today().toordinal() % len(SLEEP_ACTIVITIES)]


def get_daily_sleep_tip():
    return SLEEP_TIPS[get_today().toordinal() % len(SLEEP_TIPS)]
