from services.ai_client import ask_grok, load_prompt

AUDIT_SYSTEM_PROMPT = load_prompt("audit_prompt.txt")


class AuditAgent:
    """Generates a business audit (overview, weaknesses, opportunities,
    website recommendations, best sales angle) for a lead via Grok."""

    async def run(self, lead: dict) -> str:
        prompt = (
            "Business details:\n"
            f"- Name: {lead.get('business_name', 'Unknown')}\n"
            f"- Niche: {lead.get('niche', 'Unknown')}\n"
            f"- City: {lead.get('city', 'Unknown')}\n"
            f"- Instagram: {lead.get('instagram', 'none')}\n"
            f"- Website: {lead.get('website', 'none')}\n"
            f"- Uses Booksy: {lead.get('uses_booksy', 'unknown')}\n"
        )
        return await ask_grok(prompt, system=AUDIT_SYSTEM_PROMPT)
