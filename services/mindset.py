from services.calendar_pl import get_today
from services.ai import generate_daily_reflection
from services.database import (
    get_daily_reflection_question,
    save_daily_reflection_question
)


THOUGHTS = [
    "Nawet małe kroki mają znaczenie.",
    "Nie musisz porównywać swojego tempa do tempa innych.",
    "Pojedyncze niepowodzenie nie przekreśla wcześniejszych osiągnięć.",
    "Odpoczynek jest ważną częścią życia.",
    "Nie wszystko musi być idealne, aby było wartościowe."
]

REFLECTIONS = [
    "Za jakie trzy rzeczy możesz być dziś wdzięczna lub wdzięczny?",
    "Co dobrego udało Ci się dzisiaj zrobić?",
    "Jak możesz okazać sobie więcej wyrozumiałości?",
    "Co jest dla Ciebie naprawdę ważne?",
    "Czego nauczyło Cię ostatnie niepowodzenie?"
]

CHALLENGES = [
    "Spędź kilka minut w ciszy, bez telefonu.",
    "Zauważ dzisiaj trzy rzeczy, które sprawiają Ci radość.",
    "Poświęć chwilę na ulubioną spokojną muzykę.",
    "Zrób coś przyjemnego wyłącznie dla siebie."
]


def get_daily_thought():
    return THOUGHTS[get_today().toordinal() % len(THOUGHTS)]


def get_default_daily_reflection():
    return REFLECTIONS[get_today().toordinal() % len(REFLECTIONS)]


def get_daily_reflection():
    question = get_daily_reflection_question()

    if question:
        return question

    try:
        question = generate_daily_reflection()

    except Exception:
        question = get_default_daily_reflection()

    save_daily_reflection_question(question)

    return question


def get_daily_mindset_challenge():
    return CHALLENGES[get_today().toordinal() % len(CHALLENGES)]
