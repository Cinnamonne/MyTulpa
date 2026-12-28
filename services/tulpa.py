"""Wyświetlanie Tulpy bez cyklicznego przetwarzania pełnych plików PNG."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from threading import Lock
import time

from PIL import Image
import streamlit as st


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "tulpa"
MOODS = {"default", "happy", "thoughtful", "motivating", "calm", "sad", "sleeping"}
_IMAGE_LOCK = Lock()


def set_tulpa_mood(mood, duration=4):
    st.session_state["tulpa_mood"] = mood if isinstance(mood, str) and mood in MOODS else "default"
    st.session_state["mood_end_time"] = time.monotonic() + duration


def _current_mood():
    if time.monotonic() >= st.session_state.get("mood_end_time", 0):
        return "default"
    return st.session_state.get("tulpa_mood", "default")


def _path(mood):
    if mood in MOODS:
        candidate = ASSETS / f"{mood}.png"
        if candidate.is_file():
            return candidate
    return ASSETS / "default.png"


def get_tulpa_image():
    return str(_path(_current_mood()))


@lru_cache(maxsize=16)
def _thumbnail(path, modified_ns, width):
    # W pamięci zostaje tylko gotowy, mały PNG. Zmiana pliku odświeża miniaturę.
    with Image.open(path) as image:
        if image.width * image.height > 16_000_000:
            raise ValueError("Grafika Tulpy jest za duża.")
        image.thumbnail((width, width * 2), Image.Resampling.LANCZOS)
        with BytesIO() as data:
            image.save(data, format="PNG")
            return data.getvalue()


def _image(mood, width):
    path = _path(mood)
    try:
        # Gdy kilka osób otwiera tę samą grafikę, dekodujemy ją tylko raz.
        with _IMAGE_LOCK:
            return _thumbnail(path, path.stat().st_mtime_ns, width)
    except (OSError, ValueError, Image.DecompressionBombError):
        return None


def get_tulpa_avatar():
    return _image("default", 64) or "🌿"


def show_tulpa(width=350, mood=None):
    """Stała poza albo krótka reakcja z automatycznym powrotem do domyślnej."""
    width = max(1, min(int(width), 500))
    current = mood if mood is not None else _current_mood()
    picture = _image(current, width)
    if not picture:
        st.caption("🌿 Sprawdź pliki PNG w assets/tulpa.")
        return

    remaining = st.session_state.get("mood_end_time", 0) - time.monotonic()
    if mood is None and current != "default" and remaining > 0:
        normal = _image("default", width)
        if normal:
            # Przełącza przeglądarka. Nie trzeba odpytywać serwera co sekundę.
            # Klucz jest inny przy kolejnej reakcji, również dla tej samej emocji.
            stamp = int(st.session_state["mood_end_time"] * 1000)
            key = f"tulpa_reaction_{stamp}_{width}"
            st.html(f"""
            <style>
            @keyframes mt_hide {{ to {{ visibility: hidden; }} }}
            @keyframes mt_show {{ to {{ visibility: visible; }} }}
            .st-key-{key} {{ position: relative; width: min(100%, {width}px); }}
            .st-key-{key}_normal {{
                visibility: hidden;
                animation: mt_show 0s {remaining:.3f}s forwards;
            }}
            .st-key-{key}_pose {{
                position: absolute; inset: 0;
                animation: mt_hide 0s {remaining:.3f}s forwards;
            }}
            </style>
            """)
            with st.container(key=key, gap=None):
                with st.container(key=f"{key}_normal"):
                    st.image(normal, width=width)
                with st.container(key=f"{key}_pose"):
                    st.image(picture, width=width)
            return
    st.image(picture, width=width)


def get_bond_name(level):
    names = {
        1: "Pierwsze spotkanie",
        2: "Poznawanie się",
        3: "Budowanie więzi",
        4: "Wzajemne zaufanie"
    }
    return names.get(level, "Wspólny rozwój")
