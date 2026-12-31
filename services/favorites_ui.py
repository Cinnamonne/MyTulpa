import streamlit as st


from services.database import (
    add_favorite,
    get_favorites,
    delete_favorite
)

def show_favorite_button(category, title, content="", *, key, compact=False):

   if st.button(
            "⭐" if compact else "⭐ Zapisz do ulubionych",
            key=key,
            help="Zapisz do ulubionych"
    ):

        try:
            added = add_favorite(category, title, content)

            if added:
                st.toast("Dodano do ulubionych!", icon="⭐")
            else:
                st.toast("Ta propozycja jest już w ulubionych.")

        except Exception as error:
            print("Ulubione:", type(error).__name__)
            st.error("Nie udało się zapisać propozycji.")





FAVORITE_CATEGORIES = {
    "all": "Wszystkie",
    "daily": "Wyzwania dzienne",
    "weekly": "Wyzwania tygodniowe",
    "creative": "Twórczy odpoczynek",
    "activity": "Aktywność fizyczna",
    "reflection": "Refleksje",
    "recipe": "Przepisy",
    "sleep": "Sen i odpoczynek"
}


def show_favorites():

    st.subheader("⭐ Moje ulubione")

    category = st.selectbox(
        "Kategoria",
        list(FAVORITE_CATEGORIES),
        format_func=lambda value: FAVORITE_CATEGORIES[value],
        key="favorites_filter"
    )

    try:
        favorites = get_favorites(
            None if category == "all" else category
        )
    except Exception:
        st.error("Nie udało się pobrać ulubionych.")
        return

    if not favorites:
        st.info("Nie masz jeszcze zapisanych propozycji.")
        return

    for item in favorites:

        with st.container(
            key=f"panel_favorite_{item['id']}"
        ):

            st.caption(
                FAVORITE_CATEGORIES.get(
                    item["category"], item["category"]
                )
            )

            st.markdown(f'#### {item["title"]}')

            if item["content"]:
                st.markdown(item["content"])

            if st.button(
                "🗑️ Usuń z ulubionych",
                key=f"delete_favorite_{item['id']}"
            ):
                try:
                    delete_favorite(item["id"])
                    st.rerun()
                except Exception:
                    st.error("Nie udało się usunąć propozycji.")