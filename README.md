# CA Extractor — UPSC Current Affairs Note Maker

Capture current affairs from any PDF, website or scanned newspaper directly into a structured daily notes file. No typing, no copy-paste, just a keyboard shortcut.

## What it does

- **Ctrl+Alt+C** — Select any text → instantly summarized and saved
- **Ctrl+Alt+X** — Draw a box on a scanned newspaper → OCR reads it → saved

All entries go into a structured daily file at `~/Documents/ca_notes/` under sections:
- Polity & Governance
- Economy & Agriculture
- International Relations
- Geography & Environment
- Science & Technology
- Society & Social Issues
- Miscellaneous

## Requirements

- Ubuntu Linux (22.04 or 24.04)
- Internet connection (only during setup)
- ~1GB free disk space (for the AI model)

## Setup (one time)

```bash
# 1. Download both files: ca_extractor.py and setup.sh
# 2. Put them in the same folder
# 3. Run:
bash setup.sh
```

That's it. No manual steps needed.

## Daily use

1. Open any newspaper PDF or PIB in your browser
2. Select important text → press **Ctrl+Alt+C**
3. For scanned newspapers → press **Ctrl+Alt+X** → draw box around article
4. Check your notes anytime:

```bash
cat ~/Documents/ca_notes/$(date +"%B_%d_%Y_notes.txt" | tr '[:upper:]' '[:lower:]')
```

## Troubleshooting

```bash
# If shortcuts stop working
bash setup.sh

# If Ollama is down
sudo systemctl restart ollama

# Test manually
python3 ~/Documents/ca_extractor.py --capture
python3 ~/Documents/ca_extractor.py --ocr

# Check Ollama status
sudo systemctl status ollama
```

## Notes

- Works 100% offline after setup
- Free forever — no API keys, no subscriptions
- CPU only is fine, no GPU needed
- Summaries are in English regardless of source language
