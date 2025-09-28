import tkinter as tk
from tkinter import messagebox
import sqlite3

class NoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Note Taker")
        self.root.geometry("800x600")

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

    def setup_ui(self):
        # Frame for the list of notes (left side)
        list_frame = tk.Frame(self.root, width=200, bg="#f0f0f0")
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Frame for the note content and buttons (right side)
        content_frame = tk.Frame(self.root, bg="#ffffff")
        content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Listbox for note titles
        self.note_listbox = tk.Listbox(list_frame, font=("Helvetica", 12), borderwidth=0, highlightthickness=0)
        self.note_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.note_listbox.bind("<<ListboxSelect>>", self.on_note_select)

        # Buttons for note actions
        button_frame = tk.Frame(list_frame)
        button_frame.pack(fill=tk.X, pady=5)

        new_button = tk.Button(button_frame, text="New", command=self.new_note, width=8)
        new_button.pack(side=tk.LEFT, padx=5, pady=5)

        delete_button = tk.Button(button_frame, text="Delete", command=self.delete_note, width=8)
        delete_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        save_button = tk.Button(content_frame, text="Save", command=self.save_note, width=8)
        save_button.pack(side=tk.BOTTOM, padx=5, pady=5)

        # Text widget for note content
        self.note_content = tk.Text(content_frame, font=("Helvetica", 12), wrap=tk.WORD)
        self.note_content.pack(fill=tk.BOTH, expand=True)
        
        # Add a title entry for the note
        self.note_title_entry = tk.Entry(content_frame, font=("Helvetica", 16, "bold"), borderwidth=0)
        self.note_title_entry.pack(fill=tk.X, pady=5)


    # --- CRUD Operations ---

    def load_notes(self):
        self.note_listbox.delete(0, tk.END)  # Clear the listbox
        self.cursor.execute("SELECT id, title FROM notes ORDER BY id DESC")
        self.notes = self.cursor.fetchall()
        for note in self.notes:
            self.note_listbox.insert(tk.END, note[1]) # Insert the title

    def on_note_select(self, event):
        selection = self.note_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        note_id = self.notes[index][0]
        
        self.cursor.execute("SELECT title, content FROM notes WHERE id=?", (note_id,))
        title, content = self.cursor.fetchone()
        
        self.note_title_entry.delete(0, tk.END)
        self.note_title_entry.insert(0, title)
        
        self.note_content.delete(1.0, tk.END)
        self.note_content.insert(1.0, content)

    def new_note(self):
        # Clear the entry and text area
        self.note_title_entry.delete(0, tk.END)
        self.note_content.delete(1.0, tk.END)
        self.note_listbox.selection_clear(0, tk.END)

    def save_note(self):
        title = self.note_title_entry.get().strip()
        content = self.note_content.get(1.0, tk.END).strip()

        if not title:
            messagebox.showerror("Error", "Note title cannot be empty.")
            return

        selection = self.note_listbox.curselection()
        if selection:
            # Update existing note
            index = selection[0]
            note_id = self.notes[index][0]
            self.cursor.execute("UPDATE notes SET title=?, content=? WHERE id=?", (title, content, note_id))
            self.conn.commit()
            
        else:
            # Insert new note
            self.cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))
            self.conn.commit()

        self.load_notes()

    def delete_note(self):
        selection = self.note_listbox.curselection()
        if not selection:
            messagebox.showinfo("Info", "Please select a note to delete.")
            return

        index = selection[0]
        note_id = self.notes[index][0]

        if messagebox.askyesno("Delete Note", "Are you sure you want to delete this note?"):
            self.cursor.execute("DELETE FROM notes WHERE id=?", (note_id,))
            self.conn.commit()
            self.load_notes()
            self.new_note() # Clear the fields after deletion

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = NoteApp(root)
    root.mainloop()