import tkinter as tk
from tkinter import scrolledtext
import threading
import queue
import re
import main as assistant

# -------------------- SETTINGS --------------------
BG = "#101827"
PANEL = "#182438"
CARD = "#203149"
ACCENT = "#6C63FF"
TEXT = "#FFFFFF"
MUTED = "#AAB7CA"
GREEN = "#36D399"
YELLOW = "#FBBF24"

app = tk.Tk()
app.title("AI Voice Assistant")
app.geometry("1100x720")
app.minsize(900, 600)
app.configure(bg=BG)

ui_queue = queue.Queue()
task_lock = threading.Lock()
audio_lock = threading.RLock()

original_listen = assistant.listen
original_process = assistant.process_command
original_set_timer = assistant.set_timer

# -------------------- UI QUEUE --------------------
def add_message(sender, message):
    ui_queue.put(("MESSAGE", (sender, str(message))))

def set_status(message, color=GREEN):
    ui_queue.put(("STATUS", (message, color)))

def gui_speak(message):
    add_message("ASSISTANT", message)
    print("Assistant:", message)
    try:
        with audio_lock:
            assistant.engine.say(str(message))
            assistant.engine.runAndWait()
    except Exception as error:
        print("Speech error:", error)

def gui_listen(timeout=8):
    add_message("SYSTEM", "Listening now. Please speak.")
    set_status("LISTENING", YELLOW)
    try:
        with audio_lock:
            try:
                result = original_listen(timeout=timeout)
            except TypeError:
                result = original_listen()
    except Exception as error:
        print("Microphone error:", error)
        add_message("ERROR", "Microphone error: " + str(error))
        result = None

    if result:
        add_message("YOU", result)
        set_status("PROCESSING", ACCENT)
    else:
        add_message("SYSTEM", "No clear speech detected. Please try again.")
        set_status("READY", GREEN)
    return result

assistant.speak = gui_speak
assistant.listen = gui_listen

def ask_once(question, attempts=2):
    for attempt in range(attempts):
        assistant.speak(question)
        answer = assistant.listen(timeout=10)
        if answer:
            return answer.strip()
        if attempt < attempts - 1:
            assistant.speak("I could not hear clearly. Please repeat.")
    assistant.speak("I did not receive a clear answer. Returning to dashboard.")
    return None

# -------------------- STUDY MODE --------------------
def safe_study_mode(initial_level=None):
    assistant.speak("Welcome to Study Mode.")
    level_text = initial_level
    if not level_text:
        level_text = ask_once(
            "Tell me your education level. Say 10th, Intermediate, Diploma, BTech, Degree or PG."
        )
    if not level_text:
        return

    level = assistant.identify_education_level(level_text)
    if not level:
        assistant.speak("I could not identify your education level. Please try Study Mode again.")
        return

    assistant.speak("You selected " + level)
    subjects = assistant.EDUCATION_LEVELS.get(level, [])
    if subjects:
        add_message("ASSISTANT", "Available subjects: " + ", ".join(subjects))

    subject = ask_once("Tell me the subject or topic you want to study.")
    if not subject:
        return

    requirement = ask_once(
        "Do you need notes, explanation, important questions, previous papers, syllabus or video tutorials?"
    )
    if not requirement:
        return

    query = f"{level} {subject} {requirement} study material"
    assistant.speak(f"Searching Google for {level} {subject} {requirement}")
    assistant.google_search(query)

assistant.study_mode = safe_study_mode

# -------------------- JOBS --------------------
def safe_job_request():
    try:
        assistant.show_job_categories()
    except Exception:
        pass

    category = ask_once(
        "Which job category are you interested in? Say software, hardware, electronics, electrical, mechanical, civil, medical or banking."
    )
    if not category:
        return

    category = category.lower()
    match = next((name for name in assistant.JOB_CATEGORIES if name.lower() in category), None)
    if match:
        assistant.job_search(match)
    else:
        assistant.google_search(category + " jobs eligibility skills salary India")

assistant.handle_job_request = safe_job_request

# -------------------- TIMER --------------------
def safe_set_timer(command):
    duration_pattern = r"(\d+)\s*(seconds?|secs?|minutes?|mins?|hours?|hrs?)"
    match = re.search(duration_pattern, command.lower())

    if not match:
        answer = ask_once("What timer duration should I set? For example, 10 seconds or 5 minutes.")
        if not answer:
            assistant.speak("Timer cancelled.")
            return
        match = re.search(duration_pattern, answer.lower())
        if not match:
            assistant.speak("I could not identify the timer duration. Timer cancelled.")
            return
        command = answer

    assistant.speak("Please confirm. Should I start this timer? Say yes or no.")
    confirmation = ask_once("Do you want to start the timer?")
    if not confirmation:
        assistant.speak("Timer cancelled.")
        return

    answer = confirmation.lower().strip()
    if re.search(r"\b(no|nope|cancel|stop)\b", answer):
        assistant.speak("Timer cancelled.")
        return
    if not re.search(r"\b(yes|yeah|yep|start|confirm|correct)\b", answer):
        assistant.speak("I did not hear a clear yes. Timer cancelled.")
        return

    original_set_timer(command)

assistant.set_timer = safe_set_timer

# -------------------- COMMAND ROUTING --------------------
EXIT_WORDS = {"exit", "quit", "close assistant", "stop assistant", "goodbye", "bye"}
NOTE_WORDS = {"take a note", "save a note", "save note", "take note", "write a note", "write note"}
JOB_WORDS = {"jobs", "job", "career", "find jobs", "and jobs", "career options"}
TIMER_PATTERN = re.compile(r"\b(timer|countdown)\b|\bset\s+time\b", re.I)

def dispatch_command(command):
    clean = re.sub(r"[.!?,]", "", command.lower()).strip()

    if clean in EXIT_WORDS or clean.startswith("exit ") or clean.startswith("quit "):
        assistant.speak("Closing the voice assistant. Goodbye!")
        ui_queue.put(("CLOSE", None))
        return

    if clean in NOTE_WORDS:
        assistant.save_note()
        return

    if clean.startswith("take a note ") or clean.startswith("save a note "):
        note_text = re.sub(r"^(take a note|save a note)\s+", "", command, flags=re.I).strip()
        if note_text:
            try:
                with open("assistant_notes.txt", "a", encoding="utf-8") as file:
                    file.write(note_text + "\n")
                assistant.speak("Your note has been saved.")
            except Exception as error:
                assistant.speak("I could not save the note.")
                add_message("ERROR", str(error))
        else:
            assistant.save_note()
        return

    if clean in JOB_WORDS or "find jobs" in clean or clean.endswith(" jobs"):
        assistant.handle_job_request()
        return

    if TIMER_PATTERN.search(clean):
        safe_set_timer(command)
        return

    if clean in {"start study", "study", "study mode", "open study"}:
        assistant.study_mode()
        return

    original_process(command)

# -------------------- TASK MANAGEMENT --------------------
def start_task(work, description="PROCESSING"):
    if not task_lock.acquire(blocking=False):
        add_message("SYSTEM", "Please wait. The current task is still running.")
        return

    mic_button.config(state="disabled")
    send_button.config(state="disabled")
    set_status(description, ACCENT)

    def worker():
        try:
            work()
        except Exception as error:
            add_message("ERROR", str(error))
            print("Task error:", error)
        finally:
            task_lock.release()
            ui_queue.put(("TASK_FINISHED", None))

    threading.Thread(target=worker, daemon=True).start()

def run_text_command(command):
    add_message("YOU", command)
    dispatch_command(command)

def send_text_command(event=None):
    command = command_entry.get().strip()
    if not command:
        return
    command_entry.delete(0, tk.END)
    start_task(lambda: run_text_command(command))

def voice_command():
    def work():
        command = assistant.listen(timeout=10)
        if command:
            dispatch_command(command)
        else:
            assistant.speak("I did not hear a clear command. Please try again.")
    start_task(work, "LISTENING")

def drain_ui_queue():
    while True:
        try:
            kind, payload = ui_queue.get_nowait()
        except queue.Empty:
            break

        if kind == "MESSAGE":
            sender, message = payload
            chat.configure(state="normal")
            chat.insert(tk.END, sender + ": ", "sender")
            chat.insert(tk.END, message + "\n\n", "message")
            chat.see(tk.END)
            chat.configure(state="disabled")
        elif kind == "STATUS":
            message, color = payload
            status_label.config(text="● " + message, fg=color)
        elif kind == "TASK_FINISHED":
            mic_button.config(state="normal")
            send_button.config(state="normal")
            status_label.config(text="● READY", fg=GREEN)
        elif kind == "CLOSE":
            app.after(0, app.destroy)
            return

    app.after(100, drain_ui_queue)

# -------------------- WINDOW HEADER --------------------
header = tk.Frame(app, bg=BG)
header.pack(fill="x", padx=25, pady=20)

tk.Label(header, text="◈", font=("Arial", 30, "bold"), fg=ACCENT, bg=BG).pack(side="left")
heading = tk.Frame(header, bg=BG)
heading.pack(side="left", padx=12)
tk.Label(heading, text="AI VOICE ASSISTANT", font=("Arial", 20, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
tk.Label(heading, text="Your Personal Smart Assistant", font=("Arial", 10), fg=MUTED, bg=BG).pack(anchor="w")

status_label = tk.Label(header, text="● READY", font=("Arial", 10, "bold"), fg=GREEN, bg=BG)
status_label.pack(side="right")

# -------------------- MAIN LAYOUT --------------------
main_frame = tk.Frame(app, bg=BG)
main_frame.pack(fill="both", expand=True, padx=25, pady=5)

sidebar = tk.Frame(main_frame, bg=PANEL, width=225)
sidebar.pack(side="left", fill="y", padx=(0, 18))
sidebar.pack_propagate(False)

content = tk.Frame(main_frame, bg=BG)
content.pack(side="left", fill="both", expand=True)

tk.Label(sidebar, text="DASHBOARD", font=("Arial", 11, "bold"), fg=MUTED, bg=PANEL).pack(anchor="w", padx=20, pady=(25, 15))

def side_button(title, command):
    tk.Button(
        sidebar, text=title,
        command=lambda c=command: start_task(lambda: run_text_command(c)),
        font=("Arial", 11), fg=TEXT, bg=CARD,
        activebackground=ACCENT, activeforeground=TEXT,
        relief="flat", anchor="w", padx=18, pady=12, cursor="hand2"
    ).pack(fill="x", padx=12, pady=5)

side_button("📚  Study Assistant", "start study")
side_button("💼  Career & Jobs", "jobs")
side_button("📝  Save a Note", "take a note")
side_button("📖  Read Notes", "read my notes")
side_button("⏱  Timer", "set timer")
side_button("🧠  Aptitude Practice", "start aptitude test")
side_button("❓  Help", "help")
side_button("🚪  Exit", "exit")

tk.Label(content, text="Welcome to your AI Assistant", font=("Arial", 21, "bold"), fg=TEXT, bg=BG).pack(anchor="w", pady=(10, 5))
tk.Label(content, text="Click the microphone or type a command.", font=("Arial", 11), fg=MUTED, bg=BG).pack(anchor="w", pady=(0, 15))

chat_frame = tk.Frame(content, bg=PANEL)
chat_frame.pack(fill="both", expand=True)

chat = scrolledtext.ScrolledText(
    chat_frame, wrap=tk.WORD, font=("Arial", 11), bg=PANEL,
    fg=TEXT, insertbackground=TEXT, relief="flat", padx=18, pady=18
)
chat.pack(fill="both", expand=True, padx=5, pady=5)
chat.tag_config("sender", foreground="#8B83FF", font=("Arial", 11, "bold"))
chat.tag_config("message", foreground=TEXT)
chat.configure(state="disabled")

mic_frame = tk.Frame(content, bg=BG)
mic_frame.pack(fill="x", pady=15)

mic_button = tk.Button(
    mic_frame, text="🎤  START LISTENING", command=voice_command,
    font=("Arial", 12, "bold"), fg=TEXT, bg=ACCENT,
    activebackground="#5148D9", activeforeground=TEXT,
    relief="flat", padx=25, pady=14, cursor="hand2"
)
mic_button.pack(side="left")

tk.Label(mic_frame, text="Microphone: Realtek Audio", font=("Arial", 9), fg=MUTED, bg=BG).pack(side="right", padx=10)

input_frame = tk.Frame(content, bg=CARD)
input_frame.pack(fill="x", pady=(0, 15))

command_entry = tk.Entry(input_frame, font=("Arial", 12), bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat")
command_entry.pack(side="left", fill="x", expand=True, padx=15, pady=15)
command_entry.bind("<Return>", send_text_command)

send_button = tk.Button(
    input_frame, text="SEND ➤", command=send_text_command,
    font=("Arial", 10, "bold"), fg=TEXT, bg=ACCENT,
    relief="flat", padx=18, pady=10, cursor="hand2"
)
send_button.pack(side="right", padx=10)

tk.Label(
    app, text="AI Voice Assistant | Python Project | R.V.R. & J.C. College Of Engineering",
    font=("Arial", 9), fg=MUTED, bg=BG
).pack(pady=(0, 12))

add_message("ASSISTANT", "Hello! I am your AI Voice Assistant.")
add_message("ASSISTANT", "How can I help you today?")
add_message("SYSTEM", "Click Start Listening or type a command.")

drain_ui_queue()
app.mainloop()
