import autogen
from tools import create_snapshot, rollback_from_snapshot, commit_changes, get_last_commit_diff

# ... (configuração do Ollama como antes) ...

# --- Agentes ---

# O UserProxyAgent agora é o nosso "Supervisor de Workflow"
user_proxy = autogen.UserProxyAgent(
    name="WorkflowSupervisor",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=15,
    code_execution_config={"work_dir": "/path/to/project"},
    # Registra as novas ferramentas
    function_map={
        "create_snapshot": create_snapshot,
        "rollback_from_snapshot": rollback_from_snapshot,
        "commit_changes": commit_changes,
        "get_last_commit_diff": get_last_commit_diff,
    }
)

code_writer = autogen.AssistantAgent(name="CodeWriter", llm_config=llm_config)
code_reviewer = autogen.AssistantAgent(
    name="CodeReviewer",
    llm_config=llm_config,
    system_message="Você é um revisor de código. Analise o diff fornecido e aponte possíveis problemas ou sugira melhorias."
)

# ... (outros agentes) ...

groupchat = autogen.GroupChat(agents=[user_proxy, code_writer, code_reviewer], messages=[], max_round=20)
manager = autogen.GroupChatManager(groupchat=groupchat, llm_config=llm_config)

# --- O Novo Fluxo de Tarefa ---

# A tarefa inicial agora é uma sequência de passos para o supervisor
initial_task = """
A tarefa é adicionar uma nova rota '/status' a um aplicativo Flask em 'app.py'.

Siga estes passos estritamente:
1.  Primeiro, crie um snapshot do diretório de trabalho '/path/to/project' e salve-o em '/path/to/snapshots'.
2.  Instrua o CodeWriter para adicionar a nova rota.
3.  Quando o CodeWriter terminar, commite as alterações com a mensagem "feat: add /status endpoint".
4.  Obtenha o diff do último commit.
5.  Passe o diff para o CodeReviewer e peça uma análise.
6.  Se a revisão for aprovada, termine. Se não, instrua o CodeWriter a fazer as correções.
"""

user_proxy.initiate_chat(manager, message=initial_task)
