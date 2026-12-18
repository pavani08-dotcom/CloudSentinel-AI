# CloudSentinel AI 🛡️
### A memory-powered cloud incident response assistant using Hindsight

CloudSentinel AI helps cloud security teams investigate recurring incidents by remembering what happened before. It retrieves relevant incident history from **Hindsight**, uses an LLM to prepare a prioritized response brief, and stores verified outcomes so future investigations can benefit from them.

> **Hackathon track:** AI Agents That Learn Using Hindsight  
> **Primary use case:** Engineering, DevOps & cloud security incident response

## The problem

During a cloud security incident, responders lose valuable time searching old tickets, postmortems, and runbooks. Similar incidents may repeat, but the lessons from previous root causes and successful containment steps are not always available when they are needed.

## The solution

CloudSentinel AI creates a continuous incident-learning loop:

1. **Recall:** Search Hindsight for incidents with similar cloud services, categories, and symptoms.
2. **Reason:** Pass the current incident and recalled memories to an LLM.
3. **Recommend:** Generate a structured response brief with triage, evidence preservation, containment, investigation, recovery, and prevention.
4. **Retain:** Store the new incident in Hindsight.
5. **Learn:** After responders verify the root cause and resolution, save the post-incident outcome. Future incidents can recall those lessons.

## Why Hindsight is central

Hindsight is not being used as a simple chat transcript store. It is the agent's persistent memory layer.

- `recall()` retrieves relevant past incidents before recommendations are generated.
- `retain()` stores each new incident.
- `retain()` stores the verified root cause and resolution after the incident.
- As the incident history grows, the agent can ground future recommendations in previous experience.

The demo should show the same type of incident twice: first with little or no relevant history, then again after a verified outcome has been saved. Compare the recommendations and the recalled memories.

## Features

- Cloud incident intake form
- Severity and incident-category classification fields
- Hindsight memory retrieval
- LLM-generated incident response brief
- Past-memory transparency panel
- Post-incident outcome capture
- Environment-based secrets configuration

## Architecture

```mermaid
flowchart TD
    A[Security Analyst] --> B[Streamlit Incident Intake]
    B --> C[CloudSentinel Agent]
    C --> D[Hindsight Recall]
    D --> E[Relevant Incident Memories]
    E --> F[Groq LLM Reasoning]
    B --> F
    F --> G[Prioritized Response Brief]
    G --> H[Analyst validates and responds]
    H --> I[Verified Root Cause and Outcome]
    I --> J[Hindsight Retain]
    J --> D
```

## Tech stack

- Python
- Streamlit
- Hindsight Python SDK (`hindsight-client`)
- Groq API with an OpenAI-compatible client
- python-dotenv

## Prerequisites

- Python 3.10+
- A Hindsight Cloud account or a running self-hosted Hindsight instance
- A Groq API key
- Internet connection for the hosted APIs

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/CloudSentinel-AI.git
cd CloudSentinel-AI
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in your actual credentials:

```env
HINDSIGHT_API_URL=https://api.hindsight.vectorize.io
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BANK_ID=cloudsentinel-incidents
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Do not commit `.env` or expose API keys in screenshots, videos, or source code.

### 5. Start the application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Demo walkthrough (60–90 seconds)

1. Open the app and submit a sample incident such as **Public exposure / misconfiguration** on an AWS S3 bucket.
2. Show the response brief and the Hindsight memories recalled.
3. In the outcome box, enter a verified sample postmortem, for example:  
   `Root cause: bucket policy allowed public reads. Resolution: access was restricted, S3 Block Public Access was enabled, and access logs were reviewed.`
4. Submit a similar incident again.
5. Show that Hindsight recalls the earlier postmortem and that the new response can use that experience.

Use clearly labelled simulated incidents for the demo. Do not connect this prototype to production cloud accounts.

## Example incident for demo

- **Title:** Public S3 bucket detected
- **Cloud:** AWS
- **Affected service:** S3 bucket `customer-uploads-demo`
- **Severity:** High
- **Category:** Public exposure / misconfiguration
- **Description:** A cloud security alert reports that an object storage bucket may allow public reads. The team has not yet confirmed whether sensitive objects were accessed.

## Project structure

```text
CloudSentinel-AI/
├── app.py
├── agent.py
├── config.py
├── prompts.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── tests/
```

## Safety and limitations

- This is a decision-support prototype, not an autonomous remediation tool.
- It does not connect to AWS, Azure, or Google Cloud and does not execute remediation.
- Recommendations must be reviewed by an authorized cloud/security professional.
- Preserve logs and forensic evidence before making changes.
- Do not submit real customer data, secrets, credentials, or sensitive incident details to the demo.

## Hackathon judging alignment

| Criterion | How this project addresses it |
|---|---|
| Innovation (30%) | Applies persistent agent memory to recurring cloud incidents. |
| Hindsight Memory (25%) | Uses Hindsight recall and retain as the core learning loop. |
| Technical Implementation (20%) | Separates UI, agent orchestration, prompts, and configuration. |
| User Experience (15%) | Provides a simple incident intake and transparent memory panel. |
| Real-world Impact (10%) | Targets incident-response time and repeat-incident learning. |

## Future improvements

- Integrate read-only cloud inventory and security findings.
- Import sanitized incident tickets and postmortems.
- Add team- and tenant-scoped memory banks.
- Add role-based access control and audit logging.
- Evaluate recommendation quality against a curated incident dataset.

## Acknowledgements

- [Hindsight](https://hindsight.vectorize.io/) by Vectorize
- [Groq](https://groq.com/)
- [Streamlit](https://streamlit.io/)

---

Built for Hack with Hyderabad 4.0.
