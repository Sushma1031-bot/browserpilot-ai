"""
BrowserPilot AI - Orchestrator
Wires the full pipeline together:

  User Input -> Planner Agent -> Execution Queue -> Browser Agent
             -> Validation Agent -> Report Agent -> Result

Every stage is logged to SQLite so the frontend can poll live progress, and
every failure is caught so a single bad selector or a flaky site never
takes down the whole task.
"""
import traceback

from browser.browser_agent import BrowserAgent
from database import db
from memory.memory_agent import memory_agent
from planner.planner_agent import planner_agent
from reports.report_generator import report_generator
from workflows.news_workflow import NewsWorkflow
from workflows.shopping_workflow import ShoppingWorkflow
from workflows.stub_workflow import StubWorkflow

WORKFLOW_REGISTRY = {
    "shopping": ShoppingWorkflow,
    "news": NewsWorkflow,
}

STAGES = [
    "task_started",
    "planning",
    "launching_browser",
    "searching",
    "extracting",
    "comparing",
    "generating_report",
    "completed",
]


class Orchestrator:
    async def run_task(self, task_id: str, instruction: str) -> None:
        def log(message: str, level: str = "info") -> None:
            db.add_log(task_id, message, level)

        def progress(stage: str) -> None:
            db.update_task(task_id, status=stage)
            log(f"[stage] {stage}")

        progress("task_started")
        browser_agent: BrowserAgent | None = None
        try:
            # 1) Plan
            progress("planning")
            plan = planner_agent.create_plan(instruction)
            db.update_task(
                task_id,
                workflow=plan.workflow,
                plan_json=_plan_to_json(plan),
            )
            log(f"Plan created: workflow='{plan.workflow}', {len(plan.steps)} steps")
            for i, step in enumerate(plan.steps, 1):
                log(f"Step {i}: {step}")

            # 2) Launch browser
            progress("launching_browser")
            browser_agent = BrowserAgent(task_id, log_fn=log)
            await browser_agent.launch()

            # 3) Execute workflow
            workflow_cls = WORKFLOW_REGISTRY.get(plan.workflow, StubWorkflow)
            workflow = workflow_cls(browser_agent, on_progress=progress)
            result = await workflow.run(plan)

            for issue in result.get("issues", []):
                log(issue, "warning")

            # 4) Report
            progress("generating_report")
            task_row = db.get_task(task_id)
            report_paths = report_generator.generate(task_row, result, workflow.screenshots)
            db.save_report(
                report_paths["report_id"],
                task_id,
                report_paths["pdf_path"],
                report_paths["csv_path"],
                report_paths["json_path"],
            )
            log("Report generated (PDF, CSV, JSON)")

            memory_agent.record_task(instruction, plan.workflow, result.get("websites_visited", []))

            db.update_task(task_id, result_json=_result_to_json(result, report_paths))
            progress("completed")

        except Exception as exc:  # noqa: BLE001 - orchestrator must never crash the server
            log(f"Task failed: {exc}", "error")
            log(traceback.format_exc(), "error")
            db.update_task(task_id, status="failed", error=str(exc))
        finally:
            if browser_agent:
                await browser_agent.close()


def _plan_to_json(plan) -> str:
    import json

    return json.dumps(
        {
            "workflow": plan.workflow,
            "summary": plan.summary,
            "websites": plan.websites,
            "constraints": plan.constraints,
            "steps": plan.steps,
            "implemented": plan.implemented,
        }
    )


def _result_to_json(result: dict, report_paths: dict) -> str:
    import json

    return json.dumps(
        {
            "items": result.get("items", []),
            "websites_visited": result.get("websites_visited", []),
            "recommendation": result.get("recommendation", ""),
            "report_id": report_paths["report_id"],
        }
    )


orchestrator = Orchestrator()
