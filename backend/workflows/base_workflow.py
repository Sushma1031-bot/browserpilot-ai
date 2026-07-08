"""
BrowserPilot AI - Base Workflow
Shared scaffolding that concrete workflows (shopping, news, ...) build on:
consistent logging, screenshot capture, and a uniform result shape.
"""
from abc import ABC, abstractmethod
from typing import Callable

from browser.browser_agent import BrowserAgent
from browser.vision_agent import vision_agent

ProgressFn = Callable[[str], None]  # emits a coarse-grained stage name


class BaseWorkflow(ABC):
    name: str = "base"

    def __init__(self, browser_agent: BrowserAgent, on_progress: ProgressFn):
        self.browser = browser_agent
        self.on_progress = on_progress
        self.screenshots: list[str] = []
        self.websites_visited: list[str] = []

    async def snapshot(self, label: str, tab_name: str | None = None) -> None:
        path = await self.browser.screenshot(label, tab_name=tab_name)
        self.screenshots.append(path)

    async def recover_with_vision(self, target_description: str, tab_name: str | None = None) -> dict:
        """Best-effort recovery: screenshot the current page and ask the
        Vision Agent where the target element likely is."""
        path = await self.browser.screenshot("vision_recovery", tab_name=tab_name)
        self.screenshots.append(path)
        return vision_agent.locate_element(path, target_description)

    @abstractmethod
    async def run(self, plan) -> dict:
        """Execute the workflow given an ExecutionPlan and return a result
        dict with keys: items, websites_visited, recommendation."""
        raise NotImplementedError
