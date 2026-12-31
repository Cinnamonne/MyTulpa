import streamlit as st


def show_privacy_info():

    with st.expander("🔒 Prywatność i informacje o aplikacji"):

        st.markdown("""
        **O aplikacji**

        MyTulpa jest prototypem edukacyjnym wspierającym
        rozwój osobisty, odpoczynek i budowanie zdrowych nawyków.
        Jest przeznaczona dla osób pełnoletnich.

        **Przechowywanie danych**

        Dane konta, zainteresowania, wpisy w dziennikach,
        refleksje, wyzwania, ulubione i postępy
        są przechowywane w bazie Supabase.

        **Korzystanie ze sztucznej inteligencji**

        Wiadomości z rozmów, zainteresowania oraz wybrane
        dane dotyczące samopoczucia i aktywności mogą być
        przekazywane do Gemini API podczas korzystania
        z funkcji AI.

        Unikaj podawania poufnych danych i informacji
        umożliwiających identyfikację innych osób.

        Odpowiedzi AI mogą zawierać błędy.
        MyTulpa nie zastępuje lekarza, psychologa ani terapeuty.

        **Usuwanie danych**

        Możesz usuwać wpisy z dzienników i ulubione.
        Usunięcie konta wraz z przypisanymi rekordami
        w bazie aplikacji jest dostępne w sekcji
        Moja Tulpa → Konto.
        """)