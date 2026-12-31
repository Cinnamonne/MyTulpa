"""Logowanie w prototypie z jednym procesem Streamlit."""
import json
import secrets
from threading import RLock
import time

import streamlit as st

from services.supabase_client import get_supabase_client
from services.privacy import show_privacy_info



COOKIE_NAME = "mytulpa_session"
SESSION_DURATION = 8 * 60 * 60
MAX_SESSIONS = 256



_cookie_reader = st.components.v2.component(
    "mytulpa_cookie_reader",
    js="""
    export default function({data, setStateValue}) {
        const prefix = "mytulpa_session=";
        const cookie = document.cookie.split(";")
            .map(item => item.trim())
            .find(item => item.startsWith(prefix));

        const value = cookie ? cookie.slice(prefix.length) : "";

        if (value !== data.previous) {
            setStateValue("session_id", value);
        }
    }
    """
)


def load_browser_cookie():
    if "_browser_session_id" in st.session_state:
        st.empty()
        return

    previous = st.session_state.get("mytulpa_cookie_reader") or {}

    result = _cookie_reader(
        key="mytulpa_cookie_reader",
        data={"previous": previous.get("session_id")},
        on_session_id_change=lambda: None
    )

    if result.session_id is None:
        st.stop()

    st.session_state["_browser_session_id"] = (
        result.session_id if isinstance(result.session_id, str) else ""
    )



@st.cache_resource
def get_session_store():
    # Wspólny rejestr zawiera tylko dane sesji, bez obiektów klientów HTTP.
    return {}, RLock()


def get_auth_client():
    client = st.session_state.get("supabase_client")
    if client is None:
        raise RuntimeError("Zaloguj się ponownie.")
    return client


def _drop_expired(sessions, now):
    for key in list(sessions):
        if sessions[key]["expires"] <= now:
            del sessions[key]


def _save_tokens(entry, session):
    entry["access"] = session.access_token
    entry["refresh"] = session.refresh_token


def create_browser_session(client):
    session = client.auth.get_session()
    if not session:
        raise RuntimeError("Brak sesji po zalogowaniu.")

    sessions, lock = get_session_store()
    session_id = secrets.token_urlsafe(32)
    now = time.monotonic()
    entry = {
        "expires": now + SESSION_DURATION,
        "user_id": str(session.user.id),
        "lock": RLock(),
    }
    _save_tokens(entry, session)
    with lock:
        _drop_expired(sessions, now)
        sessions.pop(st.session_state.get("_browser_session_id"), None)
        while len(sessions) >= MAX_SESSIONS:
            del sessions[next(iter(sessions))]
        sessions[session_id] = entry

    # Do przeglądarki trafia wyłącznie losowy identyfikator.
    st.html(
        f"""
        <script>
        (() => {{
            const key = {json.dumps(COOKIE_NAME)};
            const value = {json.dumps(session_id)};
            const secure = location.protocol === "https:" ? "; Secure" : "";
            document.cookie = key + "=" + value
                + "; Path=/; Max-Age={SESSION_DURATION}; SameSite=Strict" + secure;
            if (document.cookie.split("; ").includes(key + "=" + value)) {{
                window.location.reload();
            }}
        }})();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def restore_browser_session():
    session_id = st.session_state.get("_browser_session_id")
    if not session_id:
        return None

    sessions, lock = get_session_store()
    with lock:
        _drop_expired(sessions, time.monotonic())
        entry = sessions.get(session_id)
    if not entry:
        return None

    # Karty z tą samą sesją uzgadniają aktualne tokeny pod wspólną blokadą.
    # Każda karta korzysta z osobnego klienta, a inne konta nie czekają.
    with entry["lock"]:
        with lock:
            if sessions.get(session_id) is not entry:
                return None

        client = st.session_state.get("supabase_client")
        if client is None or st.session_state.get("_access") != entry["access"]:
            client = get_supabase_client()
            result = client.auth.set_session(entry["access"], entry["refresh"])
            session = result.session
        else:
            session = client.auth.get_session()

        if not session or str(session.user.id) != entry["user_id"]:
            return None
        _save_tokens(entry, session)
        # Odświeżamy token przed dłuższą akcją (np. zapytaniem do Gemini).
        if session.expires_at is not None and session.expires_at <= time.time() + 90:
            session = client.auth.refresh_session().session
            if not session or str(session.user.id) != entry["user_id"]:
                return None
            _save_tokens(entry, session)

        result = client.auth.get_user()
        if not result or not result.user or str(result.user.id) != entry["user_id"]:
            return None

        with lock:
            if sessions.get(session_id) is not entry or time.monotonic() >= entry["expires"]:
                return None
        st.session_state["supabase_client"] = client
        st.session_state["_access"] = session.access_token
        return result.user


def _clear_auth_fragment():
    # Supabase może przekazać tokeny we fragmencie adresu. MyTulpa tworzy
    # sesję dopiero po wpisaniu hasła. Usuń fragment bez wysyłania go na serwer.
    st.html(
        """
        <script>
        (() => {
            const params = new URLSearchParams(location.hash.slice(1));
            if (params.has("access_token") || params.has("refresh_token") ||
                params.has("error_code") || params.has("error_description")) {
                history.replaceState(history.state, "", location.pathname + location.search);
            }
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def _auth_error(error, action):
    # W logach pomijamy treść odpowiedzi serwera i dane użytkownika.
    print(action, type(error).__name__)
    code = getattr(error, "code", None)
    if code in ("over_email_send_rate_limit", "over_request_rate_limit") or (
        str(getattr(error, "status", "")) == "429"
    ):
        st.warning("Przekroczono limit prób. Spróbuj ponownie później.")
    elif code == "weak_password":
        st.warning("Wybierz dłuższe hasło z dużą i małą literą, cyfrą i znakiem specjalnym.")
    elif code == "email_not_confirmed":
        st.warning("Najpierw kliknij link w wiadomości e-mail. Nowy link możesz zamówić poniżej.")
    elif code in ("signup_disabled", "email_provider_disabled"):
        st.warning("Rejestracja przez e-mail jest obecnie wyłączona.")
    elif code == "email_address_invalid":
        st.warning("Sprawdź, czy podany adres e-mail jest prawidłowy.")
    elif code == "email_address_not_authorized":
        st.warning("Wysyłka na ten adres jest niedostępna. Sprawdź ustawienia poczty w Supabase.")
    elif action == "Logowanie":
        st.error("Nie udało się zalogować. Sprawdź adres, hasło i połączenie.")
    else:
        st.error("Nie udało się dokończyć operacji. Sprawdź dane i ustawienia wysyłki e-mail.")


def _confirmation_notice():
    st.info(
        "Jeśli adres wymaga potwierdzenia, sprawdź skrzynkę i folder Spam. "
        "Kliknij link w wiadomości, a następnie zaloguj się w MyTulpa. "
        "Jeśli masz już aktywne konto, przejdź do logowania."
    )


def _login_form():
    with st.form("login_form", clear_on_submit=True):
        email = st.text_input("Adres e-mail", key="login_email").strip()
        password = st.text_input("Hasło", type="password", key="login_password")
        submitted = st.form_submit_button("Zaloguj się")

    if not submitted:
        return
    if not email or not password:
        st.warning("Wprowadź adres e-mail i hasło.")
        return
    try:
        client = get_supabase_client()
        response = client.auth.sign_in_with_password({
            "email": email,
            "password": password,
        })
        if response.session is None:
            st.error("Nie udało się utworzyć sesji.")
            return
        create_browser_session(client)
        st.success("Zalogowano. Otwieranie aplikacji…")
        st.caption("Jeśli strona się nie przeładuje, sprawdź ustawienia cookies.")
    except Exception as error:
        _auth_error(error, "Logowanie")


def _signup_form():
    st.caption("Po rejestracji potwierdź swój adres przez link w wiadomości e-mail.")
    with st.form("signup_form", clear_on_submit=True):
        email = st.text_input("Adres e-mail", key="signup_email").strip()
        password = st.text_input(
            "Hasło (minimum 8 znaków)", type="password", key="signup_password"
        )
        repeated = st.text_input("Powtórz hasło", type="password", key="signup_repeat")
        submitted = st.form_submit_button("Utwórz konto")

    if not submitted:
        return
    if email.count("@") != 1 or not all(email.split("@")) or any(c.isspace() for c in email):
        st.warning("Wprowadź poprawny adres e-mail.")
        return
    if len(password) < 8:
        st.warning("Hasło powinno mieć co najmniej 8 znaków.")
        return
    if password != repeated:
        st.warning("Wpisane hasła różnią się. Wpisz je ponownie.")
        return
    try:
        result = get_supabase_client().auth.sign_up({
            "email": email,
            "password": password,
        })
    except Exception as error:
        if getattr(error, "code", None) in ("user_already_exists", "email_exists"):
            _confirmation_notice()
        else:
            _auth_error(error, "Rejestracja")
        return

    if result.session is None:
        _confirmation_notice()
    else:
        # Gdy projekt ma wyłączone potwierdzanie adresu.
        st.success("Możesz teraz przejść do logowania.")


def _resend_form():
    with st.expander("Nie dotarł link potwierdzający?"):
        st.caption("Sprawdź folder Spam. Jeśli link wygasł, poproś o nowy.")
        with st.form("resend_form", clear_on_submit=True):
            email = st.text_input("Adres podany przy rejestracji", key="resend_email").strip()
            submitted = st.form_submit_button("Wyślij link ponownie")
        if not submitted:
            return
        if not email:
            st.warning("Wpisz adres e-mail.")
            return
        try:
            get_supabase_client().auth.resend({"type": "signup", "email": email})
        except Exception as error:
            _auth_error(error, "Ponowna wysyłka")
            return
        _confirmation_notice()


def show_login():
    _clear_auth_fragment()
    st.title("🌿 MyTulpa")
    show_privacy_info()

    login, signup = st.tabs(["Zaloguj się", "Załóż konto"])

    with login:
        _login_form()

    with signup:
        _signup_form()

    _resend_form()
    _reset_password_form()




def _reset_password_form():

    with st.expander("🔑 Nie pamiętasz hasła?"):

        st.write(
            "Podaj adres e-mail, aby otrzymać kod "
            "umożliwiający zmianę hasła."
        )

        # Wysłanie kodu
        with st.form("password_reset_request"):

            email = st.text_input(
                "Adres e-mail",
                key="reset_email"
            ).strip()

            send = st.form_submit_button("Wyślij kod")

        if send:

            if (
                email.count("@") != 1
                or not all(email.split("@"))
                or any(c.isspace() for c in email)
            ):
                st.warning("Wprowadź poprawny adres e-mail.")
                return

            try:
                get_supabase_client().auth.reset_password_for_email(email)

            except Exception as error:
                print("Odzyskiwanie hasła:", type(error).__name__)

            st.session_state["password_reset_email"] = email

            st.info(
                "Jeśli konto istnieje, otrzymasz kod. "
                "Sprawdź również folder Spam."
            )

        recovery_email = st.session_state.get("password_reset_email")

        if not recovery_email:
            return

        st.divider()

        # Weryfikacja kodu i ustawienie nowego hasła
        with st.form("password_reset_confirm", clear_on_submit=True):

            st.caption(f"Odzyskiwanie konta: {recovery_email}")

            token = st.text_input(
                "Kod z wiadomości e-mail",
                max_chars=10,
                type="password"
            ).strip()

            password = st.text_input(
                "Nowe hasło (minimum 8 znaków)",
                type="password"
            )

            repeated = st.text_input(
                "Powtórz nowe hasło",
                type="password"
            )

            submitted = st.form_submit_button("Zmień hasło")

        if not submitted:
            return

        if not 6 <= len(token) <= 10 or not token.isascii() or not token.isdigit():
            st.warning("Wprowadź poprawny kod z wiadomości e-mail.")
            return

        if len(password) < 8:
            st.warning("Hasło powinno mieć co najmniej 8 znaków.")
            return

        if password != repeated:
            st.warning("Hasła muszą być identyczne.")
            return

        try:
            client = get_supabase_client()

            result = client.auth.verify_otp({
                "email": recovery_email,
                "token": token,
                "type": "recovery"
            })

            if result.session is None or result.user is None:
                raise RuntimeError("Brak sesji odzyskiwania.")

        except Exception as error:
            print("Weryfikacja kodu:", type(error).__name__)
            st.error("Kod jest nieprawidłowy, wygasł lub wystąpił błąd połączenia.")
            return

        try:
            client.auth.update_user({
                "password": password
            })

        except Exception as error:
            print("Zmiana hasła:", type(error).__name__)

            try:
                client.auth.sign_out({"scope": "local"})
            except Exception:
                pass

            st.error(
                "Nie udało się zmienić hasła. "
                "Wybierz silniejsze hasło i wyślij nowy kod."
            )
            return

        # Zakończenie wcześniejszych sesji MyTulpy
        user_id = str(result.user.id)
        sessions, lock = get_session_store()

        with lock:
            for session_id, entry in list(sessions.items()):
                if entry["user_id"] == user_id:
                    sessions.pop(session_id, None)

        # Unieważnienie tokenów odświeżania sesji w Supabase
        try:
            client.auth.sign_out({"scope": "global"})
        except Exception as error:
            print("Zakończenie sesji:", type(error).__name__)

        st.session_state.pop("password_reset_email", None)

        st.success(
            "Hasło zostało zmienione! "
            "Możesz zalogować się nowym hasłem."
        )







def require_login():
    load_browser_cookie()

    try:
        user = restore_browser_session()
    except Exception as error:
        print("Przywracanie sesji:", type(error).__name__)
        st.warning(
            "Nie udało się potwierdzić sesji. "
            "Odśwież stronę lub zaloguj się ponownie."
        )
        user = None

    if user:
        return user

    if "supabase_client" in st.session_state:
        session_id = st.session_state.get("_browser_session_id")
        st.session_state.clear()
        st.session_state["_browser_session_id"] = session_id

    show_login()
    st.stop()


def logout():
    sessions, lock = get_session_store()
    session_id = st.session_state.get("_browser_session_id")
    with lock:
        entry = sessions.pop(session_id, None)

    if entry:
        with entry["lock"]:
            try:
                get_auth_client().auth.sign_out({"scope": "local"})
            except Exception as error:
                print("Wylogowanie z Supabase:", type(error).__name__)
                st.warning("Zakończono sesję MyTulpa. Supabase nie potwierdziło wylogowania.")

    st.session_state.clear()
    st.html(
        f"""
        <script>
        (() => {{
            const secure = location.protocol === "https:" ? "; Secure" : "";
            document.cookie = "{COOKIE_NAME}=; Path=/; Max-Age=0; SameSite=Strict" + secure;
            window.location.reload();
        }})();
        </script>
        """,
        unsafe_allow_javascript=True,
    )
    st.stop()





def delete_account(password):

    current_user = get_auth_client().auth.get_user().user

    if not current_user or not current_user.email:
        raise RuntimeError("Brak zalogowanego użytkownika.")

    user_id = str(current_user.id)

    # Ponowne uwierzytelnienie na osobnym kliencie
    client = get_supabase_client()

    try:
        result = client.auth.sign_in_with_password({
            "email": current_user.email,
            "password": password
        })

        if (
            result.session is None
            or result.user is None
            or str(result.user.id) != user_id
        ):
            raise RuntimeError("Nie udało się potwierdzić tożsamości.")

        deleted = client.rpc("delete_own_account").execute().data

        if deleted is not True:
            raise RuntimeError("Nie potwierdzono usunięcia konta.")

    except Exception:
        try:
            client.auth.sign_out({"scope": "local"})
        except Exception:
            pass
        raise

    # Usunięcie sesji użytkownika z pamięci aplikacji
    sessions, lock = get_session_store()

    with lock:
        for session_id, entry in list(sessions.items()):
            if entry["user_id"] == user_id:
                sessions.pop(session_id, None)