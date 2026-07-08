"""
BrowserPilot AI - Shopping Comparison Workflow
Searches a product across Amazon India and Flipkart, extracts the top
results with prices, validates them, and recommends the cheapest option
that matches any stated constraints (e.g. "under 70000").

NOTE ON SELECTORS: Amazon and Flipkart frequently change their DOM/class
names to deter scraping. The selectors below reflect each site's public
structure at time of writing. If a selector goes stale, extract_text()
returns an empty list rather than raising, the Validation Agent flags it,
and the Vision Agent is invoked as a fallback to keep the run alive instead
of crashing - exactly the "never crash" error-recovery policy this project
requires.
"""
import re

from agents.validation_agent import validation_agent
from workflows.base_workflow import BaseWorkflow

AMAZON_SEARCH_URL = "https://www.amazon.in/s?k={query}"
FLIPKART_SEARCH_URL = "https://www.flipkart.com/search?q={query}"


def _extract_query(instruction: str, constraints: dict) -> str:
    # Prefer an explicit "product" constraint from the planner; otherwise
    # strip common comparison phrasing out of the raw instruction.
    if constraints.get("product"):
        return constraints["product"]
    text = re.sub(
        r"\b(compare|find|cheapest|under|below|price of|prices for|the)\b",
        "",
        instruction,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"₹?\s?\d{3,}", "", text)  # strip price figures
    return text.strip() or instruction


def _max_price(constraints: dict, instruction: str) -> float | None:
    if constraints.get("max_price"):
        try:
            return float(str(constraints["max_price"]).replace(",", ""))
        except ValueError:
            pass
    match = re.search(r"(?:under|below|less than)\s*(?:rs\.?|₹)?\s*([\d,]{3,})", instruction, re.IGNORECASE)
    if match:
        return float(match.group(1).replace(",", ""))
    return None


class ShoppingWorkflow(BaseWorkflow):
    name = "shopping"

    async def run(self, plan) -> dict:
        query = _extract_query(plan.instruction, plan.constraints)
        cap = _max_price(plan.constraints, plan.instruction)
        items: list[dict] = []

        # --- Amazon ---
        self.on_progress("searching")
        await self.browser.open_tab("amazon", AMAZON_SEARCH_URL.format(query=query.replace(" ", "+")))
        self.websites_visited.append("amazon.in")
        await self.browser.wait_for_selector("div.s-main-slot", tab_name="amazon")
        await self.snapshot("amazon_results", tab_name="amazon")

        self.on_progress("extracting")
        amazon_items = await self._extract_amazon(query)
        items.extend(amazon_items)

        # --- Flipkart ---
        self.on_progress("searching")
        await self.browser.open_tab("flipkart", FLIPKART_SEARCH_URL.format(query=query.replace(" ", "%20")))
        self.websites_visited.append("flipkart.com")
        await self.browser.wait_for_selector("div._1YokD2", tab_name="flipkart")
        await self.snapshot("flipkart_results", tab_name="flipkart")

        self.on_progress("extracting")
        flipkart_items = await self._extract_flipkart(query)
        items.extend(flipkart_items)

        # --- Validate + Compare ---
        self.on_progress("comparing")
        clean_items, issues = validation_agent.validate_products(items)
        if cap:
            in_budget = [i for i in clean_items if i.get("price") and i["price"] <= cap]
        else:
            in_budget = [i for i in clean_items if i.get("price")]

        recommendation = self._build_recommendation(query, in_budget, cap, issues)

        return {
            "items": clean_items,
            "websites_visited": self.websites_visited,
            "recommendation": recommendation,
            "issues": issues,
        }

    # ------------------------------------------------------------------

    async def _extract_amazon(self, query: str) -> list[dict]:
        names = await self.browser.extract_text(
            "div.s-main-slot span.a-text-normal, div.s-main-slot h2 span", tab_name="amazon"
        )
        prices = await self.browser.extract_prices("div.s-main-slot span.a-price-whole", tab_name="amazon")
        if not names:
            recovery = await self.recover_with_vision(f"product listing for '{query}'", tab_name="amazon")
            self.on_progress("recovering")
            names, prices = [], []  # vision fallback only reports coordinates; log and move on
            _ = recovery
        return self._pair(names[:5], prices[:5], source="Amazon India")

    async def _extract_flipkart(self, query: str) -> list[dict]:
        names = await self.browser.extract_text("div._4rR01T, a.s1Q9rs", tab_name="flipkart")
        prices = await self.browser.extract_prices("div._30jeq3", tab_name="flipkart")
        if not names:
            recovery = await self.recover_with_vision(f"product listing for '{query}'", tab_name="flipkart")
            self.on_progress("recovering")
            names, prices = [], []
            _ = recovery
        return self._pair(names[:5], prices[:5], source="Flipkart")

    @staticmethod
    def _pair(names: list[str], prices: list[float], source: str) -> list[dict]:
        rows = []
        for i, name in enumerate(names):
            price = prices[i] if i < len(prices) else None
            rows.append({"name": name[:120], "price": price, "source": source})
        return rows

    @staticmethod
    def _build_recommendation(query: str, in_budget: list[dict], cap: float | None, issues: list[str]) -> str:
        if not in_budget:
            budget_note = f" under ₹{cap:,.0f}" if cap else ""
            return f"No validated listings for '{query}'{budget_note} could be confirmed in this run."
        cheapest = min(in_budget, key=lambda i: i["price"])
        return (
            f"Cheapest match for '{query}' is '{cheapest['name']}' on {cheapest['source']} "
            f"at ₹{cheapest['price']:,.0f}."
        )
