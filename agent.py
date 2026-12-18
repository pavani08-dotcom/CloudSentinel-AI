from hindsight_client import Hindsight
from openai import OpenAI
from config import settings
from prompts import SYSTEM_PROMPT, build_user_prompt

class IncidentResponseAgent:
    """Coordinates Hindsight memory retrieval, LLM reasoning, and memory retention."""

    def __init__(self):
        self.memory = Hindsight(
            base_url=settings.HINDSIGHT_API_URL,
            api_key=settings.HINDSIGHT_API_KEY or None,
            timeout=30.0,
        )
        self.llm = OpenAI(
            api_key=settings.GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        ) if settings.GROQ_API_KEY else None
        self.bank_id = settings.HINDSIGHT_BANK_ID
        self._ensure_bank()

    def _ensure_bank(self):
        try:
            self.memory.create_bank(
                bank_id=self.bank_id,
                name="CloudSentinel Incident Memory",
                mission="Remember cloud security incidents, root causes, response actions, and outcomes to improve future incident response.",
                disposition={"skepticism": 4, "literalism": 3, "empathy": 2},
            )
        except Exception as exc:
            # A bank that already exists may return a conflict; other failures surface on recall/retain.
            message = str(exc).lower()
            if not any(word in message for word in ("already exists", "409", "conflict")):
                raise

    @staticmethod
    def _memory_text(memory):
        return {
            "type": getattr(memory, "type", "memory"),
            "text": getattr(memory, "text", str(memory)),
        }

    def analyze(self, incident):
        query = (
            f"Find previous cloud security incidents similar to this incident: "
            f"{incident['cloud']} {incident['category']} affecting {incident['service']}. "
            f"Look for root causes, investigation steps, containment actions, and outcomes."
        )
        recalled = self.memory.recall(
            bank_id=self.bank_id,
            query=query,
            max_tokens=3000,
            budget="mid",
        )
        memories = [self._memory_text(m) for m in (recalled.results or [])]
        answer = self._generate_response(incident, memories)
        self.memory.retain(
            bank_id=self.bank_id,
            content=(
                f"New incident reported. Title: {incident['title']}. Cloud: {incident['cloud']}. "
                f"Service: {incident['service']}. Severity: {incident['severity']}. "
                f"Category: {incident['category']}. Description: {incident['description']}. "
                f"Initial response guidance was generated. Outcome pending."
            ),
            context="Cloud security incident",
            metadata={"cloud": incident["cloud"], "severity": incident["severity"], "category": incident["category"]},
        )
        return {"answer": answer, "memories": memories, "memory_count": len(memories)}

    def _generate_response(self, incident, memories):
        if not self.llm:
            raise RuntimeError("GROQ_API_KEY is missing. Add it to .env to generate incident guidance.")
        prompt = build_user_prompt(incident, memories)
        response = self.llm.chat.completions.create(
            model=settings.GROQ_MODEL,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content or "No response was generated."

    def record_outcome(self, incident, outcome):
        self.memory.retain(
            bank_id=self.bank_id,
            content=(
                f"Incident outcome. Title: {incident['title']}. Cloud: {incident['cloud']}. "
                f"Service: {incident['service']}. Category: {incident['category']}. "
                f"Severity: {incident['severity']}. Verified root cause and resolution: {outcome}"
            ),
            context="Verified incident postmortem",
            metadata={"cloud": incident["cloud"], "category": incident["category"], "status": "resolved"},
        )
