from services.ai_client import ask_grok, load_prompt

SALES_SYSTEM_PROMPT = load_prompt("sales_prompt.txt")


class SalesAgent:
    """Recommends the best package (starter/growth/premium) for a lead,
    given its audit result, via Grok."""

    async def run(self, lead: dict, audit_result: str) -> str:
        prompt = (
            "Lead details:\n"
            f"- Name: {lead.get('business_name', 'Unknown')}\n"
            f"- Niche: {lead.get('niche', 'Unknown')}\n"
            f"- City: {lead.get('city', 'Unknown')}\n"
            f"- Score: {lead.get('score', 'N/A')}\n\n"
            "Business audit:\n"
            f"{audit_result}\n"
        )
        return await ask_grok(prompt, system=SALES_SYSTEM_PROMPT)
