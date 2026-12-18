import streamlit as st
from agent import IncidentResponseAgent
from config import settings

st.set_page_config(page_title="CloudSentinel AI", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
.hero {padding: 1.5rem 1.8rem; border-radius: 16px; background: linear-gradient(120deg,#101c35,#1c4161); color:white; margin-bottom:1.2rem;}
.hero h1 {color:white; margin:0;}
.hero p {color:#d7e6f5; margin:.4rem 0 0 0;}
.small-muted {color:#64748b; font-size:.9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🛡️ CloudSentinel AI</h1>
  <p>Memory-powered cloud incident response assistant — learn from previous incidents, not just the current alert.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("System status")
    st.write("Hindsight URL:", settings.HINDSIGHT_API_URL or "Not configured")
    st.write("Memory bank:", settings.HINDSIGHT_BANK_ID)
    st.write("Groq LLM:", "Configured" if settings.GROQ_API_KEY else "Not configured")
    st.caption("Configure credentials in a local .env file. Never commit secrets.")

if not settings.HINDSIGHT_API_URL:
    st.error("Hindsight is not configured. Copy .env.example to .env and add your Hindsight API URL and credentials.")
    st.stop()
if not settings.GROQ_API_KEY:
    st.warning("Add GROQ_API_KEY to .env to enable AI-generated incident guidance.")

agent = IncidentResponseAgent()

left, right = st.columns([1, 1], gap="large")
with left:
    st.subheader("Submit a cloud incident")
    with st.form("incident_form"):
        title = st.text_input("Incident title", placeholder="e.g. Public S3 bucket detected")
        cloud = st.selectbox("Cloud provider", ["AWS", "Azure", "Google Cloud", "Other"])
        service = st.text_input("Affected service / resource", placeholder="e.g. S3 bucket: customer-uploads")
        severity = st.select_slider("Severity", options=["Low", "Medium", "High", "Critical"], value="High")
        category = st.selectbox("Incident category", [
            "Public exposure / misconfiguration", "IAM / excessive permissions",
            "Suspicious access", "Credential compromise", "Network exposure",
            "Malware / workload compromise", "Data exfiltration", "Other"
        ])
        description = st.text_area("What happened?", height=130,
            placeholder="Describe the alert, observed evidence, affected resources, and actions already taken.")
        submitted = st.form_submit_button("Analyze incident", type="primary", use_container_width=True)

with right:
    st.subheader("How memory improves response")
    st.info("CloudSentinel searches Hindsight for similar past incidents, recalls what worked or failed, and uses those lessons to shape the current response.")
    st.markdown("""
    **The memory loop**
    1. **Recall** relevant past incidents from Hindsight.
    2. **Reason** over the current alert and retrieved lessons.
    3. **Recommend** prioritized investigation and containment steps.
    4. **Retain** the new incident and its outcome for future learning.
    """)
    st.caption("For real environments, validate every recommendation and follow your organization's incident-response procedures.")

if submitted:
    if not title.strip() or not service.strip() or not description.strip():
        st.warning("Please complete the incident title, affected service, and incident description.")
    else:
        incident = {
            "title": title.strip(), "cloud": cloud, "service": service.strip(),
            "severity": severity, "category": category, "description": description.strip()
        }
        with st.spinner("Searching incident memory and preparing response..."):
            try:
                result = agent.analyze(incident)
                st.session_state["last_incident"] = incident
                st.session_state["last_result"] = result
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")
                st.stop()

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    st.divider()
    st.subheader("Incident response brief")
    c1, c2, c3 = st.columns(3)
    c1.metric("Similar memories found", result["memory_count"])
    c2.metric("Severity", st.session_state["last_incident"]["severity"])
    c3.metric("Memory system", "Hindsight")
    st.markdown(result["answer"])
    with st.expander("Past incidents recalled from Hindsight"):
        if result["memories"]:
            for item in result["memories"]:
                st.markdown(f"- **{item.get('type', 'memory')}** — {item.get('text', '')}")
        else:
            st.write("No matching past incidents were found. This incident has been retained for future reference.")
    st.success("This incident has been saved to Hindsight so future analyses can learn from its outcome.")
    st.caption("After completing the real-world response, record the verified root cause and resolution below to improve future recommendations.")
    with st.form("outcome_form"):
        outcome = st.text_area("Verified root cause, actions taken, and final outcome",
            placeholder="Example: Bucket policy was changed to private; public access block enabled; access logs reviewed.")
        save_outcome = st.form_submit_button("Save incident outcome")
    if save_outcome:
        if outcome.strip():
            try:
                agent.record_outcome(st.session_state["last_incident"], outcome.strip())
                st.success("Outcome saved to Hindsight.")
            except Exception as exc:
                st.error(f"Could not save outcome: {exc}")
        else:
            st.warning("Enter the verified outcome before saving.")
