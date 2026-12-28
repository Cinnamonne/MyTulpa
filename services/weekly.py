"""Gotowe wyzwania tygodniowe i wspólny kalendarz (poniedziałek–niedziela)."""
from datetime import date, timedelta

if __package__:
    from services.calendar_pl import get_today
else:
    from calendar_pl import get_today

WEEKLY_XP = 25

CHALLENGES = {
    "nutrition": [
        {
            "title": "Pieczona papryka faszerowana kaszą i soczewicą",
            "time": "Około 50 minut",
            "ingredients": [
                "2 duże papryki", "80 g kaszy bulgur", "150 g ugotowanej soczewicy",
                "1 mała cebula", "1 ząbek czosnku", "150 g passaty pomidorowej",
                "1 łyżka oliwy", "Natka pietruszki i zioła do smaku"
            ],
            "steps": [
                "Ugotuj kaszę według instrukcji. Piekarnik rozgrzej do 190°C.",
                "Przekrój papryki na pół i usuń nasiona.",
                "Na oliwie zeszklij cebulę, dodaj czosnek, passatę i soczewicę. Duś kilka minut.",
                "Połącz farsz z kaszą i ziołami. Napełnij połówki papryk.",
                "Piecz około 30–35 minut, aż papryki zmiękną. Posyp natką."
            ]
        },
        {
            "title": "Curry z ciecierzycą i warzywami",
            "time": "Około 45 minut",
            "ingredients": [
                "240 g odsączonej ciecierzycy", "1 mały kalafior lub pół dużego",
                "1 marchew", "1 cebula", "1 ząbek czosnku", "200 ml passaty",
                "150 ml mleczka kokosowego", "120 g ryżu", "1 łyżka oliwy",
                "Curry, kurkuma i sok z cytryny do smaku"
            ],
            "steps": [
                "Ugotuj ryż według instrukcji na opakowaniu.",
                "Pokrój marchew, kalafior i cebulę.",
                "Podsmaż cebulę na oliwie, dodaj czosnek i przyprawy.",
                "Dodaj warzywa, passatę i mleczko kokosowe. Duś 20–25 minut do miękkości.",
                "Dodaj ciecierzycę, podgrzej całość i dopraw sokiem z cytryny. Podaj z ryżem."
            ]
        },
        {
            "title": "Domowe pełnoziarniste wrapy z pieczonymi warzywami",
            "time": "Około 55 minut",
            "ingredients": [
                "180 g mąki pełnoziarnistej", "100–120 ml ciepłej wody",
                "2 łyżki oliwy", "1 cukinia", "1 papryka", "1 marchew",
                "150 g hummusu", "Garść rukoli", "Szczypta soli i ulubione przyprawy"
            ],
            "steps": [
                "Połącz mąkę, sól, wodę i łyżkę oliwy. Zagnieć miękkie ciasto i odstaw na 15 minut.",
                "Pokrój warzywa, wymieszaj z resztą oliwy i przyprawami, piecz 25 minut w 200°C.",
                "Podziel ciasto na cztery części. Każdą cienko rozwałkuj.",
                "Smaż placki na rozgrzanej suchej patelni po około 1–2 minuty z każdej strony, aż będą upieczone.",
                "Posmaruj hummusem, dodaj warzywa i rukolę, a następnie zwiń."
            ]
        },
        {
            "title": "Zapiekanka z bakłażanem, fasolą i pomidorami",
            "time": "Około 60 minut",
            "ingredients": [
                "1 bakłażan", "1 cukinia", "240 g odsączonej białej fasoli",
                "400 g pomidorów z puszki", "1 cebula", "2 ząbki czosnku",
                "80 g mozzarelli", "1 łyżka oliwy", "Bazylia i oregano"
            ],
            "steps": [
                "Rozgrzej piekarnik do 200°C. Pokrój bakłażan i cukinię w plastry.",
                "Posmaruj warzywa częścią oliwy i piecz 15 minut.",
                "Zeszklij cebulę i czosnek na pozostałej oliwie, dodaj pomidory, fasolę i zioła. Duś 10 minut.",
                "W naczyniu żaroodpornym przełóż warzywa sosem i posyp mozzarellą.",
                "Piecz przez kolejne 20–25 minut. Podaj z ulubionymi dodatkami."
            ]
        }
    ],
    "activity": [
        {
            "title": "Dłuższy spacer w swoim tempie",
            "description": "Zaplanuj jedno dłuższe wyjście na świeże powietrze. Wybierz trasę i czas odpowiadające Twoim możliwościom, na przykład 30–40 minut.",
            "alternative": "Jeżeli potrzebujesz, podziel spacer na dwa krótsze odcinki lub wybierz łagodniejszą trasę."
        },
        {
            "title": "Pełniejsza sesja ruchu",
            "description": "Wybierz lubiany zestaw ćwiczeń i zaplanuj spokojną sesję nieco dłuższą niż zwykle. Uwzględnij rozgrzewkę, przerwy i własne możliwości.",
            "alternative": "Możesz skrócić sesję lub podzielić ją na kilka części. Nie ćwicz mimo bólu."
        },
        {
            "title": "Odkryj nową trasę",
            "description": "Wybierz się na spacer po parku lub okolicy, której zwykle nie odwiedzasz. Zarezerwuj więcej czasu niż na codzienny spacer.",
            "alternative": "Nowa, krótka trasa także się liczy; dopasuj wysiłek do samopoczucia."
        },
        {
            "title": "Połącz ruch i mobilność",
            "description": "Zaplanuj dłuższą chwilę na ulubioną aktywność oraz łagodne ćwiczenia mobilności dostosowane do Twoich możliwości.",
            "alternative": "Wybierz tylko te ćwiczenia, które są dla Ciebie komfortowe, i odpoczywaj w razie potrzeby."
        }
    ],
    "sleep": [
        {
            "title": "Narysuj spokojny krajobraz",
            "description": "Zarezerwuj spokojną chwilę bez telefonu. Naszkicuj krajobraz, dodając szczegóły, kolory i elementy przyrody. Możesz wracać do rysunku przez kilka dni.",
            "alternative": "Nie oceniaj efektu. Wybierz prostszy szkic lub krótszą sesję, jeśli tego potrzebujesz."
        },
        {
            "title": "Stwórz kolaż inspiracji",
            "description": "Zbierz papier, wycinki lub własne rysunki i ułóż kolaż przedstawiający rzeczy, które kojarzą Ci się ze spokojem.",
            "alternative": "Wystarczy mały kolaż z kilku elementów. Celem jest przyjemność z tworzenia."
        },
        {
            "title": "Narysuj własne miejsce odpoczynku",
            "description": "Wyobraź sobie miejsce, w którym możesz odpoczywać. Narysuj je z kilkoma szczegółami, na przykład roślinami, światłem lub ulubionymi przedmiotami.",
            "alternative": "Możesz przygotować prosty szkic zamiast szczegółowego rysunku."
        },
        {
            "title": "Przygotuj wieczór twórczego odpoczynku",
            "description": "Wybierz spokojne zajęcie poza ekranem, na przykład układanie puzzli, origami lub rysowanie. Zarezerwuj na nie dłuższą chwilę w dogodnym dniu.",
            "alternative": "Nie musisz kończyć pracy za jednym razem. Możesz wracać do niej w wolnych chwilach."
        }
    ]
}


def get_week_start(day=None):
    day = day or get_today()
    return day - timedelta(days=day.weekday())


def get_weekly_challenge(category, day=None):
    day = day or get_today()
    start = get_week_start(day)
    end = start + timedelta(days=6)
    # Numer tygodnia od stałego poniedziałku, ciągły także na przełomie lat.
    week_index = (start - date(2020, 1, 6)).days // 7
    options = CHALLENGES[category]

    return {
        **options[week_index % len(options)],
        "id": category,
        "week_start": start,
        "week_end": end,
        "days_left": (end - day).days + 1,
        "xp": WEEKLY_XP
    }


def remaining_days_label(challenge):
    days = challenge["days_left"]
    if days == 1:
        return "Ostatni dzień wyzwania"
    if 2 <= days <= 4:
        return f"Pozostały {days} dni (wliczając dziś)"
    return f"Pozostało {days} dni (wliczając dziś)"
