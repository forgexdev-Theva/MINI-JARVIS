import pvporcupine
import sounddevice as sd
import struct
import speech_recognition as sr
import pyautogui
import os
import datetime
import sys
import json
import threading
import cv2
import face_recognition
from flask import Flask, request
from openai import OpenAI
from PyQt5.QtWidgets import QApplication
from ui import JarvisUI
from elevenlabs import play, generate, set_api_key

# ====== KEYS ======
PORCUPINE_ACCESS_KEY = "YOUR_PORCUPINE_KEY"
OPENAI_API_KEY = "YOUR_OPENAI_KEY"
ELEVEN_API_KEY = "YOUR_ELEVENLABS_KEY"

# ====== INIT ======
set_api_key(ELEVEN_API_KEY)

porcupine = pvporcupine.create(
    access_key=PORCUPINE_ACCESS_KEY,
    keywords=["jarvis"]
)

client = OpenAI(api_key=OPENAI_API_KEY)

# ====== UI ======
app = QApplication(sys.argv)
ui = JarvisUI()
ui.show()

# ====== MEMORY ======
MEMORY_FILE = "memory.json"

def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

memory = load_memory()
chat_history = []

# ====== SPEAK (HUMAN VOICE) ======
def speak(text):
    print("Jarvis:", text)
    ui.update_output(text)
    audio = generate(
        text=text,
        voice="Rachel",
        model="eleven_monolingual_v1"
    )
    play(audio)

# ====== LISTEN ======
def listen_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        ui.update_status("Listening...")
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    try:
        command = r.recognize_google(audio)
        print("You:", command)
        return command.lower()
    except:
        speak("Say again please")
        return ""

# ====== AI ======
def ask_ai(prompt):
    global chat_history

    chat_history.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": "You are Jarvis."}] + chat_history
    )

    reply = response.choices[0].message.content
    chat_history.append({"role": "assistant", "content": reply})

    return reply

# ====== MEMORY ======
def memory_control(command):
    global memory

    if "remember that" in command:
        memory["note"] = command.replace("remember that", "")
        save_memory(memory)
        speak("Saved")
    elif "my name is" in command:
        memory["name"] = command.replace("my name is", "")
        save_memory(memory)
        speak(f"Hello {memory['name']}")
    elif "what is my name" in command:
        speak(memory.get("name", "I don't know your name"))
    else:
        return False

    return True

# ====== SYSTEM ======
def system_control(command):
    if "open chrome" in command:
        os.system("start chrome")
    elif "shutdown" in command:
        os.system("shutdown /s /t 1")
    elif "restart" in command:
        os.system("shutdown /r /t 1")
    elif "volume up" in command:
        pyautogui.press("volumeup")
    elif "volume down" in command:
        pyautogui.press("volumedown")
    elif "time" in command:
        speak(datetime.datetime.now().strftime("%H:%M"))
    else:
        return False

    return True

# ====== FACE LOCK ======
def recognize_user():
    known = face_recognition.load_image_file("faces/user.jpg")
    known_encoding = face_recognition.face_encodings(known)[0]

    cam = cv2.VideoCapture(0)

    while True:
        ret, frame = cam.read()
        rgb = frame[:, :, ::-1]

        faces = face_recognition.face_encodings(rgb)

        for face in faces:
            match = face_recognition.compare_faces([known_encoding], face)
            if True in match:
                cam.release()
                cv2.destroyAllWindows()
                return True

        cv2.imshow("Scanning...", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()
    return False

# ====== MOBILE SERVER ======
server = Flask(__name__)

@server.route("/command")
def command():
    cmd = request.args.get("cmd")

    if cmd:
        if not system_control(cmd):
            if not memory_control(cmd):
                speak(ask_ai(cmd))
        return "OK"

    return "No command"

def run_server():
    server.run(host="0.0.0.0", port=5000)

# ====== WAKE WORD ======
def callback(indata, frames, time, status):
    pcm = struct.unpack_from("h" * porcupine.frame_length, indata)

    if porcupine.process(pcm) >= 0:
        speak("Yes boss")

        cmd = listen_command()

        if cmd:
            if not system_control(cmd):
                if not memory_control(cmd):
                    speak(ask_ai(cmd))

# ====== MAIN ======
def start():
    ui.update_status("Scanning face...")

    if not recognize_user():
        speak("Access denied")
        return

    speak("Welcome back boss")

    threading.Thread(target=run_server).start()

    with sd.RawInputStream(
        samplerate=porcupine.sample_rate,
        blocksize=porcupine.frame_length,
        dtype='int16',
        channels=1,
        callback=callback
    ):
        while True:
            app.processEvents()

if __name__ == "__main__":
    start()