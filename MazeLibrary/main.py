
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

FILE_DATA = "data_buku.json"

# Warna tema Maze Library
BG = "#101820"
PANEL = "#1B2B34"
GREEN = "#00C897"
WHITE = "#F1F5F9"
GRAY = "#94A3B8"


class MazeLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("MAZE LIBRARY | Perpustakaan Labirin")
        self.root.geometry("1050x680")
        self.root.configure(bg=BG)

        self.books = self.load_data()

        self.create_header()
        self.create_sidebar()
        self.create_content()
        self.refresh_table()

    def load_data(self):
        if os.path.exists(FILE_DATA):
            try:
                with open(FILE_DATA, "r") as file:
                    return json.load(file)
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def save_data(self):
        with open(FILE_DATA, "w") as file:
            json.dump(self.books, file, indent=4)

    def create_header(self):
        header = tk.Frame(self.root, bg="#172A35", height=90)
        header.pack(fill="x")

        tk.Label(
            header,
            text="♜ MAZE LIBRARY",
            font=("Consolas", 23, "bold"),
            fg=GREEN,
            bg="#172A35"
        ).pack(side="left", padx=25, pady=20)

        tk.Label(
            header,
            text="EXPLORE KNOWLEDGE THROUGH THE MAZE",
            font=("Consolas", 10),
            fg=GRAY,
            bg="#172A35"
        ).pack(side="right", padx=25)

    def create_sidebar(self):
        sidebar = tk.Frame(self.root, bg=PANEL, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="NAVIGASI LABIRIN",
            bg=PANEL,
            fg=GREEN,
            font=("Consolas", 12, "bold")
        ).pack(pady=25)

        menus = [
            ("🏠  Dashboard", self.show_dashboard),
            ("📚  Daftar Buku", self.show_books),
            ("➕  Tambah Buku", self.clear_form),
            ("🔍  Cari Buku", self.focus_search)
        ]

        for title, command in menus:
            tk.Button(
                sidebar,
                text=title,
                command=command,
                bg="#263C48",
                fg=WHITE,
                activebackground=GREEN,
                activeforeground=BG,
                relief="flat",
                anchor="w",
                font=("Consolas", 11),
                padx=15,
                pady=13
            ).pack(fill="x", padx=12, pady=5)

        tk.Label(
            sidebar,
            text="FIND YOUR WAY\nTO KNOWLEDGE",
            bg=PANEL,
            fg=GRAY,
            font=("Consolas", 10),
            justify="center"
        ).pack(side="bottom", pady=25)

    def create_content(self):
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

        # Judul halaman
        tk.Label(
            self.content,
            text="LIBRARY CONTROL CENTER",
            font=("Consolas", 18, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self.content,
            text="Manage books, borrowing, and discover new knowledge.",
            font=("Arial", 10),
            bg=BG,
            fg=GRAY
        ).pack(anchor="w", padx=25)

        # Dashboard statistik
        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x", padx=20, pady=15)

        self.total_label = self.create_stat(stats, "TOTAL BUKU", "0")
        self.available_label = self.create_stat(stats, "TERSEDIA", "0")
        self.borrowed_label = self.create_stat(stats, "DIPINJAM", "0")

        # Form input
        form = tk.Frame(self.content, bg=PANEL)
        form.pack(fill="x", padx=25, pady=5)

        tk.Label(
            form, text="FORM DATA BUKU",
            bg=PANEL, fg=GREEN,
            font=("Consolas", 12, "bold")
        ).grid(row=0, column=0, columnspan=4,
               sticky="w", padx=15, pady=12)

        self.id_entry = self.create_entry(form, "ID Buku", 1, 0)
        self.title_entry = self.create_entry(form, "Judul Buku", 1, 2)
        self.author_entry = self.create_entry(form, "Penulis", 2, 0)

        buttons = tk.Frame(form, bg=PANEL)
        buttons.grid(row=2, column=2, columnspan=2, pady=12)

        self.create_button(buttons, "TAMBAH", self.add_book)
        self.create_button(buttons, "PINJAM", self.borrow_book)
        self.create_button(buttons, "KEMBALIKAN", self.return_book)

        # Pencarian
        search_frame = tk.Frame(self.content, bg=BG)
        search_frame.pack(fill="x", padx=25, pady=12)

        self.search_entry = tk.Entry(
            search_frame,
            font=("Arial", 11),
            bg=PANEL,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )
        self.search_entry.pack(side="left", fill="x",
                               expand=True, ipady=9)

        tk.Button(
            search_frame,
            text="CARI",
            command=self.search_book,
            bg=GREEN,
            fg=BG,
            font=("Consolas", 10, "bold"),
            relief="flat",
            padx=20
        ).pack(side="left", padx=8)

        # Tabel buku
        table_frame = tk.Frame(self.content, bg=PANEL)
        table_frame.pack(fill="both", expand=True,
                         padx=25, pady=(0, 20))

        columns = ("ID", "Judul", "Penulis", "Status")

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, anchor="center", width=140)

        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#263C48",
            foreground=WHITE,
            fieldbackground="#263C48",
            rowheight=30
        )
        style.configure(
            "Treeview.Heading",
            background=GREEN,
            foreground=BG,
            font=("Arial", 10, "bold")
        )

        tk.Button(
            self.content,
            text="HAPUS BUKU TERPILIH",
            command=self.delete_book,
            bg="#B83B3B",
            fg=WHITE,
            relief="flat",
            font=("Consolas", 10, "bold"),
            padx=15,
            pady=8
        ).pack(anchor="e", padx=25, pady=(0, 12))

    def create_stat(self, parent, title, value):
        card = tk.Frame(parent, bg=PANEL, padx=20, pady=15)
        card.pack(side="left", fill="x", expand=True, padx=5)

        tk.Label(
            card, text=title,
            bg=PANEL, fg=GRAY,
            font=("Consolas", 10)
        ).pack()

        label = tk.Label(
            card, text=value,
            bg=PANEL, fg=GREEN,
            font=("Consolas", 23, "bold")
        )
        label.pack()

        return label

    def create_entry(self, parent, label, row, col):
        tk.Label(
            parent, text=label,
            bg=PANEL, fg=WHITE,
            font=("Arial", 9)
        ).grid(row=row, column=col,
               sticky="w", padx=15)

        entry = tk.Entry(
            parent,
            bg="#263C48",
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            width=22
        )
        entry.grid(row=row, column=col+1,
                   padx=5, pady=8, ipady=6)

        return entry

    def create_button(self, parent, text, command):
        tk.Button(
            parent,
            text=text,
            command=command,
            bg=GREEN,
            fg=BG,
            font=("Consolas", 9, "bold"),
            relief="flat",
            padx=8,
            pady=7
        ).pack(side="left", padx=3)

    def add_book(self):
        book_id = self.id_entry.get().strip()
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()

        if not book_id or not title or not author:
            messagebox.showwarning(
                "Peringatan", "Semua data harus diisi!"
            )
            return

        if any(b["id"] == book_id for b in self.books):
            messagebox.showerror(
                "Error", "ID buku sudah digunakan!"
            )
            return

        self.books.append({
            "id": book_id,
            "judul": title,
            "penulis": author,
            "status": "Tersedia"
        })

        self.save_data()
        self.refresh_table()
        self.clear_form()

        messagebox.showinfo(
            "Berhasil", "Buku berhasil ditambahkan!"
        )

    def get_selected_book(self):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Peringatan", "Pilih buku terlebih dahulu!"
            )
            return None

        book_id = self.table.item(selected[0])["values"][0]

        for book in self.books:
            if book["id"] == book_id:
                return book

        return None

    def borrow_book(self):
        book = self.get_selected_book()

        if book is None:
            return

        if book["status"] == "Dipinjam":
            messagebox.showwarning(
                "Peringatan", "Buku sedang dipinjam!"
            )
            return

        book["status"] = "Dipinjam"
        self.save_data()
        self.refresh_table()

        messagebox.showinfo(
            "Berhasil", "Buku berhasil dipinjam!"
        )

    def return_book(self):
        book = self.get_selected_book()

        if book is None:
            return

        if book["status"] == "Tersedia":
            messagebox.showwarning(
                "Peringatan", "Buku belum dipinjam!"
            )
            return

        book["status"] = "Tersedia"
        self.save_data()
        self.refresh_table()

        messagebox.showinfo(
            "Berhasil", "Buku berhasil dikembalikan!"
        )

    def delete_book(self):
        book = self.get_selected_book()

        if book is None:
            return

        confirm = messagebox.askyesno(
            "Konfirmasi",
            f"Hapus buku {book['judul']}?"
        )

        if confirm:
            self.books.remove(book)
            self.save_data()
            self.refresh_table()

    def search_book(self):
        keyword = self.search_entry.get().strip().lower()

        self.table.delete(*self.table.get_children())

        for book in self.books:
            if (keyword in book["judul"].lower()
                or keyword in book["penulis"].lower()
                or keyword in book["id"].lower()):

                self.table.insert(
                    "", "end",
                    values=(
                        book["id"],
                        book["judul"],
                        book["penulis"],
                        book["status"]
                    )
                )

    def refresh_table(self):
        self.table.delete(*self.table.get_children())

        for book in self.books:
            self.table.insert(
                "", "end",
                values=(
                    book["id"],
                    book["judul"],
                    book["penulis"],
                    book["status"]
                )
            )

        total = len(self.books)
        available = sum(
            1 for b in self.books
            if b["status"] == "Tersedia"
        )
        borrowed = total - available

        self.total_label.config(text=str(total))
        self.available_label.config(text=str(available))
        self.borrowed_label.config(text=str(borrowed))

    def clear_form(self):
        self.id_entry.delete(0, tk.END)
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)

    def show_dashboard(self):
        self.refresh_table()

    def show_books(self):
        self.search_entry.delete(0, tk.END)
        self.refresh_table()

    def focus_search(self):
        self.search_entry.focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    app = MazeLibrary(root)
    root.mainloop()
