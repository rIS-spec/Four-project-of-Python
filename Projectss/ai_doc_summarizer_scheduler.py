import tkinter as tk
from tkinter import filedialog, messagebox
from transformers import pipeline
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
import threading
import pytesseract
from PIL import Image


pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


summarizer = pipeline("summarization", model="t5-small")

# --- Scheduler setup ---
# scheduler = BackgroundScheduler()
# scheduler.start()

def summarize_text():
    text = input_text.get("1.0", tk.END).strip()
    if not text:
        messagebox.showerror("Error", "Please enter or load some text first!")
        return
    try:
        result = summarizer(text, max_length=100, min_length=25, do_sample=False)
        summary = result[0]['summary_text']
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, summary)
    except Exception as e:
        messagebox.showerror("Error", str(e))

def load_file():
    file_path = filedialog.askopenfilename(
        title="Select File", filetypes=[("Text or Image", "*.txt *.jpg *.png"), ("All Files", "*.*")]
    )
    if not file_path:
        return

    try:
        if file_path.lower().endswith((".jpg", ".jpeg", ".png")):
            img = Image.open(file_path)
            extracted_text = pytesseract.image_to_string(img)
            input_text.delete("1.0", tk.END)
            input_text.insert(tk.END, extracted_text)
        elif file_path.lower().endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            input_text.delete("1.0", tk.END)
            input_text.insert(tk.END, content)
        else:
            messagebox.showwarning("Unsupported", "Only .txt, .jpg, or .png files are supported!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read file:\n{e}")

def schedule_task():
    text = reminder_text.get().strip()
    minutes = time_entry.get().strip()
    if not text or not minutes.isdigit():
        messagebox.showerror("Error", "Enter valid task and minutes!")
        return

    run_time = datetime.now() + timedelta(minutes=int(minutes))

    def reminder():
        messagebox.showinfo("Reminder", f"⏰ Reminder: {text}")

    scheduler.add_job(reminder, 'date', run_date=run_time)
    messagebox.showinfo("Scheduled", f"Reminder set for {minutes} minute(s) later!")

def run_tk():
    root.mainloop()

# --- GUI Setup ---
root = tk.Tk()
root.title("AI Document Summarizer & Scheduler")
root.geometry("650x600")
root.config(bg="#202020")

tk.Label(root, text="AI Document Summarizer", font=("Arial", 16, "bold"), fg="white", bg="#202020").pack(pady=10)

frame = tk.Frame(root, bg="#303030")
frame.pack(padx=10, pady=5, fill="both", expand=True)

input_label = tk.Label(frame, text="Enter or Load Text / Image:", bg="#303030", fg="white")
input_label.pack()
input_text = tk.Text(frame, height=10, wrap=tk.WORD, bg="#181818", fg="white")
input_text.pack(fill="both", padx=5, pady=5)

btn_frame = tk.Frame(frame, bg="#303030")
btn_frame.pack()
tk.Button(btn_frame, text="Load File", command=load_file, bg="#444", fg="white").pack(side="left", padx=10)
tk.Button(btn_frame, text="Summarize", command=summarize_text, bg="#007ACC", fg="white").pack(side="left", padx=10)

tk.Label(frame, text="Summary Output:", bg="#303030", fg="white").pack(pady=(10, 0))
output_text = tk.Text(frame, height=8, wrap=tk.WORD, bg="#181818", fg="white")
output_text.pack(fill="both", padx=5, pady=5)

# --- Scheduler Section ---
tk.Label(root, text="Set Reminder", font=("Arial", 14, "bold"), fg="white", bg="#202020").pack(pady=5)

sched_frame = tk.Frame(root, bg="#303030")
sched_frame.pack(pady=5)
tk.Label(sched_frame, text="Task:", bg="#303030", fg="white").grid(row=0, column=0, padx=5)
reminder_text = tk.Entry(sched_frame, width=25)
reminder_text.grid(row=0, column=1, padx=5)

tk.Label(sched_frame, text="After (min):", bg="#303030", fg="white").grid(row=0, column=2, padx=5)
time_entry = tk.Entry(sched_frame, width=5)
time_entry.grid(row=0, column=3, padx=5)

tk.Button(sched_frame, text="Set Reminder", command=schedule_task, bg="#007ACC", fg="white").grid(row=0, column=4, padx=5)

tk.Label(root, text="© College Project 2025 - AI Summarizer & Scheduler", bg="#202020", fg="gray").pack(side="bottom", pady=10)

threading.Thread(target=run_tk, daemon=True).start()
root.mainloop()
