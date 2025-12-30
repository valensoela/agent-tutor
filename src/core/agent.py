from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.messages import HumanMessage, AIMessage
from sentence_transformers import CrossEncoder

from src.core.prompt import get_adaptive_system_prompt, get_expansion_prompt
from src.tools.agent_tools import get_agent_tools

# ENV
load_dotenv()


# CLASS
class AgentTutor:
    def __init__(self, user_id: str):
        """Inicializa o agente tutor para um usuário específico."""
        self.user_id = user_id
        self.model_name = "gpt-4o-mini"
        self.current_history = []

        # MODELS
        self.llm = ChatOpenAI(model=self.model_name)
        self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

        # SYSTEM PROMPT FOR USER
        self.system_message = get_adaptive_system_prompt(user_id=self.user_id)

        # INTERNAL TOOLS
        self.tools = get_agent_tools(
            user_id=self.user_id,
            reranker=self.reranker,
            expand_query_func=self.expand_query,
            get_history_func=lambda: self.current_history,
        )

        # AGENT
        self.agent = create_agent(model=self.llm, tools=self.tools)

    def expand_query(self, query: str, history: list) -> str:
        """
        Transforma perguntas vagas em buscas ricas em contexto.
        Utiliza o histórico recente para enriquecer a query.
        """
        if not history or len(history) == 0:
            return query

        # LAST 3 MESSAGES
        msgs = history[-3:] if len(history) >= 3 else history
        context = "\n".join(
            [f"{message['role']}: {message['content']}" for message in msgs]
        )

        # EXPANDED PROMPT
        expansion_prompt = get_expansion_prompt(context=context, query=query)

        # OPTMIZED QUERY
        try:
            response = self.llm.invoke(expansion_prompt)
            enriched_query = response.content.strip()
            return enriched_query

        except Exception as e:
            print(f"Erro ao expandir query: {e}")
            return query

    def ask(self, history: list):
        """
        Processa a conversa e gera respostas em streaming.

        Args:
            history: Lista de dicionários [{"role": "user", "content": "..."}]

        Yields:
            str: Chunks da resposta do agente
        """
        # UPDATE CURRENT HISTORY
        self.current_history = history

        # MESSAGES LIST
        messages = [self.system_message]

        # CONVERT HISTORY TO LANGCHAIN
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))

        # STREAMINH
        try:
            for msg, chunk in self.agent.stream(
                {"messages": messages}, stream_mode="messages"
            ):
                if isinstance(msg, AIMessage) and msg.content:
                    yield msg.content

        except Exception as e:
            print(f"Erro no agente: {e}")
            yield f"Desculpe, ocorreu um erro ao processar sua mensagem: {str(e)}"
