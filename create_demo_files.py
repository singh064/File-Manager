"""
Create Demo Files — Test Data Generator
========================================
Generates 10 dummy files with realistic names inside a 'Demo_Files' folder
so you can quickly test the AI File Manager's upload, categorisation,
and search features.
"""

import os

# Folder where all demo files will be created.
DEMO_DIR = os.path.join(os.getcwd(), "Demo_Files")

# 10 realistic filenames spanning different categories.
FILE_NAMES = [
    "Q3_Financial_Report.pdf",
    "family_vacation_hawaii.jpg",
    "python_script.py",
    "meeting_recording.mp3",
    "funny_cat.mp4",
    "invoice_pending.docx",
    "database_backup.sql",
    "logo_design_v2.png",
    "presentation_slides.pptx",
    "song_draft_mix.wav",
]


def main():
    # Create the Demo_Files directory if it doesn't exist.
    os.makedirs(DEMO_DIR, exist_ok=True)

    for name in FILE_NAMES:
        filepath = os.path.join(DEMO_DIR, name)
        # Write a small identifier string so each file has unique content
        # (important — the AI File Manager uses MD5 hashes for duplicate
        # detection, so truly empty files would all hash the same).
        with open(filepath, "w") as f:
            f.write(f"Demo content for: {name}\n")
        print(f"  [OK] Created: {filepath}")

    print(f"\nDone! {len(FILE_NAMES)} demo files created in '{DEMO_DIR}'.")


if __name__ == "__main__":
    main()
