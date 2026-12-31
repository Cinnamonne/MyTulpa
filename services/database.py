from services.calendar_pl import get_today
from postgrest.exceptions import APIError

from services.auth import get_auth_client
from services.weekly import get_week_start
import hashlib
import json




def _client():
    client = get_auth_client()

    if client.auth.get_session() is None:
        raise RuntimeError("Użytkownik nie jest zalogowany.")

    return client


# PROFIL UŻYTKOWNIKA

def init_db():
    client = _client()
    user = client.auth.get_session().user

    profile = client.table("user_profile").select(
        "user_id"
    ).eq("user_id", str(user.id)).execute()

    if not profile.data:
        try:
            client.table("user_profile").insert({
                "user_id": str(user.id)
            }).execute()

        except APIError as error:
            if error.code != "23505":
                raise


def get_user_profile():
    client = _client()
    user_id = str(client.auth.get_session().user.id)
    result = client.table("user_profile").select(
        "*"
    ).eq("user_id", user_id).limit(1).execute()

    if not result.data:
        raise RuntimeError("Brak profilu użytkownika.")

    return result.data[0]


def update_tulpa_name(name):
    if not name.strip():
        raise ValueError("Imię nie może być puste.")

    profile = get_user_profile()

    _client().table("user_profile").update({
        "tulpa_name": name.strip()
    }).eq("user_id", profile["user_id"]).execute()


# WYZWANIA DZIENNE

def get_completed_challenges():
    result = _client().table(
        "completed_challenges"
    ).select("challenge_id").eq(
        "completion_date", get_today().isoformat()
    ).execute()

    return {row["challenge_id"] for row in result.data}


def complete_challenge(challenge_id, points):
    # Liczbę XP ustala teraz funkcja w PostgreSQL.
    result = _client().rpc("complete_challenge", {
        "p_challenge_id": challenge_id
    }).execute()

    return result.data


# WYZWANIA TYGODNIOWE

def get_completed_weekly_challenges(week_start=None):
    start = week_start or get_week_start(get_today())

    result = _client().table(
        "completed_weekly_challenges"
    ).select("challenge_id").eq(
        "week_start", start.isoformat()
    ).execute()

    return {row["challenge_id"] for row in result.data}


def complete_weekly_challenge(challenge_id, week_start):
    result = _client().rpc("complete_weekly_challenge", {
        "p_challenge_id": challenge_id,
        "p_week_start": week_start.isoformat()
    }).execute()

    return result.data


# DZIENNIK SAMOPOCZUCIA

def get_today_checkin():
    result = _client().table("daily_checkins").select(
        "*"
    ).eq(
        "entry_date", get_today().isoformat()
    ).limit(1).execute()

    return result.data[0] if result.data else None


def get_checkin_history():
    result = _client().table("daily_checkins").select(
        "*"
    ).order("entry_date", desc=True).execute()

    return result.data


def save_checkin(mood, activities, notes):
    result = _client().rpc("save_checkin", {
        "p_mood": mood,
        "p_activities": activities,
        "p_notes": notes
    }).execute()

    return result.data


def delete_checkin(entry_date):
    _client().table("daily_checkins").delete().eq(
        "entry_date", str(entry_date)
    ).execute()


# ZAINTERESOWANIA

def get_interests():
    result = _client().table("user_interests").select(
        "name"
    ).order("name").execute()

    return [row["name"] for row in result.data]


def save_interests(interests):
    _client().rpc("save_interests", {
        "p_interests": interests
    }).execute()


# REFLEKSJE

def get_material_reflections(source_ids):
    # Jedno zapytanie dla całej grupy materiałów.
    if not source_ids:
        return {}
    result = _client().table("reflections").select(
        "source_id, content"
    ).in_("source_id", list(source_ids)).execute()
    return {row["source_id"]: row["content"] for row in result.data}


def get_reflection(source_id):
    result = _client().table("reflections").select(
        "content"
    ).eq("source_id", source_id).limit(1).execute()

    return result.data[0]["content"] if result.data else None


def save_reflection(source_id, section, title, content):
    result = _client().rpc("save_reflection", {
        "p_source_id": source_id,
        "p_section": section,
        "p_title": title,
        "p_content": content
    }).execute()

    return result.data


def get_reflection_history():
    result = _client().table("reflections").select(
        "source_id, section, title, content, reflection_date"
    ).order(
        "reflection_date", desc=True
    ).order(
        "created_at", desc=True
    ).execute()

    return result.data


def delete_reflection(source_id):
    _client().table("reflections").delete().eq(
        "source_id", source_id
    ).execute()


# WYZWANIA GENEROWANE PRZEZ AI

def get_daily_ai_challenges():
    result = _client().table("daily_ai_challenges").select(
        "challenges"
    ).eq(
        "challenge_date", get_today().isoformat()
    ).limit(1).execute()

    return result.data[0]["challenges"] if result.data else None


def save_daily_ai_challenges(challenges):
    result = _client().rpc("save_daily_ai_challenges", {
        "p_challenges": challenges
    }).execute()

    return result.data


# CODZIENNE PYTANIA DO REFLEKSJI

def get_daily_reflection_question():
    today = get_today().isoformat()

    result = _client().table(
        "daily_reflection_questions"
    ).select("question").eq(
        "question_date", today
    ).limit(1).execute()

    if result.data:
        return result.data[0]["question"]

    # Zachowanie pytania, jeśli refleksja już istnieje
    reflection = _client().table("reflections").select(
        "title"
    ).eq(
        "source_id", f"mindset:{today}"
    ).limit(1).execute()

    return reflection.data[0]["title"] if reflection.data else None


def save_daily_reflection_question(question):
    result = _client().rpc("save_daily_reflection_question", {
        "p_question": question
    }).execute()

    return result.data






# ULUBIONE

def make_favorite_key(title, content=""):
    data = json.dumps(
        [title.strip(), content.strip()],
        ensure_ascii=False
    )

    return hashlib.sha256(
        data.encode("utf-8")
    ).hexdigest()


def get_favorites(category=None):
    query = _client().table("favorites").select("*")

    if category is not None:
        query = query.eq("category", category)

    result = query.order(
        "created_at", desc=True
    ).execute()

    return result.data


def add_favorite(category, title, content=""):
    client = _client()
    user_id = str(client.auth.get_session().user.id)

    try:
        client.table("favorites").insert({
            "user_id": user_id,
            "category": category,
            "item_key": make_favorite_key(title, content),
            "title": title.strip(),
            "content": content.strip()
        }).execute()

        return True

    except APIError as error:
        # Propozycja jest już w ulubionych
        if error.code == "23505":
            return False

        raise


def delete_favorite(favorite_id):
    _client().table("favorites").delete().eq(
        "id", favorite_id
    ).execute()