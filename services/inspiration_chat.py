import streamlit as st
from services.energy import EnergyExhausted
from services.tulpa import get_tulpa_avatar


def show_inspiration_chat(section, title, question, placeholder, advisor):

    history_key = f"{section}_history"

    if history_key not in st.session_state:
        st.session_state[history_key] = []

    history = st.session_state[history_key]

    left, right = st.columns([1, 2])

    with left:
        st.markdown(f"#### {title}")

        with st.form(f"{section}_form", clear_on_submit=True):

            situation = st.text_area(
                question,
                placeholder=placeholder,
                height=100
            )

            submitted = st.form_submit_button(
                "Poproś Tulpę o wskazówkę"
            )

        if st.button("Nowa rozmowa", key=f"{section}_reset"):
            history.clear()
            st.session_state.pop(f"{section}_count", None)

        st.caption("Historia tej rozmowy jest przesyłana do Gemini.")

    with right:
        st.markdown("#### Wskazówki Tulpy")

        with st.container(
            height=380,
            border=False,
            key=f"panel_{section}_conversation"
        ):

            count = st.session_state.get(f"{section}_count", 30)
            if len(history) > count and st.button(
                "Pokaż wcześniejsze wiadomości", key=f"{section}_more"
            ):
                count += 30
                st.session_state[f"{section}_count"] = count
            for message in history[-count:]:
                with st.chat_message(
                    message["role"],
                    avatar=get_tulpa_avatar()
                    if message["role"] == "assistant"
                    else None
                ):
                    st.write(message["content"])

            if submitted and situation.strip():

                with st.chat_message("user"):
                    st.write(situation)

                # Ostatnich 6 wiadomości i aktualne pytanie
                conversation = "\n".join(
                    f'{message["role"]}: {message["content"]}'
                    for message in history[-6:]
                )

                conversation += f"\nuser: {situation}"

                with st.chat_message(
                    "assistant",
                    avatar=get_tulpa_avatar()
                ):
                    with st.spinner("Tulpa zastanawia się..."):
                        try:
                            answer = advisor(conversation)

                            history.append({
                                "role": "user",
                                "content": situation
                            })

                            history.append({
                                "role": "assistant",
                                "content": answer
                            })

                            st.write(answer)

                        except EnergyExhausted as error:
                            st.warning(str(error))
                        except Exception:
                            st.error(
                                "Nie udało się uzyskać odpowiedzi."
                            )

            elif not history:
                st.caption("Tutaj pojawią się wskazówki Tulpy.")
