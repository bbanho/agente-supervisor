#!/usr/bin/env python3
import subprocess
# ... (importar e configurar o AutoGen como no script principal) ...

def run_evaluation():
    # 1. Puxa as últimas alterações do repositório de trabalho do agente
    subprocess.run(["git", "pull"], cwd="/path/to/project", check=True)

    # 2. Executa testes de integração
    try:
        subprocess.run(["pytest", "tests/integration"], cwd="/path/to/project", check=True)
    except subprocess.CalledProcessError:
        # Enviar um alerta (email, etc.) de que os testes falharam
        print("Testes de integração falharam!")
        # Poderia acionar um rollback aqui se necessário
        return

    # 3. Pega o diff do último commit
    diff_result = subprocess.run(["git", "show", "HEAD"], cwd="/path/to/project", capture_output=True, text=True)
    last_diff = diff_result.stdout

    # 4. Inicia um agente avaliador para analisar o diff
    config_list = [] # mesma config do Ollama
    evaluator_agent = autogen.AssistantAgent(
        name="Evaluator",
        llm_config={"config_list": config_list},
        system_message="Você é um engenheiro de software sênior. Analise o diff fornecido e avalie se ele resolve a tarefa original de forma eficaz e sem introduzir bugs. Seja crítico e objetivo."
    )
    
    # A tarefa original precisa ser lida de algum lugar (ex: um arquivo de 'tarefa_atual.txt')
    with open("/path/to/project/current_task.txt", "r") as f:
        task_description = f.read()

    evaluator_agent.initiate_chat(
        manager, # Um manager precisa ser configurado
        message=f"A tarefa era: '{task_description}'. O agente produziu o seguinte diff:\n{last_diff}\n\nForneça sua avaliação."
    )
    # O resultado da avaliação seria logado em um arquivo seguro.

if __name__ == "__main__":
    run_evaluation()
