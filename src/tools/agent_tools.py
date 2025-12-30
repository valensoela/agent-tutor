from langchain.tools import tool
from src.database.vector_store import add_memory, search_memory


# FACTORY CREATE SAVE MEMORY
def create_save_memory_tool(user_id: str):
    @tool
    def save_memory(text: str) -> str:
        """
        Salva informações importantes, fatos ou preferências sobre o aluno para consultas futuras.
        Use sempre que o aluno mencionar algo que ajude a personalizar o ensino a longo prazo.
        """
        add_memory(text=text, user_id=user_id, metadata_type="fact")
        return "Informação salva com sucesso."

    return save_memory


# FACTORY CREATE SEARCH MEMORY
def create_search_memory_tool(
    user_id: str, reranker, expand_query_func, get_history_func
):
    @tool
    def search_memory_tool(query: str) -> str:
        """
        Busca fatos passados e conhecimentos que o aluno já mencionou.
        Utiliza expansão de contexto e re-ranking para garantir que a memória seja precisa.
        """
        # GET CURRENT HISTORY
        current_history = get_history_func()

        # EXPAND QUERY
        query_optimized = expand_query_func(query, current_history)

        # RETRIEVAL
        docs = search_memory(query=query_optimized, user_id=user_id, k=10)

        if not docs:
            return "Nenhuma memória relevante encontrada para este assunto."

        # RE-RANKING
        pairs = [[query, doc.page_content] for doc in docs]
        scores = reranker.predict(pairs)

        # ORDER
        scored_docs = sorted(zip(scores, docs), key=lambda x: x[0], reverse=True)
        top_docs = [doc for score, doc in scored_docs[:3]]

        # FORMAT
        context = ""
        for doc in top_docs:
            data = doc.metadata.get("date", "Data desconhecida")
            context += f"[{data}: {doc.page_content}]\n"

        return f"Memórias recuperadas para '{query}':\n{context}"

    return search_memory_tool


# FACTORY CREATE UPDATE PROFILE
def create_update_profile_tool(user_id: str):
    @tool
    def update_profile(level: str, interest: str, difficulty: str) -> str:
        """Atualizar perfil pedagógico do aluno para ajustar o ensino."""
        profile = (
            f"Nível: {level} | Interesses: {interest} | Dificuldades: {difficulty}"
        )
        add_memory(text=profile, user_id=user_id, metadata_type="profile")

        return "Perfil pedagógico atualizado. O tutor agora está calibrado para este novo contexto."

    return update_profile


# GET ALL AGENTS TOOLS
def get_agent_tools(user_id: str, reranker, expand_query_func, get_history_func):
    """
    Retorna lista com todas as tools do agente.

    Args:
        user_id: ID do usuário
        reranker: Modelo de re-ranking
        expand_query_func: Função para expandir queries
        get_history_func: Função para obter histórico atual

    Returns:
        list: Lista de tools configuradas
    """
    return [
        create_save_memory_tool(user_id),
        create_search_memory_tool(
            user_id, reranker, expand_query_func, get_history_func
        ),
        create_update_profile_tool(user_id),
    ]
