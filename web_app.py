
from flask import Flask, render_template, request, jsonify
from datetime import datetime
from zoneinfo import ZoneInfo
import ast
import operator
import random
import re
import urllib.parse
import urllib.request
import json
import io

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

EDUCATION_LEVELS = {
    "10th": ["Mathematics", "Physical Science", "Biological Science", "Social Studies", "English"],
    "Intermediate": {
        "MPC": ["Mathematics 1A", "Mathematics 1B", "Physics", "Chemistry"],
        "BIPC": ["Botany", "Zoology", "Physics", "Chemistry"],
        "CEC": ["Civics", "Economics", "Commerce"],
        "MEC": ["Mathematics", "Economics", "Commerce"],
        "HEC": ["History", "Economics", "Civics"]
    },
    "Diploma": ["ECE", "EEE", "CSE", "Mechanical", "Civil", "Automobile"],
    "BTech": ["ECE", "CSE", "EEE", "Mechanical", "Civil", "AI & ML", "Data Science", "IT"],
    "Degree": ["BSc", "BCom", "BA", "BBA", "BCA", "Other"],
    "PG": ["MTech", "MBA", "MCA", "MSc", "MA", "MCom", "Other"]
}

JOB_CATEGORIES = {
    "Software": ["Software Developer", "Python Developer", "Java Developer", "Web Developer", "Frontend Developer", "Backend Developer", "Full Stack Developer", "Data Analyst", "Data Scientist", "AI/ML Engineer", "Cloud Engineer", "Cybersecurity Analyst", "Software Tester", "DevOps Engineer"],
    "Hardware & Electronics": ["Hardware Engineer", "Embedded Systems Engineer", "VLSI Engineer", "PCB Design Engineer", "IoT Engineer", "Electronics Engineer", "Network Engineer", "Field Service Engineer"],
    "Electrical": ["Electrical Engineer", "Power Systems Engineer", "Maintenance Engineer", "Solar Engineer"],
    "Mechanical": ["Mechanical Design Engineer", "Production Engineer", "Quality Engineer", "Automobile Engineer"],
    "Civil": ["Civil Engineer", "Site Engineer", "Structural Engineer", "Quantity Surveyor"],
    "Medical & Healthcare": ["Doctor", "Nurse", "Pharmacist", "Lab Technician", "Medical Coder", "Healthcare Administrator"],
    "Banking & Finance": ["Bank Clerk", "Probationary Officer", "Accountant", "Financial Analyst", "Auditor"],
    "Government": ["UPSC", "SSC", "Railway Jobs", "Police Jobs", "State Government Jobs", "Defence Jobs"],
    "Teaching & Education": ["School Teacher", "Lecturer", "Assistant Professor", "Tutor", "Academic Counselor"],
    "Management": ["HR Executive", "Business Analyst", "Project Coordinator", "Operations Executive", "Management Trainee"],
    "Design & Creative": ["UI/UX Designer", "Graphic Designer", "Video Editor", "Content Writer"],
    "Marketing & Sales": ["Digital Marketing Executive", "Sales Executive", "SEO Specialist", "Social Media Manager"],
    "Law": ["Lawyer", "Legal Associate", "Legal Advisor"],
    "Aviation & Hospitality": ["Cabin Crew", "Airport Ground Staff", "Hotel Manager", "Travel Consultant"],
    "Agriculture & Science": ["Agriculture Officer", "Research Assistant", "Food Technologist", "Lab Researcher"]
}

KNOWLEDGE = {
    "english": "English is a language used for communication around the world. Improve it through daily listening, speaking, reading and writing practice.",
    "python": "Python is a high-level, general-purpose programming language known for readable syntax. It is used in automation, web development, data science and AI.",
    "flask": "Flask is a lightweight Python web framework used to build websites and APIs.",
    "html": "HTML stands for HyperText Markup Language. It defines the structure and content of web pages.",
    "css": "CSS stands for Cascading Style Sheets. It controls the appearance and layout of web pages.",
    "javascript": "JavaScript is a programming language used to add interaction and dynamic behaviour to websites.",
    "sql": "SQL stands for Structured Query Language. It is used to manage relational databases.",
    "excel": "Microsoft Excel is a spreadsheet application used for calculations, data analysis, charts and reporting.",
    "ai": "Artificial Intelligence is the ability of computer systems to perform tasks that normally require human intelligence.",
    "database": "A database is an organised collection of data that can be stored, searched, updated and managed.",
    "computer": "A computer is an electronic device that accepts input, processes data, stores information and produces output.",
    "internet": "The internet is a worldwide network of connected devices that communicate and share information.",
    "communication": "Communication is the process of sharing information, ideas and feelings clearly between people.",
    "teamwork": "Teamwork means people cooperating, sharing responsibilities and combining their skills to achieve a common goal.",
    "management": "Management is the process of planning, organising, leading and controlling resources to achieve objectives.",
    "resume": "A resume is a short professional document describing your education, skills, projects, experience and achievements.",
    "interview": "An interview is a formal conversation used by an organisation to evaluate a candidate's skills and suitability.",
    "leadership": "Leadership is the ability to guide, motivate and support people towards a shared goal.",
    "iot": "The Internet of Things connects physical devices to the internet so they can collect and exchange data.",
    "vlsi": "VLSI means Very Large Scale Integration. It integrates a large number of electronic components into a single chip.",
    "cybersecurity": "Cybersecurity is the practice of protecting devices, networks, applications and data from digital attacks.",
    "cloud computing": "Cloud computing provides computing resources such as storage, servers and software over the internet.",
    "global warming": "Global warming is the long-term rise in Earth's average temperature, mainly caused by greenhouse gas emissions.",
    "democracy": "Democracy is a system of government in which people have the power to choose their representatives.",
    "project management": "Project management is the process of planning, organising and controlling work to complete a project."
}

TELUGU_KNOWLEDGE = {
    "english": "English అనేది ప్రపంచవ్యాప్తంగా ఉపయోగించే భాష. రోజూ వినడం, మాట్లాడడం, చదవడం, రాయడం ప్రాక్టీస్ చేస్తే English మెరుగుపడుతుంది.",
    "python": "Python అనేది సులభంగా చదవగలిగే syntax ఉన్న programming language. దీనిని automation, web development, data science, AI వంటి రంగాల్లో ఉపయోగిస్తారు.",
    "flask": "Flask అనేది Python ఆధారిత lightweight web framework. Websites మరియు APIs తయారు చేయడానికి ఉపయోగిస్తారు.",
    "html": "HTML అంటే HyperText Markup Language. Web page structure తయారు చేయడానికి ఉపయోగిస్తారు.",
    "css": "CSS అంటే Cascading Style Sheets. Website colours, fonts, spacing, layout మరియు design ను నియంత్రిస్తుంది.",
    "javascript": "JavaScript అనేది websites లో interactive features తయారు చేయడానికి ఉపయోగించే programming language.",
    "ai": "AI అంటే Artificial Intelligence. మనుషుల తెలివితేటలు అవసరమయ్యే కొన్ని పనులను computers ద్వారా చేయించే సాంకేతికత.",
    "computer": "Computer అనేది input తీసుకుని, data process చేసి, information ను store చేసి output ఇచ్చే electronic device.",
    "database": "Database అనేది సమాచారాన్ని క్రమబద్ధంగా నిల్వ చేసి, అవసరమైనప్పుడు search, update చేయడానికి ఉపయోగించే వ్యవస్థ.",
    "communication": "Communication అంటే మన ఆలోచనలు, సమాచారం, భావాలను ఇతరులకు స్పష్టంగా తెలియజేయడం.",
    "teamwork": "Teamwork అంటే ఒకే లక్ష్యాన్ని చేరుకోవడానికి అందరూ కలిసి పని చేయడం, బాధ్యతలు పంచుకోవడం.",
    "resume": "Resume అనేది మీ education, skills, projects, experience మరియు achievements వివరాలను చూపించే professional document.",
    "interview": "Interview అనేది ఉద్యోగానికి వచ్చిన అభ్యర్థి knowledge, skills మరియు suitability తెలుసుకోవడానికి చేసే conversation."
}

DICTIONARY = {
    "ability": "The power or skill to do something.",
    "achieve": "To successfully complete or reach a goal.",
    "brave": "Showing courage; not afraid to face danger.",
    "communication": "The act of sharing information or ideas.",
    "confident": "Feeling sure about your own abilities.",
    "dedication": "Commitment and effort towards a task.",
    "honest": "Truthful and fair.",
    "improve": "To make something better.",
    "success": "The achievement of a desired goal."
}

QUIZ_QUESTIONS = [
    {"q": "What does CPU stand for?", "o": ["Central Processing Unit", "Computer Personal Unit", "Central Power Unit", "Control Program Unit"], "a": 0, "topic": "Computer"},
    {"q": "Which language is commonly used for AI?", "o": ["HTML", "Python", "CSS", "XML"], "a": 1, "topic": "Programming"},
    {"q": "What is 15 × 4?", "o": ["45", "50", "60", "65"], "a": 2, "topic": "Aptitude"},
    {"q": "What does HTML stand for?", "o": ["HyperText Markup Language", "HighText Machine Language", "Hyper Transfer Markup Link", "Home Tool Markup Language"], "a": 0, "topic": "Web"},
    {"q": "Which device is an input device?", "o": ["Monitor", "Printer", "Keyboard", "Speaker"], "a": 2, "topic": "Computer"},
    {"q": "Binary number system base is?", "o": ["2", "8", "10", "16"], "a": 0, "topic": "Computer"},
    {"q": "Which one is a database language?", "o": ["CSS", "SQL", "HTML", "Photoshop"], "a": 1, "topic": "Programming"},
    {"q": "What is 20% of 250?", "o": ["25", "40", "50", "60"], "a": 2, "topic": "Aptitude"},
    {"q": "Which technology styles web pages?", "o": ["Python", "CSS", "SQL", "C"], "a": 1, "topic": "Web"},
    {"q": "What does IoT stand for?", "o": ["Internet of Things", "Input of Technology", "Internal Online Tool", "Internet of Text"], "a": 0, "topic": "Technology"},
    {"q": "Which is an operating system?", "o": ["Linux", "HTML", "Python", "MySQL"], "a": 0, "topic": "Computer"},
    {"q": "What is the full form of VLSI?", "o": ["Very Large Scale Integration", "Virtual Logic System Interface", "Visual Large System Internet", "Variable Logic Storage Input"], "a": 0, "topic": "ECE"},
    {"q": "Which component stores data permanently?", "o": ["RAM", "Cache", "SSD", "Register"], "a": 2, "topic": "Computer"},
    {"q": "What is 144 ÷ 12?", "o": ["10", "11", "12", "14"], "a": 2, "topic": "Aptitude"},
    {"q": "Which protocol is used to access web pages?", "o": ["HTTP", "SMTP", "FTP only", "POP3"], "a": 0, "topic": "Web"}
]

def clean_text(value, limit=1000):
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]

def wikipedia_lookup(question):
    try:
        query = urllib.parse.quote(question)
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&format=json&utf8=1"
        req = urllib.request.Request(url, headers={"User-Agent": "AIVoiceAssistant/1.0"})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))
        hits = data.get("query", {}).get("search", [])
        if not hits:
            return None
        title = hits[0]["title"]
        summary_url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title)
        req = urllib.request.Request(summary_url, headers={"User-Agent": "AIVoiceAssistant/1.0"})
        with urllib.request.urlopen(req, timeout=4) as response:
            summary = json.loads(response.read().decode("utf-8"))
        return clean_text(summary.get("extract", ""), 700) or None
    except Exception:
        return None

def office_answer(message, lang="en"):
    q = message.lower()
    if "leave email" in q or "leave letter" in q or "sick leave" in q:
        return "For a leave email, use the subject 'Leave Request'. Mention dates and reason politely." if lang == "en" else "Leave email లో తేదీలు, కారణం మర్యాదగా పేర్కొనండి."
    if "meeting minutes" in q or "minutes of meeting" in q:
        return "Meeting minutes should include date, attendees, discussion points, decisions and action items."
    if "self introduction" in q or "introduce yourself" in q:
        return "A good self-introduction covers your name, education, key skills, project or experience, and career goal."
    if "deadline" in q:
        return "A deadline is the final date or time by which a task must be completed."
    return None

def smart_answer(message, lang="en"):
    q = clean_text(message, 500)
    low = q.lower()
    if not q:
        return "Please type your question."
    if any(x in low for x in ["hello", "hi", "hey", "namaste", "నమస్కారం", "హాయ్"]):
        return "హాయ్! నమస్కారం 😊 నేను మీ AI Voice Assistant." if lang == "te" else "Hello! 😊 I am your AI Voice Assistant. Ask me about studies, careers, technology or daily life."
    if any(x in low for x in ["your name", "who are you", "నీ పేరు", "మీరు ఎవరు"]):
        return "నేను మీ AI Voice Assistant." if lang == "te" else "I am your AI Voice Assistant. I can help with study topics, careers, office tasks and general questions."
    office = office_answer(q, lang)
    if office:
        return office
    knowledge = TELUGU_KNOWLEDGE if lang == "te" else KNOWLEDGE
    for key, answer in knowledge.items():
        if key in low:
            return answer
    if "time" in low or "సమయం" in low:
        now = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%I:%M %p")
        return f"ఇప్పుడు సమయం {now}" if lang == "te" else f"The current time is {now}."
    if "date" in low or "తేదీ" in low:
        today = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %B %Y")
        return f"ఈరోజు తేదీ {today}" if lang == "te" else f"Today's date is {today}."
    if "joke" in low or "జోక్" in low:
        return "టీచర్: ఎందుకు ఆలస్యంగా వచ్చావు? 😄" if lang == "te" else "Why did the computer go to the doctor? Because it had a virus! 😄"
    if lang == "te":
        return "క్షమించండి, ఈ ప్రశ్నకు నా built-in Telugu knowledge లో సమాధానం లేదు. కొంచెం వేరే విధంగా అడగండి."
    wiki = wikipedia_lookup(q)
    if wiki:
        return wiki
    return "I don't have a reliable built-in answer for that yet. Try Python, HTML, CSS, AI, communication, teamwork or interviews."

def safe_calculate(expression):
    allowed = {
        ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }
    def evaluate(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in allowed:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Power too large")
            return allowed[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
            return allowed[type(node.op)](evaluate(node.operand))
        raise ValueError("Only basic arithmetic is allowed")
    tree = ast.parse(expression, mode="eval")
    result = evaluate(tree.body)
    if abs(result) > 10**15:
        raise ValueError("Result too large")
    return result

def extract_pdf_text(file):
    if PdfReader is None:
        raise RuntimeError("PDF package is not installed. Install pypdf.")
    reader = PdfReader(io.BytesIO(file.read()))
    pages = []
    for page in reader.pages[:50]:
        pages.append(page.extract_text() or "")
    text = "\n".join(pages).strip()
    if not text:
        raise ValueError("No readable text found. This may be a scanned PDF.")
    return text[:200000]

def find_pdf_answer(document, question):
    words = set(re.findall(r"[a-zA-Z0-9]{3,}", question.lower()))
    if not words:
        return "Please enter a clear question."
    chunks = re.split(r"(?<=[.!?])\s+|\n+", document)
    scored = []
    for chunk in chunks:
        tokens = set(re.findall(r"[a-zA-Z0-9]{3,}", chunk.lower()))
        score = len(words & tokens)
        if score:
            scored.append((score, chunk.strip()))
    scored.sort(key=lambda item: item[0], reverse=True)
    if not scored:
        return "I could not find a matching passage in this PDF. Try using keywords from the document."
    return "\n\n".join(item[1] for item in scored[:5])[:2500]

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/catalog")
def catalog():
    return jsonify({
        "education_levels": EDUCATION_LEVELS,
        "job_categories": JOB_CATEGORIES,
        "education": EDUCATION_LEVELS,
        "jobs": JOB_CATEGORIES
    })

@app.post("/api/search")
def search_catalog():
    data = request.get_json(silent=True) or {}
    category = clean_text(data.get("category"))
    query = clean_text(data.get("query")).lower()
    source = JOB_CATEGORIES if data.get("type") == "jobs" else EDUCATION_LEVELS
    values = source.get(category, [])
    if isinstance(values, dict):
        values = [item for group in values.values() for item in group]
    return jsonify({"results": [x for x in values if query in x.lower()]})

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = clean_text(data.get("message"), 500)
    lang = "te" if data.get("lang") == "te" else "en"
    reply = smart_answer(message, lang)
    return jsonify({"reply": reply, "response": reply})

@app.post("/api/calculate")
def calculate():
    data = request.get_json(silent=True) or {}
    expression = clean_text(data.get("expression") or request.args.get("expression"), 200)
    try:
        result = safe_calculate(expression)
        return jsonify({"result": result, "answer": str(result)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.route("/api/dictionary", methods=["GET", "POST"])
def dictionary():
    data = request.get_json(silent=True) or {}
    word = clean_text(data.get("word") or request.args.get("word"), 80).lower()
    meaning = DICTIONARY.get(word) or (wikipedia_lookup(word) if word else None)
    if not meaning:
        return jsonify({"error": "Meaning not found"}), 404
    return jsonify({"word": word, "meaning": meaning, "result": meaning})

@app.post("/api/command")
def command():
    data = request.get_json(silent=True) or {}
    cmd = clean_text(data.get("command") or data.get("message"), 500)
    q = cmd.lower()
    lang = "te" if data.get("lang") == "te" else "en"
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    reply, panel, action, seconds, url = "", None, None, None, None

    navigation = {
        "chat": ["smart ai chat", "open chat"],
        "planner": ["study planner", "open planner"],
        "pdf": ["pdf question answering", "pdf question", "open pdf"],
        "resume": ["resume builder", "open resume"],
        "coding": ["coding assistant", "open coding"],
        "quiz": ["advanced quiz", "open advanced quiz", "open quiz"],
        "study": ["study mode", "open study", "చదువు"],
        "jobs": ["jobs", "career", "placement", "ఉద్యోగ"],
        "aptitude": ["aptitude"],
        "email": ["email"],
        "interview": ["interview"],
        "english": ["english practice"],
        "tools": ["calculator", "timer", "smart tools", "smart tool", "notes", "dictionary"]
    }
    for page, words in navigation.items():
        if any(word in q for word in words):
            panel = page
            break

    if panel:
        reply = "Opening " + panel.title() + "."
    elif "time" in q or "సమయం" in q:
        reply = f"The current time is {now.strftime('%I:%M %p')}."
    elif "date" in q or "తేదీ" in q:
        reply = f"Today's date is {now.strftime('%d %B %Y')}."
    elif "timer" in q:
        match = re.search(r"(\d+)\s*(seconds?|secs?|minutes?|mins?)", q)
        if match:
            amount, unit = int(match.group(1)), match.group(2)
            seconds = amount * (60 if unit.startswith(("minute", "min")) else 1)
            action = "timer"
            reply = f"Starting a timer for {amount} {unit}."
        else:
            reply = "Please say, for example, 'set timer for 5 minutes'."
    elif "google" in q:
        url, action, reply = "https://www.google.com", "open_url", "Opening Google."
    elif "youtube" in q:
        url, action, reply = "https://www.youtube.com", "open_url", "Opening YouTube."
    elif "gmail" in q:
        url, action, reply = "https://mail.google.com", "open_url", "Opening Gmail."
    elif "chatgpt" in q:
        url, action, reply = "https://chatgpt.com", "open_url", "Opening ChatGPT."
    else:
        reply = smart_answer(cmd, lang)

    return jsonify({"reply": reply, "response": reply, "panel": panel, "page": panel, "action": action, "seconds": seconds, "url": url})

# NEW FEATURE 1: Dashboard analytics
@app.get("/api/analytics")
def analytics():
    return jsonify({
        "features": [
            "PDF Question Answering", "AI Study Planner", "Resume Builder",
            "Coding Assistant", "Advanced Quiz System"
        ],
        "quiz_question_count": len(QUIZ_QUESTIONS),
        "education_levels": len(EDUCATION_LEVELS),
        "job_categories": len(JOB_CATEGORIES)
    })

# NEW FEATURE 2: PDF upload and question answering
@app.post("/api/pdf")
def pdf_question():
    file = request.files.get("file")
    question = clean_text(request.form.get("question"), 500)
    if not file or not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Please upload a PDF file."}), 400
    if not question:
        return jsonify({"error": "Please enter a question about the PDF."}), 400
    try:
        document = extract_pdf_text(file)
        answer = find_pdf_answer(document, question)
        return jsonify({"answer": answer, "characters_read": len(document)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

# NEW FEATURE 3: AI Study Planner
@app.post("/api/study-plan")
def study_plan():
    data = request.get_json(silent=True) or {}
    subject = clean_text(data.get("subject"), 100)
    days = max(1, min(int(data.get("days", 7)), 60))
    hours = max(1, min(int(data.get("hours", 2)), 12))
    topics = [clean_text(x, 120) for x in data.get("topics", []) if clean_text(x, 120)]
    if not subject:
        return jsonify({"error": "Enter a subject."}), 400
    if not topics:
        topics = ["Introduction and basics", "Important concepts", "Examples and applications", "Practice questions", "Revision and self-test"]
    plan = []
    for day in range(days):
        topic = topics[day % len(topics)]
        plan.append({
            "day": day + 1,
            "subject": subject,
            "topic": topic,
            "hours": hours,
            "task": f"Study {topic}, write short notes and solve practice questions."
        })
    return jsonify({"plan": plan})

# NEW FEATURE 4: Resume Builder
@app.post("/api/resume")
def resume_builder():
    data = request.get_json(silent=True) or {}
    name = clean_text(data.get("name"), 100)
    email = clean_text(data.get("email"), 120)
    phone = clean_text(data.get("phone"), 40)
    education = clean_text(data.get("education"), 250)
    skills = clean_text(data.get("skills"), 500)
    projects = clean_text(data.get("projects"), 1000)
    objective = clean_text(data.get("objective"), 500)
    if not name:
        return jsonify({"error": "Please enter your name."}), 400
    resume = f"""{name}
Email: {email}
Phone: {phone}

CAREER OBJECTIVE
{objective or "Seeking an opportunity to apply my knowledge, develop professional skills and contribute to organisational goals."}

EDUCATION
{education or "Add your education details here."}

TECHNICAL SKILLS
{skills or "Add your skills here."}

PROJECTS
{projects or "Add your project details here."}

DECLARATION
I hereby declare that the information provided above is true to the best of my knowledge.
"""
    return jsonify({"resume": resume})

# NEW FEATURE 5: Coding Assistant (rule-based learning helper)
@app.post("/api/coding")
def coding_assistant():
    data = request.get_json(silent=True) or {}
    language = clean_text(data.get("language"), 40).lower()
    question = clean_text(data.get("question"), 1000)
    if not question:
        return jsonify({"error": "Enter a coding question."}), 400
    examples = {
        "python": "Example:\nname = input('Enter your name: ')\nprint('Hello', name)",
        "java": "Example:\npublic class Main {\n  public static void main(String[] args) {\n    System.out.println(\"Hello World\");\n  }\n}",
        "c": "Example:\n#include <stdio.h>\nint main() {\n  printf(\"Hello World\");\n  return 0;\n}",
        "javascript": "Example:\nconst name = 'Student';\nconsole.log('Hello ' + name);",
        "html": "Example:\n<!DOCTYPE html>\n<html><body><h1>Hello World</h1></body></html>"
    }
    key = language if language in examples else "python"
    answer = examples[key]
    low = question.lower()
    if "loop" in low:
        answer = {
            "python": "for i in range(1, 6):\n    print(i)",
            "java": "for (int i = 1; i <= 5; i++) {\n    System.out.println(i);\n}",
            "c": "for (int i = 1; i <= 5; i++) {\n    printf(\"%d\\n\", i);\n}",
            "javascript": "for (let i = 1; i <= 5; i++) {\n  console.log(i);\n}",
            "html": "HTML does not provide programming loops. Use JavaScript for loops."
        }[key]
    elif "function" in low:
        answer = {
            "python": "def greet(name):\n    return 'Hello ' + name\n\nprint(greet('Student'))",
            "java": "static void greet(String name) {\n    System.out.println(\"Hello \" + name);\n}",
            "c": "void greet(char name[]) {\n    printf(\"Hello %s\", name);\n}",
            "javascript": "function greet(name) {\n  return 'Hello ' + name;\n}",
            "html": "HTML has no functions. Use JavaScript to define functions."
        }[key]
    return jsonify({
        "answer": answer,
        "note": "This is a basic coding learning helper with sample patterns, not a full AI code debugger."
    })

# NEW FEATURE 6: Advanced quiz
@app.get("/api/quiz")
def get_quiz():
    topic = clean_text(request.args.get("topic"), 40).lower()
    pool = [q for q in QUIZ_QUESTIONS if topic in q["topic"].lower()] if topic else QUIZ_QUESTIONS[:]
    if not pool:
        pool = QUIZ_QUESTIONS[:]
    selected = random.sample(pool, min(10, len(pool)))
    questions = [{"id": i, "question": q["q"], "options": q["o"], "topic": q["topic"]} for i, q in enumerate(selected)]
    return jsonify({"questions": questions, "answer_key": [q["a"] for q in selected], "total": len(selected)})

@app.post("/api/quiz/submit")
def submit_quiz():
    data = request.get_json(silent=True) or {}
    answers = data.get("answers", [])
    key = data.get("answer_key", [])
    if not isinstance(answers, list) or not isinstance(key, list) or len(answers) != len(key):
        return jsonify({"error": "Invalid quiz submission."}), 400
    score = sum(1 for i, answer in enumerate(answers) if answer == key[i])
    total = len(key)
    percent = round(score / total * 100) if total else 0
    return jsonify({"score": score, "total": total, "percent": percent})

@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "File too large. Maximum PDF size is 10 MB."}), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
