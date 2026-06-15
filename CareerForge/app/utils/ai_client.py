import json
import logging
from typing import Any

from app.config import get_settings
from app.utils.exceptions import BadRequestException

logger = logging.getLogger(__name__)
settings = get_settings()

ROADMAP_SYSTEM_PROMPT = """You are an expert career coach and technical mentor.
Generate personalized, practical, step-by-step learning roadmaps for students and early-career professionals.
Always respond with valid JSON only — no markdown fences, no extra text."""


def _build_roadmap_prompt(
    domain: str,
    experience_level: str,
    full_name: str | None,
    college: str | None,
    branch: str | None,
    year: int | None,
    skills: list[str] | None,
    goals: str | None,
) -> str:
    profile_parts = []
    if full_name:
        profile_parts.append(f"Name: {full_name}")
    if college:
        profile_parts.append(f"College: {college}")
    if branch:
        profile_parts.append(f"Branch: {branch}")
    if year:
        profile_parts.append(f"Academic year: {year}")
    if skills:
        profile_parts.append(f"Existing skills: {', '.join(skills)}")

    profile_block = "\n".join(profile_parts) if profile_parts else "No profile details provided."

    return f"""Create a personalized learning roadmap for the domain: {domain}
Experience level: {experience_level}
Additional goals: {goals or "Not specified"}

User profile:
{profile_block}

Return JSON with this exact structure:
{{
  "title": "Roadmap title",
  "summary": "2-3 sentence overview",
  "estimated_duration_weeks": 24,
  "steps": [
    {{
      "order": 1,
      "title": "Step title",
      "description": "What to learn and why",
      "duration_weeks": 2,
      "skills_gained": ["skill1", "skill2"],
      "resources": ["Resource name or URL"],
      "milestones": ["Concrete milestone 1"]
    }}
  ]
}}

Provide 6-10 steps ordered from fundamentals to advanced topics.
Tailor difficulty to the experience level and existing skills."""


async def _call_openai(prompt: str, system_prompt: str) -> str:
    from openai import AsyncOpenAI

    if not settings.openai_api_key:
        raise BadRequestException("OpenAI API key is not configured")

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.7,
    )
    return response.choices[0].message.content or ""


async def _call_anthropic(prompt: str, system_prompt: str) -> str:
    from anthropic import AsyncAnthropic

    if not settings.anthropic_api_key:
        raise BadRequestException("Anthropic API key is not configured")

    client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    response = await client.messages.create(
        model="claude-3-5-haiku-20241022",
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


async def generate_json_completion(
    prompt: str,
    system_prompt: str,
    error_context: str = "response",
) -> dict[str, Any]:
    """Call the configured AI provider and return parsed JSON."""
    try:
        if settings.ai_provider == "anthropic":
            raw = await _call_anthropic(prompt, system_prompt)
        else:
            raw = await _call_openai(prompt, system_prompt)

        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

        return json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("AI returned invalid JSON: %s", exc)
        raise BadRequestException(
            f"AI failed to generate a valid {error_context}. Please try again."
        ) from exc
    except BadRequestException:
        raise
    except Exception as exc:
        logger.exception("AI provider error")
        raise BadRequestException(f"AI service error: {exc}") from exc


ATS_SYSTEM_PROMPT = """You are an expert ATS (Applicant Tracking System) resume analyzer and career coach.
Evaluate resumes for ATS compatibility, clarity, impact, and keyword alignment with job descriptions.
Always respond with valid JSON only — no markdown fences, no extra text."""


def build_ats_prompt(resume_text: str, job_description: str | None) -> str:
    jd_block = job_description if job_description else "No job description provided — evaluate general ATS readiness."

    return f"""Analyze the following resume for ATS compatibility.

Job Description:
{jd_block}

Resume Text:
{resume_text[:12000]}

Return JSON with this exact structure:
{{
  "ats_score": 75,
  "suggestions": [
    "Specific, actionable improvement suggestion"
  ],
  "missing_keywords": ["keyword1", "keyword2"],
  "matched_keywords": ["keyword1", "keyword2"],
  "summary": "Brief 2-3 sentence overall assessment"
}}

Rules:
- ats_score must be an integer from 0 to 100
- Provide 5-8 specific suggestions covering formatting, content, keywords, and impact
- missing_keywords: important terms from the job description NOT found in the resume (empty list if no JD)
- matched_keywords: relevant terms from the job description found in the resume (empty list if no JD)
- Be honest and constructive"""
