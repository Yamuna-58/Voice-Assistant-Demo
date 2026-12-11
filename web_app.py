
from flask import Flask, render_template, request, jsonify
from urllib.parse import quote_plus
from datetime import datetime
import re
import random

app = Flask(__name__)

# ================= EDUCATION =================

EDUCATION_LEVELS = {
    "10th": [
        "Mathematics", "Physical Science", "Biological Science",
        "Social Studies", "English", "Hindi"
    ],

    "Intermediate": {
        "MPC": ["Mathematics 1A", "Mathematics 1B", "Physics", "Chemistry", "English"],
        "BIPC": ["Botany", "Zoology", "Physics", "Chemistry", "English"],
        "CEC": ["Commerce", "Economics", "Civics", "English"],
        "MEC": ["Mathematics", "Economics", "Commerce", "English"],
        "HEC": ["History", "Economics", "Civics", "English"]
    },

    "Diploma": [
        "Computer Engineering",
        "Electronics and Communication Engineering",
        "Electrical and Electronics Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
        "Automobile Engineering"
    ],

    "BTech": [
        "Computer Science and Engineering",
        "Electronics and Communication Engineering",
        "Electrical and Electronics Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
        "Artificial Intelligence and Data Science",
        "Information Technology"
    ],

    "Degree": [
        "BSc", "BCom", "BA", "BBA", "BCA",
        "Mathematics", "Physics", "Chemistry", "Computer Science"
    ],

    "PG": [
        "MTech", "MBA", "MCA", "MSc", "MA",
        "MCom", "Computer Science", "Electronics", "Management"
    ]
}


# ================= JOB CATEGORIES =================

JOB_CATEGORIES = {
    "software": [
        "Software Developer", "Python Developer",
        "Web Developer", "App Developer",
        "Software Tester", "Data Analyst"
    ],

    "hardware": [
        "Hardware Engineer", "Computer Hardware Technician",
        "Network Engineer", "System Administrator"
    ],

    "electronics": [
        "Embedded Systems Engineer", "VLSI Engineer",
        "PCB Design Engineer", "IoT Engineer",
        "Electronics Technician"
    ],

    "electrical": [
        "Electrical Engineer", "Power Systems Engineer",
        "Electrical Technician", "Control Systems Engineer"
    ],

    "mechanical": [
        "Mechanical Design Engineer", "Production Engineer",
        "Quality Engineer", "Automobile Engineer"
    ],

    "civil": [
        "Civil Engineer", "Structural Engineer",
        "Site Engineer", "Quantity Surveyor"
    ],

    "medical": [
        "Doctor", "Nurse", "Pharmacist",
        "Lab Technician", "Medical Coder"
    ],

    "banking": [
        "Bank Probationary Officer", "Clerk",
        "Relationship Manager", "Banking Associate"
    ],

    "government": [
        "Civil Services", "SSC Jobs",
        "Railway Jobs", "Police Services",
        "Public Sector Jobs"
    ],

    "teaching": [
        "School Teacher", "Lecturer",
        "Assistant Professor", "Tutor"
    ],

    "management": [
        "Business Analyst", "Project Manager",
        "HR Executive", "Operations Manager"
    ],

    "design": [
        "UI/UX Designer", "Graphic Designer",
        "Product Designer", "CAD Designer"
    ],

    "marketing": [
        "Digital Marketing Executive", "SEO Specialist",
        "Content Marketer", "Sales Executive"
    ],

    "finance": [
        "Financial Analyst", "Accountant",
        "Tax Consultant", "Auditor"
    ],

    "law": [
        "Lawyer", "Legal Associate",
        "Corporate Legal Advisor", "Paralegal"
    ],

    "aviation": [
        "Pilot", "Cabin Crew",
        "Airport Operations Executive",
        "Aircraft Maintenance Engineer"
    ],

    "hospitality": [
        "Hotel Manager", "Chef",
        "Travel Consultant", "Event Manager"
    ],

    "agriculture": [
        "Agriculture Officer", "Agronomist",
        "Food Technologist", "Agriculture Engineer"
    ],

    "science": [
        "Research Assistant", "Lab Scientist",
        "Quality Control Analyst", "Scientific Officer"
    ]
}


# ================= GENERAL DATA =================

JOKES = [
    "Why did the computer go to the doctor? Because it had a virus!",
    "Why was the mathematics book sad? Because it had too many problems.",
    "What do computers like to eat? Microchips!",
    "Why did the student eat his homework? Because the teacher said it was a piece of cake!"
]


def google_url(query):
    return "https://www.google.com/search?q=" + quote_plus(query)


# ================= TIMER PARSER =================

NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "fifteen": 15,
    "twenty": 20,
    "thirty": 30
}


def get_timer_seconds(text):

    if not re.search(r"\b(timer|countdown)\b", text):
        return None

    pattern = (
        r"\b(\d+(?:\.\d+)?|one|two|three|four|five|six|seven|"
        r"eight|nine|ten|fifteen|twenty|thirty)\s*"
        r"(seconds?|secs?|minutes?|mins?|hours?|hrs?)\b"
    )

    match = re.search(pattern, text)

    if not match:
        return None

    number_text = match.group(1)
    unit = match.group(2)

    if number_text in NUMBER_WORDS:
        amount = NUMBER_WORDS[number_text]
    else:
        amount = float(number_text)

    if unit.startswith(("second", "sec")):
        seconds = amount

    elif unit.startswith(("minute", "min")):
        seconds = amount * 60

    else:
        seconds = amount * 3600

    return int(seconds) if seconds > 0 else None


# ================= HOME =================

@app.route("/")
def home():
    return render_template("index.html")


# ================= EDUCATION AND JOB CATALOG =================

@app.route("/api/catalog", methods=["GET"])
def catalog():

    education = {}

    for level, subjects in EDUCATION_LEVELS.items():

        if isinstance(subjects, dict):

            education[level] = [
                stream + " - " + subject
                for stream, subject_list in subjects.items()
                for subject in subject_list
            ]

        else:
            education[level] = subjects

    return jsonify({
        "education": education,
        "jobs": JOB_CATEGORIES
    })


# ================= STUDY AND CAREER SEARCH =================

@app.route("/api/search", methods=["POST"])
def search_resources():

    data = request.get_json(silent=True) or {}

    kind = (data.get("kind") or "").strip().lower()

    if kind == "study":

        level = (data.get("level") or "").strip()
        subject = (data.get("subject") or "").strip()
        requirement = (
            data.get("requirement") or "Study materials"
        ).strip()

        if not level or not subject:
            return jsonify({
                "error": "Please select your education level and subject."
            }), 400

        query = f"{level} {subject} {requirement} study material"

        return jsonify({
            "message": (
                f"Here are learning resources for {level} - "
                f"{subject}: {requirement}."
            ),
            "url": google_url(query)
        })

    elif kind == "job":

        category = (
            data.get("category") or ""
        ).strip().lower()

        role = (data.get("role") or "").strip()

        if role:
            search_term = role

        elif category in JOB_CATEGORIES:
            search_term = category + " jobs career skills qualifications"

        else:
            return jsonify({
                "error": "Please select a job category or enter a job role."
            }), 400

        return jsonify({
            "message": (
                f"Explore career information, skills, qualifications "
                f"and openings for {search_term}."
            ),
            "roles": JOB_CATEGORIES.get(category, []),
            "url": google_url(search_term + " career jobs skills")
        })

    elif kind == "placement":

        topic = (data.get("topic") or "").strip()

        if not topic:
            return jsonify({
                "error": "Please select a placement preparation topic."
            }), 400

        return jsonify({
            "message": f"Here are placement preparation resources for {topic}.",
            "url": google_url(topic + " for freshers")
        })

    return jsonify({
        "error": "Unknown search type."
    }), 400


# ================= VOICE ASSISTANT COMMANDS =================

@app.route("/api/command", methods=["POST"])
def command():

    data = request.get_json(silent=True) or {}

    original_text = (data.get("text") or "").strip()
    text = re.sub(r"\s+", " ", original_text.lower())

    if not text:
        return jsonify({
            "reply": "Please say or type a command."
        }), 400

    # TIMER

    if re.search(r"\b(timer|countdown)\b", text):

        seconds = get_timer_seconds(text)

        if seconds is None:
            return jsonify({
                "reply": "Please tell me the duration. For example, set timer for 2 minutes."
            })

        if seconds < 60:
            duration = f"{seconds} seconds"

        elif seconds % 60 == 0 and seconds < 3600:
            duration = f"{seconds // 60} minutes"

        elif seconds % 3600 == 0:
            duration = f"{seconds // 3600} hours"

        else:
            duration = f"{seconds} seconds"

        return jsonify({
            "reply": f"Timer started for {duration}.",
            "timer_seconds": seconds
        })

    # GREETINGS

    if re.search(
        r"\b(hello|hi|hey|good morning|good afternoon|good evening)\b",
        text
    ):

        return jsonify({
            "reply": "Hello! I am your AI Voice Assistant. How can I help you?"
        })

    # TIME

    if re.search(r"\b(time|current time)\b", text):

        current_time = datetime.now().strftime("%I:%M %p")

        return jsonify({
            "reply": "The current time is " + current_time
        })

    # DATE

    if re.search(r"\b(date|today's date|today)\b", text):

        current_date = datetime.now().strftime("%A, %d %B %Y")

        return jsonify({
            "reply": "Today's date is " + current_date
        })

    # JOKES

    if "joke" in text:

        return jsonify({
            "reply": random.choice(JOKES)
        })

    # STUDY MODE

    if re.search(r"\b(start study|study mode|^study$)\b", text):

        return jsonify({
            "reply": (
                "Welcome to Study Mode. Select your education level "
                "and subject. I support 10th, Intermediate, Diploma, "
                "BTech, Degree and PG."
            )
        })

    # JOBS

    if re.search(r"\b(job|jobs|career|careers|placement)\b", text):

        return jsonify({
            "reply": (
                "Welcome to Jobs and Careers. Explore software, "
                "hardware, electronics, electrical, mechanical, "
                "civil, medical, banking and other professional careers."
            )
        })

    # REMINDERS

    if re.search(r"\b(remind me|reminder|reminders)\b", text):

        return jsonify({
            "reply": (
                "You can add and manage your reminders "
                "in the Timer and Notes section."
            )
        })

    # NOTES

    if re.search(r"\b(note|notes|save a note|take a note)\b", text):

        return jsonify({
            "reply": (
                "You can write and save your notes "
                "in the Timer and Notes section."
            )
        })

    # HELP

    if re.search(r"\b(help|commands)\b", text):

        return jsonify({
            "reply": (
                "You can ask me the time, date, set a timer, "
                "start study mode, explore jobs, tell a joke, "
                "open Gmail, YouTube, GitHub or ChatGPT, "
                "and search Google or Wikipedia."
            )
        })

    # WEBSITE OPENING

    websites = {
        "gmail": (
            "https://mail.google.com/",
            "Opening Gmail."
        ),
        "email": (
            "https://mail.google.com/",
            "Opening Gmail."
        ),
        "mail": (
            "https://mail.google.com/",
            "Opening Gmail."
        ),
        "youtube": (
            "https://www.youtube.com/",
            "Opening YouTube."
        ),
        "chatgpt": (
            "https://chatgpt.com/",
            "Opening ChatGPT."
        ),
        "chat gpt": (
            "https://chatgpt.com/",
            "Opening ChatGPT."
        ),
        "github": (
            "https://github.com/",
            "Opening GitHub."
        ),
        "wikipedia": (
            "https://www.wikipedia.org/",
            "Opening Wikipedia."
        ),
        "google": (
            "https://www.google.com/",
            "Opening Google."
        )
    }

    if re.search(r"\b(open|launch|go to|visit)\b", text):

        for site, details in websites.items():

            if site in text:

                return jsonify({
                    "reply": details[1],
                    "url": details[0]
                })

    # GOOGLE SEARCH

    search_match = re.match(
        r"^(?:search(?:\s+for)?|google)\s+(.+)$",
        text
    )

    if search_match:

        query = search_match.group(1).strip()

        return jsonify({
            "reply": "Searching Google for " + query,
            "url": google_url(query)
        })

    # WIKIPEDIA SEARCH

    wiki_match = re.match(
        r"^(?:search wikipedia|wikipedia)\s+(.+)$",
        text
    )

    if wiki_match:

        query = wiki_match.group(1).strip()

        return jsonify({
            "reply": "Searching Wikipedia for " + query,
            "url": (
                "https://en.wikipedia.org/w/index.php?search="
                + quote_plus(query)
            )
        })

    # UNKNOWN COMMAND

    return jsonify({
        "reply": (
            "Sorry, I did not understand that command. "
            "Please say help to know my available commands."
        )
    })


# ================= RUN APPLICATION =================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
