# 🤖 Agent Tutor - Tutor Educacional com IA e Memória

Um tutor educacional inteligente que usa IA (GPT-4o-mini) com **memória de longo prazo** para personalizar o ensino de acordo com o perfil de cada aluno. O sistema aprende com cada conversa e adapta suas explicações ao nível do estudante.

---

## 🎯 Funcionalidades

- ✅ **Memória de Longo Prazo**: Salva informações importantes sobre o aluno no ChromaDB
- ✅ **Perfil Adaptativo**: Ajusta o nível de explicação (iniciante, intermediário, avançado)
- ✅ **Busca Contextual Inteligente**: Usa expansão de query + re-ranking para encontrar memórias relevantes
- ✅ **Histórico Persistente**: SQLite carrega conversas anteriores automaticamente
- ✅ **Resumo Automático**: Condensa conversas longas mantendo o contexto
- ✅ **Interface Amigável**: Streamlit com chat interativo e dashboard de perfil
- ✅ **Streaming de Respostas**: Experiência fluida com respostas em tempo real
- ✅ **Observabilidade com LangSmith**: Monitoramento detalhado de todas as execuções do agente (traces visuais, latência, custo de tokens, erros, etc.)

---

## 📁 Estrutura do Projeto

```
agent-tutor/
├── src/
│   ├── core/
│   │   ├── agent.py              # Classe AgentTutor (ask + expand_query)
│   │   └── prompt.py             # System prompts e funções de prompt
│   ├── database/
│   │   ├── chat_db.py            # Gerenciamento SQLite (histórico)
│   │   └── vector_store.py       # Gerenciamento ChromaDB (memórias)
│   ├── services/
│   │   └── summarizer.py         # Sumarização automática de conversas
│   ├── tools/
│   │   └── agent_tools.py        # Factories para criar tools do LangChain
│   └── web/
│       └── app.py                # Aplicação Streamlit
├── data/
│   ├── chroma/                   # Banco vetorial (persistente)
│   └── sql/
│       └── sql.db                # Banco SQLite (histórico)
├── .env                          # Variáveis de ambiente
├── .env.example                  # Template de configuração
├── requirements.txt              # Dependências Python
├── main.py                       # Script de execução simplificado
└── README.md                     # Esta documentação
```

### 🏗️ Arquitetura Modular

O projeto segue o **princípio de responsabilidade única (SRP)**:

| Módulo | Responsabilidade |
|--------|------------------|
| `agent.py` | 🎯 Orquestração de conversas (ask + expand_query) |
| `agent_tools.py` | 🔧 Criação de ferramentas do LangChain |
| `prompt.py` | 📝 Geração de prompts e busca de perfil |
| `vector_store.py` | 💾 Operações no ChromaDB (memórias) |
| `chat_db.py` | 💾 Operações no SQLite (histórico) |
| `summarizer.py` | 📊 Resumo de conversas longas |
| `app.py` | 🖥️ Interface Streamlit |

---

## 🚀 Como Usar

### 1. Instalação

```bash
# Clone o repositório
git clone <seu-repo>
cd agent-tutor

# Crie um ambiente virtual com UV (recomendado)
uv init
uv venv

# Ative o ambiente virtual
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows

# Instale as dependências com UV (mais rápido e eficiente)
uv sync
```

### 2. Configuração

Crie um arquivo `.env` na raiz do projeto (use `.env.example` como referência):

```env
# Chave da API OpenAI (obrigatório)
OPENAI_API_KEY=sua_chave_api_aqui

# LangSmith (opcional, mas altamente recomendado para observabilidade)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=sua_langsmith_api_key
LANGCHAIN_PROJECT="agent-tutor"          # Nome do projeto no LangSmith

# Caminhos dos bancos de dados
SQLITE_PATH=./data/sql/sql.db
CHROMA_PATH=./data/chroma
```

**🔑 Como obter a chave da OpenAI:**
1. Acesse [platform.openai.com](https://platform.openai.com)
2. Crie uma conta ou faça login
3. Vá em "API Keys" e gere uma nova chave

**🔑 Como obter a chave LangSmith:**
1. Acesse [smith.langchain.com](https://smith.langchain.com)
2. Crie uma conta (ou faça login com GitHub/Google)
3. Vá em "Settings" → "API Keys" e gere uma nova chave
4. Crie ou use um projeto existente (o nome definido em `LANGCHAIN_PROJECT`)

Com essas variáveis habilitadas, todas as execuções do agente serão automaticamente enviadas ao LangSmith para visualização em tempo real.

### 3. Execução
```bash
uv run streamlit run src/web/app.py
```

Acesse no navegador: `http://localhost:8501`

**Acompanhe a observabilidade:**
- Abra o dashboard do seu projeto no LangSmith para ver traces detalhados de cada interação.

---

## 🧠 Como Funciona

### 📊 Fluxo Completo de Conversa

```mermaid
graph TD
    A[👤 Usuário faz login] --> B{Já tem histórico?}
    B -->|Sim| C[📥 Carrega do SQLite]
    B -->|Não| D[✨ Cria mensagem inicial]
    C --> E[💬 Exibe chat]
    D --> E
    E --> F[📝 Usuário envia mensagem]
    F --> G{Chat tem >10 msgs?}
    G -->|Sim| H[📊 Resume mensagens antigas]
    G -->|Não| I[⚙️ Processa normalmente]
    H --> I
    I --> J[🔍 Busca em memórias]
    J --> K[🤖 IA gera resposta]
    K --> L[💾 Salva no SQLite]
    L --> M[📈 Envia trace completo ao LangSmith]
    M --> E
```

### 🛠️ Ferramentas Disponíveis para o Agente

O agente tem acesso a 3 ferramentas especializadas:

1. **`save_memory`**: Salva fatos importantes sobre o aluno
   - Exemplo: "O aluno está estudando Python para Data Science"
   
2. **`search_memory_tool`**: Busca informações passadas com re-ranking
   - Usa expansão de query para melhorar a busca
   - Re-ranking com CrossEncoder para precisão
   
3. **`update_profile`**: Atualiza perfil pedagógico
   - Nível: iniciante, intermediário, avançado
   - Interesses e dificuldades do aluno

Todas as chamadas de tools, chains e LLM são rastreadas automaticamente pelo LangSmith.

### 🔍 Busca Contextual Inteligente

**Problema:** Perguntas vagas como "me explica melhor" não funcionam em buscas simples.

**Solução:** Expansão de query + Re-ranking

```python
# 1. Query original (vaga)
"me explica melhor"

# 2. Expansão com contexto (histórico recente)
→ "conceitos de variáveis em Python explicação iniciante"

# 3. Busca no ChromaDB
→ Retorna 10 documentos relevantes

# 4. Re-ranking com CrossEncoder
→ Ordena por relevância real
→ Retorna os 3 melhores resultados
```

(Todo o processo acima é visível em detalhes no LangSmith)

---

## 🎓 Exemplo de Uso Real

### Primeira Conversa

```
👤 Usuário: "Estou começando a estudar Python"

🤖 Tutor: [🔧 usa update_profile: nível=iniciante, interesse=Python]
         "Ótimo! Vou te ensinar Python do zero. Python é uma 
          linguagem de programação muito versátil e fácil de aprender..."
```

### Segunda Conversa (dias depois)

```
👤 Usuário: "Olá!"

🤖 Tutor: [📥 carrega histórico do SQLite]
         [🔍 busca perfil: "iniciante, Python"]
         "Olá! Vi que você estava estudando Python. 
          Quer continuar de onde paramos?"
```

### Durante a Conversa

```
👤 Usuário: "O que é uma variável?"

🤖 Tutor: [🔍 busca memórias sobre Python iniciante]
         "Uma variável é como uma caixa onde guardamos informações.
          Por exemplo: nome = 'João' cria uma caixa chamada 'nome'..."

👤 Usuário: "Agora entendi! Me explica sobre listas"

🤖 Tutor: [🔧 atualiza perfil: evoluiu em conceitos básicos]
         [💾 salva: "Aluno compreendeu conceito de variáveis"]
         "Perfeito! Listas são coleções de dados. Imagine uma 
          lista de compras: ['maçã', 'banana', 'laranja']..."
```

### Conversa Longa (>10 mensagens)

```
[Após 10 mensagens, o sistema automaticamente:]

📊 Resumindo contexto anterior...
✅ Resumo criado e inserido no histórico
→ Chat mantém contexto mas ocupa menos tokens
```

---

## 🛠️ Tecnologias Utilizadas

### Core
- **Python 3.12**: Linguagem base
- **LangChain**: Framework para construir aplicações com LLMs
- **OpenAI GPT-4o-mini**: Modelo de linguagem (rápido e eficiente)
- **LangSmith**: Observabilidade, debugging e análise de performance de agentes LangChain

### Banco de Dados
- **ChromaDB**: Banco vetorial para memórias de longo prazo
- **SQLite**: Banco relacional para histórico de conversas

### Interface
- **Streamlit**: Framework web para Python (interface moderna)

### Embeddings e Busca
- **OpenAI Embeddings**: Vetorização de texto
- **Sentence Transformers**: CrossEncoder para re-ranking

---

## 📊 Interface do Sistema

### Tela Principal

```
──────────────────────────────────────────
  🔐 Login                    [Sidebar]           
  Qual seu nome? [João_____]                      
  ✅ Logado como: João                            
                                                   
  ─────────────────────────────                   
  🎓 Perfil de Aprendizado                        
  ℹ️  Nível: Iniciante                            
     Interesses: Python, Data Science             
     Dificuldades: Loops                          
                                                   
  ─────────────────────────────                   
  📋 Ver Todas as Memórias                      
──────────────────────────────────────────

─────────────────────────────────────────
           🤖 Agent Tutor                      
   Seu tutor pessoal de IA com memória           
─────────────────────────────────────────
                                                
 🤖 Olá João! 👋 Sou seu tutor...               
                                                 
 👤 Quero aprender sobre listas em Python        
                                                 
 🤖 Perfeito! Listas são estruturas...           
                                                 
─────────────────────────────────────────
 Digite sua mensagem... [____] [Enviar]  
─────────────────────────────────────────
```

**LangSmith**: Você pode visualizar:
- Latência de cada tool
- Tokens consumidos por chamada
- Entrada/saída de cada chain
- Erros e retries
- Comparação entre sessões de diferentes alunos

---

## ⚙️ Configurações Avançadas

### Limites de Memória

Em `chat_db.py`, função `load_history`:
```python
def load_history(user_id: str, limit: int = 20):
    # Carrega últimas 20 mensagens por padrão
    # Ajuste 'limit' para mais ou menos contexto
```

### Resumo Automático

Em `app.py`:
```python
if len(st.session_state.messages) > 10:
    # Resume quando passa de 10 mensagens
    # Ajuste esse número conforme necessário
```

### Modelo de IA

Em `agent.py`:
```python
self.model_name = "gpt-4o-mini"
# Opções: "gpt-4o-mini", "gpt-4o", "gpt-4-turbo"
```

### Observabilidade LangSmith

```env
LANGCHAIN_TRACING_V2=true           # Ativa o tracing
LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
LANGCHAIN_API_KEY="ls__..."         # Sua chave
LANGCHAIN_PROJECT="Agent-Tutor"     # Nome do projeto (aparece no dashboard)
```

---

## 🧪 Testes

### Teste Básico

```bash
# 1. Execute a aplicação
uv run streamlit run src/web/app.py

# 2. Faça login com "Teste"
# 3. Digite: "Estou estudando Python"
# 4. Feche e reabra a aplicação
# 5. Faça login novamente com "Teste"
# ✅ O histórico deve ser carregado automaticamente
```

### Teste de Memória

```bash
# 1. Converse por algumas mensagens
# 2. Clique em "📋 Ver Todas as Memórias"
# ✅ Deve mostrar fatos salvos pelo agente
```

### Teste de Observabilidade

1. Execute a aplicação com as variáveis LangSmith configuradas
2. Faça uma conversa com pelo menos 3 mensagens
3. Acesse seu projeto no LangSmith
4. ✅ Você deve ver traces detalhados de cada interação (chains, tools, LLM calls)

---

## 📄 Licença

MIT License.