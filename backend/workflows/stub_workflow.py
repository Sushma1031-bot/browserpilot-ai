"""
BrowserPilot AI - Stub Workflow
Used for workflows the Planner can classify (job_search, flight_comparison,
hotel_comparison, restaurant_finder, weather_assistant, form_filling) but
that are not yet wired to real site automation in this build phase. Returns
a clear, honest "not yet available" result instead of crashing or faking
data - consistent with the project's error-recovery policy of never
crashing, and with not fabricating success for unfinished features.
"""
from workflows.base_workflow import BaseWorkflow


class StubWorkflow(BaseWorkflow):
    name = "stub"

    async def run(self, plan) -> dict:
        self.on_progress("planning")
        self.on_progress("completed")
        return {
            "items": [],
            "websites_visited": [],
            "recommendation": (
                f"The '{plan.workflow}' workflow is planned but not yet implemented in this build. "
                f"Currently live: shopping comparison and news summarization. "
                f"Your instruction was classified correctly and the plan below shows what it would execute."
            ),
            "issues": [f"Workflow '{plan.workflow}' has no browser automation wired up yet."],
        }
