"""Local text extraction, keyword matching and section feedback."""
import re
from io import BytesIO
from docx import Document
from pypdf import PdfReader


def extract(name, data):
    if name.lower().endswith(".pdf"):
        pages = PdfReader(BytesIO(data)).pages
        return "\n".join(page.extract_text() or "" for page in pages).strip()
    if name.lower().endswith(".docx"):
        doc = Document(BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines.extend(cell.text for cell in row.cells)
        return "\n".join(lines).strip()
    return data.decode("utf-8-sig").strip()


# Add new terms here or type them in the app.
terms = """SQL|Excel|Python|Power BI|DAX|data cleaning|Tableau|Power Query|Pandas|NumPy|ETL|data validation|data modelling|statistics|machine learning|deep learning|NLP|LLM|RAG|LangChain|Streamlit|Git|GitHub|AWS|Azure|GCP|Docker|Java|JavaScript|React|HTML|CSS|C++|C#|MySQL|PostgreSQL|Oracle|Spark|Snowflake|VBA|Pivot Tables|XLOOKUP|VLOOKUP|data visualization|EDA|communication|stakeholder management|reporting|forecasting|financial analysis|customer support|Salesforce|CRM|Agile|testing|Linux|scikit-learn|TensorFlow|PyTorch|FastAPI|REST API|KPI|joins|window functions"""
aliases = {t: [] for t in terms.split("|")}
aliases.update({
    "Power BI": ["powerbi"], "data cleaning": ["data cleansing", "cleaning data"],
    "data modelling": ["data modeling"], "Pivot Tables": ["pivot table", "pivottables"],
    "data visualization": ["data visualisation"], "EDA": ["exploratory data analysis"],
    "NLP": ["natural language processing"], "LLM": ["LLMs", "large language models"],
    "KPI": ["KPIs"], "REST API": ["REST APIs"], "joins": ["join"],
    "scikit-learn": ["sklearn"], "PostgreSQL": ["postgres"]
})


def contains(text, term):
    text = " ".join(text.lower().split())
    for phrase in [term] + aliases.get(term, []):
        if re.search(r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)", text):
            return True
    return False


def detect(job):
    return [term for term in aliases if contains(job, term)]


headings = {
    "Summary": "summary|professional summary|career objective|profile|objective|about me",
    "Skills": "skills|technical skills|key skills|core competencies|tools|skills and tools",
    "Experience": "experience|internship|internships|internship experience|professional experience|work experience|employment history|work history",
    "Projects": "projects|project|academic projects|personal projects|key projects",
    "Education": "education|academic qualifications|educational qualifications|academic background",
    "Other": "certifications|languages|achievements|awards|interests"
}


def sections(resume):
    result = dict.fromkeys(headings, "")
    current = "Other"
    for line in resume.splitlines():
        label, _, rest = line.strip().partition(":")
        for section, variants in headings.items():
            if label.strip().lower() in variants.split("|"):
                current = section
                line = rest
                break
        result[current] += line.strip() + "\n"
    return {key: value.strip() for key, value in result.items()}


def compare(resume, selected):
    parts = sections(resume)
    found = [t for t in selected if contains(resume, t)]
    missing = [t for t in selected if t not in found]

    def within(section):
        return [t for t in found if contains(parts[section], t)]

    evidence = within("Experience") + within("Projects")
    unsupported = [t for t in found if t not in evidence]
    omitted = [t for t in found if t not in within("Skills")]
    tips = {}
    focus = [t for t in dict.fromkeys(evidence) if t not in within("Summary")]
    if focus:
        tips["Summary"] = "Mention the target role and a task you completed using " + ", ".join(focus[:2]) + "."
    elif not parts["Summary"]:
        tips["Summary"] = "Consider a short introduction naming your target role and strongest relevant task."
    if omitted:
        tips["Skills"] = "Already mentioned elsewhere. List these if you can use them independently — " + ", ".join(omitted)
    if missing:
        tips["Skills"] = (tips.get("Skills", "") + "\nCheck these missing terms — " + ", ".join(missing) +
                          ". Add only skills you actually have. Treat the others as learning goals.").strip()
    if unsupported:
        tips["Projects"] = "Show where you used " + ", ".join(unsupported) + ". Name the input, what you did and the result. Use Experience instead if this was work."
    elif not parts["Projects"] and not evidence:
        tips["Projects"] = "If you have relevant coursework, describe a real project and what it produced."
    if parts["Experience"] and not within("Experience"):
        tips["Experience"] = "Connect a real responsibility to a job requirement. Include the tool and who used the result."
    elif within("Experience") and not re.search(r"\d+\s*(?:%|rows|orders|hours|reports|records)", parts["Experience"], re.I):
        tips["Experience"] = "For your work with " + within("Experience")[0] + ", include a verified outcome or scale, such as the number of orders reviewed, if known."
    if not parts["Education"]:
        tips["Education"] = "No Education heading detected. Check the extraction and include your degree, college and graduation year."
    return found, missing, tips, parts
