#!/usr/bin/env python3
"""
CA Extractor v4 — UPSC Current Affairs Note Maker
Run once in background. Press Ctrl+Alt+C to capture selected text.
Zero polling. Zero flickering. Completely silent.
"""

import subprocess
import json
import urllib.request
from pathlib import Path
from datetime import datetime
# from pynput import keyboard

NOTES_DIR = Path("/home/simar/Documents/ca_notes")
NOTES_DIR.mkdir(parents=True, exist_ok=True)

OLLAMA_MODEL = "gemma3:1b"
OLLAMA_URL   = "http://localhost:11434/api/generate"

SECTIONS = [
    "POLITY & GOVERNANCE",
    "ECONOMY & AGRICULTURE",
    "INTERNATIONAL RELATIONS",
    "GEOGRAPHY & ENVIRONMENT",
    "SCIENCE & TECHNOLOGY",
    "SOCIETY & SOCIAL ISSUES",
    "MISCELLANEOUS",
]

OLLAMA_PROMPT = """You are a UPSC Current Affairs assistant.
Given a text snippet from a newspaper or PIB article, you must:
1. Write a crisp 1-2 line summary (max 25 words) capturing the key UPSC-relevant fact.
2. Assign it to exactly ONE category from this list:
   - POLITY & GOVERNANCE
   - ECONOMY & AGRICULTURE
   - INTERNATIONAL RELATIONS
   - GEOGRAPHY & ENVIRONMENT
   - SCIENCE & TECHNOLOGY
   - SOCIETY & SOCIAL ISSUES
   - MISCELLANEOUS

Respond ONLY in this exact JSON format with no extra text, no markdown, no explanation:
{"category": "CATEGORY NAME", "summary": "Your 1-2 line summary here."}

Text to process:
"""

def get_selected_text():
    """Get currently selected text using wl-paste primary selection (Wayland)."""
    for cmd in [
        ["wl-paste", "--no-newline", "--primary"],   # Wayland: selected text
        ["xclip", "-selection", "primary", "-o"],    # X11 fallback
    ]:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=2)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    return ""


def get_ocr_text():
    """Take a region screenshot and extract text via Tesseract."""
    screenshot_path = "/tmp/ca_ocr_region.png"
    try:
        result = subprocess.run(
            ["gnome-screenshot", "-a", "-f", screenshot_path],
            timeout=30
        )
        if result.returncode != 0:
            return ""
        ocr = subprocess.run(
            ["tesseract", screenshot_path, "stdout", "-l", "eng"],
            capture_output=True, text=True, timeout=15
        )
        return ocr.stdout.strip()
    except Exception as e:
        print(f"  OCR error: {e}")
        return ""

def call_ollama(text):
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": OLLAMA_PROMPT + text,
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 120}
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw  = data.get("response", "").strip()
            raw  = raw.replace("```json", "").replace("```", "").strip()
            start = raw.find("{")
            end   = raw.rfind("}") + 1
            if start == -1 or end == 0:
                raise ValueError("No JSON")
            parsed   = json.loads(raw[start:end])
            category = parsed.get("category", "MISCELLANEOUS").upper().strip()
            summary  = parsed.get("summary", "").strip()
            if category not in SECTIONS:
                category = "MISCELLANEOUS"
            return category, summary
    except Exception as e:
        return "MISCELLANEOUS", f"[ERROR: {e}] {text[:100]}"

def get_today_file():
    return NOTES_DIR / datetime.now().strftime("%B_%d_%Y_notes.txt").lower()

def load_sections(filepath):
    data = {s: [] for s in SECTIONS}
    if not filepath.exists():
        return data
    current_section = None
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.rstrip("\n").strip()
            if stripped in SECTIONS:
                current_section = stripped
            elif stripped.startswith("•") and current_section:
                data[current_section].append(stripped)
    return data

def write_file(filepath, sections_data):
    date_str = datetime.now().strftime("%B %d, %Y").upper()
    lines = [f"DATE: {date_str}", "━" * 70, ""]
    for section in SECTIONS:
        lines.append(section)
        entries = sections_data.get(section, [])
        if entries:
            for entry in entries:
                lines.append(entry)
        else:
            lines.append("  (no entries yet)")
        lines.append("")
    lines.append("━" * 70)
    lines.append(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def add_entry(filepath, category, summary):
    sections_data = load_sections(filepath)
    timestamp = datetime.now().strftime("%H:%M")
    sections_data[category].append(f"  • [{timestamp}] {summary}")
    write_file(filepath, sections_data)

def on_capture():
    """Called when Ctrl+Alt+C is pressed."""
    text = get_selected_text()
    if not text or len(text) < 20:
        print("  ⚠  No text selected.")
        return

    print(f"  → Captured ({len(text)} chars)... ", end="", flush=True)
    category, summary = call_ollama(text)
    notes_file = get_today_file()
    if not notes_file.exists():
        write_file(notes_file, {s: [] for s in SECTIONS})
    add_entry(notes_file, category, summary)
    print(f"[{category}]")
    print(f"     └─ {summary[:80]}")

# def main():
#     print("=" * 55)
#     print("  CA Extractor — UPSC Current Affairs Note Maker")
#     print("  Shortcut: Ctrl+Alt+C  |  To stop: Ctrl+C here")
#     print("=" * 55)

#     try:
#         urllib.request.urlopen("http://localhost:11434", timeout=2)
#         print(f"  ✓  Ollama running ({OLLAMA_MODEL})")
#     except:
#         print("  ✗  Ollama not running! Run: ollama serve")

#     notes_file = get_today_file()
#     if not notes_file.exists():
#         write_file(notes_file, {s: [] for s in SECTIONS})
#     print(f"  ✓  Notes: {notes_file}")
#     print(f"\n  Select any text and press Ctrl+Alt+C to capture.\n")

#     hotkey = keyboard.GlobalHotKeys({
#         '<ctrl>+<alt>+c': on_capture
#     })
#     hotkey.start()
#     hotkey.join()


def main():
    import sys
    if "--capture" in sys.argv:
        on_capture()
        return
    if "--ocr" in sys.argv:
        text = get_ocr_text()
        if text and len(text) > 20:
            print(f"  → OCR read ({len(text)} chars)... ", end="", flush=True)
            category, summary = call_ollama(text)
            notes_file = get_today_file()
            if not notes_file.exists():
                write_file(notes_file, {s: [] for s in SECTIONS})
            add_entry(notes_file, category, summary)
            print(f"[{category}]")
            print(f"     └─ {summary[:80]}")
        else:
            print("  ⚠  No text detected.")
        return

    print("=" * 55)
    print("  CA Extractor — UPSC Current Affairs Note Maker")
    print("  Shortcut: Ctrl+Alt+C  |  To stop: Ctrl+C here")
    print("=" * 55)
    notes_file = get_today_file()
    if not notes_file.exists():
        write_file(notes_file, {s: [] for s in SECTIONS})
    print(f"  ✓  Notes: {notes_file}")
    print("  Set up Ctrl+Alt+C shortcut in Ubuntu Settings.")

if __name__ == "__main__":
    main()