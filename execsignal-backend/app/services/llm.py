"""
llm.py

AsyncOpenAI wrapper that generates cold-outreach draft emails for
executive change events.  Returns a placeholder string if OPENAI_API_KEY
is not configured.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are an expert B2B sales copywriter. "
    "Write a concise, personalised cold-outreach email (≤150 words) "
    "to a newly appointed or recently changed executive. "
    "The tone should be professional but warm, focused on value, not features. "
    "Do NOT use filler phrases like 'I hope this email finds you well'. "
    "Output only the email body, no subject line."
)

_PLACEHOLDER = (
    "[LLM draft unavailable — OPENAI_API_KEY not configured]\n\n"
    "Hi {executive_name},\n\n"
    "Congratulations on your new role as {role} at {company_name}. "
    "I wanted to reach out because {product_pitch_or_generic}.\n\n"
    "Would you be open to a quick 20-minute call this week?\n\n"
    "Best,\n{sender_or_team}"
)


async def generate_draft(
    executive_name: str,
    role: str,
    change_type: str,
    company_name: str,
    item_502_text: str,
    sender_name: Optional[str] = None,
    product_pitch: Optional[str] = None,
) -> str:
    """
    Call OpenAI to generate a cold-outreach draft.
    Falls back to a placeholder template if the API key is absent.
    """
    from app.config import settings

    if not settings.OPENAI_API_KEY:
        logger.warning("generate_draft: OPENAI_API_KEY not set, returning placeholder")
        return _PLACEHOLDER.format(
            executive_name=executive_name,
            role=role,
            company_name=company_name,
            product_pitch_or_generic=(
                product_pitch or "we help companies like yours accelerate growth"
            ),
            sender_or_team=sender_name or "The ExecSignal Team",
        )

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        user_prompt_parts = [
            f"Executive: {executive_name}",
            f"Role: {role}",
            f"Change type: {change_type}",
            f"Company: {company_name}",
        ]
        if sender_name:
            user_prompt_parts.append(f"Sender name: {sender_name}")
        if product_pitch:
            user_prompt_parts.append(f"Product/pitch: {product_pitch}")
        if item_502_text:
            # Include a truncated excerpt for context
            excerpt = item_502_text[:800].replace("\n", " ")
            user_prompt_parts.append(f"SEC filing excerpt: {excerpt}")

        user_prompt = "\n".join(user_prompt_parts)

        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=300,
            temperature=0.7,
        )
        draft = response.choices[0].message.content or ""
        return draft.strip()

    except Exception as exc:
        logger.error("generate_draft: OpenAI call failed: %s", exc)
        return (
            f"[Draft generation failed: {exc}]\n\n"
            f"Hi {executive_name},\n\n"
            "Congratulations on your new role. I'd love to connect.\n\n"
            f"Best,\n{sender_name or 'The ExecSignal Team'}"
        )
