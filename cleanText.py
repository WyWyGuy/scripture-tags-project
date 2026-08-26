import sys
import re
import tkinter as tk
from tkinter import filedialog

# --- Ask user for a text file ---
root = tk.Tk()
root.withdraw()
file_path = filedialog.askopenfilename(
    title="Select your text file",
    filetypes=[("Text files", "*.txt")]
)

if not file_path:
    print("No file selected.")
    sys.exit()

print(f"Selected file: {file_path}")

# --- Read file ---
with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# --- Step 1: Combine lines separated by blank lines ---
verses = []
current_block = []

for line in lines:
    stripped = line.strip()

    if stripped == "":
        # End of a verse block
        if current_block:
            verses.append(" ".join(current_block))
            current_block = []
    else:
        current_block.append(stripped)

# Add last block if file doesn't end with blank line
if current_block:
    verses.append(" ".join(current_block))

# --- Step 2: Remove verses containing the word "Chapter" (case-sensitive) ---
verses = [v for v in verses if "Chapter" not in v]

# --- Step 3: Remove verse references (#:# at start of verse) ---
verse_ref_pattern = re.compile(r"^\s*\d+:\d+\s*")

cleaned_output = []
for v in verses:
    cleaned = verse_ref_pattern.sub("", v).strip()
    cleaned_output.append(cleaned)

# --- Step 4: Split verses that contain internal #:# patterns ---
split_output = []
pattern = re.compile(r"\d+:\d+")

for verse in cleaned_output:
    # Find all verse reference markers
    parts = pattern.split(verse)
    refs = pattern.findall(verse)

    if not refs:
        # No internal references → keep verse as-is
        split_output.append(verse)
        continue

    # Rebuild each split verse with its reference removed
    for part in parts:
        cleaned_part = part.strip()
        if cleaned_part:
            split_output.append(cleaned_part)


# --- Save reformatted text next to original file ---
output_path = file_path.rsplit(".", 1)[0] + "_reformatted.txt"

with open(output_path, "w", encoding="utf-8") as f:
    for v in split_output:
        f.write(v + "\n\n")  # blank line between verses

print(f"Reformatted file saved as:\n{output_path}")
