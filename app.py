import json
import os
import gradio as gr
from dotenv import load_dotenv
from src.agent import TutorFocus, run_outer_heaven_agent
from src.auth import AuthMiddleware

# Load environment variables from .env file
load_dotenv()

# Initialize authentication middleware (locks out after 3 failed attempts for 4 hours)
auth = AuthMiddleware(max_attempts=3, lockout_hours=4)

CORRECT_PASSWORD = os.getenv("CORRECT_PASSWORD", "standard-fallback")
CORRECT_CHALLENGE_ANSWER = os.getenv("CORRECT_CHALLENGE_ANSWER", "0000")
ADMIN_NAME = os.getenv("ADMIN_NAME", "Admin")

# Available focus scopes for guided problem-solving
FOCUS_DOMAINS = [
    "General (Single Task)",
    "Backend",
    "Frontend",
    "Fullstack: Backend First",
    "Fullstack: Frontend First",
]

# Structured tutoring phases inspired by socratic guidance
TUTOR_STAGES = [
    "1. Understand & Break Down",
    "2. Step-by-Step Implementation",
    "3. Debugging & Edge Cases",
]


def chat_with_Steffi(
    message,
    history,
    user_role,
    guest_authenticated,
    pwd_input,
    challenge_input,
    focus_domain,
    tutor_stage,
    task_description,
    current_code,
):
    """Processes a Gradio chat turn, delegates to the agent, and formats the structured JSON response."""
    # Convert Gradio chat history into a plain-text transcript for the LLM prompt
    formatted_history = ""
    for item in history:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            user_msg, ai_msg = item
            formatted_history += f"User: {user_msg}\nSteffi: {ai_msg}\n"
        elif isinstance(item, dict):
            role = item.get("role", "")
            content = item.get("content", "")
            formatted_history += f"{role}: {content}\n"

    # Encapsulate current tutoring domain, stage, task statement, and code draft
    focus = TutorFocus(
        domain=focus_domain or FOCUS_DOMAINS[0],
        stage=tutor_stage or TUTOR_STAGES[0],
        task_description=task_description or "",
        current_code=current_code or "",
    )

    # Invoke the local AI agent (admins are implicitly authenticated after passing login)
    raw_response = run_outer_heaven_agent(
        user_role=user_role,
        guest_authenticated=guest_authenticated or (user_role == "admin"),
        user_query=message,
        chat_history=formatted_history,
        admin_name=ADMIN_NAME,
        tutor_focus=focus,
    )

    try:
        # Parse structured JSON output from the model
        response_json = json.loads(raw_response, strict=False)
        spoken_text = response_json.get("spoken_response", "No response received.")
        code_snippet = response_json.get("code_snippet", "")

        # Append optional code block only when the tutor explicitly provides one
        final_output = spoken_text
        if code_snippet and code_snippet.strip():
            final_output += f"\n\n```\n{code_snippet}\n```"

        # Log smart-home control actions for future hardware integration
        actions = response_json.get("system_actions", [])
        if actions and response_json.get("access_granted"):
            print(f"[ACTION EXECUTION] Commands to execute: {actions}")

        return final_output

    except json.JSONDecodeError:
        # Fallback if the LLM returns raw text instead of valid JSON
        return raw_response


# Build Gradio Web UI
with gr.Blocks(title="Outer Heaven AI - Steffi") as demo:
    gr.Markdown("# Outer Heaven AI Core (Steffi)")

    # Session state stored across chat turns
    active_role_state = gr.State("guest")
    guest_auth_state = gr.State(False)

    # Login section (hidden after successful authentication or guest entry)
    with gr.Column(visible=True) as login_container:
        gr.Markdown("### Sign In")

        with gr.Row():
            # Left box: passwordless guest entry with restricted permissions
            with gr.Column(scale=1):
                with gr.Group():
                    gr.Markdown("#### Guest Access")
                    gr.Markdown(
                        "Limited read-only / tutoring access without password. "
                        "Smart-home write actions and admin controls remain restricted."
                    )
                    guest_btn = gr.Button("Continue as Guest", variant="secondary")

            # Right box: admin sign-in via AuthMiddleware
            with gr.Column(scale=1):
                with gr.Group():
                    gr.Markdown("#### Admin Access")
                    pwd_input = gr.Textbox(label="Admin Password", type="password", placeholder="...")
                    challenge_input = gr.Textbox(
                        label="Challenge",
                        info=auth.get_dynamic_challenge(),
                        placeholder="...",
                    )
                    admin_login_btn = gr.Button("Admin Sign In", variant="primary")

        login_output = gr.Markdown()

    # Main chat interface (revealed after login or guest entry)
    with gr.Column(visible=False) as chat_container:
        with gr.Row(equal_height=False):
            # Left wrapper column: collapsible settings box
            with gr.Column(scale=1, min_width=360):
                with gr.Accordion("Guided Tutor Focus (Task, Layer & Code)", open=True):
                    focus_domain_input = gr.Dropdown(
                        choices=FOCUS_DOMAINS,
                        value=FOCUS_DOMAINS[0],
                        label="Focus Domain",
                    )
                    tutor_stage_input = gr.Dropdown(
                        choices=TUTOR_STAGES,
                        value=TUTOR_STAGES[0],
                        label="Solution Stage",
                    )
                    task_description_input = gr.Textbox(
                        label="Task Description (for any exercise or full-stack project)",
                        value="",
                        lines=4,
                        placeholder="Paste the current problem statement here (leave empty for general questions)...",
                    )
                    current_code_input = gr.Code(
                        label="Current Code",
                        language=None,
                        lines=10,
                    )

            # Right column: chat window
            with gr.Column(scale=2, min_width=500):
                gr.ChatInterface(
                    fn=chat_with_Steffi,
                    additional_inputs=[
                        active_role_state,
                        guest_auth_state,
                        pwd_input,
                        challenge_input,
                        focus_domain_input,
                        tutor_stage_input,
                        task_description_input,
                        current_code_input,
                    ],
                    textbox=gr.Textbox(placeholder="Ask Steffi something..."),
                )

    def handle_guest_login():
        """Grants restricted guest access without requiring a password."""
        return (
            "guest",
            True,
            gr.update(visible=False),
            gr.update(visible=True),
            "GUEST ACCESS GRANTED (restricted mode).",
        )

    def handle_admin_login(pwd, challenge):
        """Validates admin credentials via AuthMiddleware and toggles UI visibility."""
        success, auth_message = auth.verify_credentials(
            pwd, CORRECT_PASSWORD, challenge, CORRECT_CHALLENGE_ANSWER
        )
        if not success:
            return (
                "guest",
                False,
                gr.update(visible=True),
                gr.update(visible=False),
                f"ACCESS DENIED: {auth_message}",
            )

        return (
            "admin",
            True,
            gr.update(visible=False),
            gr.update(visible=True),
            "ADMIN ACCESS GRANTED!",
        )

    guest_btn.click(
        fn=handle_guest_login,
        inputs=[],
        outputs=[active_role_state, guest_auth_state, login_container, chat_container, login_output],
    )

    admin_login_btn.click(
        fn=handle_admin_login,
        inputs=[pwd_input, challenge_input],
        outputs=[active_role_state, guest_auth_state, login_container, chat_container, login_output],
    )

if __name__ == "__main__":
    # Launch local Gradio server on all interfaces
    demo.launch(server_name="0.0.0.0", server_port=7860, inbrowser=True)