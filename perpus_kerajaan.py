import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class RoyalLibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("👑 Arsip & Perpustakaan Kerajaan Agung")
        self.root.geometry("950x620")
        self.root.resizable(False, False)

        # Palet Warna Kerajaan
        self.bg_royal_dark = "#1A0F14"      # Merah marun sangat gelap
        self.bg_panel = "#2D161E"           # Marun panel
        self.gold_primary = "#D4AF37"       # Emas klasik
        self.gold_light = "#F9E29C"         # Emas terang untuk teks
        self.crimson_accent = "#7A1C24"     # Merah kerajaan
        self.parchment = "#FDF5E6"          # Warna kertas perkamen

        # Data Awal Naskah/Buku Kerajaan
        self.daftar_buku = [
            {"kode": "KRJ-001", "judul": "Kitab Sejarah Dinasti Nusantara", "penulis": "Empu Prapanca", "kategori": "Sejarah", "status": "Tersedia"},
            {"kode": "KRJ-002", "judul": "Strategi Perang & Diplomasi", "penulis": "Panglima Gajah", "kategori": "Militer", "status": "Tersedia"},
            {"kode": "KRJ-003", "judul": "Astronomi & Ramalan Bintang", "penulis": "Resi Wiyasa", "kategori": "Sains Kuno", "status": "Dipinjam"},
            {"kode": "KRJ-004", "judul": "Hukum Adat & Tata Negara", "penulis": "Patih Agung", "kategori": "Hukum", "status": "Tersedia"},
        ]

        self.setup_wallpaper()
        self.setup_ui()
        self.muat_data_tabel()

    def setup_wallpaper(self):
        """Membuat wallpaper latar belakang kerajaan menggunakan Canvas (tanpa file eksternal)"""
        self.canvas = tk.Canvas(self.root, width=950, height=620, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Gradien latar belakang marun gelap
        for i in range(620):
            r = int(26 + (i / 620) * 20)
            g = int(10 + (i / 620) * 8)
            b = int(15 + (i / 620) * 12)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_line(0, i, 950, i, fill=color)

        # Pola berlian emas halus sebagai motif wallpaper dinding istana
        for x in range(0, 960, 60):
            for y in range(0, 640, 60):
                self.canvas.create_polygon(
                    x, y - 15, x + 15, y, x, y + 15, x - 15, y,
                    outline="#3D222B", fill="", width=1
                )

        # Bingkai Ornamen Emas Ganda di tepi jendela
        self.canvas.create_rectangle(12, 12, 938, 608, outline=self.gold_primary, width=3)
        self.canvas.create_rectangle(18, 18, 932, 602, outline=self.gold_light, width=1)

    def setup_ui(self):
        # Header Kerajaan
        header_frame = tk.Frame(self.canvas, bg=self.bg_panel, bd=2, relief="ridge")
        header_frame.place(x=30, y=28, width=890, height=75)

        lbl_title = tk.Label(
            header_frame,
            text="👑 PERPUSTAKAAN AGUNG KERAJAAN 👑",
            font=("Georgia", 20, "bold"),
            fg=self.gold_primary,
            bg=self.bg_panel
        )
        lbl_title.pack(pady=(8, 0))

        lbl_subtitle = tk.Label(
            header_frame,
            text="⚜️ Tempat Penyimpanan Gulungan Naskah, Kitab Kuno, dan Arsip Istana ⚜️",
            font=("Georgia", 10, "italic"),
            fg=self.gold_light,
            bg=self.bg_panel
        )
        lbl_subtitle.pack()

        # Panel Kiri: Form Input Naskah
        form_frame = tk.LabelFrame(
            self.canvas,
            text=" 📜 Kelola Arsip Naskah ",
            font=("Georgia", 11, "bold"),
            fg=self.gold_primary,
            bg=self.bg_panel,
            bd=2,
            relief="groove"
        )
        form_frame.place(x=30, y=118, width=320, height=465)

        fields = [
            ("🔑 Kode Naskah:", "entry_kode"),
            ("📖 Judul Kitab:", "entry_judul"),
            ("✍️ Pujangga / Penulis:", "entry_penulis"),
        ]

        y_pos = 20
        for label_text, attr_name in fields:
            lbl = tk.Label(form_frame, text=label_text, font=("Georgia", 10, "bold"), fg=self.gold_light, bg=self.bg_panel)
            lbl.place(x=15, y=y_pos)
            entry = tk.Entry(form_frame, font=("Georgia", 10), bg=self.parchment, fg="#1A0F14", relief="sunken", bd=2)
            entry.place(x=15, y=y_pos + 25, width=285, height=28)
            setattr(self, attr_name, entry)
            y_pos += 70

        # Dropdown Kategori
        lbl_kat = tk.Label(form_frame, text="🏛️ Bidang Ilmu:", font=("Georgia", 10, "bold"), fg=self.gold_light, bg=self.bg_panel)
        lbl_kat.place(x=15, y=y_pos)
        self.combo_kategori = ttk.Combobox(
            form_frame,
            values=["Sejarah", "Militer", "Sains Kuno", "Hukum", "Sastra & Seni"],
            state="readonly",
            font=("Georgia", 10)
        )
        self.combo_kategori.set("Sejarah")
        self.combo_kategori.place(x=15, y=y_pos + 25, width=285, height=28)

        # Tombol Aksi Kerajaan
        btn_style = {"font": ("Georgia", 9, "bold"), "bd": 2, "relief": "raised", "cursor": "hand2"}

        btn_tambah = tk.Button(
            form_frame, text="➕ Simpan Naskah Baru", bg=self.gold_primary, fg="#1A0F14",
            command=self.tambah_buku, **btn_style
        )
        btn_tambah.place(x=15, y=305, width=285, height=34)

        btn_pinjam = tk.Button(
            form_frame, text="⏳ Pinjam / Kembalikan", bg=self.crimson_accent, fg=self.gold_light,
            command=self.ubah_status, **btn_style
        )
        btn_pinjam.place(x=15, y=348, width=285, height=34)

        btn_hapus = tk.Button(
            form_frame, text="🗑️ Musnahkan Arsip", bg="#4A0E12", fg="#FF9999",
            command=self.hapus_buku, **btn_style
        )
        btn_hapus.place(x=15, y=391, width=285, height=34)

        # Panel Kanan: Pencarian & Tabel Koleksi
        table_frame = tk.LabelFrame(
            self.canvas,
            text=" 📚 Daftar Koleksi Pustaka Istana ",
            font=("Georgia", 11, "bold"),
            fg=self.gold_primary,
            bg=self.bg_panel,
            bd=2,
            relief="groove"
        )
        table_frame.place(x=365, y=118, width=555, height=465)

        # Bar Pencarian
        lbl_cari = tk.Label(table_frame, text="🔍 Cari Kitab:", font=("Georgia", 10, "bold"), fg=self.gold_light, bg=self.bg_panel)
        lbl_cari.place(x=15, y=12)

        self.entry_cari = tk.Entry(table_frame, font=("Georgia", 10), bg=self.parchment, fg="#1A0F14")
        self.entry_cari.place(x=115, y=12, width=310, height=26)
        self.entry_cari.bind("<KeyRelease>", self.cari_buku)

        btn_reset = tk.Button(
            table_frame, text="🔄 Reset", font=("Georgia", 9, "bold"),
            bg=self.gold_primary, fg="#1A0F14", command=self.reset_pencarian
        )
        btn_reset.place(x=435, y=11, width=100, height=28)

        # Styling Treeview (Tabel)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Royal.Treeview",
            background=self.parchment,
            foreground="#1A0F14",
            rowheight=28,
            fieldbackground=self.parchment,
            font=("Georgia", 9)
        )
        style.configure(
            "Royal.Treeview.Heading",
            background=self.crimson_accent,
            foreground=self.gold_light,
            font=("Georgia", 9, "bold")
        )
        style.map("Royal.Treeview", background=[("selected", self.gold_primary)], foreground=[("selected", "#1A0F14")])

        columns = ("kode", "judul", "penulis", "kategori", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Royal.Treeview")

        headers = [
            ("kode", "Kode", 65),
            ("judul", "Judul Naskah", 170),
            ("penulis", "Pujangga", 105),
            ("kategori", "Bidang", 75),
            ("status", "Status", 100),
        ]
        for col, text, width in headers:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center" if col in ("kode", "status") else "w")

        self.tree.place(x=15, y=50, width=520, height=345)

        # Status Bar Bawah
        self.lbl_info = tk.Label(
            table_frame,
            text="✨ Total Koleksi: 4 Naskah | Siap melayani titah pembaca.",
            font=("Georgia", 9, "italic"),
            fg=self.gold_light,
            bg=self.bg_panel
        )
        self.lbl_info.place(x=15, y=408)

    def muat_data_tabel(self, data=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        sumber = data if data is not None else self.daftar_buku
        for buku in sumber:
            ikon_status = "✅ Tersedia" if buku["status"] == "Tersedia" else "⏳ Dipinjam"
            self.tree.insert("", "end", values=(buku["kode"], buku["judul"], buku["penulis"], buku["kategori"], ikon_status))
        self.lbl_info.config(text=f"✨ Menampilkan {len(sumber)} dari {len(self.daftar_buku)} naskah kerajaan.")

    def tambah_buku(self):
        kode = self.entry_kode.get().strip().upper()
        judul = self.entry_judul.get().strip()
        penulis = self.entry_penulis.get().strip()
        kategori = self.combo_kategori.get()

        if not kode or not judul or not penulis:
            messagebox.showwarning("Titah Ditolak", "Harap lengkapi Kode, Judul Kitab, dan Nama Pujangga!")
            return

        if any(b["kode"] == kode for b in self.daftar_buku):
            messagebox.showerror("Duplikasi Arsip", f"Kode naskah '{kode}' sudah terdaftar di lemari istana!")
            return

        self.daftar_buku.append({
            "kode": kode,
            "judul": judul,
            "penulis": penulis,
            "kategori": kategori,
            "status": "Tersedia"
        })
        self.muat_data_tabel()
        self.entry_kode.delete(0, tk.END)
        self.entry_judul.delete(0, tk.END)
        self.entry_penulis.delete(0, tk.END)
        messagebox.showinfo("Berhasil", f"Naskah '{judul}' telah diarsipkan ke Perpustakaan Kerajaan.")

    def ubah_status(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Pilih Naskah", "Klik salah satu naskah pada tabel terlebih dahulu!")
            return

        item_values = self.tree.item(selected[0], "values")
        kode_pilih = item_values[0]

        for buku in self.daftar_buku:
            if buku["kode"] == kode_pilih:
                buku["status"] = "Dipinjam" if buku["status"] == "Tersedia" else "Tersedia"
                break

        self.muat_data_tabel()

    def hapus_buku(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Pilih Naskah", "Pilih naskah yang hendak dimusnahkan dari arsip!")
            return

        item_values = self.tree.item(selected[0], "values")
        kode_pilih = item_values[0]

        konfirmasi = messagebox.askyesno("Konfirmasi Istana", f"Yakin ingin menghapus naskah {kode_pilih}?")
        if konfirmasi:
            self.daftar_buku = [b for b in self.daftar_buku if b["kode"] != kode_pilih]
            self.muat_data_tabel()

    def cari_buku(self, event=None):
        keyword = self.entry_cari.get().strip().lower()
        hasil = [
            b for b in self.daftar_buku
            if keyword in b["kode"].lower() or keyword in b["judul"].lower() or keyword in b["penulis"].lower()
        ]
        self.muat_data_tabel(hasil)

    def reset_pencarian(self):
        self.entry_cari.delete(0, tk.END)
        self.muat_data_tabel()

if __name__ == "__main__":
    root = tk.Tk()
    app = RoyalLibraryApp(root)
    root.mainloop()