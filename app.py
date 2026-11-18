import json
import os
import gradio as gr
from dotenv import load_dotenv
from src.agent import run_outer_heaven_agent
from src.auth import AuthMiddleware

load_dotenv()

auth = AuthMiddleware(max_attempts=3, lockout_hours=4)

CORRECT_PASSWORD = os.getenv("CORRECT_PASSWORD", "standard-fallback")
CORRECT_CHALLENGE_ANSWER = os.getenv("CORRECT_CHALLENGE_ANSWER", "0000")
ADMIN_NAME = os.getenv("ADMIN_NAME", "Admin")


def chat_with_sheldon(message, history, user_role, guest_authenticated, pwd_input, challenge_input):
    # Format conversation history for context awareness
    formatted_history = ""
    for item in history:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            user_msg, ai_msg = item
            formatted_history += f"User: {user_msg}\nSheldon: {ai_msg}\n"
        elif isinstance(item, dict):
            role = item.get("role", "")
            content = item.get("content", "")
            formatted_history += f"{role}: {content}\n"

    # Invoke the AI agent
    raw_response = run_outer_heaven_agent(
        user_role=user_role,
        guest_authenticated=guest_authenticated or (user_role == "admin"),
        user_query=message,
        chat_history=formatted_history,
        admin_name=ADMIN_NAME
    )

    try:
        response_json = json.loads(raw_response)
        spoken_text = response_json.get("spoken_response", "Keine Antwort erhalten.")
        code_snippet = response_json.get("code_snippet", "")

        final_output = spoken_text
        if code_snippet and code_snippet.strip():
            final_output += f"\n\n```java\n{code_snippet}\n```"

        # Log smart-home actions for future hardware integration
        actions = response_json.get("system_actions", [])
        if actions and response_json.get("access_granted"):
            print(f"[ACTION EXECUTION] Commands to execute: {actions}")

        return final_output

    except json.JSONDecodeError:
        # Fallback if the LLM returns raw text instead of valid JSON
        return raw_response


with gr.Blocks(title="Outer Heaven AI - Sheldon") as demo:
    gr.Markdown("# Outer Heaven AI Core (Sheldon)")

    # Login section (hidden after successful authentication)
    with gr.Column(visible=True) as login_container:
        gr.Markdown("### Bitte anmelden")
        user_role_input = gr.Radio(["guest", "admin"], value="guest", label="Benutzerrolle")
        guest_auth_input = gr.Checkbox(label="Gast authentifiziert (hat 'Doktor Cooper' gesagt)", value=False)

        pwd_input = gr.Textbox(label="Admin Passwort", type="password", placeholder="...")
        challenge_input = gr.Textbox(label="Challenge", placeholder="...")

        login_btn = gr.Button("Anmelden / Starten", variant="primary")
        login_output = gr.Markdown()

    # Main chat interface (revealed after login)
    with gr.Column(visible=False) as chat_container:
        gr.ChatInterface(
            fn=chat_with_sheldon,
            additional_inputs=[
                user_role_input,
                guest_auth_input,
                pwd_input,
                challenge_input
            ],
            textbox=gr.Textbox(placeholder="Ask Sheldon something..."),
        )

    def handle_login(user_role, guest_auth, pwd, challenge):
        if user_role == "admin":
            success, auth_message = auth.verify_credentials(
                pwd, CORRECT_PASSWORD, challenge, CORRECT_CHALLENGE_ANSWER
            )
            if not success:
                return gr.update(visible=True), gr.update(visible=False), f"ACCESS DENIED: {auth_message}"

        return gr.update(visible=False), gr.update(visible=True), "ACCESS GRANTED!"

    login_btn.click(
        fn=handle_login,
        inputs=[user_role_input, guest_auth_input, pwd_input, challenge_input],
        outputs=[login_container, chat_container, login_output]
    )


if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, inbrowser=True)
    
    
    
    