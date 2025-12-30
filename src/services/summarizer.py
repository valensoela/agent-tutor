def summarize_messages(llm: object, messages: list) -> str:
    """Transformar uma lista de mensagens em um resumo conciso."""
    if len(messages) <= 4:
        return ""

    content = "\n".join([f"{m["role"]}: {m["content"]}" for m in messages])
    prompt = (
        f"Resuma a conversa abaixo em um único parágrafo curto, "
        f"focando no progresso do aluno e tópicos discutidos:\n\n{content}"
    )
    response = llm.invoke(prompt)

    return response.content
