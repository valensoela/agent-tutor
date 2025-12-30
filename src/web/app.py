import streamlit as st
from src.core.agent import AgentTutor
from src.database.chat_db import save_message, init_db, load_history
from src.database.vector_store import get_all_user_memories
from src.services.summarizer import summarize_messages

# DB SQLITE
init_db()

# PAGE CONFIG
st.set_page_config(
    page_icon="🤖",
    page_title="Agent Tutor",
    layout="centered",
    initial_sidebar_state="expanded",
)

# SIDEBAR
with st.sidebar:
    st.title(body="🔐 Login")

    # GET USER NAME
    user_name = st.text_input(label="Qual seu nome?", placeholder="Digite...")

    if user_name:
        st.success(body=f"Logado como: {user_name}", icon="✅")

    # PERFIL DO ALUNO
    if user_name:
        st.divider()
        st.subheader("🎓 Perfil de Aprendizado")

        memories = get_all_user_memories(user_id=user_name)

        # Busca o perfil mais recente
        profile = next(
            (m for m in reversed(memories) if m["metadata"].get("type") == "profile"),
            None,
        )

        if profile:
            st.info(profile["content"])
        else:
            st.info(
                "Perfil ainda não definido. Continue conversando para eu te conhecer!"
            )

        # MEMÓRIAS
        st.divider()

        if st.button("📋 Ver Todas as Memórias"):
            st.session_state.show_memories = not st.session_state.get(
                "show_memories", False
            )

        if st.session_state.get("show_memories", False):
            st.subheader("🧠 Histórico de Memória")

            if memories:
                st.write(f"**Total: {len(memories)} memórias**")

                for i, mem in enumerate(reversed(memories), 1):
                    if mem["metadata"].get("type") != "profile":
                        with st.expander(
                            f"Memória {i} - {mem['metadata'].get('date', 'N/A')}"
                        ):
                            st.write(f"**Tipo:** {mem['metadata'].get('type', 'N/A')}")
                            st.write(f"**Conteúdo:** {mem['content']}")
            else:
                st.info("Nenhuma memória salva ainda.")


# HEADER
st.markdown("# 🤖 Agent Tutor")
st.markdown("*Seu tutor pessoal de IA com memória*")

# VERIFY USER NAME
if not user_name:
    st.warning(
        body="Por favor, digite seu nome na barra lateral para começar.", icon="⚠️"
    )
    st.stop()

# USER SESSION
if "current_user" not in st.session_state or st.session_state.current_user != user_name:
    # NEW AGENT
    st.session_state.agent = AgentTutor(user_id=user_name)
    st.session_state.current_user = user_name

    # SQLite HISTORY
    historico = load_history(user_id=user_name, limit=20)

    if historico:
        st.session_state.messages = historico
    else:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": f"Olá {user_name}! 👋 Sou seu tutor pessoal de IA. Posso te ajudar a aprender qualquer assunto. Do que vamos falar hoje?",
            }
        ]

# CHAT HISTORY
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(body=msg["content"])

# INPUT
if prompt := st.chat_input("Digite sua mensagem..."):
    # SAVE USER MESSAGE
    save_message(user_id=user_name, role="user", content=prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # SHOW USER MESSSAGE
    with st.chat_message("user"):
        st.markdown(prompt)

    # SUMMARIZE MESSAGES
    if len(st.session_state.messages) > 10:
        with st.sidebar:
            with st.spinner("Consolidando memória..."):
                # THE LAST 5 MESSAGES
                to_summarize = st.session_state.messages[1:6]
                summary = summarize_messages(
                    llm=st.session_state.agent.llm, messages=to_summarize
                )

                if summary:
                    # NEW HISTORY
                    new_messages = [st.session_state.messages[0]]  # Mensagem inicial
                    new_messages.append(
                        {
                            "role": "assistant",
                            "content": f"Contexto anterior resumido: {summary}",
                        }
                    )
                    new_messages.extend(st.session_state.messages[6:])

                    st.session_state.messages = new_messages

    # ANSWER AI
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        # STREAMING
        for chunk in st.session_state.agent.ask(st.session_state.messages):
            full_response += chunk
            message_placeholder.markdown(full_response + "▌")

        message_placeholder.markdown(full_response)

    # SAVE AI MESSAGE
    st.session_state.messages.append({"role": "assistant", "content": full_response})
    save_message(user_id=user_name, role="assistant", content=full_response)

# FOOTER
st.divider()
st.caption(
    "💡 Dica: O tutor salva automaticamente informações importantes sobre você para personalizar o aprendizado!"
)
