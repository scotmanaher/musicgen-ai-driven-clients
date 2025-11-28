"""
MusicGen AI-Driven Clients
Local AudioCraft/MusicGen GUI for generating AI music from text prompts.

Created by: Scot Manaher (Owner, AI Driven Clients)
Website: https://aidrivenclients.com
GitHub: https://github.com/scotmanaher
Upwork: https://www.upwork.com/freelancers/aidrivenclients

This tool wraps Meta's AudioCraft/MusicGen models for local use.
Please review the AudioCraft/MusicGen license before commercial use.
"""

import os
import sys
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import torch
import soundfile as sf

# --- Make sure we can import the local audiocraft clone ---
# This file:   C:\ai\audiocraft\musicgen-ai-driven-clients\musicgen_gui.py
# Repo root:   C:\ai\audiocraft
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIOCRAFT_ROOT = os.path.dirname(BASE_DIR)  # one level up

if AUDIOCRAFT_ROOT not in sys.path:
    sys.path.insert(0, AUDIOCRAFT_ROOT)

from audiocraft.models import MusicGen

# Default output folder inside this project
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "musicgen_outputs")
os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)

# ---------- Global model + settings ----------

MODEL_NAME = "facebook/musicgen-small"
MODEL = None
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

STYLE_PRESETS = {
    "None (just my prompt)": "",
    "Corporate / clean / minimal": "corporate, clean, minimal",
    "Cinematic / strings / big impacts": "cinematic, strings, big impacts",
    "Chill / lofi": "lofi, soft drums, vinyl texture",
}

QUICK_FILENAMES = [
    "None (auto timestamp)",
    "Intro",
    "Outro",
    "Loop",
    "Stinger",
    "Background",
]

# Core colors
BG = "#050B18"       # main deep navy
FG = "#FFFFFF"       # white text
BTN_BG = "#182135"   # button background
PROMPT_LOG_BG = "#0B1B33"  # slightly lighter navy for Prompt + Log
SHADOW_BG = "#020713"      # darker "shadow" border


# ---------- Simple tooltip helper ----------

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        if self.tipwindow or not self.text:
            return
        # For ttk widgets, bbox("insert") may fail, so fall back to (0,0)
        try:
            x, y, cx, cy = self.widget.bbox("insert")
        except Exception:
            x, y, cx, cy = 0, 0, 0, 0
        x = x + self.widget.winfo_rootx() + 20
        y = y + self.widget.winfo_rooty() + 20
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            tw,
            text=self.text,
            justify="left",
            background="#333333",
            foreground="#ffffff",
            relief="solid",
            borderwidth=1,
            padx=4,
            pady=2,
            font=("Segoe UI", 8),
        )
        label.pack(ipadx=1)

    def hide_tip(self, event=None):
        tw = self.tipwindow
        if tw:
            tw.destroy()
        self.tipwindow = None


# ---------- Logging + model loading ----------

def log(msg: str) -> None:
    """Append a line to the log box."""
    log_box.config(state="normal")
    # use the "pad" tag so left margin stays
    log_box.insert("end", msg + "\n", "pad")
    log_box.see("end")
    log_box.config(state="disabled")


def ensure_model_loaded() -> None:
    """Lazy-load MusicGen once and keep it in memory."""
    global MODEL
    if MODEL is None:
        log(f"Loading {MODEL_NAME} on device: {DEVICE} ...")
        MODEL = MusicGen.get_pretrained(MODEL_NAME, device=DEVICE)
        log("Model loaded.")


def browse_output_dir() -> None:
    directory = filedialog.askdirectory(
        title="Choose output folder", initialdir=DEFAULT_OUTPUT_DIR
    )
    if directory:
        output_path_var.set(directory)


def do_generate() -> None:
    """Run generation in a background thread."""
    generate_btn.config(state="disabled")
    threading.Thread(target=generate_music, daemon=True).start()


def resolve_output_path():
    """
    Use the Output box + Quick filename to build a final .wav path.

    - If box ends with .wav -> treat as full filename (Quick filename ignored).
    - Else -> treat as folder, use quick filename + timestamp.
    """
    raw_path = output_path_var.get().strip()

    if raw_path.lower().endswith(".wav"):
        base_dir = os.path.dirname(raw_path) or os.getcwd()
        base_name = os.path.basename(raw_path)
    else:
        base_dir = raw_path or DEFAULT_OUTPUT_DIR
        base_name = ""

    os.makedirs(base_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if base_name:
        final_name = base_name
    else:
        quick = quick_name_var.get() or "None (auto timestamp)"
        if quick == "None (auto timestamp)":
            base = f"musicgen_{timestamp}"
        else:
            base = f"{quick.lower()}_{timestamp}"
        final_name = base + ".wav"

    return os.path.join(base_dir, final_name), base_dir


def generate_music() -> None:
    try:
        prompt = prompt_text.get("1.0", "end").strip()
        if not prompt:
            messagebox.showwarning("Missing prompt", "Please enter a text prompt.")
            return

        style_key = style_var.get()
        style_suffix = STYLE_PRESETS.get(style_key, "")
        full_prompt = f"{prompt}, {style_suffix}" if style_suffix else prompt

        # Parse numeric fields with fallbacks
        try:
            duration = float(duration_var.get())
        except ValueError:
            duration = 10.0

        try:
            temperature = float(temp_var.get())
        except ValueError:
            temperature = 1.0

        try:
            top_k = int(topk_var.get())
        except ValueError:
            top_k = 250

        try:
            top_p = float(topp_var.get())
        except ValueError:
            top_p = 0.0

        out_path, out_dir = resolve_output_path()

        log("--------------------------------------------------")
        log(f"Using device: {DEVICE}")
        log(f"Prompt: {full_prompt}")
        log(
            f"Duration: {duration} sec | temp: {temperature} | "
            f"top_k (Variety): {top_k} | top_p (Randomness): {top_p}"
        )
        log(f"Output file: {out_path}")

        ensure_model_loaded()

        # Set generation parameters
        gen_params = {
            "duration": duration,
            "temperature": temperature,
            "top_k": top_k,
        }
        # Only pass top_p if > 0 to avoid surprising behaviour
        if top_p > 0:
            gen_params["top_p"] = top_p

        MODEL.set_generation_params(**gen_params)

        log("Generating audio... (this may take a bit)")
        wav = MODEL.generate([full_prompt], progress=False)

        # wav -> numpy in shape (frames, channels)
        data = wav[0].cpu().numpy()

        if data.ndim == 1:
            audio = data
        elif data.ndim == 2:
            # Expect (channels, samples). Transpose if that seems true.
            if data.shape[0] <= 4 and data.shape[1] > data.shape[0]:
                audio = data.T
            else:
                audio = data
        elif data.ndim == 3:
            # Fallback: flatten channels dimension
            c = data.shape[0]
            audio = data.reshape(c, -1).T
        else:
            raise RuntimeError(f"Unexpected audio shape: {data.shape}")

        audio = audio.astype("float32")

        # Write as standard 16-bit WAV to avoid "format not recognised"
        sf.write(out_path, audio, 32000, format="WAV", subtype="PCM_16")

        log(f"✅ Done. Saved audio to: {out_path}")
        messagebox.showinfo("MusicGen", f"Saved audio to:\n{out_path}")

        if open_folder_var.get():
            try:
                os.startfile(out_dir)
            except Exception as e:
                log(f"⚠ Could not open folder: {e}")

    except Exception as e:
        log(f"❌ Error: {e}")
        messagebox.showerror("Error", str(e))
    finally:
        generate_btn.config(state="normal")


# ---------- Build the Tkinter UI ----------

root = tk.Tk()
root.title("MusicGen – Simple UI")
root.geometry("860x520")
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

# Global defaults
style.configure(".", background=BG, foreground=FG)

# Specific widgets
style.configure("TFrame", background=BG)
style.configure("TLabel", background=BG, foreground=FG)
style.configure(
    "TButton",
    background=BTN_BG,
    foreground=FG,
    borderwidth=1,
    focusthickness=1,
)
style.map("TButton", background=[("active", "#22304a")])

style.configure("TEntry", fieldbackground=BG, foreground=FG, insertcolor=FG)
style.configure("TCombobox", fieldbackground=BG, foreground=FG)
style.map(
    "TCombobox",
    fieldbackground=[("readonly", BG), ("!readonly", BG)],
    foreground=[("readonly", FG), ("!readonly", FG)],
)

main_frame = ttk.Frame(root, padding=10)
main_frame.pack(fill="both", expand=True)

# ----- Prompt area with "shadow" -----
prompt_shadow = tk.Frame(main_frame, bg=SHADOW_BG)
prompt_shadow.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(0, 10))

prompt_container = tk.Frame(prompt_shadow, bg=BG)
prompt_container.pack(fill="both", expand=True, padx=3, pady=3)

ttk.Label(main_frame, text="Prompt:").grid(row=0, column=0, sticky="w")
prompt_text = tk.Text(
    prompt_container,
    height=4,
    width=90,
    wrap="word",
    bg=PROMPT_LOG_BG,
    fg=FG,
    insertbackground=FG,
    relief="flat",
    bd=0,
)
# margin tag for indentation
prompt_text.tag_configure(
    "pad",
    lmargin1=10,
    lmargin2=10,
    spacing1=6,  # top padding for the first line
)

prompt_text.insert(
    "1.0",
    "inspiring background music for a tech/AI demo video",
    "pad",
)
prompt_text.pack(fill="both", expand=True)
ToolTip(prompt_text, "Describe the music you want.")

# Style preset
ttk.Label(main_frame, text="Style preset:").grid(row=2, column=0, sticky="w")
style_var = tk.StringVar(value="None (just my prompt)")
style_menu = ttk.Combobox(
    main_frame,
    textvariable=style_var,
    values=list(STYLE_PRESETS.keys()),
    state="readonly",
    width=30,
)
style_menu.grid(row=2, column=1, sticky="w", pady=5)
ToolTip(style_menu, "Extra tags added to your prompt.")

# Duration / temperature / Variety / Randomness
ttk.Label(main_frame, text="Duration (sec):").grid(row=3, column=0, sticky="w")
duration_var = tk.StringVar(value="10")
duration_entry = ttk.Entry(main_frame, textvariable=duration_var, width=8)
duration_entry.grid(row=3, column=1, sticky="w")
ToolTip(duration_entry, "Length of the clip in seconds.")

ttk.Label(main_frame, text="Temperature:").grid(row=4, column=0, sticky="w")
temp_var = tk.StringVar(value="1.0")
temp_entry = ttk.Entry(main_frame, textvariable=temp_var, width=8)
temp_entry.grid(row=4, column=1, sticky="w")
ToolTip(temp_entry, "Overall creativity. 0.7–1.2 is typical.")

ttk.Label(main_frame, text="Variety Choices:").grid(row=5, column=0, sticky="w")
topk_var = tk.StringVar(value="250")
topk_entry = ttk.Entry(main_frame, textvariable=topk_var, width=8)
topk_entry.grid(row=5, column=1, sticky="w")
ToolTip(topk_entry, "How many options to sample from.")

ttk.Label(main_frame, text="Randomness:").grid(row=6, column=0, sticky="w")
topp_var = tk.StringVar(value="0.0")
topp_entry = ttk.Entry(main_frame, textvariable=topp_var, width=8)
topp_entry.grid(row=6, column=1, sticky="w")
ToolTip(topp_entry, "Alternative randomness control (0–1).")

# Output path (folder or file)
ttk.Label(main_frame, text="Output (folder or .wav file):").grid(
    row=7, column=0, sticky="w", pady=(10, 0)
)
output_path_var = tk.StringVar(value=DEFAULT_OUTPUT_DIR)
output_path_entry = ttk.Entry(main_frame, textvariable=output_path_var, width=60)
output_path_entry.grid(row=7, column=1, columnspan=2, sticky="w", pady=(10, 0))
ToolTip(output_path_entry, "Folder or full .wav path.")

browse_btn = ttk.Button(main_frame, text="Browse...", command=browse_output_dir)
browse_btn.grid(row=7, column=3, sticky="w", pady=(10, 0))
ToolTip(browse_btn, "Pick an output folder.")

# Quick filename
ttk.Label(main_frame, text="Quick filename:").grid(
    row=8, column=0, sticky="w", pady=(10, 0)
)
quick_name_var = tk.StringVar(value="Background")
quick_name_combo = ttk.Combobox(
    main_frame,
    textvariable=quick_name_var,
    values=QUICK_FILENAMES,
    state="readonly",
    width=20,
)
quick_name_combo.grid(row=8, column=1, sticky="w", pady=(10, 0))
ToolTip(quick_name_combo, "Auto names like Intro/Outro/Loop.")

# Open folder when done  (plain tk.Checkbutton so hover doesn't change color)
open_folder_var = tk.BooleanVar(value=False)
open_folder_check = tk.Checkbutton(
    main_frame,
    text="Open folder when done",
    variable=open_folder_var,
    bg=BG,
    fg=FG,
    activebackground=BG,
    activeforeground=FG,
    selectcolor=BG,
    highlightthickness=0,
    bd=0,
    anchor="w",
    pady=0,
    padx=0,
)
open_folder_check.grid(row=8, column=2, sticky="w", pady=(10, 0))
ToolTip(open_folder_check, "Open output folder after saving.")

# Generate button
generate_btn = ttk.Button(
    main_frame, text="Generate 🎵", command=do_generate, width=14
)
generate_btn.grid(row=8, column=3, sticky="e", pady=(10, 0))
ToolTip(generate_btn, "Generate audio with current settings.")

# ----- Log area with "shadow" -----
ttk.Label(main_frame, text="Log:").grid(
    row=9, column=0, sticky="w", pady=(10, 0)
)

log_shadow = tk.Frame(main_frame, bg=SHADOW_BG)
log_shadow.grid(row=10, column=0, columnspan=4, sticky="nsew")

log_container = tk.Frame(log_shadow, bg=BG)
log_container.pack(fill="both", expand=True, padx=3, pady=3)

log_box = tk.Text(
    log_container,
    height=8,
    width=90,
    state="disabled",
    wrap="word",
    bg=PROMPT_LOG_BG,
    fg=FG,
    insertbackground=FG,
    relief="flat",
    bd=0,
)
# margin tag for indentation
log_box.tag_configure(
    "pad",
    lmargin1=10,
    lmargin2=10,
    spacing1=6,  # top padding for each log entry
)
log_box.pack(fill="both", expand=True)

# Make rows/cols expandable
main_frame.rowconfigure(1, weight=1)
main_frame.rowconfigure(10, weight=1)
for c in range(4):
    main_frame.columnconfigure(c, weight=1 if c in (0, 1, 2) else 0)

log(f"Device detected: {DEVICE}")
log(
    "Tip: set a prompt, style, duration, temp/Variety/Randomness, "
    "then click 'Generate 🎵'."
)
log("Use the output box for a folder or an exact .wav file name.")

root.mainloop()