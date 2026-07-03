from typing import Optional

from services.ai_client import ask_grok, load_prompt

OUTREACH_SYSTEM_PROMPT = load_prompt("outreach_prompt.txt")


def build_outreach_message(business_name: str, service_type: str) -> str:
    """Static fallback message, used when Grok isn't configured."""
    return (
        f"Hello {business_name}!\n\n"
        f"We are PageSpark, a premium web agency for {service_type}. "
        "We help local businesses in Poland grow with AI-powered websites and automated lead follow-up. "
        "If you'd like, I can share a tailor-made website overview for your business."
    )


async def generate_outreach_message(lead: dict, audit_result: Optional[str] = None) -> str:
    """Personalized, Polish-language outreach message via Grok."""
    prompt = (
        "Business details:\n"
        f"- Name: {lead.get('business_name', 'Unknown')}\n"
        f"- Niche: {lead.get('niche', 'Unknown')}\n"
        f"- City: {lead.get('city', 'Unknown')}\n"
    )
    if audit_result:
        prompt += f"\nBusiness audit summary:\n{audit_result}\n"
    return await ask_grok(prompt, system=OUTREACH_SYSTEM_PROMPT)
