import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os
import re

# ===================== APPEARANCE =====================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ===================== MAIN WINDOW =====================
app = ctk.CTk()
app.title("Advanced File Pattern Scanner")
app.geometry("1000x700")

# ===================== SCROLLABLE ROOT =====================
main_scroll = ctk.CTkScrollableFrame(app)
main_scroll.pack(fill="both", expand=True)

selected_source = tk.StringVar()
selected_file_path = tk.StringVar()
is_uploaded = False

# ===================== FILE DISPLAY =====================
file_name_vars = {
    "Local Drive": tk.StringVar(value="No file selected"),
    "Google Drive": tk.StringVar(value="Not connected"),
    "OneDrive": tk.StringVar(value="Not connected"),
    "Other URL": tk.StringVar(value="No URL")
}

# ===================== SETTINGS =====================
settings_visible = False
def toggle_settings():
    global settings_visible
    if settings_visible:
        settings_panel.pack_forget()
    else:
        settings_panel.pack(anchor="nw", padx=10, pady=5)
    settings_visible = not settings_visible

top_bar = ctk.CTkFrame(main_scroll, fg_color="transparent")
top_bar.pack(fill="x", padx=10, pady=5)

ctk.CTkButton(top_bar, text="⚙ Settings", width=120, command=toggle_settings).pack(anchor="nw")

settings_panel = ctk.CTkFrame(top_bar)
ctk.CTkButton(settings_panel, text="History",
              command=lambda: messagebox.showinfo("History", "Coming soon")).pack(fill="x", padx=5, pady=3)
ctk.CTkButton(settings_panel, text="Configuration",
              command=lambda: messagebox.showinfo("Config", "Coming soon")).pack(fill="x", padx=5, pady=3)

# ===================== STATUS =====================
status_label = ctk.CTkLabel(
    main_scroll,
    text="Select a source and file",
    text_color="orange",
    font=ctk.CTkFont(size=14, weight="bold")
)
status_label.pack(pady=10)

# ===================== SOURCE HANDLER =====================
def handle_source_change():
    global is_uploaded
    is_uploaded = False
    status_label.configure(text="File not uploaded", text_color="orange")

    src = selected_source.get()

    if src == "Local Drive":
        path = filedialog.askopenfilename()
        if path:
            selected_file_path.set(path)
            file_name_vars[src].set(path)

    elif src == "Google Drive":
        messagebox.showinfo("Google Drive", "OAuth integration coming soon")
        file_name_vars[src].set("Signed in (future)")

    elif src == "OneDrive":
        messagebox.showinfo("OneDrive", "OAuth integration coming soon")
        file_name_vars[src].set("Signed in (future)")

    elif src == "Other URL":
        url = simpledialog.askstring("URL", "Enter file URL")
        if url:
            selected_file_path.set(url)
            file_name_vars[src].set(url)

# ===================== SOURCES =====================
source_frame = ctk.CTkFrame(main_scroll)
source_frame.pack(fill="x", padx=20, pady=10)

for src in file_name_vars:
    row = ctk.CTkFrame(source_frame)
    row.pack(fill="x", pady=4, padx=10)

    ctk.CTkRadioButton(
        row,
        text=src,
        variable=selected_source,
        value=src,
        command=handle_source_change
    ).pack(side="left")

    ctk.CTkLabel(
        row,
        textvariable=file_name_vars[src],
        wraplength=700,
        anchor="w"
    ).pack(side="left", padx=10)

# ===================== UPLOAD =====================
def upload_file():
    global is_uploaded

    if not selected_file_path.get():
        messagebox.showwarning("Upload Required", "Select a file first")
        return

    is_uploaded = True
    status_label.configure(text="Upload successful!", text_color="green")

ctk.CTkButton(main_scroll, text="Upload File", command=upload_file).pack(pady=10)

# ===================== PATTERNS =====================
pattern_frame = ctk.CTkFrame(main_scroll)
pattern_frame.pack(fill="x", padx=20, pady=10)

ctk.CTkLabel(pattern_frame, text="Patterns (Regex Supported)",
             font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=10)

patterns = []

# Add pattern
def add_pattern():
    row = ctk.CTkFrame(pattern_frame)
    row.pack(anchor="w", padx=10, pady=3)

    ctk.CTkLabel(row, text=f"Pattern {len(patterns)+1}:").pack(side="left")
    entry = ctk.CTkEntry(row, width=450)
    entry.pack(side="left", padx=8)

    patterns.append((entry, row))  # store entry AND its row frame

# Remove pattern (LIFO)
def remove_pattern():
    if patterns:
        entry, row = patterns.pop()  # remove last added
        row.destroy()  # remove the row from GUI
    else:
        messagebox.showinfo("Remove Pattern", "No patterns to remove")

# Buttons to add/remove patterns
buttons_frame = ctk.CTkFrame(pattern_frame, fg_color="transparent")
buttons_frame.pack(anchor="w", padx=10, pady=5)

ctk.CTkButton(buttons_frame, text="Add Pattern", command=add_pattern).pack(side="left", padx=5)
ctk.CTkButton(buttons_frame, text="Remove Pattern", fg_color="red", command=remove_pattern).pack(side="left", padx=5)

# Start with one pattern
add_pattern()

# ===================== SEARCH =====================
def search_patterns():
    if not is_uploaded:
        messagebox.showwarning("Upload Required", "Upload file before searching")
        return

    if selected_source.get() != "Local Drive":
        messagebox.showinfo("Info", "Search works only for Local Drive")
        return

    result_box.configure(state="normal")
    result_box.delete("1.0", "end")

    with open(selected_file_path.get(), "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    found = False
    for i, (p, _) in enumerate(patterns, 1):
        if not p.get().strip():
            continue
        regex = re.compile(p.get())
        for ln, line in enumerate(lines, 1):
            if regex.search(line):
                found = True
                result_box.insert("end", f"[Pattern {i}] Line {ln}: {line}")

    status_label.configure(
        text="Pattern(s) found!" if found else "No matches found",
        text_color="green" if found else "red"
    )

    result_box.configure(state="disabled")

ctk.CTkButton(main_scroll, text="Search", fg_color="#FF9800",
              command=search_patterns).pack(pady=10)

# ===================== RESULTS =====================
result_box = ctk.CTkTextbox(main_scroll, height=260)
result_box.pack(fill="both", expand=True, padx=20, pady=10)
result_box.configure(state="disabled")

app.mainloop()
