# Outer Heaven AI Core ("Sheldon")

> **Status: v0.1-alpha (Offline Simulation Mode)**  
> This project is currently in an experimental prototype stage. Environmental and smart-home sensor data are simulated locally via `data/environment_state.json`. Real hardware integration (Home Assistant / MQTT) and local voice biometrics are planned for future releases.

A local, privacy-focused Smart-Home AI assistant powered by **Ollama** (`hermes3`), **LangChain**, and **Gradio**. Inspired by classic sitcom sci-fi and theoretical physics enthusiasts, "Sheldon" manages simulated household states, enforces strict multi-tier access control, and acts as a pedantic yet helpful coding tutor for Java and JavaScript.

---

## Features & Architecture

### Multi-Tier Security & Access Control
Outer Heaven strictly separates resident administrators from guests:

* **Admin Tier (Sudo / Read & Write):** Protected by password and a dynamic challenge-response authentication (`AuthMiddleware`) with automatic brute-force lockout. Grants full access to smart-home controls, status summaries, and system alerts.
* **Guest Tier (Read-Only & Key-Phrase Auth):**
  * Unauthenticated guests are denied access to any household data or commands.
  * Once authenticated via the required key-phrase (*"Doktor Cooper"*), guests receive read-only access to basic public information (e.g., weather, time).
  * Security-critical actions (e.g., unlocking doors, changing heating) remain strictly blocked for guests.

### Planned Voice-Biometrics & Wake-Word Pipeline (Roadmap)

```text
[Voice Input: "Hey Sheldon..."]
                                 │
                   [1. Wake-Word Detection]
                                 │
               [2. Speaker Verification (Biometrics)]
                   /                           \
        (Voice recognized: Admin)      (Voice unknown: Guest)
                  │                                │
          [Sudo / Write Mode]                     [Read-Only Mode]
  "Ja, wie kann ich helfen?"              "Für dich immer noch Doktor Cooper."
• Control locks, heating, scripts        • Read-only info (weather, time)
• Modify sensitive settings              • No command execution




[1. Guest asks: "Hey Sheldon, wie wird das Wetter?"]
                         │
        [2. System detects: UNAUTHENTICATED GUEST]
                         │
        [3. Sheldon responds:]
     "Für dich immer noch Doktor Cooper! Bitte identifiziere
      dich mit dem korrekten Titel, um Auskunft zu erhalten."
                         │
[4. Guest replies: "Doktor Cooper, wie wird das Wetter?"]
                         │
        [5. System verifies Key-Phrase "Doktor Cooper"]
                         │
               [6. Access Granted: READ-ONLY MODE]
        -> "Morgen regnet es in Graz bei 12 Grad."
```

Quickstart (Local Setup)
Prerequisites: Install Ollama locally and pull the required model:

Bash
ollama pull hermes3
Clone & Install Dependencies:

Bash
git clone [https://github.com/your-username/outer-heaven-ai.git](https://github.com/your-username/outer-heaven-ai.git)
cd outer-heaven-ai
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
Environment Configuration:
Copy .env.example to .env and set your local admin credentials:

Bash
cp .env.example .env
Run the Application:

Bash
python app.py
The Gradio web interface will open automatically at http://localhost:7860.

Legal Disclaimer & Fan-Project Notice
Non-Commercial Fan Project: This software is an independent, non-commercial hobby and educational project created purely for personal learning and entertainment.

Trademarks & Parody: The persona and wake-word "Sheldon" / "Doktor Cooper" are affectionate parodies inspired by the character Sheldon Cooper from The Big Bang Theory (Warner Bros. Entertainment Inc. / CBS). The project name "Outer Heaven" is a nod to the Metal Gear franchise (Konami). This project is not affiliated with, endorsed by, or sponsored by any of the respective trademark or copyright holders.

Liability Disclaimer: This software is provided "as is", without warranty of any kind. Do not connect this experimental prototype to critical physical security infrastructure (such as real door locks or alarm systems) without proper fail-safes. The author assumes no liability for any damages or malfunctions resulting from its use.



License
This project is licensed under the MIT License – see the LICENSE file for details.