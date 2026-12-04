from dataclasses import dataclass
import json
import os
from langchain_ollama import OllamaLLM


@dataclass
class TutorFocus:
    """Encapsulated context for guided problem-solving across programming and full-stack tasks."""

    domain: str = "General (Single Task)"
    stage: str = "1. Understand & Break Down"
    task_description: str = ""
    current_code: str = ""

    def formatted_task_context(self) -> str:
        task_text = self.task_description.strip() or "(No specific task description provided yet.)"
        return (
            f"Focus Domain: {self.domain}\n"
            f"Current Stage: {self.stage}\n"
            f"Task Description:\n{task_text}"
        )

    def formatted_code(self) -> str:
        return self.current_code.strip() or "(No code provided yet.)"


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

    return "\n".join([f"{i + 1}. {rule}" for i, rule in enumerate(rules_list)])


def _strip_json_fences(raw_text: str) -> str:
    """Removes optional ```json ... ``` wrappers if the model adds them."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def run_outer_heaven_agent(
    user_role: str = "guest",
    guest_authenticated: bool = False,
    user_query: str = "",
    chat_history: str = "",
    admin_name: str = "Admin",
    tutor_focus: TutorFocus | None = None,
)-> str:
    """Builds the contextual prompt, queries the local Ollama LLM, and returns the raw JSON response."""
    # Load static and dynamic context sources
    json_path = os.path.join("data", "environment_state.json")
    state = load_environment_state(json_path)

    prompt_template = load_system_prompt()
    formatted_rules = load_asimov_rules()
    normalized_role = user_role.upper()
    focus = tutor_focus or TutorFocus()

    # Replace placeholders sequentially so curly braces inside user code or JSON schemas stay intact
    replacements = {
        "{asimov_rules}": formatted_rules,
        "{user_role}": normalized_role,
        "{admin_name}": admin_name,
        "{guest_authenticated}": str(guest_authenticated),
        "{user_query}": user_query,
        "{task_context}": focus.formatted_task_context(),
        "{current_code}": focus.formatted_code(),
        "{chat_history}": chat_history,
        "{environment_state}": json.dumps(state, indent=2, ensure_ascii=False),
    }

    prompt = prompt_template
    for placeholder, value in replacements.items():
        prompt = prompt.replace(placeholder, value)

    # Build connection to Ollama / Hermes 3
    llm = OllamaLLM(model="hermes3", temperature=0.5, num_predict=2048, format="json")

    print(f"Outer Heaven analyzing request ({normalized_role} | Focus: {focus.domain}) via Hermes 3 ...\n")
    response = llm.invoke(prompt)

    print("--- A.I. Agent Response ---")
    print(response)
    return _strip_json_fences(response)