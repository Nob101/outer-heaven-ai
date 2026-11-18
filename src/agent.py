import json
import os
from langchain_ollama import OllamaLLM


def load_environment_state(file_path: str) -> dict:
    """Loads the current sensor state from the JSON file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_system_prompt() -> str:
    """Loads the system prompt template from the TXT file."""
    prompt_path = os.path.join("prompts", "system_prompt.txt")
    if not os.path.exists(prompt_path):
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")
        
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()


def load_asimov_rules() -> str:
    """Reads the Asimov rules from JSON and formats them as a numbered list."""
    rules_path = os.path.join("prompts", "asimov_rules.json")
    if not os.path.exists(rules_path):
        return ""
    
    with open(rules_path, "r", encoding="utf-8") as f:
        rules_list = json.load(f)
    
    return "\n".join([f"{i+1}. {rule}" for i, rule in enumerate(rules_list)])


def run_outer_heaven_agent(
    user_role: str = "guest",
    guest_authenticated: bool = False,
    user_query: str = "",
    chat_history: str = "",
    admin_name: str = "Admin"
):
    json_path = os.path.join("data", "environment_state.json")
    state = load_environment_state(json_path)
    
    prompt_template = load_system_prompt()
    formatted_rules = load_asimov_rules()
    
    prompt = prompt_template.format(
        asimov_rules=formatted_rules,
        user_role=user_role.upper(),
        admin_name=admin_name,
        guest_authenticated=guest_authenticated,
        chat_history=chat_history,
        user_query=user_query,
        environment_state=json.dumps(state, indent=2)
    )
    
    # Build connection to Ollama / Hermes 3
    llm = OllamaLLM(model="hermes3", temperature=0.5, num_predict=2048)

    print(f"Outer Heaven analyzing request ({user_role.upper()}) via Hermes 3 ...\n")
    response = llm.invoke(prompt)
    
    print("--- A.I. Agent Response ---")
    print(response)
    return response

