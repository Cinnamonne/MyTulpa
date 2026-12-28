import sqlite3
import json
from contextlib import closing
from pathlib import Path
from datetime import date
# Zachowujemy możliwość uruchomienia bazy również jako samodzielny skrypt.
if __package__:
    from services.weekly import CHALLENGES, WEEKLY_XP, get_week_start
else:
    from weekly import CHALLENGES, WEEKLY_XP, get_week_start


# Ścieżka do bazy danych
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "mytulpa.db"


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Tabela przechowująca profil użytkownika
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_profile (
            id INTEGER PRIMARY KEY,
            tulpa_name TEXT DEFAULT 'Tulpa',
            experience_points INTEGER DEFAULT 0
        )
    """)

    # Utworzenie początkowego profilu
    cursor.execute("""
        INSERT OR IGNORE INTO user_profile (id)
        VALUES (1)
    """)

    # Tabela wykonanych wyzwań
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS completed_challenges (
            challenge_id TEXT,
            completion_date TEXT,
            PRIMARY KEY (challenge_id, completion_date)
        )
    """)

    # Wyzwania tygodniowe: jeden zapis na kategorię i tydzień.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS completed_weekly_challenges (
            challenge_id TEXT NOT NULL,
            week_start TEXT NOT NULL,
            completion_date TEXT NOT NULL,
            PRIMARY KEY (challenge_id, week_start)
        )
    """)

    # Jeden wpis dziennika na dzień
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_checkins (
            entry_date TEXT PRIMARY KEY,
            mood INTEGER NOT NULL CHECK (mood BETWEEN 1 AND 5),
            activities TEXT NOT NULL,
            notes TEXT NOT NULL DEFAULT ''
        )
    """)

    # Tabela zainteresowań użytkownika
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_interests (
            name TEXT PRIMARY KEY
        )
    """)

    # Tabela refleksji użytkownika
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reflections (
            source_id TEXT PRIMARY KEY,
            section TEXT,
            title TEXT,
            content TEXT,
            reflection_date TEXT
        )
    """)

    # Wyzwania wygenerowane przez AI
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_ai_challenges (
            challenge_date TEXT PRIMARY KEY,
            challenges TEXT NOT NULL
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_reflection_questions (
            question_date TEXT PRIMARY KEY,
            question TEXT NOT NULL
        )
    """)


    # Historia przyznanych nagród za wpisy
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS journal_rewards (
            reward_id TEXT PRIMARY KEY
        )
    """)

    # Uwzględnienie wcześniej zapisanych wpisów
    cursor.execute("""
        INSERT OR IGNORE INTO journal_rewards (reward_id)
        SELECT 'checkin:' || entry_date FROM daily_checkins
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO journal_rewards (reward_id)
        SELECT 'reflection:' || source_id FROM reflections
    """)

    connection.commit()
    connection.close()


def get_user_profile():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    profile = connection.execute(
        "SELECT * FROM user_profile WHERE id = 1"
    ).fetchone()

    connection.close()

    return dict(profile)



def add_experience_points(points):
    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        UPDATE user_profile
        SET experience_points = experience_points + ?
        WHERE id = 1
    """, (points,))

    connection.commit()
    connection.close()



# Pobranie wyzwań wykonanych dzisiaj
def get_completed_challenges():
    connection = sqlite3.connect(DB_PATH)

    rows = connection.execute("""
        SELECT challenge_id FROM completed_challenges
        WHERE completion_date = ?
    """, (date.today().isoformat(),)).fetchall()

    connection.close()

    return {row[0] for row in rows}


# Oznaczenie wyzwania jako wykonanego
def complete_challenge(challenge_id, points):
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.execute("""
        INSERT OR IGNORE INTO completed_challenges
        (challenge_id, completion_date)
        VALUES (?, ?)
    """, (challenge_id, date.today().isoformat()))

    # Przyznanie punktów tylko za pierwsze wykonanie
    if cursor.rowcount == 1:
        connection.execute("""
            UPDATE user_profile
            SET experience_points = experience_points + ?
            WHERE id = 1
        """, (points,))

    connection.commit()
    connection.close()


def get_completed_weekly_challenges(week_start=None):
    start = week_start or get_week_start()
    with closing(sqlite3.connect(DB_PATH)) as connection:
        rows = connection.execute("""
            SELECT challenge_id FROM completed_weekly_challenges
            WHERE week_start = ?
        """, (start.isoformat(),)).fetchall()

    return {row[0] for row in rows}


def complete_weekly_challenge(challenge_id, week_start):
    today = date.today()
    # Nie zapisuj przeterminowanego wyzwania, jeśli strona była otwarta w niedzielę.
    if challenge_id not in CHALLENGES or week_start != get_week_start(today):
        return False

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.execute("""
            INSERT OR IGNORE INTO completed_weekly_challenges
            (challenge_id, week_start, completion_date)
            VALUES (?, ?, ?)
        """, (challenge_id, week_start.isoformat(), today.isoformat()))

        if cursor.rowcount != 1:
            return False

        connection.execute("""
            UPDATE user_profile
            SET experience_points = experience_points + ?
            WHERE id = 1
        """, (WEEKLY_XP,))

    return True


def _checkin_dict(row):
    if row is None:
        return None

    entry = dict(row)
    entry["activities"] = json.loads(entry["activities"])
    return entry


# Pobranie dzisiejszego wpisu dziennika
def get_today_checkin():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute("""
            SELECT * FROM daily_checkins WHERE entry_date = ?
        """, (date.today().isoformat(),)).fetchone()

    return _checkin_dict(row)


# Pobranie historii wpisów, od najnowszego
def get_checkin_history():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute("""
            SELECT * FROM daily_checkins ORDER BY entry_date DESC
        """).fetchall()

    return [_checkin_dict(row) for row in rows]

def save_checkin(mood, activities, notes):
    today = date.today().isoformat()
    activities_json = json.dumps(activities, ensure_ascii=False)

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:

        connection.execute("""
            INSERT INTO daily_checkins
            (entry_date, mood, activities, notes)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(entry_date) DO UPDATE SET
                mood = excluded.mood,
                activities = excluded.activities,
                notes = excluded.notes
        """, (today, mood, activities_json, notes.strip()))

        return grant_journal_reward(
            connection, f"checkin:{today}", 5
        )




# Pobranie zainteresowań użytkownika
def get_interests():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        rows = connection.execute(
            "SELECT name FROM user_interests ORDER BY name"
        ).fetchall()

    return [row[0] for row in rows]


# Zapis zainteresowań użytkownika
def save_interests(interests):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("DELETE FROM user_interests")
        connection.executemany(
            "INSERT INTO user_interests (name) VALUES (?)",
            [(interest,) for interest in interests]
        )


def get_reflection(source_id):
    with closing(sqlite3.connect(DB_PATH)) as connection:
        row = connection.execute("""
            SELECT content FROM reflections WHERE source_id = ?
        """, (source_id,)).fetchone()

    return row[0] if row else None

def save_reflection(source_id, section, title, content):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:

        connection.execute("""
            INSERT INTO reflections
            (source_id, section, title, content, reflection_date)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(source_id) DO UPDATE SET
                content = excluded.content,
                reflection_date = excluded.reflection_date
        """, (
            source_id,
            section,
            title,
            content,
            date.today().isoformat()
        ))

        return grant_journal_reward(
            connection, f"reflection:{source_id}", 10
        )





def get_daily_ai_challenges():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        row = connection.execute("""
            SELECT challenges FROM daily_ai_challenges
            WHERE challenge_date = ?
        """, (date.today().isoformat(),)).fetchone()

    return json.loads(row[0]) if row else None


def save_daily_ai_challenges(challenges):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            INSERT OR IGNORE INTO daily_ai_challenges
            (challenge_date, challenges)
            VALUES (?, ?)
        """, (
            date.today().isoformat(),
            json.dumps(challenges, ensure_ascii=False)
        ))



def get_reflection_history():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT source_id, section, title, content, reflection_date
            FROM reflections
            ORDER BY reflection_date DESC, rowid DESC
        """).fetchall()

    return [dict(row) for row in rows]




def get_daily_reflection_question():
    today = date.today().isoformat()

    with closing(sqlite3.connect(DB_PATH)) as connection:
        row = connection.execute("""
            SELECT question
            FROM daily_reflection_questions
            WHERE question_date = ?
        """, (today,)).fetchone()

        if row:
            return row[0]

        # Zachowanie pytania, jeśli dzisiejsza refleksja
        # została już wcześniej zapisana
        row = connection.execute("""
            SELECT title FROM reflections
            WHERE source_id = ?
        """, (f"mindset:{today}",)).fetchone()

        return row[0] if row else None


def save_daily_reflection_question(question):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            INSERT OR IGNORE INTO daily_reflection_questions
            (question_date, question)
            VALUES (?, ?)
        """, (date.today().isoformat(), question))





# Usuwanie wpisu samopoczucia
def delete_checkin(entry_date):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            DELETE FROM daily_checkins
            WHERE entry_date = ?
        """, (entry_date,))


# Usuwanie refleksji
def delete_reflection(source_id):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            DELETE FROM reflections
            WHERE source_id = ?
        """, (source_id,))


# Przyznawanie nagrody tylko raz
def grant_journal_reward(connection, reward_id, points):
    cursor = connection.execute("""
        INSERT OR IGNORE INTO journal_rewards (reward_id)
        VALUES (?)
    """, (reward_id,))

    if cursor.rowcount == 1:
        connection.execute("""
            UPDATE user_profile
            SET experience_points = experience_points + ?
            WHERE id = 1
        """, (points,))

        return True

    return False



# Zmiana imienia Tulpy
def update_tulpa_name(name):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            UPDATE user_profile
            SET tulpa_name = ?
            WHERE id = 1
        """, (name.strip(),))




if __name__ == "__main__":
    init_db()
    print("Baza danych została przygotowana.")



