from services.calendar_pl import get_today

ACTIVITIES = [
    {
        "title": "Spacer na świeżym powietrzu",
        "description": "Znajdź 15 minut na spokojny spacer.",
        "alternative": "Masz mniej czasu? Spróbuj 5-minutowego spaceru."
    },
    {
        "title": "Chwila rozciągania",
        "description": "Poświęć kilka minut na delikatne rozciąganie dostosowane do swoich możliwości.",
        "alternative": "Zacznij od dwóch minut swobodnego ruchu."
    },
    {
        "title": "Ruch przy muzyce",
        "description": "Włącz ulubioną muzykę i poruszaj się w swoim tempie.",
        "alternative": "Wystarczy nawet jedna ulubiona piosenka."
    }
]


def get_daily_activity():
    return ACTIVITIES[get_today().toordinal() % len(ACTIVITIES)]
