"""
BrowserPilot AI - Validation Agent
Sanity-checks extracted data before it reaches the Report Agent: drops empty
or malformed records, flags suspicious values, and guarantees the pipeline
always has *something* usable even when a site returns partial data.
"""


class ValidationAgent:
    def validate_products(self, products: list[dict]) -> tuple[list[dict], list[str]]:
        issues: list[str] = []
        clean: list[dict] = []
        for p in products:
            name = (p.get("name") or "").strip()
            price = p.get("price")
            if not name:
                issues.append("Dropped a product with no name")
                continue
            if price is None or (isinstance(price, (int, float)) and price <= 0):
                issues.append(f"Product '{name}' has missing/invalid price, kept with price=null")
                p["price"] = None
            clean.append(p)
        if not clean:
            issues.append("No valid products survived validation")
        return clean, issues

    def validate_articles(self, articles: list[dict]) -> tuple[list[dict], list[str]]:
        issues: list[str] = []
        clean: list[dict] = []
        seen_titles = set()
        for a in articles:
            title = (a.get("title") or "").strip()
            if not title or title.lower() in seen_titles:
                issues.append("Dropped a duplicate or empty headline")
                continue
            seen_titles.add(title.lower())
            clean.append(a)
        if not clean:
            issues.append("No valid articles survived validation")
        return clean, issues


validation_agent = ValidationAgent()
