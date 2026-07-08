"""
BrowserPilot AI - News Assistant Workflow
Searches Google News for the requested topic, extracts the top headlines,
validates them, and asks Gemini for a short synthesized summary.
"""
from agents.validation_agent import validation_agent
from config import settings
from workflows.base_workflow import BaseWorkflow

GOOGLE_NEWS_URL = "https://news.google.com/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"


class NewsWorkflow(BaseWorkflow):
    name = "news"

    async def run(self, plan) -> dict:
        topic = plan.constraints.get("topic") or _infer_topic(plan.instruction)

        self.on_progress("searching")
        await self.browser.open_tab("news", GOOGLE_NEWS_URL.format(query=topic.replace(" ", "+")))
        self.websites_visited.append("news.google.com")
        await self.browser.wait_for_selector("article", tab_name="news")
        await self.snapshot("news_results", tab_name="news")

        self.on_progress("extracting")
        headlines = await self.browser.extract_text("article h3, article h4", tab_name="news")
        if not headlines:
            await self.recover_with_vision(f"news headlines about '{topic}'", tab_name="news")
            self.on_progress("recovering")

        articles = [{"title": h[:200], "topic": topic} for h in headlines[:10]]
        clean_articles, issues = validation_agent.validate_articles(articles)

        self.on_progress("comparing")
        summary = self._summarize(topic, clean_articles)

        return {
            "items": clean_articles,
            "websites_visited": self.websites_visited,
            "recommendation": summary,
            "issues": issues,
        }

    @staticmethod
    def _summarize(topic: str, articles: list[dict]) -> str:
        if not articles:
            return f"No headlines could be confirmed for '{topic}' in this run."
        if not settings.GEMINI_API_KEY:
            titles = "; ".join(a["title"] for a in articles[:5])
            return f"Top headlines on '{topic}': {titles}"

        try:
            import google.generativeai as genai

            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel(settings.GEMINI_MODEL)
            joined = "\n".join(f"- {a['title']}" for a in articles)
            prompt = (
                f"Summarize the following headlines about '{topic}' into a concise, "
                f"3-4 sentence news briefing for a busy reader:\n{joined}"
            )
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception:
            titles = "; ".join(a["title"] for a in articles[:5])
            return f"Top headlines on '{topic}': {titles}"


def _infer_topic(instruction: str) -> str:
    lowered = instruction.lower()
    for phrase in ("news about", "news on", "latest news", "headlines about", "headlines on"):
        if phrase in lowered:
            return instruction[lowered.index(phrase) + len(phrase):].strip(" .") or "AI"
    return "AI" if "ai" in lowered else instruction
