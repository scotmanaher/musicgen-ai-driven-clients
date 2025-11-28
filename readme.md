# MusicGen AI-Driven Clients 🎵

**MusicGen AI-Driven Clients** is a Windows Tkinter desktop app that lets you generate AI music from text prompts using Meta's [AudioCraft / MusicGen](https://github.com/facebookresearch/audiocraft) models.

It’s built for creators, media buyers, and small agencies who want quick, royalty-friendly background tracks, ad beds, intros/outros, and loops **without depending on cloud subscriptions** — and can easily save **hundreds of dollars per year** vs. stock music subscriptions and per-track licenses.

Created by **Scot Manaher** (Owner, **AI Driven Clients**)  
🌐 Website: https://aidrivenclients.com  
💻 GitHub: https://github.com/scotmanaher  
🎯 Upwork: https://www.upwork.com/freelancers/aidrivenclients  

---

## ✨ Features (MVP)

- 🧠 **Local MusicGen model (inference only)**
  - Uses `facebook/musicgen-small` via a local clone of Meta’s `audiocraft`
  - Runs fully on your machine: **CUDA GPU if available, CPU fallback**  
  - No external API keys or per-track fees

- 🖥️ **Simple desktop GUI (Tkinter)**
  - Single-window layout with:
    - **Prompt card** (top) for your text prompt
    - **Controls row** for style, duration, and sampling settings
    - **Log card** (bottom) for generation details and errors
  - Dark-theme styling with subtle “card” and “shadow” effect for Prompt and Log regions

- 📝 **Prompt + style presets**
  - Free-form text prompt input (with indentation and top padding for readability)
  - Optional **Style preset dropdown**, e.g.:
    - `None (just my prompt)`
    - `Corporate / clean / minimal`
    - `Cinematic / strings / big impacts`
    - `Chill / lofi`
  - Style text is appended to your prompt so you stay in control of the main idea

- 🎚️ **Core generation controls**
  - **Duration (seconds)** – length of the clip
  - **Temperature** – overall creativity / “wildness”
  - **Variety Choices (top_k)** – how many options to sample from
  - **Randomness (top_p)** – alternative sampling control (optional)
  - All values parsed with safe fallbacks if the user input is invalid

- 💾 **Smart output handling**
  - **Output box** accepts either:
    - A folder path (e.g. `C:\ai\audiocraft\musicgen-ai-driven-clients\musicgen_outputs`)
    - A full `.wav` file path (e.g. `C:\...\my_intro.wav`)
  - **Quick filename presets**:
    - `None (auto timestamp)` → `musicgen_YYYYMMDD_HHMMSS.wav`
    - `Intro`, `Outro`, `Loop`, `Stinger`, `Background` → e.g. `intro_YYYYMMDD_HHMMSS.wav`
  - Optional **“Open folder when done”** checkbox
  - Writes standard **16-bit PCM WAV (32kHz)** via `soundfile` to avoid player compatibility issues

- 📜 **Activity log**
  - Logs:
    - Device (CPU / CUDA)
    - Prompt + style
    - Duration, temperature, top_k, top_p
    - Final output path
  - Shows exceptions in the log and via a Tkinter error dialog
  - Scrollable, padded text area for easier reading

---

## 🧩 Tech Stack

- **Language:** Python 3.9 (tested)
- **GUI:** Tkinter (`tk` / `ttk`)
- **AI / Audio:**
  - [PyTorch](https://pytorch.org/) `2.1.0`
  - Local clone of [audiocraft](https://github.com/facebookresearch/audiocr)
