import os
import logging

log = logging.getLogger(__name__)

# ── Gemini setup (key from .env) ──────────────────────────────────────────────
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")

_gemini_model = None

def _get_model():
    global _gemini_model
    if _gemini_model is not None:
        return _gemini_model
    if not GEMINI_KEY:
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_KEY)
        _gemini_model = genai.GenerativeModel("gemini-1.5-flash")
        log.info("Gemini model loaded ✓")
        return _gemini_model
    except Exception as e:
        log.warning(f"Gemini init failed: {e}")
        return None


def _call_gemini(prompt: str, fallback: str) -> str:
    model = _get_model()
    if model is None:
        return fallback
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        log.warning(f"Gemini call failed: {e}")
        return fallback


# ── Public API ────────────────────────────────────────────────────────────────
def get_resume_tips(skills: list, role: str) -> str:
    prompt = f"""You are a professional career coach and resume expert.

Candidate's detected skills: {', '.join(skills) if skills else 'none detected'}
Predicted best-fit career role: {role}

Provide 5 concise, actionable bullet-point tips to improve their resume for this role.
Be specific, practical and encouraging. Format with "• " bullets."""

    fallback = (
        f"• Tailor your resume headline to highlight your fit for {role}.\n"
        f"• Quantify achievements with numbers wherever possible.\n"
        f"• Add a Skills section listing: {', '.join(skills[:6]) if skills else 'relevant technical skills'}.\n"
        f"• Use strong action verbs (Built, Designed, Led, Optimised).\n"
        f"• Keep your resume to 1-2 pages and proofread carefully."
    )
    return _call_gemini(prompt, fallback)


def get_career_roadmap(role: str) -> str:
    prompt = f"""You are a senior tech career mentor.

Create a clear 6-step career roadmap for someone who wants to become a {role}.
Each step should include: a title, what to learn/do, and a time estimate.
Format each step as: "Step N: [Title] — [Description] (~X months)"."""

    fallback = (
        f"Step 1: Learn Fundamentals — Master core concepts for {role} (~3 months)\n"
        f"Step 2: Build Projects — Create 2-3 portfolio projects to showcase skills (~2 months)\n"
        f"Step 3: Get Certified — Pursue relevant industry certifications (~2 months)\n"
        f"Step 4: Contribute to Open Source — Demonstrate real-world code quality (~1 month)\n"
        f"Step 5: Network & Apply — Connect on LinkedIn, attend meetups, apply to roles (~ongoing)\n"
        f"Step 6: Land the Job — Ace interviews with mock sessions and coding challenges (~1-2 months)"
    )
    return _call_gemini(prompt, fallback)
