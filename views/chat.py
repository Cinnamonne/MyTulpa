import streamlit as st
from services.energy import EnergyExhausted
from services.ai import get_chat_response
from services.tulpa import show_tulpa, set_tulpa_mood, get_tulpa_avatar


TULPA_AVATAR = get_tulpa_avatar()


st.title("Rozmowa z Tulpą")
st.caption("Wiadomości są przesyłane do Gemini API. Nie podawaj poufnych danych.")

if "tulpa_chat" not in st.session_state:
    st.session_state["tulpa_chat"] = [
        {
            "role": "assistant",
            "content": "Cześć! Jak mogę Ci dzisiaj pomóc?"
        }
    ]

if "tulpa_chat_failed" not in st.session_state:
    st.session_state["tulpa_chat_failed"] = False

left, right = st.columns([1.2, 3])

with left:
    tulpa_placeholder = st.empty()

    if st.button("Nowa rozmowa"):
        st.session_state["tulpa_chat"] = [
            {
                "role": "assistant",
                "content": "Cześć! Jak mogę Ci dzisiaj pomóc?"
            }
        ]
        st.session_state["tulpa_chat_failed"] = False
        st.session_state.pop("chat_limit_message", None)
        st.session_state.pop("chat_count", None)
        set_tulpa_mood("default")
        st.rerun()

with right:
    messages = st.container(height=420, border=False, key="panel_chat")

    with messages:
        history = st.session_state["tulpa_chat"]
        count = st.session_state.get("chat_count", 30)
        if len(history) > count and st.button("Pokaż wcześniejsze wiadomości"):
            count += 30
            st.session_state["chat_count"] = count
        for message in history[-count:]:
            with st.chat_message(
                    message["role"],
                    avatar=TULPA_AVATAR if message["role"] == "assistant" else None
            ):
                st.write(message["content"])

    retry = False

    # Obsługa nieudanej odpowiedzi
    if st.session_state["tulpa_chat_failed"]:
        st.warning(st.session_state.get(
            "chat_limit_message",
            "Nie udało mi się teraz odpowiedzieć. Spróbujmy jeszcze raz."
        ))

        retry = st.button("Ponów próbę")

    prompt = st.chat_input(
        "Napisz do Tulpy...",
        disabled=st.session_state["tulpa_chat_failed"]
    )

    # Zapisanie nowej wiadomości
    if prompt:
        st.session_state["tulpa_chat"].append({
            "role": "user",
            "content": prompt
        })

        with messages:
            with st.chat_message("user"):
                st.write(prompt)

    # Nowe zapytanie lub ponowienie poprzedniego
    if prompt or retry:
        st.session_state.pop("chat_limit_message", None)
        with tulpa_placeholder.container():
            show_tulpa(width=330, mood="thoughtful")

        conversation = "\n".join(
            f'{message["role"]}: {message["content"]}'
            for message in st.session_state["tulpa_chat"][-12:]
        )

        with messages:
            with st.chat_message("assistant", avatar=TULPA_AVATAR):
                with st.spinner("Tulpa zastanawia się..."):
                    try:
                        response = get_chat_response(conversation)

                        answer = response["message"]
                        mood = response["mood"]

                        set_tulpa_mood(mood)

                        st.session_state["tulpa_chat"].append({
                            "role": "assistant",
                            "content": answer
                        })

                        st.session_state["tulpa_chat_failed"] = False

                    except EnergyExhausted as error:
                        st.session_state["tulpa_chat_failed"] = True
                        st.session_state["chat_limit_message"] = str(error)
                        set_tulpa_mood("default")
                    except Exception as error:
                        st.session_state["tulpa_chat_failed"] = True

                        set_tulpa_mood("default")

                        print(
                            "Błąd Gemini:",
                            type(error).__name__
                        )

        st.rerun()

with tulpa_placeholder.container():
    show_tulpa(width=330)
