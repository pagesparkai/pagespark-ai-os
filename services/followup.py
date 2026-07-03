def build_followup_message(client_name: str, next_step: str) -> str:
    return (
        f"Hi {client_name},\n\n"
        f"Just checking in on the next step: {next_step}. "
        "We can help move your website project forward with AI-powered content and lead capture."
    )
