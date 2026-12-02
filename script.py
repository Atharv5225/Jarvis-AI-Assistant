import speech_recognition as sr
import webbrowser
import pyttsx3
import datetime
import wikipedia
import urllib.parse
import os
import sqlite3
import time


# =========================================================
# INITIALIZATION
# =========================================================

recognizer = sr.Recognizer()
engine = pyttsx3.init()

engine.setProperty("rate", 170)

# Time before Jarvis automatically goes to sleep
INACTIVITY_TIME = 30


# =========================================================
# DATABASE
# =========================================================

def create_database():

    connection = sqlite3.connect("jarvis.db")

    cursor = connection.cursor()

    # Notes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Reminders table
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
# TEXT TO SPEECH
# =========================================================

def speak(text):

    print("Jarvis:", text)

    engine.say(text)
    engine.runAndWait()


# =========================================================
# LISTEN
# =========================================================

def listen(timeout=5):

    with sr.Microphone() as source:

        print("\nListening...")

        recognizer.adjust_for_ambient_noise(
            source,
            duration=0.5
        )

        try:

            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=7
            )

            command = recognizer.recognize_google(audio)

            print("You:", command)

            return command.lower()

        except sr.WaitTimeoutError:

            print("No speech detected.")

            return ""

        except sr.UnknownValueError:

            print("Could not understand.")

            return ""

        except sr.RequestError:

            speak("Speech recognition service is unavailable.")

            return ""

        except Exception as e:

            print("Error:", e)

            return ""


# =========================================================
# TIME
# =========================================================

def tell_time():

    current_time = datetime.datetime.now().strftime("%I:%M %p")

    speak(f"The time is {current_time}")


# =========================================================
# DATE
# =========================================================

def tell_date():

    today = datetime.datetime.now().strftime(
        "%A, %d %B %Y"
    )

    speak(f"Today is {today}")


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

        speak(f"Searching Google for {query}")

        url = (
            "https://www.google.com/search?q="
            + urllib.parse.quote(query)
        )

        webbrowser.open(url)

    else:

        speak("What should I search for?")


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

        speak(f"Searching YouTube for {query}")

        url = (
            "https://www.youtube.com/results?search_query="
            + urllib.parse.quote(query)
        )

        webbrowser.open(url)

    else:

        speak("What should I search on YouTube?")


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

        speak("What should I search on Wikipedia?")

        return

    try:

        speak(f"Searching Wikipedia for {query}")

        result = wikipedia.summary(
            query,
            sentences=2
        )

        print("\nWikipedia:")
        print(result)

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

            speak(f"Opening {name}")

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

    speak("Opening weather information.")

    webbrowser.open(
        "https://www.google.com/search?q=weather+today"
    )


# =========================================================
# SAVE NOTE
# =========================================================

def save_note():

    speak("What should I write?")

    note = listen(timeout=10)

    if not note:

        speak("I couldn't hear the note.")

        return

    connection = sqlite3.connect("jarvis.db")

    cursor = connection.cursor()

    current_time = datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO notes (note, created_at)
        VALUES (?, ?)
        """,
        (note, current_time)
    )

    connection.commit()

    connection.close()

    speak("Your note has been saved.")


# =========================================================
# SHOW NOTES
# =========================================================

def show_notes():

    connection = sqlite3.connect("jarvis.db")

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

        speak("You don't have any saved notes.")

        return

    print("\n========== YOUR NOTES ==========")

    for note in notes:

        print(
            f"{note[0]}. {note[1]} "
            f"({note[2]})"
        )

    print("================================")

    speak(
        f"You have {len(notes)} saved notes."
    )


# =========================================================
# SET REMINDER
# =========================================================

def set_reminder():

    speak("What should I remind you about?")

    reminder = listen(timeout=10)

    if not reminder:

        speak("I couldn't hear the reminder.")

        return

    speak(
        "In how many minutes should I remind you?"
    )

    minutes_text = listen(timeout=10)

    try:

        minutes = int(minutes_text)

    except (ValueError, TypeError):

        speak(
            "Please provide the number of minutes."
        )

        return

    reminder_time = (
        datetime.datetime.now()
        + datetime.timedelta(minutes=minutes)
    )

    reminder_time_string = reminder_time.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    connection = sqlite3.connect("jarvis.db")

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

    connection = sqlite3.connect("jarvis.db")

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


# =========================================================
# PROCESS COMMAND
# =========================================================

def process_command(command):

    # Exit completely
    if (
        "exit jarvis" in command
        or "quit jarvis" in command
        or "shutdown jarvis" in command
    ):

        speak(
            "Goodbye. Shutting down."
        )

        return "exit"


    # Sleep
    elif (
        "go to sleep" in command
        or "sleep" in command
        or "deactivate" in command
    ):

        speak(
            "Going to sleep. "
            "Say hey Jarvis when you need me."
        )

        return "sleep"


    # Time
    elif "time" in command:

        tell_time()


    # Date
    elif "date" in command:

        tell_date()


    # Google search
    elif "search google" in command:

        google_search(command)


    # YouTube search
    elif "search youtube" in command:

        youtube_search(command)


    # Wikipedia
    elif "wikipedia" in command:

        wikipedia_search(command)


    # Weather
    elif "weather" in command:

        weather()


    # Save note
    elif (
        "take a note" in command
        or "save a note" in command
        or "write a note" in command
    ):

        save_note()


    # Show notes
    elif (
        "show my notes" in command
        or "read my notes" in command
        or "my notes" in command
    ):

        show_notes()


    # Reminder
    elif (
        "set a reminder" in command
        or "remind me" in command
    ):

        set_reminder()


    # Windows application
    elif open_application(command):

        pass


    # Website
    elif open_website(command):

        pass


    # General search
    elif command.startswith("search for"):

        query = command.replace(
            "search for", ""
        ).strip()

        speak(
            f"Searching for {query}"
        )

        url = (
            "https://www.google.com/search?q="
            + urllib.parse.quote(query)
        )

        webbrowser.open(url)


    else:

        speak(
            "I don't understand that command."
        )

    return "continue"


# =========================================================
# MAIN PROGRAM
# =========================================================

if __name__ == "__main__":

    # Create database
    create_database()

    speak(
        "Jarvis is ready. "
        "Say hey Jarvis to activate me."
    )

    while True:

        # =================================================
        # WAITING MODE
        # =================================================

        command = listen()

        if not command:

            continue

        # Check wake word
        if (
            "hey jarvis" in command
            or "jarvis" in command
        ):

            speak(
                "Yes, I'm listening."
            )

            # =============================================
            # ACTIVE MODE
            # =============================================

            last_activity = time.time()

            while True:

                # Check reminders
                check_reminders()

                # Automatic sleep
                if (
                    time.time() - last_activity
                    > INACTIVITY_TIME
                ):

                    speak(
                        "No activity detected. "
                        "Going to sleep."
                    )

                    break

                # Listen
                command = listen(
                    timeout=5
                )

                # Nothing heard
                if not command:

                    continue

                # Update activity time
                last_activity = time.time()

                # Process command
                result = process_command(
                    command
                )

                # Sleep
                if result == "sleep":

                    break

                # Exit
                if result == "exit":

                    exit()