import streamlit as st
from services.database import get_user_profile
from services.tulpa import show_tulpa, get_bond_name
from services.database import update_tulpa_name
from services.favorites_ui import show_favorites

from services.auth import delete_account, logout

from services.privacy import show_privacy_info


st.title("Moja Tulpa")
tab_profile, tab_favorites, tab_account = st.tabs([
    "🐾 Profil Tulpy",
    "⭐ Ulubione",
    "⚙️ Konto"
])

with tab_profile:


    profile = get_user_profile()
    xp = profile["experience_points"]
    level = xp // 100 + 1
    progress = xp % 100

    # Tulpa poza ramką, na środku ekranu.
    with st.container(key="center_tulpa", horizontal=True, horizontal_alignment="center"):
        show_tulpa(width=390)

    _, center, _ = st.columns([1, 3, 1])

    with center:
        with st.container(border=False, key="panel_profile"):
            with st.expander("🌿 Personalizacja Tulpy"):
                with st.form("tulpa_name_form"):
                    new_name = st.text_input(
                        "Imię Twojej Tulpy",
                        value=profile["tulpa_name"],
                        max_chars=30
                    )

                    if st.form_submit_button("Zapisz imię"):
                        if new_name.strip():
                            update_tulpa_name(new_name)
                            st.rerun()
                        else:
                            st.warning("Wprowadź imię Tulpy.")
            left, right = st.columns(2)
            with left:
                st.metric("Punkty doświadczenia", xp)
            with right:
                st.metric("Poziom więzi", level)

            st.subheader(get_bond_name(level))
            st.progress(progress / 100)
            st.caption(f"Do kolejnego poziomu: {100 - progress} XP")
            with st.expander("🏆 Moje osiągnięcia"):

                achievements = [
                    (10, "🌱 Pierwszy krok"),
                    (100, "🌿 Budowanie nawyków"),
                    (250, "🍀 Wspólna podróż"),
                    (500, "🌳 Silna więź"),
                    (1000, "✨ Razem przez świat")
                ]

                for required_xp, name in achievements:
                    if xp >= required_xp:
                        st.success(f"{name} — odblokowano!")
                    else:
                        st.caption(f"🔒 {name} — {xp}/{required_xp} XP")

                        st.progress(min(xp / required_xp, 1.0))



with tab_favorites:
    show_favorites()




with tab_account:

    st.subheader("Ustawienia konta")
    show_privacy_info()

    with st.container(key="panel_delete_account"):

        st.markdown("#### Usunięcie konta")

        st.warning(
            "Usunięcie konta jest nieodwracalne. "
            "Utracisz swoją Tulpę, punkty doświadczenia, "
            "dzienniki, ulubione i pozostałe zapisane dane."
        )

        with st.form("delete_account_form", clear_on_submit=True):

            password = st.text_input(
                "Potwierdź swoje hasło",
                type="password"
            )

            confirmed = st.checkbox(
                "Rozumiem konsekwencje i chcę usunąć konto."
            )

            submitted = st.form_submit_button(
                "Usuń konto na zawsze"
            )

        if submitted:

            if not confirmed:
                st.warning("Potwierdź swoją decyzję.")

            elif not password:
                st.warning("Wprowadź hasło.")

            else:
                try:
                    delete_account(password)

                except Exception as error:
                    print("Usuwanie konta:", type(error).__name__)

                    st.error(
                        "Nie udało się potwierdzić usunięcia konta. "
                        "Sprawdź hasło i połączenie."
                    )

                else:
                    st.success("Konto zostało usunięte.")
                    logout()