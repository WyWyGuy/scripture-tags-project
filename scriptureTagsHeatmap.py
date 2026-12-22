import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import tkinter as tk
from tkinter import filedialog
from datetime import datetime

# Key variables
EXCLUDE_IF_LESS_THAN = 4

# Get file from user
root = tk.Tk()
root.withdraw()
file_path = filedialog.askopenfilename(
    title="Select your CSV file",
    filetypes=[("CSV files", "*.csv")]
)
if file_path:
    print(f"Selected file: {file_path}")
else:
    print("No file selected.")
    sys.exit()

#Parse and set up the file for analysis
og_df = pd.read_csv(file_path)
df = pd.DataFrame({
    'raw_tags': og_df['tags'],
})
df['tag_groups'] = df['raw_tags'].apply(lambda x: [group.strip() for group in str(x).split(';') if group.strip()] if pd.notnull(x) else [])

# Count total occurrences of each tag
tag_counts = {}
for row in df['tag_groups']:
    for tag in row:
        tag_counts[tag] = tag_counts.get(tag, 0) + 1

#Find unique tags (excluding ones that don't have enough)
unique_tags = sorted([tag for tag, count in tag_counts.items() if count >= EXCLUDE_IF_LESS_THAN])
tag_index = {tag: i for i, tag in enumerate(unique_tags)}
n = len(unique_tags)

date_str = datetime.now().strftime("%Y-%m-%d")

#Ask which chart to generate
print("What association would you like to see?")
print("1. Count")
print("2. Percentage")
print("3. Lift")
choice = ""
while choice not in ['1', '2', '3']:
    choice = input("Enter a number: ").strip()

if choice == '1':
    co_matrix = np.zeros((n, n), dtype=int)
    for row in df['tag_groups']:
        # Used to count total occurence of each tag
        for tag in row:
            if tag not in tag_index:
                continue
            idx = tag_index[tag]
            co_matrix[idx, idx] += 1
        # Used to count associations between tags
        for i in range(len(row)):
            for j in range(i + 1, len(row)):
                tag_i = row[i]
                tag_j = row[j]
                if tag_i not in tag_index or tag_j not in tag_index:
                    continue
                idx_i = tag_index[tag_i]
                idx_j = tag_index[tag_j]
                co_matrix[idx_i, idx_j] += 1
                co_matrix[idx_j, idx_i] += 1
    # Create the heatmap
    heatmap_df = pd.DataFrame(co_matrix, index=unique_tags, columns=unique_tags)
    scale = 0.25
    fig_width = max(8, int(n * scale))
    fig_height = max(6, int(n * scale))
    plt.figure(figsize=(fig_width, fig_height))
    sns.heatmap(heatmap_df, cmap="YlGnBu", linewidths=0.5)
    plt.title("Gospel Library Tag Association by Count")
    plt.xlabel("Tag")
    plt.ylabel("Tag")
    plt.xticks(rotation=90)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f"tags_counts_heatmap_{date_str}.svg", dpi=600)
    #plt.show()

elif choice == '2':
    # Create the same map as option 1
    co_matrix = np.zeros((n, n), dtype=int)
    for row in df['tag_groups']:
        for tag in row:
            if tag not in tag_index:
                continue
            idx = tag_index[tag]
            co_matrix[idx, idx] += 1
        for i in range(len(row)):
            for j in range(i + 1, len(row)):
                tag_i = row[i]
                tag_j = row[j]
                if tag_i not in tag_index or tag_j not in tag_index:
                    continue
                idx_i = tag_index[tag_i]
                idx_j = tag_index[tag_j]
                co_matrix[idx_i, idx_j] += 1
                co_matrix[idx_j, idx_i] += 1
    # Convert to percentage by dividing each row by the diagonal
    percentage_matrix = np.zeros((n, n), dtype=float)
    for i in range(n):
        row_total = co_matrix[i, i]
        if row_total > 0:
            percentage_matrix[i] = co_matrix[i] / row_total
    # Create the heatmap
    heatmap_df = pd.DataFrame(percentage_matrix, index=unique_tags, columns=unique_tags)
    scale = 0.25
    fig_width = max(8, int(n * scale))
    fig_height = max(6, int(n * scale))
    plt.figure(figsize=(fig_width, fig_height))
    sns.heatmap(heatmap_df, cmap="YlGnBu", linewidths=0.5, annot=False)
    plt.title("Gospel Library Tag Association by Percentage")
    plt.xlabel("Tag")
    plt.ylabel("Tag")
    plt.xticks(rotation=90)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f"tags_percentages_heatmap_{date_str}.svg", dpi=600)
    #plt.show()

elif choice == '3':
    # Create the same map as option 1
    co_matrix = np.zeros((n, n), dtype=int)
    for row in df['tag_groups']:
        for tag in row:
            if tag not in tag_index:
                continue
            idx = tag_index[tag]
            co_matrix[idx, idx] += 1
        for i in range(len(row)):
            for j in range(i + 1, len(row)):
                tag_i = row[i]
                tag_j = row[j]
                if tag_i not in tag_index or tag_j not in tag_index:
                    continue
                idx_i = tag_index[tag_i]
                idx_j = tag_index[tag_j]
                co_matrix[idx_i, idx_j] += 1
                co_matrix[idx_j, idx_i] += 1
    # Convert to lift
    total_notes = len(df)
    tag_frequencies = np.diag(co_matrix)
    probabilities = tag_frequencies / total_notes
    lift_matrix = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            expected = probabilities[i] * probabilities[j]
            observed = co_matrix[i, j] / total_notes
            if expected > 0:
                lift_matrix[i, j] = observed / expected
    np.fill_diagonal(lift_matrix, np.nan)
    log_lift_matrix = np.full((n, n), np.nan, dtype=float)
    positive = lift_matrix > 0
    log_lift_matrix[positive] = np.log2(lift_matrix[positive])
    # Create the heatmap
    heatmap_df = pd.DataFrame(log_lift_matrix, index=unique_tags, columns=unique_tags)
    scale = 0.25
    fig_width = max(8, int(n * scale))
    fig_height = max(6, int(n * scale))
    plt.figure(figsize=(fig_width, fig_height))
    sns.heatmap(heatmap_df, cmap="RdYlGn", center=0, linewidths=0.5, annot=False)
    plt.title("Gospel Library Tag Association by Log2 Lift")
    plt.xlabel("Tag")
    plt.ylabel("Tag")
    plt.xticks(rotation=90)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(f"tags_lift_heatmap_{date_str}.svg", dpi=600)
    #plt.show()