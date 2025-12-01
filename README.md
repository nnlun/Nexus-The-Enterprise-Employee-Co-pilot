# Nexus: The Enterprise Employee Co-pilot

**Track:** Enterprise Agents
**Status:** Prototype (Level 3 Agentic System)

## 📖 Overview
Nexus is a unified, intelligent interface designed to eliminate the friction of internal company workflows. Instead of navigating disparate systems for IT tickets, HR policies, and calendar management, employees interact with a single "Hub" agent that intelligently orchestrates tasks across specialized "Spoke" services.

## 🏗️ Architecture
The system follows a **Hub-and-Spoke Multi-Agent Architecture**:

* **Nexus Orchestrator (Hub):** A "Generalist" agent (Gemini 1.5 Pro) that manages the user session, maintains context, and plans complex workflows.
* **IT Support Agent (Spoke):** A specialized service running on its own port that handles software provisioning via the **A2A Protocol**.
* **HR Policy Agent (Spoke):** A specialized **RAG (Retrieval Augmented Generation)** agent that queries an internal policy vector store (simulated).

 
*(You can verify this architecture in `src/nexus_orchestrator/agent.py`)*

## ✨ Key Features Implemented
1.  **Multi-Agent Delegation (A2A):** Nexus automatically routes requests to IT or HR based on intent.
2.  **Tool Use:** Includes local tools (Calendar) and remote tools (IT/HR Agents).
3.  **RAG (Retrieval):** The HR agent grounds its answers in a real `policy.txt` document.
4.  **Context & Memory:** Nexus maintains conversation history across turns using ADK Sessions.
5.  **Evaluation Pipeline:** Includes a "Golden Dataset" and an automated "LLM-as-a-Judge" script (`tests/eval_pipeline.py`) to ensure quality.

## 🚀 How to Run Locally

### Prerequisites
* Python 3.11+
* Google AI Studio API Key

### 1. Setup
```bash
# Clone and Install
pip install .
```

---

## 📂 Project Structure

```text
nexus-copilot/
├── src/
│   ├── nexus_orchestrator/   # HUB: Main Agent (Gemini)
│   │   ├── main.py           # Entry point & Orchestration Logic
│   │   ├── tools/            # Local Tools (e.g., Calendar)
│   │   └── user_profile.json # Simulated User Context
│   ├── it_support_agent/     # SPOKE: Handles Software (A2A)
│   │   ├── main.py
│   │   └── tools/            # Provisioning Logic
│   ├── hr_policy_agent/      # SPOKE: RAG Agent (A2A)
│   │   ├── main.py
│   │   ├── tools/            # Vector Search Logic
│   │   └── policy.txt        # Ground Truth Documents
│   ├── finance_agent/        # SPOKE: Budget Keeper (A2A)
│   │   ├── main.py
│   │   └── tools/            # SQL Budget Checker
│   └── utils/                # Shared Loggers & Server Utils
├── tests/
│   ├── eval_pipeline.py      # LLM-as-a-Judge Evaluation Script
│   └── golden_dataset.json   # Test Cases
├── nexus_data.db             # SQLite Database (Tickets & Budgets)
├── setup_db.py               # Database Initialization Script
└── run_nexus.py              # Demo Runner
```

---

## 🔄 Sequence Diagram

This visualizes the "Human-in-the-Loop" logic:

```mermaid
sequenceDiagram
    participant U as User
    participant N as Nexus (Hub)
    participant IT as IT Agent
    participant F as Finance Agent

    U->>N: "I need a license for SAP."
    Note over N: 1. Identify Intent & Delegate

    N->>IT: Call provision_software("SAP")
    IT-->>N: Returns {status: "Pending", cost: 600.0}

    Note over N: 2. Check Budget
    N->>F: Call check_budget("Engineering", 600.0)
    F-->>N: Returns {approved: True}

    Note over N: 3. Security Guardrail
    alt Cost > $100
        N->>U: "Cost is $600. Do you authorize?"
        U->>N: "Yes"
    end

    N->>U: "Request approved and ticket created."
```

---

## 🗄️ Database Schema

**Table: `budgets`** (Used by Finance Agent)
| Column | Type | Description |
| :--- | :--- | :--- |
| `department` | TEXT (PK) | The department name (e.g., "Engineering") |
| `remaining_amount` | REAL | Funds available for software purchases |

**Table: `tickets`** (Used by IT Agent)
| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT (PK) | Unique Ticket ID (e.g., "TKT-1234") |
| `user_email` | TEXT | Requestor's email |
| `item` | TEXT | Software requested |
| `status` | TEXT | Current status (e.g., "PENDING") |
| `cost` | REAL | Monthly cost of the item |

---

## 💬 Sample Interaction Log

**User:** "I need a license for Photoshop."

**Nexus:** (Thinking...)

  * *Delegating to IT Support...*
  * *IT Tool Output:* Cost is $25.00. Ticket TKT-8842 created.
  * *Delegating to Finance...*
  * *Finance Tool Output:* Budget check for Design department: Approved.
  * *Security Check:* Cost ($25) is under limit ($100). No human authorization needed.

**Nexus:** "I've handled that for you. A request for **Photoshop** (Ticket TKT-8842) has been submitted. The $25.00 monthly cost was automatically approved by Finance."

---

## 🚀 Future Improvements

  * **Vector Database:** Migrate from local embeddings to **ChromaDB** or **Vertex AI Vector Search** for scalable policy retrieval.
  * **Authentication:** Replace the simulated user profile with real **OAuth2 / Google Sign-In**.
  * **Frontend:** Connect the Agents to a **Slack Bot** or a **Streamlit** dashboard instead of the CLI.
  * **Observability:** Integrate **LangSmith** or **Google Cloud Trace** to visualize the full agent-to-agent chain.