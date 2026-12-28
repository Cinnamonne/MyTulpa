from datetime import datetime
from zoneinfo import ZoneInfo

from postgrest.exceptions import APIError
import streamlit as st

from services.auth import get_auth_client


DAILY_LIMIT = 250
USER_LIMIT = 25  # Zgodnie z funkcją SQL 07_individual_energy_limit.


class EnergyExhausted(RuntimeError):
    """Odmowa pobrania energii przez funkcję bazy danych."""


def get_gemini_day():
    return datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()


def get_used_requests():
    return get_auth_client().rpc("get_used_requests").execute().data


def get_user_used_requests():
    # Wersja bazy bez kroku 07 obsługuje wyłącznie wspólną pulę.
    if st.session_state.get("_shared_energy_only"):
        return None
    try:
        return get_auth_client().rpc("get_user_used_requests").execute().data
    except APIError as error:
        if error.code not in {"PGRST202", "42883"}:
            raise
        st.session_state["_shared_energy_only"] = True
        return None


def use_energy():
    # Jedyna operacja naliczająca zużycie pozostaje po stronie Supabase.
    if not get_auth_client().rpc("use_energy").execute().data:
        raise EnergyExhausted(
            "Dzienna pula zapytań AI dla konta lub aplikacji została wyczerpana."
        )


def show_energy():
    try:
        shared = max(0, DAILY_LIMIT - get_used_requests())
        used = get_user_used_requests()
    except Exception as error:
        print("Odczyt energii:", type(error).__name__)
        st.caption("Nie udało się odczytać energii Tulpy.")
        return

    if used is None:
        limit = DAILY_LIMIT
        remaining = shared
        label = f"Wspólna pula: {shared}/{DAILY_LIMIT} zapytań AI"
    else:
        limit = USER_LIMIT
        remaining = min(shared, max(0, USER_LIMIT - used))
        label = f"Dostępne dla Ciebie: {remaining}/{USER_LIMIT} zapytań AI"

    energy = min(1.0, remaining / limit)
    st.progress(energy, text=f"🌿 Energia Tulpy: {energy:.0%}")
    st.caption(label)
    if used is not None and shared < max(0, USER_LIMIT - used):
        st.caption(f"Pozostało {shared} zapytań we wspólnej puli.")
    if remaining == 0:
        st.caption("Tulpa potrzebuje odpoczynku.")
