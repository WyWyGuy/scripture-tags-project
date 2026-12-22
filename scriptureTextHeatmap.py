import sys
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import tkinter as tk
from tkinter import filedialog
from datetime import datetime

EXCLUDE_IF_LESS_THAN = 100

# --- Load text files ---
root = tk.Tk()
root.withdraw()
file_paths = filedialog.askopenfilenames(
    title="Select one or more reformatted text files",
    filetypes=[("Text files", "*.txt")]
)

if not file_paths:
    print("No files selected.")
    sys.exit()

print("Selected files:")
for fp in file_paths:
    print(" -", fp)

# --- Read and combine all lines ---
all_lines = []
for file_path in file_paths:
    with open(file_path, "r", encoding="utf-8") as f:
        all_lines.extend(f.readlines())


# --- Clean and parse verses ---
cleaned_verses = []

for line in all_lines:
    stripped = line.strip()
    if stripped:
        cleaned_verses.append(stripped)

# --- Convert verses into word groups ---
df = pd.DataFrame({"verse": cleaned_verses})

def tokenize(text):
    # Remove punctuation, lowercase, split into words
    text = re.sub(r"[^a-zA-Z0-9']", " ", text)
    words = [w.lower() for w in text.split() if w.strip()]
    return list(dict.fromkeys(words))

df["word_groups"] = df["verse"].apply(tokenize)

# --- Count word frequencies ---
word_counts = {}
for words in df["word_groups"]:
    for w in words:
        word_counts[w] = word_counts.get(w, 0) + 1

# Filter out rare words
unique_words = sorted([w for w, c in word_counts.items() if c >= EXCLUDE_IF_LESS_THAN])
word_index = {w: i for i, w in enumerate(unique_words)}
n = len(unique_words)

date_str = datetime.now().strftime("%Y-%m-%d")
works = []
for fp in file_paths:
    lower = fp.lower()
    if "old_testament" in lower or "ot" in lower:
        works.append("OT")
    if "new_testament" in lower or "nt" in lower:
        works.append("NT")
    if "book_of_mormon" in lower or "bom" in lower:
        works.append("BOM")
    if "doctrine_and_covenants" in lower or "dnc" in lower or "d&c" in lower:
        works.append("DNC")
    if "pearl_of_great_price" in lower or "pogp" in lower or "pgp" in lower:
        works.append("POGP")
ORDER = ["OT", "NT", "BOM", "DNC", "POGP"]
works_str = "-".join([w for w in ORDER if w in works]) or "UNKNOWN"


# --- Ask user which heatmap to generate ---
print("What association would you like to see?")
print("1. Count")
print("2. Percentage")
print("3. Lift")
choice = ""
while choice not in ["1", "2", "3"]:
    choice = input("Enter a number: ").strip()

# --- Build co-occurrence matrix ---
co_matrix = np.zeros((n, n), dtype=int)

for words in df["word_groups"]:
    # Count individual occurrences
    for w in words:
        if w not in word_index:
            continue
        idx = word_index[w]
        co_matrix[idx, idx] += 1

    # Count pairwise co-occurrences
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            w1, w2 = words[i], words[j]
            if w1 not in word_index or w2 not in word_index:
                continue
            idx1 = word_index[w1]
            idx2 = word_index[w2]
            co_matrix[idx1, idx2] += 1
            co_matrix[idx2, idx1] += 1

# --- Generate heatmap ---
if choice == "1":
    heatmap_df = pd.DataFrame(co_matrix, index=unique_words, columns=unique_words)
    title = "Word Association by Count"
    filename = f"scripture_counts_heatmap_{date_str}_{works_str}.svg"
    cmap = "YlGnBu"

elif choice == "2":
    percentage_matrix = np.zeros((n, n), dtype=float)
    for i in range(n):
        row_total = co_matrix[i, i]
        if row_total > 0:
            percentage_matrix[i] = co_matrix[i] / row_total

    heatmap_df = pd.DataFrame(percentage_matrix, index=unique_words, columns=unique_words)
    title = "Word Association by Percentage"
    filename = f"scripture_percentages_heatmap_{date_str}_{works_str}.svg"
    cmap = "YlGnBu"

elif choice == "3":
    total_verses = len(df)
    word_frequencies = np.diag(co_matrix)
    probabilities = word_frequencies / total_verses
    lift_matrix = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            expected = probabilities[i] * probabilities[j]
            observed = co_matrix[i, j] / total_verses
            if expected > 0:
                lift_matrix[i, j] = observed / expected
    
    np.fill_diagonal(lift_matrix, np.nan)
    log_lift_matrix = np.full((n, n), np.nan, dtype=float)
    positive = lift_matrix > 0
    log_lift_matrix[positive] = np.log2(lift_matrix[positive])
    heatmap_df = pd.DataFrame(log_lift_matrix, index=unique_words, columns=unique_words)

    title = "Word Association by Log2 Lift"
    filename = f"scripture_lift_heatmap_{date_str}_{works_str}.svg"
    cmap = "RdYlGn"
    

scale = 0.25
fig_width = max(8, int(n * scale))
fig_height = max(6, int(n * scale))

plt.figure(figsize=(fig_width, fig_height))
if choice == "3":
    sns.heatmap(heatmap_df, cmap=cmap, center=0, linewidths=0.5, annot=False)
else:
    sns.heatmap( heatmap_df, cmap=cmap, linewidths=0.5, annot=False)
plt.title(title)
plt.xlabel("Word")
plt.ylabel("Word")
plt.xticks(rotation=90)
plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig(filename, dpi=600)

print(f"Saved heatmap as {filename}")
