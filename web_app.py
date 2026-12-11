from flask import Flask, render_template, request, jsonify
from urllib.parse import quote_plus
import re

app = Flask(__name__)

EDUCATION_LEVELS = {
    "10th": ["Mathematics", "Physical Science", "Biological Science", "English", "Social Studies", "Hindi"],
    "Intermediate": ["Mathematics", "Physics", "Chemistry", "Botany", "Zoology", "English", "Commerce", "Economics", "Accountancy", "Computer Science"],
    "Diploma": ["Mechanical Engineering", "Civil Engineering", "Electrical Engineering", "Electronics", "Computer Engineering", "Automobile Engineering"],
    "BTech": ["Programming", "Data Structures", "DBMS", "Computer Networks", "Operating Systems", "Artificial Intelligence", "Machine Learning", "Cyber Security", "Electronics", "VLSI", "Digital Electronics", "Communication Systems", "Electrical Engineering", "Mechanical Engineering", "Civil Engineering"],
    "Degree": ["Mathematics", "Computer Science", "Physics", "Chemistry", "Commerce", "Economics", "Statistics", "English", "Management"],
    "PG": ["MTech", "MBA", "MCA", "MSc", "MA", "MCom", "Research"]
}

JOB_CATEGORIES = {
    "software": ["Software Developer", "Python Developer", "Java Developer", "Web Developer", "App Developer", "Full Stack Developer", "Data Analyst", "Data Scientist", "AI Engineer", "Machine Learning Engineer", "Cyber Security Analyst", "Cloud Engineer", "DevOps Engineer", "Software Tester"],
    "hardware": ["Hardware Engineer", "Computer Hardware Technician", "Network Engineer", "System Administrator", "Embedded Systems Engineer", "IoT Engineer", "Computer Repair Technician"],
    "electronics": ["Electronics Engineer", "VLSI Engineer", "Embedded Engineer", "PCB Design Engineer", "Telecommunication Engineer", "Signal Processing Engineer", "Electronics Testing Engineer"],
    "electrical": ["Electrical Engineer", "Power Systems Engineer", "Electrical Maintenance Engineer", "Control Systems Engineer", "Solar Energy Engineer"],
    "mechanical": ["Mechanical Engineer", "CAD Engineer", "Automobile Engineer", "Production Engineer", "Quality Engineer", "Robotics Engineer"],
    "civil": ["Civil Engineer", "Structural Engineer", "Site Engineer", "Construction Engineer", "Surveyor", "AutoCAD Designer"],
    "medical": ["Doctor", "Nurse", "Pharmacist", "Lab Technician", "Physiotherapist", "Medical Coder", "Healthcare Administrator"],
    "banking": ["Bank PO", "Bank Clerk", "Relationship Manager", "Financial Analyst", "Accountant"],
    "government": ["UPSC", "SSC", "Railway Jobs", "State Government Jobs", "Police Jobs", "Defence Jobs", "Government Technical Jobs"],
    "teaching": ["School Teacher", "Lecturer", "Professor", "Online Tutor", "Educational Content Creator"],
    "management": ["Business Analyst", "Project Manager", "HR Manager", "Operations Manager", "Product Manager"],
    "design": ["UI Designer", "UX Designer", "Graphic Designer", "3D Designer", "Fashion Designer", "Interior Designer"],
    "marketing": ["Digital Marketer", "SEO Specialist", "Social Media Manager", "Content Writer", "Brand Manager"],
    "finance": ["Financial Analyst", "Accountant", "Auditor", "Tax Consultant", "Investment Analyst"],
    "law": ["Lawyer", "Legal Advisor", "Legal Assistant", "Corporate Lawyer"],
    "aviation": ["Pilot", "Cabin Crew", "Aircraft Technician", "Airport Ground Staff", "Aviation Manager"],
    "hospitality": ["Hotel Manager", "Chef", "Event Manager", "Travel Consultant", "Tourism Professional"],
    "agriculture": ["Agriculture Officer", "Agriculture Engineer", "Food Technologist", "Agriculture Scientist"],
    "science": ["Research Scientist", "Lab Researcher", "Biotechnologist", "Chemist", "Environmental Scientist"]
}

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/catalog")
def catalog():
    return jsonify({"education": EDUCATION_LEVELS, "jobs": JOB_CATEGORIES})

@app.post("/api/search")
def search():
    data = request.get_json(silent=True) or {}
    kind = (data.get("kind") or "").strip().lower()
    level = (data.get("level") or "").strip()
    subject = (data.get("subject") or "").strip()
    requirement = (data.get("requirement") or "study materials").strip()
    category = (data.get("category") or "").strip().lower()
    role = (data.get("role") or "").strip()

    if kind == "study":
        if level not in EDUCATION_LEVELS:
            return jsonify({"error": "Please choose a valid education level."}), 400
        if subject not in EDUCATION_LEVELS[level]:
            return jsonify({"error": "Please choose a subject from the selected level."}), 400
        query = f"{level} {subject} {requirement}"
        message = f"Here are learning resources for {level} {subject}: {requirement}."
    elif kind == "job":
        if category not in JOB_CATEGORIES and not role:
            return jsonify({"error": "Choose a job category or enter a job role."}), 400
        if category in JOB_CATEGORIES:
            query = f"{category} jobs eligibility skills salary fresher India"
            roles = JOB_CATEGORIES[category]
        else:
            query = f"{role} jobs eligibility skills salary India"
            roles = [role]
        message = f"Showing career search results for {category or role}."
        return jsonify({"message": message, "query": query, "url": "https://www.google.com/search?q=" + quote_plus(query), "roles": roles})
    elif kind == "placement":
        topic = (data.get("topic") or "placement preparation").strip()
        query = f"{topic} preparation questions tips for freshers India"
        message = f"Here are resources for {topic}."
    else:
        return jsonify({"error": "Unknown request."}), 400

    return jsonify({"message": message, "query": query, "url": "https://www.google.com/search?q=" + quote_plus(query)})

@app.post("/api/command")
def command():
    data = request.get_json(silent=True) or {}
    text = re.sub(r"[.,!?]", "", (data.get("text") or "").lower().strip())
    if not text:
        return jsonify({"reply": "Please type or say a command."})

    if any(x in text for x in ["hello", "hi", "hey"]):
        return jsonify({"reply": "Hello! I am your voice assistant. How can I help you?"})
    if "time" in text:
        from datetime import datetime
        return jsonify({"reply": "The current time is " + datetime.now().strftime("%I:%M %p") + "."})
    if "date" in text or "today" in text:
        from datetime import datetime
        return jsonify({"reply": "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."})
    if "joke" in text:
        return jsonify({"reply": "Why do programmers prefer dark mode? Because light attracts bugs!"})
    if "help" in text:
        return jsonify({"reply": "Try: what is the time, what is today's date, set timer for 2 minutes, start study, jobs, save note, read notes, aptitude test, or search Python tutorial."})
    if "aptitude" in text:
        return jsonify({"reply": "Aptitude practice is available in the Aptitude Test panel. Choose an answer for each question."})
    if "start study" in text or text == "study":
        return jsonify({"reply": "Study Mode is ready. Choose your education level and subject in the Study Mode panel."})
    if "job" in text or "career" in text or "placement" in text:
        return jsonify({"reply": "Career Mode is ready. Choose a job category in the Jobs panel or ask for resume, interview, or aptitude preparation."})
    if text.startswith("search "):
        q = text[7:].strip()
        return jsonify({"reply": "Searching the web for " + q, "url": "https://www.google.com/search?q=" + quote_plus(q)})
    if "youtube" in text:
        q = re.sub(r"^(search )?youtube( for)?", "", text).strip() or "YouTube"
        return jsonify({"reply": "Opening YouTube search for " + q, "url": "https://www.youtube.com/results?search_query=" + quote_plus(q)})
    if "wikipedia" in text:
        q = re.sub(r"^(search )?wikipedia( for)?", "", text).strip() or "Wikipedia"
        return jsonify({"reply": "Searching Wikipedia for " + q, "url": "https://en.wikipedia.org/wiki/Special:Search?search=" + quote_plus(q)})
    if "google" in text:
        q = re.sub(r"^(search )?google( for)?", "", text).strip() or "Google"
        return jsonify({"reply": "Searching Google for " + q, "url": "https://www.google.com/search?q=" + quote_plus(q)})
    return jsonify({"reply": "I heard: " + text + ". Try Help to see available commands, or use Study Mode and Jobs panels."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
