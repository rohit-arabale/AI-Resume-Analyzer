import re
import logging

# Support both modern 'pypdf' and legacy 'PyPDF2'
try:
    import pypdf as PyPDF2
except ImportError:
    import PyPDF2  # type: ignore

import docx

log = logging.getLogger(__name__)

# ── Extended skills database ──────────────────────────────────────────────────
SKILLS_DB = [
    # Programming languages
    "python", "java", "c++", "c#", "javascript", "typescript", "ruby", "go",
    "rust", "swift", "kotlin", "scala", "r", "matlab", "php", "bash",
    # Web
    "html", "css", "react", "angular", "vue", "node", "django", "flask",
    "fastapi", "express", "rest api", "graphql", "bootstrap", "tailwind",
    "responsive design", "next.js", "nuxt",
    # Data / AI / ML
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
    "data analysis", "statistics", "visualization", "matplotlib", "seaborn",
    "power bi", "tableau", "transformers", "hugging face", "mlops", "cuda",
    # Cloud / DevOps
    "aws", "gcp", "azure", "docker", "kubernetes", "linux", "devops",
    "ci/cd", "terraform", "ansible", "jenkins", "git", "github", "gitlab",
    "monitoring", "grafana", "prometheus",
    # Data Engineering
    "sql", "nosql", "mongodb", "postgresql", "mysql", "spark", "airflow",
    "kafka", "hadoop", "etl", "data pipelines", "data warehousing", "redis",
    # Mobile
    "android", "ios", "flutter", "dart", "react native", "firebase",
    # Security
    "network security", "cryptography", "ethical hacking", "penetration testing",
    "siem", "firewall", "vulnerability assessment", "cybersecurity",
    # Soft / general
    "agile", "scrum", "leadership", "communication",
]

# Role → required skills for gap analysis
from model import ROLE_SKILLS


def extract_text(file_path: str) -> str:
    """Extract plain text from PDF or DOCX."""
    if file_path.endswith(".pdf"):
        return _extract_pdf(file_path)
    elif file_path.endswith(".docx"):
        return _extract_docx(file_path)
    raise ValueError(f"Unsupported file type: {file_path}")


def _extract_pdf(path: str) -> str:
    text = []
    try:
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text.append(page_text)
    except Exception as e:
        log.error(f"PDF extraction error: {e}")
        raise RuntimeError(f"Could not read PDF: {e}") from e
    return " ".join(text).lower()


def _extract_docx(path: str) -> str:
    try:
        doc = docx.Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also grab text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text)
        return " ".join(paragraphs).lower()
    except Exception as e:
        log.error(f"DOCX extraction error: {e}")
        raise RuntimeError(f"Could not read DOCX: {e}") from e


def extract_skills(text: str) -> list:
    """Return list of skills detected in text."""
    found = set()
    text = text.lower()
    # Normalise whitespace & remove punctuation clutter
    text = re.sub(r"[^\w\s/+#.]", " ", text)
    for skill in SKILLS_DB:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text):
            found.add(skill)
    return sorted(found)


def skill_gap_analysis(skills: list, role: str) -> dict:
    """Return matched vs missing skills for the predicted role."""
    required = ROLE_SKILLS.get(role, [])
    skills_lower = [s.lower() for s in skills]
    matched = [s for s in required if s.lower() in skills_lower]
    missing = [s for s in required if s.lower() not in skills_lower]
    return {"required": required, "matched": matched, "missing": missing}
