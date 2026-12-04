

https://github.com/user-attachments/assets/e3852c57-b73b-4cf6-8876-5d2f82cb2708

# Outer Heaven AI Core ("Steffi")

> **Status: v0.1-alpha (Offline Simulation Mode)**  
> This project is currently in an experimental prototype stage. Environmental and smart-home sensor data are simulated locally via `data/environment_state.json`. Real hardware integration (Home Assistant / MQTT) and local voice biometrics are planned for future releases.

A local, privacy-focused Smart-Home AI assistant powered by **Ollama** (`hermes3`), **LangChain**, and **Gradio**. Inspired by classic sitcom sci-fi and theoretical physics enthusiasts, "Steffi" manages simulated household states, enforces strict multi-tier access control, and acts as a pedantic yet helpful coding tutor for Java and JavaScript.

---

## Features & Architecture

### Socratic Coding & Full-Stack Tutor
Built around a strict "no spoon-feeding" tutoring approach, Steffi guides users step-by-step instead of handing out ready-to-submit solutions:
- **Configurable Focus Domains:** Supports `General (Single Task)`, `Backend`, `Frontend`, `Fullstack: Backend First`, and `Fullstack: Frontend First` to keep architectural guidance focused on the right layer.
- **Structured Solution Stages:** Adapts feedback across `1. Understand & Break Down`, `2. Step-by-Step Implementation`, and `3. Debugging & Edge Cases`.
- **Live Code & Task Context:** Inspects the user's current code draft alongside the problem statement and responds via a structured JSON output schema (`spoken_response`, `code_snippet`, `system_actions`, `alerts`).


### Multi-Tier Security & Access Control
Outer Heaven separates resident administrators from guests:
- **Admin Tier (Sudo / Read & Write):** Protected by password and a dynamic challenge-response check (`AuthMiddleware`) with automatic brute-force lockout (3 attempts, 4-hour lockout). Grants full access to simulated smart-home controls, status summaries, and system alerts.
- **Guest Tier (Read-Only & Restricted Mode):**
  - Currently accessible in the Web UI via passwordless guest entry with restricted permissions.
  - Guests can use the coding tutor and query basic read-only information, while security-critical smart-home write actions remain strictly blocked.
  - Key-phrase verification (`"Stefanie"`) is designed as part of the upcoming voice-biometrics pipeline.

### Current Prototype Scope & Known Limitations
This repository is built as a **local testbed and learning environment** rather than a production-ready security system:
- **In-Memory Auth State:** Failed login counters and lockout timers in `AuthMiddleware` are stored in memory and reset when the application restarts.
- **UI & Prompt-Level Guardrails:** Role separation (`Admin` vs. `Guest`) and action restrictions are currently enforced via Gradio session state and system prompt rules rather than hardened backend middleware.
- **Simulated Hardware Actions:** Smart-home commands are parsed as structured JSON and logged to the console without executing real device actions.
- **Tooling & Release Automation:** Includes experimental container files (`Dockerfile`, `docker-compose.yml`) as well as Node-based `semantic-release` configuration (`package.json`, `.releaserc.json`, `.github/workflows/release.yml`) for automated GitHub release tagging.
- **Mixed-Language Prototype:** Documentation and prompt instructions are primarily in English, while selected auth messages and voice-pipeline examples include German localization.

### Planned Voice-Biometrics & Wake-Word Pipeline (Roadmap)

```text
[Voice Input: "Hey Steffi..."]
                                 │
                   [1. Wake-Word Detection]
                                 │
               [2. Speaker Verification (Biometrics)]
                   /                           \
        (Voice recognized: Admin)      (Voice unknown: Guest)
                  │                                │
          [Sudo / Write Mode]                     [Read-Only Mode]
  "Ja, wie kann ich helfen?"              "Für dich immer noch Stefanie."
• Control locks, heating, scripts        • Read-only info (weather, time)
• Modify sensitive settings              • No command execution




[1. Guest asks: "Hey Steffi, wie wird das Wetter?"]
                         │
        [2. System detects: UNAUTHENTICATED GUEST]
                         │
        [3. Steffi responds:]
     "Für dich immer noch Stefanie! So gut kennen wir uns nicht!"
                         │
[4. Guest replies: "Stefanie, wie wird das Wetter?"]
                         │
        [5. System verifies Key-Phrase "Stefanie"]
                         │
               [6. Access Granted: READ-ONLY MODE]
        -> "Morgen regnet es in Graz bei 12 Grad."
```

## Quickstart (Local Setup)

### 1. Prerequisites
Install [Ollama](https://ollama.com/) locally and pull the required model:

```bash
ollama pull hermes3
```

### 2. Clone & Install Dependencies

```bash
git clone https://github.com/Nob101/outer-heaven-ai.git
cd outer-heaven-ai
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and configure your local admin credentials:

```bash
cp .env.example .env
```

### 4. Run the Application

```bash
python app.py
```

The Gradio web interface will open automatically at `http://localhost:7860`.

---

## Legal Disclaimer & Fan-Project Notice

- **Non-Commercial Fan Project:** This software is an independent, non-commercial hobby and educational project created purely for personal learning and entertainment.
- **Trademarks & Homages:** The project name "Outer Heaven" is a nod to the *Metal Gear* franchise (Konami). This project is not affiliated with, endorsed by, or sponsored by any of the respective trademark or copyright holders.
- **Liability Disclaimer:** This software is provided "as is", without warranty of any kind. Do not connect this experimental prototype to critical physical security infrastructure (such as real door locks or alarm systems) without proper fail-safes. The author assumes no liability for any damages or malfunctions resulting from its use.

---

## License

This project is licensed under the MIT License – see the [LICENCE](LICENCE) file for details.
