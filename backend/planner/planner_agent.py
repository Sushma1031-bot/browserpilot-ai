"""
BrowserPilot AI - Planner Agent
Never lets the raw user instruction touch the browser directly. Instead it
asks Gemini (or OpenAI, if configured) to classify the task into one of the
supported workflows and break it into an explicit step-by-step execution
plan that the Browser Agent can run deterministically.
"""
import json
import re
from dataclasses import dataclass, field

from config import settings

SUPPORTED_WORKFLOWS = [
    "shopping",       # compare products across shopping sites - IMPLEMENTED
    "news",           # collect + summarize headlines - IMPLEMENTED
    "job_search",      # search internships/jobs - planned
    "flight_comparison",
    "hotel_comparison",
    "restaurant_finder",
    "weather_assistant",
    "form_filling",
]

IMPLEMENTED_WORKFLOWS = {"shopping", "news"}

PLANNER_SYSTEM_PROMPT = f"""You are the planning module of an autonomous browser agent called BrowserPilot AI.
Given a user's natural language instruction, you must:
1. Classify it into exactly one workflow from this list: {SUPPORTED_WORKFLOWS}
2. Produce an ordered, numbered execution plan of concrete browser actions
   (e.g. "Open Amazon", "Search laptops", "Extract top 5 results", "Open Flipkart", ...)
3. Identify the target websites involved.
4. Extract any structured constraints mentioned (max price, min rating, city, dates, etc).

Respond with ONLY valid JSON, no markdown fences, no commentary, in this exact shape:
{{
  "workflow": "<one of the supported workflow ids>",
  "summary": "<one sentence describing the task>",
  "websites": ["<domain or site name>", ...],
  "constraints": {{"key": "value"}},
  "steps": ["Step 1 text", "Step 2 text", ...]
}}
"""


@dataclass
class ExecutionPlan:
    instruction: str
    workflow: str
    summary: str
    websites: list[str]
    constraints: dict
    steps: list[str] = field(default_factory=list)
    implemented: bool = True


class PlannerAgent:
    def __init__(self):
        self.provider = settings.AI_PROVIDER

    def create_plan(self, instruction: str) -> ExecutionPlan:
        raw = self._call_ai(instruction)
        data = self._parse_json(raw)
        workflow = data.get("workflow", "shopping")
        if workflow not in SUPPORTED_WORKFLOWS:
            workflow = "shopping"
        return ExecutionPlan(
            instruction=instruction,
            workflow=workflow,
            summary=data.get("summary", instruction),
            websites=data.get("websites", []),
            constraints=data.get("constraints", {}),
            steps=data.get("steps", []),
            implemented=workflow in IMPLEMENTED_WORKFLOWS,
        )

    # ------------------------------------------------------------------
    # AI provider calls
    # ------------------------------------------------------------------

    def _call_ai(self, instruction: str) -> str:
        if self.provider == "openai":
            return self._call_openai(instruction)
        return self._call_gemini(instruction)

    def _call_gemini(self, instruction: str) -> str:
        import google.generativeai as genai

        if not settings.GEMINI_API_KEY:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Add it to backend/.env (see .env.example)."
            )
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            settings.GEMINI_MODEL,
            system_instruction=PLANNER_SYSTEM_PROMPT,
        )
        response = model.generate_content(
            instruction,
            generation_config={"response_mime_type": "application/json"},
        )
        return response.text

    def _call_openai(self, instruction: str) -> str:
        from openai import OpenAI

        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set. Add it to backend/.env")
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                {"role": "user", "content": instruction},
            ],
        )
        return response.choices[0].message.content

    # ------------------------------------------------------------------

    @staticmethod
    def _parse_json(raw: str) -> dict:
        cleaned = re.sub(r"^```json|```$", "", raw.strip(), flags=re.MULTILINE).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise


planner_agent = PlannerAgent()
