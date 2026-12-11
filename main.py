
import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import threading
import re
import os
import subprocess
import platform
import random

# ==================================================
# 1. INITIALIZATION
# ==================================================

engine = pyttsx3.init()
engine.setProperty("rate", 160)
engine.setProperty("volume", 1.0)

recognizer = sr.Recognizer()
recognizer.energy_threshold = 150
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8

MIC_DEVICE_INDEX = 1
running = True

reminders = []
NOTES_FILE = "assistant_notes.txt"


# ==================================================
# 2. SPEAK FUNCTION
# ==================================================

def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()


# ==================================================
# 3. LISTEN FUNCTION
# ==================================================

def listen(timeout=6):
    try:
        with sr.Microphone(device_index=MIC_DEVICE_INDEX) as source:
            print("\nListening... Speak clearly!")
            recognizer.adjust_for_ambient_noise(source, duration=0.4)

            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=10
            )

        command = recognizer.recognize_google(audio)
        command = command.lower().strip()

        print("You said:", command)
        return command

    except sr.WaitTimeoutError:
        print("No speech detected.")
        return None

    except sr.UnknownValueError:
        print("Could not understand. Please repeat.")
        return None

    except sr.RequestError:
        speak("Internet connection problem.")
        return None

    except Exception as e:
        print("Microphone error:", e)
        return None


# ==================================================
# 4. SEARCH FUNCTIONS
# ==================================================

def google_search(query):
    speak("Searching Google for " + query)
    url = "https://www.google.com/search?q=" + query.replace(" ", "+")
    webbrowser.open(url)


def youtube_search(query):
    speak("Searching YouTube for " + query)
    url = "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
    webbrowser.open(url)


def wikipedia_search(query):
    speak("Searching Wikipedia for " + query)
    url = "https://en.wikipedia.org/wiki/Special:Search?search=" + query.replace(" ", "+")
    webbrowser.open(url)


# ==================================================
# 5. TIMER
# ==================================================

def timer_finished(seconds):
    import time
    time.sleep(seconds)
    speak("Your timer is completed!")
    print("\n*** TIMER COMPLETED ***")


def set_timer(command):
    match = re.search(
        r"(\d+)\s*(seconds?|secs?|minutes?|mins?|hours?|hrs?)",
        command
    )

    if not match:
        speak("Please specify the duration. For example, 5 minutes.")
        return

    value = int(match.group(1))
    unit = match.group(2)

    if unit.startswith("sec"):
        seconds = value
    elif unit.startswith("min"):
        seconds = value * 60
    else:
        seconds = value * 3600

    if seconds <= 0:
        speak("Please enter a valid duration.")
        return

    thread = threading.Thread(
        target=timer_finished,
        args=(seconds,),
        daemon=True
    )
    thread.start()

    speak("Timer started for " + str(value) + " " + unit)


# ==================================================
# 6. REMINDERS
# ==================================================

def add_reminder(command=None):
    if command:
        reminder = re.sub(
            r"^(remind me to|remind me|set reminder to|set reminder)",
            "",
            command
        ).strip()
    else:
        speak("What should I remind you about?")
        reminder = listen()

    if not reminder:
        speak("I could not understand the reminder.")
        return

    reminders.append(reminder)
    speak("Reminder saved: " + reminder)


def show_reminders():
    if not reminders:
        speak("You have no reminders.")
        return

    speak("Your reminders are:")

    for index, reminder in enumerate(reminders, 1):
        print(index, reminder)
        speak(reminder)


# ==================================================
# 7. NOTES
# ==================================================

def save_note(command=None):
    if command:
        note = re.sub(
            r"^(save note|take note|write note)",
            "",
            command
        ).strip()
    else:
        speak("What should I save in your notes?")
        note = listen()

    if not note:
        speak("No note received.")
        return

    with open(NOTES_FILE, "a", encoding="utf-8") as file:
        timestamp = datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")
        file.write(timestamp + " : " + note + "\n")

    speak("Your note has been saved.")


def read_notes():
    if not os.path.exists(NOTES_FILE):
        speak("You have no saved notes.")
        return

    with open(NOTES_FILE, "r", encoding="utf-8") as file:
        notes = file.read()

    if not notes.strip():
        speak("You have no saved notes.")
        return

    print("\nYOUR SAVED NOTES\n")
    print(notes)

    speak("Here are your saved notes.")

    for line in notes.strip().splitlines():
        speak(line)


# ==================================================
# 8. EDUCATION LEVELS AND SUBJECTS
# ==================================================

EDUCATION_LEVELS = {
    "10th": [
        "Mathematics",
        "Physical Science",
        "Biological Science",
        "English",
        "Social Studies",
        "Hindi"
    ],

    "Intermediate": [
        "Mathematics",
        "Physics",
        "Chemistry",
        "Botany",
        "Zoology",
        "English",
        "Commerce",
        "Economics",
        "Accountancy",
        "Computer Science"
    ],

    "Diploma": [
        "Mechanical Engineering",
        "Civil Engineering",
        "Electrical Engineering",
        "Electronics",
        "Computer Engineering",
        "Automobile Engineering"
    ],

    "BTech": [
        "Programming",
        "Data Structures",
        "DBMS",
        "Computer Networks",
        "Operating Systems",
        "Artificial Intelligence",
        "Machine Learning",
        "Cyber Security",
        "Electronics",
        "VLSI",
        "Digital Electronics",
        "Communication Systems",
        "Electrical Engineering",
        "Mechanical Engineering",
        "Civil Engineering"
    ],

    "Degree": [
        "Mathematics",
        "Computer Science",
        "Physics",
        "Chemistry",
        "Commerce",
        "Economics",
        "Statistics",
        "English",
        "Management"
    ],

    "PG": [
        "MTech",
        "MBA",
        "MCA",
        "MSc",
        "MA",
        "MCom",
        "Research"
    ]
}


def identify_education_level(text):
    text = text.lower()

    if any(x in text for x in [
        "10th", "tenth", "ssc", "school"
    ]):
        return "10th"

    if any(x in text for x in [
        "intermediate", "inter", "mpc", "bipc",
        "cec", "mec", "hec"
    ]):
        return "Intermediate"

    if "diploma" in text:
        return "Diploma"

    if any(x in text for x in [
        "btech", "b.tech", "engineering"
    ]):
        return "BTech"

    if any(x in text for x in [
        "degree", "bsc", "bcom", "ba"
    ]):
        return "Degree"

    if any(x in text for x in [
        "pg", "mtech", "mba", "mca", "msc",
        "masters", "post graduation"
    ]):
        return "PG"

    return None


# ==================================================
# 9. JOB CATEGORIES
# ==================================================

JOB_CATEGORIES = {
    "software": [
        "Software Developer",
        "Python Developer",
        "Java Developer",
        "Web Developer",
        "App Developer",
        "Full Stack Developer",
        "Data Analyst",
        "Data Scientist",
        "AI Engineer",
        "Machine Learning Engineer",
        "Cyber Security Analyst",
        "Cloud Engineer",
        "DevOps Engineer",
        "Software Tester"
    ],

    "hardware": [
        "Hardware Engineer",
        "Computer Hardware Technician",
        "Network Engineer",
        "System Administrator",
        "Embedded Systems Engineer",
        "IoT Engineer",
        "Computer Repair Technician"
    ],

    "electronics": [
        "Electronics Engineer",
        "VLSI Engineer",
        "Embedded Engineer",
        "PCB Design Engineer",
        "Telecommunication Engineer",
        "Signal Processing Engineer",
        "Electronics Testing Engineer"
    ],

    "electrical": [
        "Electrical Engineer",
        "Power Systems Engineer",
        "Electrical Maintenance Engineer",
        "Control Systems Engineer",
        "Solar Energy Engineer"
    ],

    "mechanical": [
        "Mechanical Engineer",
        "CAD Engineer",
        "Automobile Engineer",
        "Production Engineer",
        "Quality Engineer",
        "Robotics Engineer"
    ],

    "civil": [
        "Civil Engineer",
        "Structural Engineer",
        "Site Engineer",
        "Construction Engineer",
        "Surveyor",
        "AutoCAD Designer"
    ],

    "medical": [
        "Doctor",
        "Nurse",
        "Pharmacist",
        "Lab Technician",
        "Physiotherapist",
        "Medical Coder",
        "Healthcare Administrator"
    ],

    "banking": [
        "Bank PO",
        "Bank Clerk",
        "Relationship Manager",
        "Financial Analyst",
        "Accountant"
    ],

    "government": [
        "UPSC",
        "SSC",
        "Railway Jobs",
        "State Government Jobs",
        "Police Jobs",
        "Defence Jobs",
        "Government Technical Jobs"
    ],

    "teaching": [
        "School Teacher",
        "Lecturer",
        "Professor",
        "Online Tutor",
        "Educational Content Creator"
    ],

    "management": [
        "Business Analyst",
        "Project Manager",
        "HR Manager",
        "Operations Manager",
        "Product Manager"
    ],

    "design": [
        "UI Designer",
        "UX Designer",
        "Graphic Designer",
        "3D Designer",
        "Fashion Designer",
        "Interior Designer"
    ],

    "marketing": [
        "Digital Marketer",
        "SEO Specialist",
        "Social Media Manager",
        "Content Writer",
        "Brand Manager"
    ],

    "finance": [
        "Financial Analyst",
        "Accountant",
        "Auditor",
        "Tax Consultant",
        "Investment Analyst"
    ],

    "law": [
        "Lawyer",
        "Legal Advisor",
        "Legal Assistant",
        "Corporate Lawyer"
    ],

    "aviation": [
        "Pilot",
        "Cabin Crew",
        "Aircraft Technician",
        "Airport Ground Staff",
        "Aviation Manager"
    ],

    "hospitality": [
        "Hotel Manager",
        "Chef",
        "Event Manager",
        "Travel Consultant",
        "Tourism Professional"
    ],

    "agriculture": [
        "Agriculture Officer",
        "Agriculture Engineer",
        "Food Technologist",
        "Agriculture Scientist"
    ],

    "science": [
        "Research Scientist",
        "Lab Researcher",
        "Biotechnologist",
        "Chemist",
        "Environmental Scientist"
    ]
}


def show_job_categories():
    speak("Here are the available job categories.")

    for category, jobs in JOB_CATEGORIES.items():
        print("\n" + category.upper())

        for job in jobs:
            print("-", job)


def job_search(category):
    category = category.lower().strip()

    if category in JOB_CATEGORIES:
        print("\nAVAILABLE CAREERS:")

        for job in JOB_CATEGORIES[category]:
            print("-", job)

        google_search(
            category + " jobs eligibility skills salary fresher India"
        )
    else:
        google_search(
            category + " jobs eligibility skills salary India"
        )


def handle_job_request():
    show_job_categories()

    speak(
        "Which job category are you interested in? "
        "For example, software, hardware, electronics, medical or banking."
    )

    category = listen()

    if not category:
        speak("Please try again.")
        return

    matched = False

    for job_category in JOB_CATEGORIES:
        if job_category in category:
            job_search(job_category)
            matched = True
            break

    if not matched:
        google_search(
            category + " jobs eligibility skills salary India"
        )


# ==================================================
# 10. STUDY MODE
# ==================================================

def study_mode(initial_level=None):
    speak("Welcome to Study Mode.")

    level = initial_level

    while not level:
        speak(
            "Tell me your education level. "
            "Say 10th, Intermediate, Diploma, BTech, Degree or PG. "
            "You can also say jobs to explore careers."
        )

        answer = listen()

        if not answer:
            continue

        if any(word in answer for word in [
            "job", "career", "placement"
        ]):
            handle_job_request()
            return

        level = identify_education_level(answer)

        if not level:
            speak("Please tell me a valid education level.")

    speak("You selected " + level)

    print("\nAVAILABLE SUBJECTS FOR", level)

    for subject in EDUCATION_LEVELS[level]:
        print("-", subject)

    speak("Tell me the subject or topic you want to study.")

    subject = listen()

    if not subject:
        speak("Please try again.")
        return

    if any(word in subject for word in [
        "job", "career", "placement"
    ]):
        handle_job_request()
        return

    speak(
        "What do you need? Notes, explanation, important questions, "
        "previous papers, syllabus or video tutorials?"
    )

    requirement = listen()

    if not requirement:
        requirement = "study materials"

    if any(word in requirement for word in [
        "job", "career", "placement"
    ]):
        handle_job_request()
        return

    query = level + " " + subject + " " + requirement
    google_search(query)


def previous_papers():
    speak("Tell me your class, course or examination name.")

    exam = listen()

    if exam:
        google_search(exam + " previous question papers PDF")
    else:
        speak("Please try again.")


def competitive_exam_mode():
    speak(
        "Which competitive exam do you want to prepare for? "
        "You can say GATE, EAMCET, JEE, NEET, SSC, UPSC or Banking."
    )

    exam = listen()

    if exam:
        google_search(
            exam + " exam preparation syllabus study material"
        )
    else:
        speak("Please repeat the exam name.")


# ==================================================
# 11. CAREER AND PLACEMENT MODE
# ==================================================

def placement_mode():
    speak(
        "Welcome to Career and Placement Mode. "
        "Tell me what you want to prepare for."
    )

    options = [
        "Resume preparation",
        "Technical interview",
        "HR interview",
        "Aptitude",
        "Communication skills",
        "Group discussion",
        "LinkedIn profile",
        "Internships",
        "Fresher jobs"
    ]

    print("\nCAREER OPTIONS")

    for option in options:
        print("-", option)

    choice = listen()

    if choice:
        google_search(
            choice + " preparation questions tips for freshers India"
        )
    else:
        speak("Please try again.")


# ==================================================
# 12. COMMUNICATION PRACTICE
# ==================================================

def communication_practice():
    sentences = [
        "My name is Yemuna.",
        "I am a hardworking person.",
        "I am interested in learning new technologies.",
        "I can work effectively in a team.",
        "I want to improve my communication skills.",
        "I am preparing for my career."
    ]

    speak(
        "Welcome to English communication practice. "
        "Repeat each sentence after me. Say exit anytime to stop."
    )

    for sentence in sentences:
        speak(sentence)

        answer = listen(timeout=8)

        if not answer:
            speak("No response received. Let us continue.")
            continue

        if any(word in answer for word in [
            "exit", "stop practice", "quit practice"
        ]):
            speak("Communication practice stopped.")
            return

        speak("Good effort. Let's continue.")

    speak("Communication practice completed. Well done!")


# ==================================================
# 13. APTITUDE TEST
# ==================================================

def aptitude_test():
    questions = [
        {
            "q": "What is 20 percent of 200?",
            "options": ["A. 20", "B. 40", "C. 50", "D. 60"],
            "answer": "b"
        },
        {
            "q": "Find the next number: 2, 4, 6, 8, ?",
            "options": ["A. 9", "B. 10", "C. 12", "D. 14"],
            "answer": "b"
        },
        {
            "q": "If 5 pens cost 50 rupees, what is the cost of 1 pen?",
            "options": ["A. 5", "B. 10", "C. 15", "D. 20"],
            "answer": "b"
        },
        {
            "q": "What is the square of 12?",
            "options": ["A. 124", "B. 144", "C. 132", "D. 154"],
            "answer": "b"
        },
        {
            "q": "Which is the odd one: Apple, Mango, Carrot, Banana?",
            "options": ["A. Apple", "B. Mango", "C. Carrot", "D. Banana"],
            "answer": "c"
        }
    ]

    score = 0

    speak("Starting aptitude test. Answer with A, B, C or D.")

    for question in questions:
        print("\n" + question["q"])

        for option in question["options"]:
            print(option)

        speak(question["q"])

        for option in question["options"]:
            speak(option)

        answer = listen()

        if not answer:
            speak("No answer received.")
            continue

        answer = answer.lower()
        selected = None

        for letter in ["a", "b", "c", "d"]:
            if (
                answer == letter
                or "option " + letter in answer
                or answer.startswith(letter + ".")
                or answer.startswith(letter + " ")
            ):
                selected = letter
                break

        if selected == question["answer"]:
            score += 1
            speak("Correct answer!")
        else:
            speak("Incorrect answer.")
            speak("Correct option is " + question["answer"])

    print("\nYOUR SCORE:", score, "/", len(questions))

    speak(
        "Your aptitude test score is "
        + str(score) + " out of " + str(len(questions))
    )


# ==================================================
# 14. SYSTEM INFORMATION
# ==================================================

def system_information():
    info = platform.uname()

    print("\nSYSTEM INFORMATION")
    print("Operating System:", info.system)
    print("Computer Name:", info.node)
    print("Version:", info.version)
    print("Processor:", info.processor)
    print("Architecture:", platform.architecture()[0])
    print("Python Version:", platform.python_version())

    speak(
        "Your operating system is " + info.system +
        ". Your computer name is " + info.node
    )


# ==================================================
# 15. OPEN WINDOWS APPLICATIONS
# ==================================================

def open_application(command):
    applications = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "file explorer": "explorer.exe"
    }

    for name, executable in applications.items():
        if name in command:
            try:
                subprocess.Popen(executable)
                speak("Opening " + name)
            except Exception as e:
                print("Application error:", e)
                speak("Unable to open " + name)

            return True

    return False


# ==================================================
# 16. OPEN WEBSITES
# ==================================================

def open_website(command):
    websites = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "gmail": "https://mail.google.com",
        "chatgpt": "https://chatgpt.com",
        "github": "https://github.com",
        "google maps": "https://maps.google.com",
        "linkedin": "https://www.linkedin.com",
        "naukri": "https://www.naukri.com",
        "internshala": "https://internshala.com"
    }

    for name, url in websites.items():
        if command in [
            "open " + name,
            "open " + name + " website"
        ]:
            speak("Opening " + name)
            webbrowser.open(url)
            return True

    return False


# ==================================================
# 17. JOKES
# ==================================================

def tell_joke():
    jokes = [
        "Why did the computer go to the doctor? Because it had a virus!",
        "Why was the math book sad? Because it had too many problems!",
        "What is a computer's favorite snack? Microchips!",
        "Why do programmers prefer dark mode? Because light attracts bugs!"
    ]

    speak(random.choice(jokes))


# ==================================================
# 18. HELP COMMAND
# ==================================================

def show_help():
    print("""
================ VOICE ASSISTANT COMMANDS ================

GENERAL:
hello
what is the time
what is today's date
set timer for 10 seconds
remind me to study
show reminders

NOTES:
save note
read my notes

STUDY:
start study
10th class
Intermediate
Diploma
BTech
Degree
PG
previous question papers
competitive exams

CAREER:
jobs
I want jobs
software jobs
hardware jobs
electronics jobs
electrical jobs
mechanical jobs
civil jobs
medical jobs
banking jobs
government jobs
teaching jobs
management jobs
design jobs
marketing jobs
finance jobs
law jobs
aviation jobs
hospitality jobs
agriculture jobs
science jobs

PLACEMENT:
placement details
placement preparation
resume preparation
HR interview questions
technical interview questions
communication practice
aptitude test
group discussion
internships

WEBSITES:
open Google
open YouTube
open Gmail
open ChatGPT
open GitHub
open Google Maps
open LinkedIn
open Naukri
open Internshala

APPLICATIONS:
open Notepad
open Calculator
open Paint
open File Explorer

OTHER:
system information
tell me a joke
search Python tutorial
search Wikipedia for Python
search YouTube for Python

EXIT:
exit

==========================================================
""")

    speak("I have displayed all available commands.")


# ==================================================
# 19. MAIN COMMAND PROCESSING
# ==================================================

def process_command(command):
    global running

    if not command:
        return True

    command = command.lower().strip()
    command = re.sub(r"[.,!?]", "", command)

    # EXIT
    if command in [
        "exit", "quit", "stop",
        "goodbye", "close assistant"
    ]:
        speak("Goodbye! Have a nice day.")
        running = False
        return False

    # TIMER MUST BE BEFORE TIME
    if "timer" in command or "countdown" in command:
        set_timer(command)
        return True

    # JOB REQUESTS
    if any(x in command for x in [
        "i want jobs",
        "want jobs",
        "find jobs",
        "show me jobs",
        "job opportunities",
        "career options",
        "show jobs",
        "job categories"
    ]) or command == "jobs":
        handle_job_request()
        return True

    # PLACEMENT
    if any(x in command for x in [
        "placement preparation",
        "placement mode",
        "placement details",
        "placement",
        "career guidance",
        "career mode",
        "career details"
    ]):
        placement_mode()
        return True

    # GREETING
    if re.search(r"\b(hello|hi|hey)\b", command):
        speak("Hello! How can I help you?")
        return True

    # DATE
    if "date" in command or "today" in command:
        today = datetime.datetime.now().strftime("%d %B %Y")
        speak("Today's date is " + today)
        return True

    # TIME
    if "time" in command:
        current = datetime.datetime.now().strftime("%I:%M %p")
        speak("The current time is " + current)
        return True

    # REMINDERS
    if "show reminders" in command or "my reminders" in command:
        show_reminders()
        return True

    if "remind me" in command or "set reminder" in command:
        add_reminder(command)
        return True

    # NOTES
    if "read my notes" in command or "show notes" in command:
        read_notes()
        return True

    if any(x in command for x in [
        "save note", "take note", "write note"
    ]):
        save_note(command)
        return True

    # STUDY MODE
    if any(x in command for x in [
        "start study",
        "study mode",
        "start studying",
        "help me study"
    ]):
        study_mode()
        return True

    # EDUCATION LEVEL DIRECT SELECTION
    level = identify_education_level(command)

    if level and any(x in command for x in [
        "study", "education", "class", "course",
        "intermediate", "diploma", "btech",
        "degree", "10th", "tenth", "mpc", "bipc"
    ]):
        study_mode(level)
        return True

    # PREVIOUS PAPERS
    if any(x in command for x in [
        "previous papers",
        "question papers",
        "old question papers",
        "previous question"
    ]):
        previous_papers()
        return True

    # COMPETITIVE EXAMS
    if any(x in command for x in [
        "competitive exam",
        "exam preparation",
        "gate preparation",
        "upsc preparation",
        "ssc preparation",
        "neet preparation",
        "eamcet preparation",
        "jee preparation"
    ]):
        competitive_exam_mode()
        return True

    # APTITUDE
    if "aptitude test" in command or "start aptitude" in command:
        aptitude_test()
        return True

    # COMMUNICATION
    if (
        "communication practice" in command
        or "practice english" in command
    ):
        communication_practice()
        return True

    if command in [
        "communication",
        "communication skills"
    ]:
        google_search("English communication skills improvement practice")
        return True

    # CAREER CATEGORIES
    for category in JOB_CATEGORIES:
        if (
            command == category
            or command == category + " jobs"
            or command == category + " career"
        ):
            job_search(category)
            return True

    # CAREER SEARCH
    career_keywords = [
        "resume",
        "interview",
        "hr round",
        "technical interview",
        "group discussion",
        "internship",
        "fresher jobs",
        "linkedin profile",
        "soft skills",
        "communication skills",
        "tcs nqt",
        "mock interview"
    ]

    for keyword in career_keywords:
        if keyword in command:
            google_search(
                keyword + " preparation for freshers India"
            )
            return True

    # SYSTEM INFORMATION
    if any(x in command for x in [
        "system information",
        "computer information",
        "system details",
        "about my computer"
    ]):
        system_information()
        return True

    # JOKE
    if "joke" in command or "make me laugh" in command:
        tell_joke()
        return True

    # HELP
    if "help" in command or "commands" in command:
        show_help()
        return True

    # APPLICATIONS
    if command.startswith("open "):
        if open_application(command):
            return True

        if open_website(command):
            return True

    # GOOGLE MAPS
    if "google maps" in command:
        speak("Opening Google Maps")
        webbrowser.open("https://maps.google.com")
        return True

    # WIKIPEDIA
    if "wikipedia" in command:
        query = command.replace("search wikipedia for", "")
        query = query.replace("wikipedia", "").strip()

        if query:
            wikipedia_search(query)
        else:
            speak("What do you want to search on Wikipedia?")
            query = listen()

            if query:
                wikipedia_search(query)

        return True

    # YOUTUBE SEARCH
    if "youtube" in command and "search" in command:
        query = command.replace("search youtube for", "")
        query = query.replace("youtube", "")
        query = query.replace("search", "").strip()

        if query:
            youtube_search(query)
        else:
            speak("What do you want to search on YouTube?")
            query = listen()

            if query:
                youtube_search(query)

        return True

    # WEATHER
    if "weather" in command:
        google_search(command + " weather forecast")
        return True

    # GOOGLE SEARCH
    if command.startswith("search "):
        query = command.replace("search", "", 1).strip()

        if query:
            google_search(query)
        else:
            speak("What do you want to search?")

        return True

    # UNKNOWN COMMAND
    speak("I did not understand that command. I will search Google for it.")
    google_search(command)

    return True


# ==================================================
# 20. MAIN PROGRAM
# ==================================================

def main():
    global running

    speak("Hello! I am your voice assistant.")
    speak("How can I help you?")
    speak("Say help to know my commands.")

    while running:
        command = listen()

        if command:
            process_command(command)
        else:
            print("Waiting for your next command...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        speak("Voice assistant stopped.")
