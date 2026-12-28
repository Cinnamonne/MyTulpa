from services.calendar_pl import get_today

RECIPES = [
    {
        "title": "Owsianka z owocami i orzechami",
        "time": "10 minut",
        "ingredients": ["Płatki owsiane", "Mleko lub napój roślinny", "Banan", "Orzechy włoskie"],
        "preparation": "Ugotuj płatki na mleku i dodaj pokrojonego banana oraz orzechy."
    },
    {
        "title": "Sałatka z ciecierzycą",
        "time": "15 minut",
        "ingredients": ["Ugotowana ciecierzyca", "Pomidor", "Ogórek", "Oliwa z oliwek", "Sok z cytryny"],
        "preparation": "Pokrój warzywa, wymieszaj z ciecierzycą, oliwą i sokiem z cytryny."
    },
    {
        "title": "Tortilla z hummusem i warzywami",
        "time": "10 minut",
        "ingredients": ["Tortilla pełnoziarnista", "Hummus", "Papryka", "Sałata", "Marchew"],
        "preparation": "Posmaruj tortillę hummusem, dodaj pokrojone warzywa i zwiń."
    }
]

SOURCE = "https://www.who.int/news-room/fact-sheets/detail/healthy-diet"

TIPS = [
    {
        "title": "Mrożone warzywa też są wartościowe",
        "description": "Mrożone warzywa i owoce są dobrym wyborem, zwłaszcza bez dodatku cukru lub nadmiaru soli.",
        "url": SOURCE
    },
    {
        "title": "Odkrywaj rośliny strączkowe",
        "description": "Soczewica, fasola i ciecierzyca pomagają urozmaicić dietę i dostarczają błonnika.",
        "url": SOURCE
    },
    {
        "title": "Różnorodność ma znaczenie",
        "description": "Urozmaicanie posiłków produktami z różnych grup żywności pomaga dostarczać różne składniki odżywcze.",
        "url": SOURCE
    }
]


def get_daily_recipe():
    return RECIPES[get_today().toordinal() % len(RECIPES)]


def get_daily_tip():
    return TIPS[get_today().toordinal() % len(TIPS)]
