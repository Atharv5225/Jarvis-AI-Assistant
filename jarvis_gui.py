import tkinter as tk
from tkinter import scrolledtext
import speech_recognition as sr
import pyttsx3
import webbrowser
import wikipedia
import urllib.parse
import datetime
import sqlite3
import os
import threading
import time
import ollama
conversation_history = []


# =========================================================
# INITIALIZATION
# =========================================================

recognizer = sr.Recognizer()
engine = pyttsx3.init()

engine.setProperty("rate", 170)

INACTIVITY_TIME = 30

jarvis_active = False
running = True


# =========================================================
# DATABASE
# =========================================================

def create_database():

    connection = sqlite3.connect("jarvis.db")

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reminder TEXT NOT NULL,
            reminder_time TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    connection.commit()
    connection.close()


# =========================================================
# GUI MESSAGE
# =========================================================

def add_message(sender, message):

    chat_area.config(state=tk.NORMAL)

    chat_area.insert(
        tk.END,
        f"{sender}: {message}\n\n"
    )

    chat_area.see(tk.END)

    chat_area.config(state=tk.DISABLED)


# =========================================================
# TEXT TO SPEECH
# =========================================================

def speak(text):

    add_message("Jarvis", text)

    engine.say(text)
    engine.runAndWait()


# =========================================================
# STATUS
# =========================================================

def update_status(text):

    root.after(
        0,
        lambda: status_label.config(
            text=f"Status: {text}"
        )
    )


# =========================================================
# LISTEN
# =========================================================

def listen(timeout=5):

    with sr.Microphone() as source:

        update_status("Listening...")

        try:

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=7
            )

            command = recognizer.recognize_google(
                audio
            )

            print("You:", command)

            add_message(
                "You",
                command
            )

            return command.lower()

        except sr.WaitTimeoutError:

            return ""

        except sr.UnknownValueError:

            return ""

        except sr.RequestError:

            speak(
                "Speech recognition service is unavailable."
            )

            return ""

        except Exception as e:

            print("Error:", e)

            return ""


# =========================================================
# TIME
# =========================================================

def tell_time():

    current_time = datetime.datetime.now().strftime(
        "%I:%M %p"
    )

    speak(
        f"The current time is {current_time}"
    )


# =========================================================
# DATE
# =========================================================

def tell_date():

    today = datetime.datetime.now().strftime(
        "%A, %d %B %Y"
    )

    speak(
        f"Today is {today}"
    )


# =========================================================
# GOOGLE SEARCH
# =========================================================

def google_search(command):

    query = command.replace(
        "search google for", ""
    )

    query = query.replace(
        "search google", ""
    )

    query = query.strip()

    if query:

        speak(
            f"Searching Google for {query}"
        )

        url = (
            "https://www.google.com/search?q="
            + urllib.parse.quote(query)
        )

        webbrowser.open(url)

    else:

        speak(
            "What should I search for?"
        )


# =========================================================
# YOUTUBE SEARCH
# =========================================================

def youtube_search(command):

    query = command.replace(
        "search youtube for", ""
    )

    query = query.replace(
        "search youtube", ""
    )

    query = query.strip()

    if query:

        speak(
            f"Searching YouTube for {query}"
        )

        url = (
            "https://www.youtube.com/results?search_query="
            + urllib.parse.quote(query)
        )

        webbrowser.open(url)

    else:

        speak(
            "What should I search on YouTube?"
        )


# =========================================================
# WIKIPEDIA
# =========================================================

def wikipedia_search(command):

    query = command.replace(
        "search wikipedia for", ""
    )

    query = query.replace(
        "wikipedia", ""
    )

    query = query.strip()

    if not query:

        speak(
            "What should I search on Wikipedia?"
        )

        return

    try:

        speak(
            f"Searching Wikipedia for {query}"
        )

        result = wikipedia.summary(
            query,
            sentences=2
        )

        add_message(
            "Wikipedia",
            result
        )

        speak(result)

    except wikipedia.exceptions.DisambiguationError:

        speak(
            "There are multiple results for that topic."
        )

    except wikipedia.exceptions.PageError:

        speak(
            "I couldn't find that topic."
        )

    except Exception:

        speak(
            "There was an error searching Wikipedia."
        )


# =========================================================
# OPEN WEBSITE
# =========================================================

def open_website(command):

    websites = {

        "google":
        "https://www.google.com",

        "youtube":
        "https://www.youtube.com",

        "facebook":
        "https://www.facebook.com",

        "linkedin":
        "https://www.linkedin.com",

        "gmail":
        "https://mail.google.com",

        "github":
        "https://github.com",

        "instagram":
        "https://www.instagram.com",

        "spotify":
        "https://open.spotify.com",

        "news":
        "https://news.google.com"
    }

    for name, url in websites.items():

        if name in command:

            speak(
                f"Opening {name}"
            )

            webbrowser.open(url)

            return True

    return False


# =========================================================
# OPEN WINDOWS APPLICATION
# =========================================================

def open_application(command):

    if "open notepad" in command:

        speak("Opening Notepad")

        os.system("notepad")

        return True

    elif "open calculator" in command:

        speak("Opening Calculator")

        os.system("calc")

        return True

    elif "open command prompt" in command:

        speak("Opening Command Prompt")

        os.system("start cmd")

        return True

    elif "open file explorer" in command:

        speak("Opening File Explorer")

        os.system("explorer")

        return True

    return False


# =========================================================
# WEATHER
# =========================================================

def weather():

    speak(
        "Opening weather information."
    )

    webbrowser.open(
        "https://www.google.com/search?q=weather+today"
    )


# =========================================================
# SAVE NOTE
# =========================================================

def save_note():

    speak(
        "What should I write?"
    )

    note = listen(timeout=10)

    if not note:

        speak(
            "I couldn't hear the note."
        )

        return

    connection = sqlite3.connect(
        "jarvis.db"
    )

    cursor = connection.cursor()

    current_time = datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO notes
        (note, created_at)
        VALUES (?, ?)
        """,
        (note, current_time)
    )

    connection.commit()
    connection.close()

    speak(
        "Your note has been saved."
    )


# =========================================================
# SHOW NOTES
# =========================================================

def show_notes():

    connection = sqlite3.connect(
        "jarvis.db"
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, note, created_at
        FROM notes
        ORDER BY id DESC
        """
    )

    notes = cursor.fetchall()

    connection.close()

    if not notes:

        speak(
            "You don't have any saved notes."
        )

        return

    add_message(
        "System",
        "========== YOUR NOTES =========="
    )

    for note in notes:

        add_message(
            f"Note {note[0]}",
            f"{note[1]} ({note[2]})"
        )

    speak(
        f"You have {len(notes)} saved notes."
    )


# =========================================================
# SET REMINDER
# =========================================================

def set_reminder():

    speak(
        "What should I remind you about?"
    )

    reminder = listen(timeout=10)

    if not reminder:

        speak(
            "I couldn't hear the reminder."
        )

        return

    speak(
        "In how many minutes should I remind you?"
    )

    minutes_text = listen(timeout=10)

    try:

        minutes = int(minutes_text)

    except:

        speak(
            "Please give me a number of minutes."
        )

        return

    reminder_time = (
        datetime.datetime.now()
        + datetime.timedelta(
            minutes=minutes
        )
    )

    reminder_time_string = reminder_time.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    connection = sqlite3.connect(
        "jarvis.db"
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO reminders
        (reminder, reminder_time)
        VALUES (?, ?)
        """,
        (
            reminder,
            reminder_time_string
        )
    )

    connection.commit()
    connection.close()

    speak(
        f"I will remind you in {minutes} minutes."
    )


# =========================================================
# CHECK REMINDERS
# =========================================================

def check_reminders():

    connection = sqlite3.connect(
        "jarvis.db"
    )

    cursor = connection.cursor()

    current_time = datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        SELECT id, reminder
        FROM reminders
        WHERE reminder_time <= ?
        AND completed = 0
        """,
        (current_time,)
    )

    reminders = cursor.fetchall()

    for reminder in reminders:

        speak(
            f"Reminder: {reminder[1]}"
        )

        cursor.execute(
            """
            UPDATE reminders
            SET completed = 1
            WHERE id = ?
            """,
            (reminder[0],)
        )

    connection.commit()
    connection.close()



# before proces  command

def ask_ai(question):

    global conversation_history

    try:

        # Add user's question
        conversation_history.append(
            {
                "role": "user",
                "content": question
            }
        )

        # Send conversation to Ollama
        response = ollama.chat(
            model="gemma3",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Jarvis, a helpful personal "
                        "voice assistant. Give concise and "
                        "clear answers because your answers "
                        "will be spoken aloud."
                    )
                }
            ] + conversation_history
        )

        answer = response["message"]["content"]

        # Save Jarvis's response
        conversation_history.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        return answer

    except Exception as e:

        print("AI Error:", e)

        return (
            "Sorry, I could not connect "
            "to my local AI."
        )


#     one more function

def detect_intent(command):

    try:

        prompt = f"""
You are the command classifier for a voice assistant.

Classify the user's command into exactly ONE of these categories:

OPEN_WEBSITE
GOOGLE_SEARCH
YOUTUBE_SEARCH
TIME
DATE
WEATHER
WIKIPEDIA
TAKE_NOTE
SHOW_NOTES
SET_REMINDER
OPEN_APP
AI_QUESTION
SLEEP
EXIT
UNKNOWN

User command:
{command}

Return ONLY the category name.
Do not explain anything.
"""

        response = ollama.chat(
            model="gemma3",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        intent = response["message"]["content"].strip()

        print("Detected Intent:", intent)

        return intent

    except Exception as e:

        print("Intent Error:", e)

        return "UNKNOWN"







# =========================================================
# PROCESS COMMAND
# =========================================================

def process_command(command):

    global jarvis_active

    # Exit
    if (
        "exit jarvis" in command
        or "quit jarvis" in command
        or "shutdown jarvis" in command
    ):

        speak(
            "Goodbye. Shutting down."
        )

        jarvis_active = False

        root.after(
            1000,
            root.destroy
        )

        return


    # Sleep
    if (
        "go to sleep" in command
        or "sleep" in command
        or "deactivate" in command
    ):

        speak(
            "Going to sleep. "
            "Say hey Jarvis when you need me."
        )

        jarvis_active = False

        update_status("Sleeping")

        return


    # Time
    if "time" in command:

        tell_time()

        return


    # Date
    if "date" in command:

        tell_date()

        return


    # Google
    if "search google" in command:

        google_search(command)

        return


    # YouTube
    if "search youtube" in command:

        youtube_search(command)

        return


    # Wikipedia
    if "wikipedia" in command:

        wikipedia_search(command)

        return


    # Weather
    if "weather" in command:

        weather()

        return


    # Note
    if (
        "take a note" in command
        or "save a note" in command
        or "write a note" in command
    ):

        save_note()

        return


    # Show notes
    if (
        "show my notes" in command
        or "read my notes" in command
        or "my notes" in command
    ):

        show_notes()

        return


    # Reminder
    if (
        "set a reminder" in command
        or "remind me" in command
    ):

        set_reminder()

        return


    # Windows applications
    if open_application(command):

        return


    # Websites
    if open_website(command):

        return


    # General search
    if command.startswith("search for"):

        query = command.replace(
            "search for",
            ""
        ).strip()

        speak(
            f"Searching for {query}"
        )

        url = (
            "https://www.google.com/search?q="
            + urllib.parse.quote(query)
        )

        webbrowser.open(url)

        return

    answer = ask_ai(command)

    speak(answer)


# =========================================================
# VOICE ASSISTANT LOOP
# =========================================================

def assistant_loop():

    global jarvis_active
    global running

    update_status(
        "Sleeping - Say Hey Jarvis"
    )

    while running:

        # =================================================
        # WAIT FOR HEY JARVIS
        # =================================================

        if not jarvis_active:

            command = listen(
                timeout=5
            )

            if not command:

                continue

            if (
                "hey jarvis" in command
                or "jarvis" in command
            ):

                jarvis_active = True

                update_status(
                    "Active"
                )

                speak(
                    "Yes, I'm listening."
                )

        # =================================================
        # ACTIVE MODE
        # =================================================

        else:

            start_time = time.time()

            command = listen(
                timeout=5
            )

            # Check reminders
            check_reminders()

            # Automatic sleep
            if (
                time.time() - start_time
                > INACTIVITY_TIME
            ):

                speak(
                    "No activity detected. "
                    "Going to sleep."
                )

                jarvis_active = False

                update_status(
                    "Sleeping - Say Hey Jarvis"
                )

                continue

            if command:

                process_command(
                    command
                )


# =========================================================
# BUTTON - ACTIVATE JARVIS
# =========================================================

def activate_button():

    global jarvis_active

    if not jarvis_active:

        jarvis_active = True

        update_status(
            "Active"
        )

        speak(
            "Yes, I'm listening."
        )

    else:

        speak(
            "I'm already listening."
        )


# =========================================================
# BUTTON - EXIT
# =========================================================

def exit_jarvis():

    global running

    running = False

    speak(
        "Goodbye."
    )

    root.after(
        500,
        root.destroy
    )


# =========================================================
# GUI
# =========================================================

root = tk.Tk()

root.title(
    "Jarvis AI Assistant"
)

root.geometry(
    "750x650"
)

root.resizable(
    False,
    False
)


# =========================================================
# TITLE
# =========================================================

title = tk.Label(
    root,
    text="JARVIS AI",
    font=("Arial", 28, "bold")
)

title.pack(
    pady=15
)


subtitle = tk.Label(
    root,
    text="Personal Voice Assistant",
    font=("Arial", 12)
)

subtitle.pack()


# =========================================================
# CHAT
# =========================================================

chat_area = scrolledtext.ScrolledText(
    root,
    width=80,
    height=24,
    font=("Arial", 11),
    wrap=tk.WORD
)

chat_area.pack(
    padx=20,
    pady=20
)

chat_area.config(
    state=tk.DISABLED
)


# =========================================================
# STATUS
# =========================================================

status_label = tk.Label(
    root,
    text="Status: Starting...",
    font=("Arial", 12, "bold")
)

status_label.pack(
    pady=5
)


# =========================================================
# BUTTONS
# =========================================================

activate_button_widget = tk.Button(
    root,
    text="🎤  ACTIVATE JARVIS",
    font=("Arial", 14, "bold"),
    width=25,
    height=2,
    command=activate_button
)

activate_button_widget.pack(
    pady=10
)


exit_button = tk.Button(
    root,
    text="EXIT JARVIS",
    font=("Arial", 11),
    width=15,
    command=exit_jarvis
)

exit_button.pack(
    pady=5
)


# =========================================================
# STARTUP
# =========================================================

create_database()

add_message(
    "Jarvis",
    "Hello! Say 'Hey Jarvis' to activate me."
)

add_message(
    "System",
    "Jarvis is ready."
)


# =========================================================
# START ASSISTANT THREAD
# =========================================================

assistant_thread = threading.Thread(
    target=assistant_loop,
    daemon=True
)

assistant_thread.start()


# =========================================================
# START GUI
# =========================================================

root.mainloop()

running = False