import sys
import pandas as pd
import tkinter as tk
from tkinter import filedialog, ttk

import tkinter as tk
from tkinter import ttk

def choose_tags_ui(all_tags):
    # Create popup window
    win = tk.Toplevel()
    win.title("Select Tags")
    win.geometry("400x500")

    # Frame for scrollbar + checkboxes
    frame = ttk.Frame(win)
    frame.pack(fill="both", expand=True)

    # Canvas for scrolling
    canvas = tk.Canvas(frame)
    canvas.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    # Inner frame for checkboxes
    inner = ttk.Frame(canvas)
    canvas.create_window((0, 0), window=inner, anchor="nw")

    # Smooth scrolling handler
    def _on_mousewheel(event):
        if event.num == 4:
            canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            canvas.yview_scroll(1, "units")
        else:
            if event.delta > 0:
                canvas.yview_scroll(-1, "units")
            else:
                canvas.yview_scroll(1, "units")

    # Bind scrolling to the whole window
    win.bind_all("<MouseWheel>", _on_mousewheel)   # macOS + Windows
    win.bind_all("<Button-4>", _on_mousewheel)     # Linux
    win.bind_all("<Button-5>", _on_mousewheel)     # Linux

    # Store checkbox variables
    vars_dict = {}

    # Create a checkbox for each tag
    for tag in all_tags:
        var = tk.BooleanVar()
        chk = ttk.Checkbutton(inner, text=tag, variable=var)
        chk.pack(anchor="w", padx=5, pady=2)
        vars_dict[tag] = var

        # Make scrolling work even when hovering over the checkbox text
        chk.bind("<MouseWheel>", _on_mousewheel)

    selected = []

    def submit():
        for tag, var in vars_dict.items():
            if var.get():
                selected.append(tag)
        win.destroy()

    # Submit button
    submit_btn = ttk.Button(win, text="Submit", command=submit)
    submit_btn.pack(pady=10)

    # Wait until window closes
    win.grab_set()
    win.wait_window()

    return selected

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

# Ask user which tags to include
print("\nAvailable tags:")
all_tags = sorted(set(tag for row in df['tag_groups'] for tag in row))
for t in all_tags:
    print(" -", t)

print("Opening tag selection window...")
selected_tags = choose_tags_ui(all_tags)

print("\nYou selected:")
for t in selected_tags:
    print(" -", t)

print("\nYou selected:", selected_tags)

# Filter scriptures that contain ALL selected tags
matching_rows = []

for idx, row in df.iterrows():
    tags = row['tag_groups']
    if all(tag in tags for tag in selected_tags):
        matching_rows.append(idx)

# Print source locations (column 4)
print("\nMatching scriptures (source locations):")
if not matching_rows:
    print("No scriptures matched all selected tags.")
else:
    for idx in matching_rows:
        source_location = og_df.iloc[idx, 3]
        print(source_location)