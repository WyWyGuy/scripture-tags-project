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

# --- Remove numbers at the beginning of each line ---
leading_number_pattern = re.compile(r"^\s*\d+[\.\:\)\-]*\s*")

cleaned_lines = []
for line in lines:
    cleaned = leading_number_pattern.sub("", line).strip()
    if cleaned:
        cleaned_lines.append(cleaned)

# --- Save reformatted text with blank lines between every line ---
output_path = file_path.rsplit(".", 1)[0] + "_reformatted.txt"

with open(output_path, "w", encoding="utf-8") as f:
    for line in cleaned_lines:
        f.write(line + "\n\n")

print(f"Reformatted file saved as:\n{output_path}")
