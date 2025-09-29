import customtkinter as ctk
from tkinter import messagebox
import sqlite3

class NoteApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Set up a more modern, dark theme
        ctk.set_appearance_mode("Dark")  # Options: "Dark", "Light", "System"
        ctk.set_default_color_theme("blue") # Options: "blue", "green", "dark-blue"

        self.title("Simple Note Taker")
        self.geometry("800x600")

        # 1. Set up the Database
        self.conn = sqlite3.connect('notes.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT
            )
        ''')
        self.conn.commit()

        # 2. Set up the GUI
        self.setup_ui()
        self.load_notes()
        self.selected_note_id = None

    def setup_ui(self):
        # Use grid for a structured layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Left Frame for the note list and buttons
        self.left_frame = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.left_frame.grid(row=0, column=0, sticky="nsew")
        self.left_frame.grid_rowconfigure(1, weight=1)

        # Left Frame: Header and list container
        ctk.CTkLabel(self.left_frame, text="Notes", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)
        
        # Scrollable Frame to act as the note listbox
        self.note_list_frame = ctk.CTkScrollableFrame(self.left_frame)
        self.note_list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.note_widgets = {} # Store button widgets to manage their state
        
        # Buttons for the left frame
        self.button_frame_left = ctk.CTkFrame(self.left_frame)
        self.button_frame_left.pack(pady=10)
        ctk.CTkButton(self.button_frame_left, text="New", command=self.new_note).pack(side="left", padx=5)
        ctk.CTkButton(self.button_frame_left, text="Delete", command=self.delete_note).pack(side="left", padx=5)

        # Right Frame for the note content
        self.right_frame = ctk.CTkFrame(self, corner_radius=0)
        self.right_frame.grid(row=0, column=1, sticky="nsew")
        self.right_frame.grid_rowconfigure(1, weight=1)
        
        # Right Frame: Title entry and content textbox
        self.note_title_entry = ctk.CTkEntry(self.right_frame, placeholder_text="Note Title", 
                                             font=ctk.CTkFont(size=18, weight="bold"))
        self.note_title_entry.grid(row=0, column=0, padx=20, pady=10, sticky="ew")

        self.note_content_textbox = ctk.CTkTextbox(self.right_frame)
        self.note_content_textbox.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        # Save Button at the bottom of the right frame
        ctk.CTkButton(self.right_frame, text="Save", command=self.save_note).grid(row=2, column=0, pady=10)

    # --- CRUD Operations ---

    def load_notes(self):
        # Clear existing note buttons
        for widget in self.note_list_frame.winfo_children():
            widget.destroy()

        self.note_widgets = {}
        self.cursor.execute("SELECT id, title FROM notes ORDER BY id DESC")
        self.notes = self.cursor.fetchall()
        
        for note_id, note_title in self.notes:
            # Create a button for each note
            note_button = ctk.CTkButton(self.note_list_frame, text=note_title, 
                                        fg_color="transparent", hover_color="#444444", 
                                        anchor="w", font=ctk.CTkFont(size=14))
            note_button.configure(command=lambda id=note_id: self.on_note_select(id))
            note_button.pack(fill="x", pady=2)
            self.note_widgets[note_id] = note_button

    def on_note_select(self, note_id):
        # Deselect previous button and select new one
        if self.selected_note_id in self.note_widgets:
            self.note_widgets[self.selected_note_id].configure(fg_color="transparent")
        
        self.note_widgets[note_id].configure(fg_color="#333333")
        self.selected_note_id = note_id

        self.cursor.execute("SELECT title, content FROM notes WHERE id=?", (note_id,))
        title, content = self.cursor.fetchone()
        
        self.note_title_entry.delete(0, ctk.END)
        self.note_title_entry.insert(0, title)
        
        self.note_content_textbox.delete("1.0", ctk.END)
        self.note_content_textbox.insert("1.0", content)

    def new_note(self):
        self.note_title_entry.delete(0, ctk.END)
        self.note_content_textbox.delete("1.0", ctk.END)
        
        if self.selected_note_id in self.note_widgets:
            self.note_widgets[self.selected_note_id].configure(fg_color="transparent")
        self.selected_note_id = None

    def save_note(self):
        title = self.note_title_entry.get().strip()
        content = self.note_content_textbox.get("1.0", ctk.END).strip()

        if not title:
            messagebox.showerror("Error", "Note title cannot be empty.")
            return

        if self.selected_note_id:
            # Update existing note
            self.cursor.execute("UPDATE notes SET title=?, content=? WHERE id=?", (title, content, self.selected_note_id))
            self.conn.commit()
        else:
            # Insert new note
            self.cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))
            self.conn.commit()

        self.load_notes()

    def delete_note(self):
        if not self.selected_note_id:
            messagebox.showinfo("Info", "Please select a note to delete.")
            return

        if messagebox.askyesno("Delete Note", "Are you sure you want to delete this note?"):
            self.cursor.execute("DELETE FROM notes WHERE id=?", (self.selected_note_id,))
            self.conn.commit()
            self.load_notes()
            self.new_note()

# Run the application
if __name__ == "__main__":
    app = NoteApp()
    app.mainloop()