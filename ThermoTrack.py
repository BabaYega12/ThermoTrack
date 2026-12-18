import ctypes
import re
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

POLA_REGEX = r"[0-9 ]+"
BATAS_LOG = 30

CONTOH_DEFAULT = "29 24 32 19 26 35 22 28 21 30 25 18"
PRESET_DATA = {
    "Ruang AC": "19 21 20 22 18 23 21 20 22 19",
    "Siang": "31 34 29 33 36 30 32 35 28 31",
    "Acak": "27 18 33 24 21 30 35 19 26 29 23 32",
}

WARNA = {
    "latar": "#ecf1f6",
    "putih": "#ffffff",
    "lembut": "#f4f7fa",
    "track": "#e9eff5",
    "garis": "#dde5ee",
    "garis_kuat": "#c5d1df",
    "bayangan": "#dae2ec",
    "teks": "#0f172a",
    "teks_dua": "#475569",
    "redup": "#64748b",
    "aksi": "#0d9488",
    "aksi_hover": "#0f766e",
    "aksi_tekan": "#115e59",
    "aksi_muda": "#ccfbf1",
    "aksi_lembut": "#f0fdfa",
    "dingin": "#0284c7",
    "dingin_bg": "#e0f2fe",
    "nyaman": "#059669",
    "nyaman_bg": "#d1fae5",
    "hangat": "#d97706",
    "hangat_bg": "#fef3c7",
    "panas": "#e11d48",
    "panas_bg": "#ffe4e6",
    "ok": "#059669",
    "ok_bg": "#ecfdf5",
    "error": "#e11d48",
    "error_bg": "#fff1f2",
    "scroll_thumb": "#c2cedc",
    "scroll_track": "#f1f5f9",
    "ghost": "#e9eff5",
}

FONT_UI = "Segoe UI"
FONT_MONO = "Consolas"


# Fungsi logika utama
def validasi_suhu(teks):
    """Validasi input satu baris dengan REGEX (hanya angka 0-9 dan spasi)."""
    bersih = teks.strip()
    if not bersih:
        raise ValueError(
            "Input masih kosong. Masukkan daftar angka suhu yang dipisahkan spasi."
        )

    if not re.fullmatch(POLA_REGEX, bersih):
        karakter_salah = sorted(set(re.findall(r"[^0-9 ]", bersih)))
        daftar_label = []
        for kar in karakter_salah:
            if kar == "\t":
                daftar_label.append("Tab")
            elif kar.isspace():
                daftar_label.append("Spasi-khusus")
            else:
                daftar_label.append(kar)

        raise ValueError(
            f"Karakter tidak valid terdeteksi: {' '.join(daftar_label)}\n"
            "Gunakan hanya angka (0-9) dan spasi."
        )

    return [int(item) for item in bersih.split()]


def urutkan_bubble(data_awal, naik=True):
    """Urutkan daftar angka memakai algoritma Bubble Sort secara manual."""
    hasil = data_awal.copy()
    panjang = len(hasil)
    total_pass = 0
    total_tukar = 0
    berhenti_awal = False
    jejak = []

    if panjang == 1:
        jejak.append((0, f"{hasil[0]}", 0, "Hanya 1 data, sudah terurut."))
        return hasil, total_pass, total_tukar, True, jejak

    for i in range(panjang - 1):
        ada_tukar = False
        tukar_pass = 0
        total_pass += 1

        for j in range(panjang - i - 1):
            kiri = hasil[j]
            kanan = hasil[j + 1]
            perlu_tukar = kiri > kanan if naik else kiri < kanan

            if perlu_tukar:
                hasil[j], hasil[j + 1] = kanan, kiri
                ada_tukar = True
                tukar_pass += 1
                total_tukar += 1

        if len(jejak) < BATAS_LOG:
            deret = "  ".join(str(x) for x in hasil)
            catatan = "sudah terurut (berhenti awal)" if not ada_tukar else ""
            jejak.append((total_pass, deret, tukar_pass, catatan))

        if not ada_tukar:
            berhenti_awal = True
            break

    return hasil, total_pass, total_tukar, berhenti_awal, jejak


def tentukan_kategori(suhu):
    """Kembalikan (label, warna_utama, warna_latar, kunci) berdasarkan °C."""
    if suhu < 20:
        return "Dingin", WARNA["dingin"], WARNA["dingin_bg"], "dingin"
    if suhu <= 26:
        return "Nyaman", WARNA["nyaman"], WARNA["nyaman_bg"], "nyaman"
    if suhu <= 30:
        return "Hangat", WARNA["hangat"], WARNA["hangat_bg"], "hangat"
    return "Panas", WARNA["panas"], WARNA["panas_bg"], "panas"


def hitung_ringkasan(data_urut):
    """Hitung min, maks, rata-rata, median, rentang, dan sebaran kategori."""
    if not data_urut:
        raise ValueError("Data suhu masih kosong.")

    suhu_min = data_urut[0]
    suhu_maks = data_urut[0]
    total = 0
    sebaran = {"dingin": 0, "nyaman": 0, "hangat": 0, "panas": 0}

    for nilai in data_urut:
        if nilai < suhu_min:
            suhu_min = nilai
        if nilai > suhu_maks:
            suhu_maks = nilai
        total += nilai

        _, _, _, kunci = tentukan_kategori(nilai)
        sebaran[kunci] += 1

    jumlah = len(data_urut)
    rata = total / jumlah
    tengah = jumlah // 2
    if jumlah % 2 == 1:
        median = float(data_urut[tengah])
    else:
        median = (data_urut[tengah - 1] + data_urut[tengah]) / 2

    return {
        "jumlah": jumlah,
        "min": suhu_min,
        "maks": suhu_maks,
        "rata": rata,
        "median": median,
        "rentang": suhu_maks - suhu_min,
        "sebaran": sebaran,
    }


def format_angka(nilai):
    """Tampilkan bilangan bulat tanpa akhiran .0."""
    if float(nilai).is_integer():
        return str(int(nilai))
    return f"{nilai:.1f}"


def hitung_batas_y(maks_nilai):
    """Cari batas atas sumbu Y yang kelipatannya mudah dibaca."""
    if maks_nilai <= 0:
        return 5
    if maks_nilai <= 50:
        langkah = 5
    elif maks_nilai <= 200:
        langkah = 20
    elif maks_nilai <= 1000:
        langkah = 100
    else:
        langkah = 500
    sisa = maks_nilai % langkah
    return maks_nilai if sisa == 0 else maks_nilai + (langkah - sisa)


# Helper gambar komponen
def gambar_kotak_bulat(cv, x1, y1, x2, y2, radius=12, isi="", garis="", tebal=1, tag=""):
    """Gambar persegi panjang bersudut bulat halus pada Canvas."""
    if x2 <= x1 or y2 <= y1:
        return None
    r = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
    titik = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1,
        x2, y1, x2, y1 + r, x2, y1 + r, x2, y2 - r,
        x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
        x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r,
        x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]
    opsi = {"smooth": True, "splinesteps": 24, "fill": isi, "outline": garis}
    if garis:
        opsi["width"] = tebal
    if tag:
        opsi["tags"] = tag
    return cv.create_polygon(titik, **opsi)


def gambar_batang_bulat(cv, x0, y0, x1, y1, radius, warna, tag=""):
    """Gambar batang grafik dengan sudut atas membulat dan alas rata."""
    tinggi = y1 - y0
    lebar = x1 - x0
    if lebar < 4 or tinggi < 6:
        return cv.create_rectangle(x0, y0, x1, y1, fill=warna, outline="", tags=tag)
    r = min(radius, lebar / 2, tinggi)
    item = gambar_kotak_bulat(cv, x0, y0, x1, y1, radius=r, isi=warna, tag=tag)
    # ratakan bagian bawah batang tepat di sumbu X
    cv.create_rectangle(x0, y1 - r, x1, y1, fill=warna, outline="", tags=tag)
    return item


def buat_ikon_aplikasi():
    """Buat ikon termometer 32x32 untuk title bar jendela."""
    ikon = tk.PhotoImage(width=32, height=32)
    ikon.put(WARNA["aksi"], to=(4, 0, 28, 32))
    ikon.put(WARNA["aksi"], to=(0, 4, 32, 28))
    ikon.put(WARNA["aksi"], to=(2, 2, 30, 30))
    ikon.put("#ffffff", to=(13, 6, 18, 22))
    ikon.put("#ffffff", to=(11, 19, 20, 26))
    ikon.put("#ffffff", to=(12, 18, 19, 27))
    ikon.put("#5eead4", to=(15, 13, 16, 22))
    ikon.put("#5eead4", to=(13, 21, 18, 25))
    ikon.put("#ffffff", to=(20, 9, 23, 10))
    ikon.put("#ffffff", to=(20, 13, 22, 14))
    ikon.put("#ffffff", to=(20, 17, 23, 18))
    return ikon


def gambar_strip_gradien(cv, lebar, tinggi, awal_hex, akhir_hex):
    """Gambar garis aksen gradien halus horizontal."""
    cv.delete("all")
    if lebar < 4:
        return
    r1, g1, b1 = int(awal_hex[1:3], 16), int(awal_hex[3:5], 16), int(awal_hex[5:7], 16)
    r2, g2, b2 = int(akhir_hex[1:3], 16), int(akhir_hex[3:5], 16), int(akhir_hex[5:7], 16)
    langkah = 36
    seg = lebar / langkah
    for i in range(langkah):
        t = i / (langkah - 1)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        cv.create_rectangle(
            i * seg, 0, (i + 1) * seg + 1, tinggi, fill=f"#{r:02x}{g:02x}{b:02x}", outline=""
        )


def gambar_ikon_kpi(cv, jenis, warna, warna_bg):
    """Gambar badge ikon pastel 32x32 di tiap kartu metrik."""
    gambar_kotak_bulat(cv, 0, 0, 31, 31, radius=9, isi=warna_bg)
    if jenis == "total":
        cv.create_line(10, 22, 10, 15, fill=warna, width=3, capstyle="round")
        cv.create_line(16, 22, 16, 10, fill=warna, width=3, capstyle="round")
        cv.create_line(22, 22, 22, 13, fill=warna, width=3, capstyle="round")
    elif jenis == "min":
        cv.create_line(16, 9, 16, 20, fill=warna, width=2.4, capstyle="round")
        cv.create_line(11, 16, 16, 21, 21, 16, fill=warna, width=2.4, capstyle="round", joinstyle="round")
        cv.create_line(10, 24, 22, 24, fill=warna, width=1.8, capstyle="round")
    elif jenis == "rata":
        cv.create_line(8, 16, 24, 16, fill=warna, width=1.8, dash=(2, 2))
        cv.create_oval(12, 12, 20, 20, fill=warna, outline=warna_bg, width=1.5)
    elif jenis == "maks":
        cv.create_line(16, 22, 16, 11, fill=warna, width=2.4, capstyle="round")
        cv.create_line(11, 15, 16, 10, 21, 15, fill=warna, width=2.4, capstyle="round", joinstyle="round")
        cv.create_line(10, 8, 22, 8, fill=warna, width=1.8, capstyle="round")


# Komponen custom
class KartuBulat(tk.Canvas):
    """Wadah kartu bersudut bulat dengan bayangan halus di bawahnya."""

    def __init__(
        self,
        induk,
        radius=14,
        pad_x=15,
        pad_y=13,
        warna_isi=None,
        warna_garis=None,
        warna_bayangan=None,
        bg_luar=None,
        expand=False,
        auto_lebar=False,
        tinggi_awal=64,
    ):
        bg_luar = bg_luar or induk.cget("bg")
        super().__init__(
            induk, bg=bg_luar, highlightthickness=0, bd=0, height=tinggi_awal
        )
        self.radius = radius
        self.pad_x = pad_x
        self.pad_y = pad_y
        self.warna_isi = warna_isi or WARNA["putih"]
        self.warna_garis = warna_garis if warna_garis is not None else WARNA["garis"]
        self.warna_bayangan = (
            warna_bayangan if warna_bayangan is not None else WARNA["bayangan"]
        )
        self.expand = expand
        self.auto_lebar = auto_lebar
        self._tinggi_akhir = tinggi_awal
        self._lebar_akhir = 0

        self.isi = tk.Frame(self, bg=self.warna_isi)
        self.win_id = self.create_window(pad_x, pad_y, window=self.isi, anchor="nw")

        self.bind("<Configure>", self._gambar_ulang)
        if not expand or auto_lebar:
            self.isi.bind("<Configure>", self._sesuaikan_ukuran)

    def _sesuaikan_ukuran(self, event):
        opsi = {}
        extra_bawah = 3 if self.warna_bayangan else 1
        if not self.expand:
            tinggi_baru = event.height + self.pad_y * 2 + extra_bawah
            if abs(tinggi_baru - self._tinggi_akhir) >= 1:
                self._tinggi_akhir = tinggi_baru
                opsi["height"] = tinggi_baru

        if self.auto_lebar:
            lebar_baru = event.width + self.pad_x * 2 + 2
            if abs(lebar_baru - self._lebar_akhir) >= 1:
                self._lebar_akhir = lebar_baru
                opsi["width"] = lebar_baru

        if opsi:
            self.configure(**opsi)

    def _gambar_ulang(self, _event=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 18 or h < 18:
            return

        self.delete("bg_kartu")
        offset_bawah = 4 if self.warna_bayangan else 2
        if self.warna_bayangan:
            gambar_kotak_bulat(
                self, 2, 4, w - 2, h - 1,
                radius=self.radius, isi=self.warna_bayangan, tag="bg_kartu",
            )
        gambar_kotak_bulat(
            self, 1, 1, w - 3, h - offset_bawah,
            radius=self.radius, isi=self.warna_isi,
            garis=self.warna_garis, tebal=1, tag="bg_kartu",
        )
        self.tag_lower("bg_kartu")

        opsi = {}
        if not self.auto_lebar:
            opsi["width"] = max(10, w - self.pad_x * 2 - 4)
        if self.expand:
            opsi["height"] = max(10, h - self.pad_y * 2 - offset_bawah - 1)
        if opsi:
            self.itemconfigure(self.win_id, **opsi)

    def atur_warna(self, warna_isi=None, warna_garis=None, warna_bayangan=None):
        if warna_isi is not None:
            self.warna_isi = warna_isi
            self.isi.configure(bg=warna_isi)
        if warna_garis is not None:
            self.warna_garis = warna_garis
        if warna_bayangan is not None:
            self.warna_bayangan = warna_bayangan
        self._gambar_ulang()


class TombolBulat(tk.Canvas):
    """Tombol berbentuk pill membulat dengan efek hover dan klik halus."""

    def __init__(
        self,
        induk,
        teks,
        perintah,
        warna_isi=None,
        warna_hover=None,
        warna_teks=None,
        warna_garis="",
        warna_bayangan="",
        radius=11,
        tinggi=36,
        pad_x=16,
        lebar=None,
        font=None,
        bg_luar=None,
    ):
        self.teks = teks
        self.perintah = perintah
        self.warna_isi = warna_isi or WARNA["putih"]
        self.warna_hover = warna_hover or WARNA["lembut"]
        self.warna_teks = warna_teks or WARNA["teks"]
        self.warna_garis = warna_garis
        self.warna_bayangan = warna_bayangan
        self.radius = radius
        self.font_teks = font or (FONT_UI, 9, "bold")
        self._hover = False
        self._ditekan = False

        lebar_ukur = tkfont.Font(font=self.font_teks).measure(teks)
        lebar_awal = lebar if lebar is not None else lebar_ukur + pad_x * 2
        bg_luar = bg_luar or induk.cget("bg")

        super().__init__(
            induk,
            width=lebar_awal,
            height=tinggi,
            bg=bg_luar,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.bind("<Configure>", lambda _e: self._gambar())
        self.bind("<Enter>", self._saat_masuk)
        self.bind("<Leave>", self._saat_keluar)
        self.bind("<ButtonPress-1>", self._saat_tekan)
        self.bind("<ButtonRelease-1>", self._saat_lepas)

    def _gambar(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10 or h < 10:
            return

        offset_y = 1 if self._ditekan else 0
        bawah = h - 3 if self.warna_bayangan else h - 2
        if self.warna_bayangan and not self._ditekan:
            gambar_kotak_bulat(
                self, 2, 3, w - 2, h - 1,
                radius=self.radius, isi=self.warna_bayangan,
            )

        bg = self.warna_hover if self._hover else self.warna_isi
        gambar_kotak_bulat(
            self, 1, 1 + offset_y, w - 2, bawah + offset_y,
            radius=self.radius, isi=bg, garis=self.warna_garis, tebal=1,
        )
        self.create_text(
            w / 2, (1 + bawah) / 2 + offset_y,
            text=self.teks, fill=self.warna_teks, font=self.font_teks,
        )

    def _saat_masuk(self, _e):
        self._hover = True
        self._gambar()

    def _saat_keluar(self, _e):
        self._hover = False
        self._ditekan = False
        self._gambar()

    def _saat_tekan(self, _e):
        self._ditekan = True
        self._gambar()

    def _saat_lepas(self, event):
        di_dalam = 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        self._ditekan = False
        self._gambar()
        if di_dalam and self.perintah:
            self.perintah()

    def atur_tampilan(
        self, teks=None, warna_isi=None, warna_hover=None, warna_teks=None,
        warna_garis=None, warna_bayangan=None, font=None,
    ):
        if teks is not None:
            self.teks = teks
        if warna_isi is not None:
            self.warna_isi = warna_isi
        if warna_hover is not None:
            self.warna_hover = warna_hover
        if warna_teks is not None:
            self.warna_teks = warna_teks
        if warna_garis is not None:
            self.warna_garis = warna_garis
        if warna_bayangan is not None:
            self.warna_bayangan = warna_bayangan
        if font is not None:
            self.font_teks = font
        self._gambar()

# Aplikasi utama
class ThermoTrackApp:
    def __init__(self, root):
        self.root = root
        self.data_asli = []
        self.data_urut = []
        self.ringkasan = None
        self.batang_info = []
        self.hover_idx = None

        self.urutan_naik = True
        self.tab_aktif = "ringkasan"
        self.teks_placeholder = "29 24 32 19 26 35 22 28"
        self.pakai_placeholder = True
        self.status_input_warna = WARNA["garis_kuat"]
        self.status_input_tebal = 1

        self.var_asli = tk.StringVar(value="-")
        self.var_urut = tk.StringVar(value="-")
        self.var_subjudul = tk.StringVar(
            value="Siap memvalidasi dan mengurutkan data suhu ruangan (°C)"
        )
        self.var_kpi = {}
        self.var_kpi_sub = {}
        self.var_log_info = {}
        self.widget_dist = {}
        self.tombol_tab = {}
        self.halaman = {}

        self.atur_jendela()
        self.atur_style()
        self.bangun_layout()
        self.pasang_placeholder()
        self.pilih_tab("ringkasan")

    def atur_jendela(self):
        self.root.title("ThermoTrack — Sistem Analisis Suhu Ruangan")
        lebar, tinggi = 1160, 730
        self.root.minsize(1020, 660)
        self.root.configure(bg=WARNA["latar"])

        try:
            self.ikon_app = buat_ikon_aplikasi()
            self.root.iconphoto(True, self.ikon_app)
        except Exception:
            pass

        self.root.update_idletasks()
        pos_x = (self.root.winfo_screenwidth() - lebar) // 2
        pos_y = max(14, (self.root.winfo_screenheight() - tinggi) // 2)
        self.root.geometry(f"{lebar}x{tinggi}+{pos_x}+{pos_y}")

    def atur_style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure(
            "Lab.Treeview",
            background=WARNA["putih"],
            fieldbackground=WARNA["putih"],
            foreground=WARNA["teks"],
            rowheight=34,
            borderwidth=0,
            relief="flat",
            font=(FONT_UI, 9),
        )
        style.configure(
            "Lab.Treeview.Heading",
            background=WARNA["lembut"],
            foreground=WARNA["teks_dua"],
            borderwidth=0,
            relief="flat",
            padding=(10, 9),
            font=(FONT_UI, 9, "bold"),
        )
        style.map("Lab.Treeview.Heading", background=[("active", WARNA["track"])])
        style.map(
            "Lab.Treeview",
            background=[("selected", WARNA["aksi_muda"])],
            foreground=[("selected", WARNA["teks"])],
        )

        style.configure(
            "Lab.Vertical.TScrollbar",
            background=WARNA["scroll_thumb"],
            troughcolor=WARNA["scroll_track"],
            bordercolor=WARNA["scroll_track"],
            lightcolor=WARNA["scroll_thumb"],
            darkcolor=WARNA["scroll_thumb"],
            arrowcolor=WARNA["teks_dua"],
            relief="flat",
            width=11,
        )
        style.map("Lab.Vertical.TScrollbar", background=[("active", WARNA["redup"])])

    def bangun_layout(self):
        akar = tk.Frame(self.root, bg=WARNA["latar"])
        akar.pack(fill="both", expand=True)

        self.bangun_sidebar(akar)
        tk.Frame(akar, bg=WARNA["garis"], width=1).pack(side="left", fill="y")
        self.bangun_workspace(akar)

    def bangun_sidebar(self, induk):
        wadah_side = tk.Frame(induk, bg=WARNA["putih"], width=316)
        wadah_side.pack(side="left", fill="y")
        wadah_side.pack_propagate(False)

        # strip gradien halus di tepi paling atas sidebar
        strip_atas = tk.Canvas(wadah_side, height=4, bg=WARNA["putih"], highlightthickness=0)
        strip_atas.pack(fill="x")
        strip_atas.bind(
            "<Configure>",
            lambda e: gambar_strip_gradien(strip_atas, e.width, 4, WARNA["aksi"], WARNA["dingin"]),
        )

        side = tk.Frame(wadah_side, bg=WARNA["putih"], padx=22, pady=18)
        side.pack(fill="both", expand=True)

        # header logo aplikasi
        brand = tk.Frame(side, bg=WARNA["putih"])
        brand.pack(fill="x", pady=(0, 16))

        logo = tk.Canvas(brand, width=44, height=44, bg=WARNA["putih"], highlightthickness=0)
        logo.pack(side="left", padx=(0, 12))
        self.gambar_logo(logo)

        blok_nama = tk.Frame(brand, bg=WARNA["putih"])
        blok_nama.pack(side="left")
        baris_nm = tk.Frame(blok_nama, bg=WARNA["putih"])
        baris_nm.pack(anchor="w")
        tk.Label(
            baris_nm, text="Thermo", font=(FONT_UI, 15, "bold"),
            fg=WARNA["teks"], bg=WARNA["putih"],
        ).pack(side="left")
        tk.Label(
            baris_nm, text="Track", font=(FONT_UI, 15, "bold"),
            fg=WARNA["aksi"], bg=WARNA["putih"],
        ).pack(side="left")
        tk.Label(
            blok_nama, text="Analisis & Urutan Suhu (°C)", font=(FONT_UI, 8),
            fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w")

        tk.Frame(side, bg=WARNA["garis"], height=1).pack(fill="x", pady=(0, 15))

        # input suhu membulat dengan tombol hapus cepat
        tk.Label(
            side, text="MASUKKAN DATA SUHU (°C)", font=(FONT_UI, 8, "bold"),
            fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(0, 6))

        self.cv_input = tk.Canvas(
            side, height=44, bg=WARNA["putih"], highlightthickness=0
        )
        self.cv_input.pack(fill="x")

        self.entry_suhu = tk.Entry(
            self.cv_input,
            font=(FONT_MONO, 11),
            bg=WARNA["lembut"],
            fg=WARNA["teks"],
            insertbackground=WARNA["aksi"],
            relief="flat",
            bd=0,
        )
        self.entry_win = self.cv_input.create_window(
            12, 22, window=self.entry_suhu, anchor="w"
        )
        self.clear_btn = tk.Label(
            self.cv_input,
            text="×",
            font=(FONT_UI, 13),
            fg=WARNA["redup"],
            bg=WARNA["lembut"],
            cursor="hand2",
        )
        self.clear_win = self.cv_input.create_window(
            252, 22, window=self.clear_btn, anchor="center"
        )
        self.clear_btn.bind("<Button-1>", lambda _e: self.hapus_kolom_input())
        self.clear_btn.bind("<Enter>", lambda _e: self.clear_btn.configure(fg=WARNA["error"]))
        self.clear_btn.bind("<Leave>", lambda _e: self.clear_btn.configure(fg=WARNA["redup"]))

        self.cv_input.bind("<Configure>", self._gambar_bingkai_input)
        self.entry_suhu.bind("<FocusIn>", self.saat_fokus)
        self.entry_suhu.bind("<FocusOut>", self.saat_keluar_fokus)
        self.entry_suhu.bind("<Return>", lambda _e: self.proses_data())

        tk.Label(
            side,
            text="Satu baris dipisah spasi • khusus angka 0-9",
            font=(FONT_UI, 8),
            fg=WARNA["redup"],
            bg=WARNA["putih"],
        ).pack(anchor="w", pady=(5, 14))

        # toggle arah pengurutan berbentuk pill
        tk.Label(
            side, text="ARAH PENGURUTAN", font=(FONT_UI, 8, "bold"),
            fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(0, 6))

        kartu_arah = KartuBulat(
            side, radius=11, pad_x=4, pad_y=4,
            warna_isi=WARNA["track"], warna_garis="", warna_bayangan="",
            bg_luar=WARNA["putih"], tinggi_awal=42,
        )
        kartu_arah.pack(fill="x", pady=(0, 14))
        kartu_arah.isi.columnconfigure(0, weight=1, uniform="arah")
        kartu_arah.isi.columnconfigure(1, weight=1, uniform="arah")

        self.btn_naik = TombolBulat(
            kartu_arah.isi, "Naik  ↑", lambda: self.atur_arah(True),
            radius=8, tinggi=32, bg_luar=WARNA["track"], font=(FONT_UI, 9, "bold"),
        )
        self.btn_naik.grid(row=0, column=0, sticky="ew", padx=(0, 2))

        self.btn_turun = TombolBulat(
            kartu_arah.isi, "Turun  ↓", lambda: self.atur_arah(False),
            radius=8, tinggi=32, bg_luar=WARNA["track"], font=(FONT_UI, 9),
        )
        self.btn_turun.grid(row=0, column=1, sticky="ew", padx=(2, 0))
        self.segarkan_toggle_arah()

        # tombol aksi utama & sekunder
        TombolBulat(
            side, "Analisis & Urutkan", self.proses_data,
            warna_isi=WARNA["aksi"], warna_hover=WARNA["aksi_hover"],
            warna_teks="#ffffff", warna_bayangan=WARNA["aksi_muda"],
            radius=12, tinggi=42, font=(FONT_UI, 10, "bold"),
            bg_luar=WARNA["putih"],
        ).pack(fill="x", pady=(0, 8))

        baris_btn2 = tk.Frame(side, bg=WARNA["putih"])
        baris_btn2.pack(fill="x", pady=(0, 16))
        baris_btn2.columnconfigure(0, weight=1, uniform="b2")
        baris_btn2.columnconfigure(1, weight=1, uniform="b2")

        TombolBulat(
            baris_btn2, "Contoh Data", self.isi_contoh,
            warna_isi=WARNA["putih"], warna_hover=WARNA["lembut"],
            warna_teks=WARNA["teks"], warna_garis=WARNA["garis_kuat"],
            radius=10, tinggi=34, font=(FONT_UI, 9), bg_luar=WARNA["putih"],
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        TombolBulat(
            baris_btn2, "Reset", self.reset_semua,
            warna_isi=WARNA["putih"], warna_hover=WARNA["error_bg"],
            warna_teks=WARNA["teks_dua"], warna_garis=WARNA["garis_kuat"],
            radius=10, tinggi=34, font=(FONT_UI, 9), bg_luar=WARNA["putih"],
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # preset cepat berbentuk chip pill
        tk.Label(
            side, text="CONTOH CEPAT", font=(FONT_UI, 8, "bold"),
            fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(0, 6))

        baris_preset = tk.Frame(side, bg=WARNA["putih"])
        baris_preset.pack(fill="x", pady=(0, 16))
        for idx, nama in enumerate(PRESET_DATA):
            baris_preset.columnconfigure(idx, weight=1, uniform="preset")
            jarak_r = 0 if idx == 2 else 5
            TombolBulat(
                baris_preset, nama, lambda n=nama: self.muat_preset(n),
                warna_isi=WARNA["lembut"], warna_hover=WARNA["aksi_muda"],
                warna_teks=WARNA["teks_dua"], warna_garis=WARNA["garis"],
                radius=14, tinggi=30, pad_x=6, font=(FONT_UI, 8, "bold"),
                bg_luar=WARNA["putih"],
            ).grid(row=0, column=idx, sticky="ew", padx=(0, jarak_r))

        # kartu status validasi
        self.kartu_status = KartuBulat(
            side, radius=12, pad_x=12, pad_y=10,
            warna_isi=WARNA["lembut"], warna_garis=WARNA["garis"],
            warna_bayangan="", bg_luar=WARNA["putih"], tinggi_awal=72,
        )
        self.kartu_status.pack(fill="x")

        baris_st = tk.Frame(self.kartu_status.isi, bg=WARNA["lembut"])
        baris_st.pack(fill="x")

        self.strip_status = tk.Canvas(
            baris_st, width=5, height=34, bg=WARNA["lembut"], highlightthickness=0
        )
        self.strip_status.pack(side="left", padx=(0, 10), pady=2)

        blok_st = tk.Frame(baris_st, bg=WARNA["lembut"])
        blok_st.pack(side="left", fill="both", expand=True)

        self.lbl_status_judul = tk.Label(
            blok_st, text="SIAP ANALISIS", font=(FONT_UI, 8, "bold"),
            fg=WARNA["aksi"], bg=WARNA["lembut"],
        )
        self.lbl_status_judul.pack(anchor="w")
        self.lbl_status_isi = tk.Label(
            blok_st,
            text="Ketik angka suhu atau pilih contoh cepat di atas.",
            font=(FONT_UI, 8), fg=WARNA["teks_dua"], bg=WARNA["lembut"],
            wraplength=220, justify="left",
        )
        self.lbl_status_isi.pack(anchor="w", pady=(2, 0))
        self._gambar_strip_status(WARNA["aksi"], WARNA["lembut"])

        # ruang fleksibel menuju legend bawah
        tk.Frame(side, bg=WARNA["putih"]).pack(fill="both", expand=True)
        tk.Frame(side, bg=WARNA["garis"], height=1).pack(fill="x", pady=(0, 12))

        tk.Label(
            side, text="SKALA KATEGORI", font=(FONT_UI, 8, "bold"),
            fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(0, 6))

        grid_skala = tk.Frame(side, bg=WARNA["putih"])
        grid_skala.pack(fill="x")
        skala = (
            ("Dingin", "<20°", WARNA["dingin"], WARNA["dingin_bg"]),
            ("Nyaman", "20–26°", WARNA["nyaman"], WARNA["nyaman_bg"]),
            ("Hangat", "27–30°", WARNA["hangat"], WARNA["hangat_bg"]),
            ("Panas", ">30°", WARNA["panas"], WARNA["panas_bg"]),
        )
        for i, (lbl, rent, wrn, bg_lbl) in enumerate(skala):
            r, c = divmod(i, 2)
            grid_skala.columnconfigure(c, weight=1, uniform="sk")
            chip = KartuBulat(
                grid_skala, radius=9, pad_x=8, pad_y=5,
                warna_isi=bg_lbl, warna_garis="", warna_bayangan="",
                bg_luar=WARNA["putih"], tinggi_awal=28,
            )
            chip.grid(row=r, column=c, sticky="ew", padx=(0 if c == 0 else 4, 0), pady=(0, 5))
            tk.Label(
                chip.isi, text=f"● {lbl}", font=(FONT_UI, 8, "bold"),
                fg=wrn, bg=bg_lbl,
            ).pack(side="left")
            tk.Label(
                chip.isi, text=rent, font=(FONT_MONO, 7),
                fg=wrn, bg=bg_lbl,
            ).pack(side="right")

        tk.Label(
            side, text="Bubble Sort  •  REGEX  •  Try-Except",
            font=(FONT_UI, 7), fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(8, 0))

    def gambar_logo(self, cv):
        gambar_kotak_bulat(cv, 1, 2, 43, 44, radius=13, isi=WARNA["aksi_muda"])
        gambar_kotak_bulat(cv, 1, 0, 43, 42, radius=13, isi=WARNA["aksi"])
        cv.create_line(20, 10, 20, 26, fill="#ffffff", width=6, capstyle="round")
        cv.create_oval(14, 22, 26, 34, fill="#ffffff", outline="")
        cv.create_line(20, 17, 20, 27, fill="#5eead4", width=3, capstyle="round")
        cv.create_oval(16.5, 24.5, 23.5, 31.5, fill="#5eead4", outline="")
        for y in (12, 16, 20):
            cv.create_line(26, y, 30, y, fill="#ffffff", width=1.5, capstyle="round")

    def _gambar_bingkai_input(self, _event=None):
        cv = self.cv_input
        w = cv.winfo_width()
        h = cv.winfo_height()
        if w < 40 or h < 20:
            return
        cv.delete("bingkai")
        gambar_kotak_bulat(
            cv, 1, 1, w - 2, h - 2, radius=11,
            isi=WARNA["lembut"], garis=self.status_input_warna,
            tebal=self.status_input_tebal, tag="bingkai",
        )
        cv.tag_lower("bingkai")
        cv.coords(self.entry_win, 12, h / 2)
        cv.itemconfigure(self.entry_win, width=max(20, w - 42))
        cv.coords(self.clear_win, w - 18, h / 2)

    def _gambar_strip_status(self, warna, bg_parent):
        self.strip_status.configure(bg=bg_parent)
        self.strip_status.delete("all")
        gambar_kotak_bulat(self.strip_status, 0, 0, 4, 34, radius=2, isi=warna)

    def bangun_workspace(self, induk):
        kanan = tk.Frame(induk, bg=WARNA["latar"], padx=24, pady=20)
        kanan.pack(side="left", fill="both", expand=True)

        # bilah atas: judul halaman + pill status & tombol salin
        topbar = tk.Frame(kanan, bg=WARNA["latar"])
        topbar.pack(fill="x", pady=(0, 14))

        kiri_top = tk.Frame(topbar, bg=WARNA["latar"])
        kiri_top.pack(side="left")

        tk.Label(
            kiri_top, text="Dashboard Analisis Suhu",
            font=(FONT_UI, 17, "bold"), fg=WARNA["teks"], bg=WARNA["latar"],
        ).pack(anchor="w")
        tk.Label(
            kiri_top, textvariable=self.var_subjudul,
            font=(FONT_UI, 9), fg=WARNA["redup"], bg=WARNA["latar"],
        ).pack(anchor="w", pady=(1, 0))

        kanan_top = tk.Frame(topbar, bg=WARNA["latar"])
        kanan_top.pack(side="right", anchor="center")

        self.badge_top = tk.Canvas(
            kanan_top, width=82, height=30, bg=WARNA["latar"], highlightthickness=0
        )
        self.badge_top.pack(side="left", padx=(0, 10))
        self.atur_badge_top("SIAP", WARNA["aksi"], WARNA["aksi_muda"])

        self.btn_salin = TombolBulat(
            kanan_top, "Salin Hasil", self.salin_hasil,
            warna_isi=WARNA["putih"], warna_hover=WARNA["aksi_lembut"],
            warna_teks=WARNA["teks"], warna_garis=WARNA["garis_kuat"],
            warna_bayangan=WARNA["bayangan"], radius=11, tinggi=36,
            lebar=114, font=(FONT_UI, 9, "bold"), bg_luar=WARNA["latar"],
        )
        self.btn_salin.pack(side="left")

        # switcher tab berbentuk track pill
        bar_tab = tk.Frame(kanan, bg=WARNA["latar"])
        bar_tab.pack(fill="x", pady=(0, 14))

        track_tab = KartuBulat(
            bar_tab, radius=13, pad_x=5, pad_y=5,
            warna_isi=WARNA["putih"], warna_garis=WARNA["garis"],
            warna_bayangan=WARNA["bayangan"], bg_luar=WARNA["latar"],
            auto_lebar=True, tinggi_awal=45,
        )
        track_tab.pack(side="left")

        daftar_tab = (
            ("ringkasan", "Ringkasan & Grafik"),
            ("tabel", "Tabel Perbandingan"),
            ("log", "Jejak Bubble Sort"),
        )
        for idx, (key, label) in enumerate(daftar_tab):
            btn = TombolBulat(
                track_tab.isi, label, lambda k=key: self.pilih_tab(k),
                radius=9, tinggi=32, pad_x=18, font=(FONT_UI, 9, "bold"),
                bg_luar=WARNA["putih"],
            )
            jarak = 0 if idx == 2 else 4
            btn.pack(side="left", padx=(0, jarak))
            self.tombol_tab[key] = btn

        self.wadah_halaman = tk.Frame(kanan, bg=WARNA["latar"])
        self.wadah_halaman.pack(fill="both", expand=True)

        self.halaman["ringkasan"] = self.buat_halaman_ringkasan(self.wadah_halaman)
        self.halaman["tabel"] = self.buat_halaman_tabel(self.wadah_halaman)
        self.halaman["log"] = self.buat_halaman_log(self.wadah_halaman)

    def atur_badge_top(self, teks, warna_fg, warna_bg):
        cv = self.badge_top
        cv.delete("all")
        gambar_kotak_bulat(cv, 1, 1, 81, 29, radius=14, isi=warna_bg)
        cv.create_text(41, 15, text=f"●  {teks}", fill=warna_fg, font=(FONT_UI, 8, "bold"))

    def buat_halaman_ringkasan(self, induk):
        hal = tk.Frame(induk, bg=WARNA["latar"])

        # 4 kartu KPI dengan ikon pastel
        grid_kpi = tk.Frame(hal, bg=WARNA["latar"])
        grid_kpi.pack(fill="x", pady=(0, 12))

        spec_kpi = (
            ("total", "Total Data", WARNA["aksi"], WARNA["aksi_muda"], "Menunggu input"),
            ("min", "Minimum", WARNA["dingin"], WARNA["dingin_bg"], "-"),
            ("rata", "Rata-rata", WARNA["nyaman"], WARNA["nyaman_bg"], "Median: -"),
            ("maks", "Maksimum", WARNA["panas"], WARNA["panas_bg"], "Rentang: -"),
        )
        for idx, (key, judul, warna, wrn_bg, sub) in enumerate(spec_kpi):
            grid_kpi.columnconfigure(idx, weight=1, uniform="kpi")
            kartu = KartuBulat(
                grid_kpi, radius=14, pad_x=15, pad_y=12,
                bg_luar=WARNA["latar"], tinggi_awal=96,
            )
            jarak_r = 0 if idx == 3 else 12
            kartu.grid(row=0, column=idx, sticky="nsew", padx=(0, jarak_r))

            baris_atas = tk.Frame(kartu.isi, bg=WARNA["putih"])
            baris_atas.pack(fill="x")

            ikon_cv = tk.Canvas(
                baris_atas, width=32, height=32, bg=WARNA["putih"], highlightthickness=0
            )
            ikon_cv.pack(side="left", padx=(0, 9))
            gambar_ikon_kpi(ikon_cv, key, warna, wrn_bg)

            blok_txt = tk.Frame(baris_atas, bg=WARNA["putih"])
            blok_txt.pack(side="left", fill="x")
            tk.Label(
                blok_txt, text=judul, font=(FONT_UI, 8, "bold"),
                fg=WARNA["redup"], bg=WARNA["putih"],
            ).pack(anchor="w")

            var_val = tk.StringVar(value="-")
            var_sub = tk.StringVar(value=sub)
            self.var_kpi[key] = var_val
            self.var_kpi_sub[key] = var_sub

            tk.Label(
                blok_txt, textvariable=var_val, font=(FONT_UI, 17, "bold"),
                fg=WARNA["teks"], bg=WARNA["putih"],
            ).pack(anchor="w")

            tk.Label(
                kartu.isi, textvariable=var_sub, font=(FONT_UI, 8),
                fg=warna, bg=WARNA["putih"],
            ).pack(anchor="w", pady=(6, 0))

        # kartu perbandingan deret asli dan terurut
        kartu_deret = KartuBulat(
            hal, radius=14, pad_x=16, pad_y=11,
            bg_luar=WARNA["latar"], tinggi_awal=86,
        )
        kartu_deret.pack(fill="x", pady=(0, 12))

        for label, var_teks, warna_bg, warna_fg, tebal in (
            ("Data Asli", self.var_asli, WARNA["lembut"], WARNA["teks_dua"], "normal"),
            ("Bubble Sort", self.var_urut, WARNA["aksi_lembut"], WARNA["aksi_hover"], "bold"),
        ):
            bar = tk.Frame(kartu_deret.isi, bg=WARNA["putih"])
            bar.pack(fill="x", pady=3)

            tk.Label(
                bar, text=label, font=(FONT_UI, 9, "bold"),
                fg=WARNA["teks_dua"], bg=WARNA["putih"], width=11, anchor="w",
            ).pack(side="left")

            wadah_pill = KartuBulat(
                bar, radius=9, pad_x=10, pad_y=4,
                warna_isi=warna_bg, warna_garis=WARNA["garis"], warna_bayangan="",
                bg_luar=WARNA["putih"], tinggi_awal=30,
            )
            wadah_pill.pack(side="left", fill="x", expand=True)

            tk.Entry(
                wadah_pill.isi,
                textvariable=var_teks,
                state="readonly",
                readonlybackground=warna_bg,
                fg=warna_fg,
                font=(FONT_MONO, 10, tebal),
                relief="flat",
                bd=0,
            ).pack(fill="x")

        # area bawah: grafik besar (kiri) + termometer & distribusi (kanan)
        bawah = tk.Frame(hal, bg=WARNA["latar"])
        bawah.pack(fill="both", expand=True)
        bawah.columnconfigure(0, weight=65, uniform="bwh")
        bawah.columnconfigure(1, weight=35, uniform="bwh")
        bawah.rowconfigure(0, weight=1)

        kartu_grafik = KartuBulat(
            bawah, radius=16, pad_x=16, pad_y=14,
            bg_luar=WARNA["latar"], expand=True, tinggi_awal=260,
        )
        kartu_grafik.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        kepala_g = tk.Frame(kartu_grafik.isi, bg=WARNA["putih"])
        kepala_g.pack(fill="x", pady=(0, 8))
        tk.Label(
            kepala_g, text="Grafik Batang Suhu Terurut (°C)",
            font=(FONT_UI, 10, "bold"), fg=WARNA["teks"], bg=WARNA["putih"],
        ).pack(side="left")
        tk.Label(
            kepala_g, text="Hover batang untuk detail",
            font=(FONT_UI, 8), fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(side="right")

        self.canvas_grafik = tk.Canvas(
            kartu_grafik.isi, bg=WARNA["putih"], highlightthickness=0, height=200
        )
        self.canvas_grafik.pack(fill="both", expand=True)
        self.canvas_grafik.bind("<Configure>", lambda _e: self.gambar_grafik())
        self.canvas_grafik.bind("<Motion>", self.saat_hover_grafik)
        self.canvas_grafik.bind("<Leave>", self.hapus_tooltip)

        kartu_kanan = KartuBulat(
            bawah, radius=16, pad_x=16, pad_y=14,
            bg_luar=WARNA["latar"], expand=True, tinggi_awal=260,
        )
        kartu_kanan.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        tk.Label(
            kartu_kanan.isi, text="Rentang Termal & Distribusi",
            font=(FONT_UI, 10, "bold"), fg=WARNA["teks"], bg=WARNA["putih"],
        ).pack(anchor="w")
        tk.Label(
            kartu_kanan.isi, text="Posisi rata-rata terhadap skala suhu",
            font=(FONT_UI, 8), fg=WARNA["redup"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(0, 6))

        self.canvas_termo = tk.Canvas(
            kartu_kanan.isi, bg=WARNA["putih"], highlightthickness=0, height=62
        )
        self.canvas_termo.pack(fill="x", pady=(0, 8))
        self.canvas_termo.bind("<Configure>", lambda _e: self.gambar_termometer())

        tk.Frame(kartu_kanan.isi, bg=WARNA["garis"], height=1).pack(fill="x", pady=(0, 10))

        for key, nama, warna in (
            ("dingin", "Dingin", WARNA["dingin"]),
            ("nyaman", "Nyaman", WARNA["nyaman"]),
            ("hangat", "Hangat", WARNA["hangat"]),
            ("panas", "Panas", WARNA["panas"]),
        ):
            blok = tk.Frame(kartu_kanan.isi, bg=WARNA["putih"])
            blok.pack(fill="x", pady=5)

            baris_txt = tk.Frame(blok, bg=WARNA["putih"])
            baris_txt.pack(fill="x", pady=(0, 3))
            tk.Label(
                baris_txt, text=nama, font=(FONT_UI, 8, "bold"),
                fg=WARNA["teks"], bg=WARNA["putih"],
            ).pack(side="left")

            lbl_jml = tk.Label(
                baris_txt, text="0 (0%)", font=(FONT_MONO, 8),
                fg=WARNA["redup"], bg=WARNA["putih"],
            )
            lbl_jml.pack(side="right")

            bar_cv = tk.Canvas(
                blok, height=10, bg=WARNA["putih"], highlightthickness=0
            )
            bar_cv.pack(fill="x")
            bar_cv.bind("<Configure>", lambda _e: self.gambar_distribusi())
            self.widget_dist[key] = (lbl_jml, bar_cv, warna)

        tk.Frame(kartu_kanan.isi, bg=WARNA["putih"]).pack(fill="both", expand=True)
        self.lbl_info_sort = tk.Label(
            kartu_kanan.isi, text="Pass: -  •  Pertukaran: -",
            font=(FONT_MONO, 8), fg=WARNA["teks_dua"], bg=WARNA["putih"],
        )
        self.lbl_info_sort.pack(anchor="w", pady=(6, 0))

        return hal

    def buat_halaman_tabel(self, induk):
        hal = KartuBulat(
            induk, radius=16, pad_x=18, pad_y=16,
            bg_luar=WARNA["latar"], expand=True, tinggi_awal=420,
        )

        header = tk.Frame(hal.isi, bg=WARNA["putih"])
        header.pack(fill="x", pady=(0, 12))
        tk.Label(
            header, text="Perbandingan Suhu Sebelum & Sesudah Pengurutan",
            font=(FONT_UI, 11, "bold"), fg=WARNA["teks"], bg=WARNA["putih"],
        ).pack(side="left")

        pill_jml = KartuBulat(
            header, radius=11, pad_x=10, pad_y=4,
            warna_isi=WARNA["aksi_lembut"], warna_garis="", warna_bayangan="",
            bg_luar=WARNA["putih"], auto_lebar=True, tinggi_awal=26,
        )
        pill_jml.pack(side="right")
        self.lbl_jumlah_baris = tk.Label(
            pill_jml.isi, text="0 baris data", font=(FONT_UI, 8, "bold"),
            fg=WARNA["aksi"], bg=WARNA["aksi_lembut"],
        )
        self.lbl_jumlah_baris.pack()

        wadah_tabel = tk.Frame(
            hal.isi, bg=WARNA["putih"],
            highlightbackground=WARNA["garis"], highlightthickness=1,
        )
        wadah_tabel.pack(fill="both", expand=True)

        kolom = ("no", "awal", "urut", "selisih", "kategori")
        self.tabel = ttk.Treeview(
            wadah_tabel, columns=kolom, show="headings", style="Lab.Treeview"
        )
        self.tabel.heading("no", text="No")
        self.tabel.heading("awal", text="Suhu Awal (°C)")
        self.tabel.heading("urut", text="Terurut (°C)")
        self.tabel.heading("selisih", text="Selisih dr Rata²")
        self.tabel.heading("kategori", text="Kategori Ruangan")

        self.tabel.column("no", width=55, anchor="center", stretch=False)
        self.tabel.column("awal", width=130, anchor="center")
        self.tabel.column("urut", width=130, anchor="center")
        self.tabel.column("selisih", width=140, anchor="center")
        self.tabel.column("kategori", width=160, anchor="center")

        for key in ("dingin", "nyaman", "hangat", "panas"):
            self.tabel.tag_configure(
                f"{key}_genap", background=WARNA["putih"], foreground=WARNA[key]
            )
            self.tabel.tag_configure(
                f"{key}_ganjil", background=WARNA["lembut"], foreground=WARNA[key]
            )

        scroll = ttk.Scrollbar(
            wadah_tabel, orient="vertical", command=self.tabel.yview,
            style="Lab.Vertical.TScrollbar",
        )
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        return hal

    def buat_halaman_log(self, induk):
        hal = tk.Frame(induk, bg=WARNA["latar"])

        strip = tk.Frame(hal, bg=WARNA["latar"])
        strip.pack(fill="x", pady=(0, 12))

        for idx, (key, label, warna) in enumerate(
            (
                ("arah", "Arah Sort", WARNA["aksi"]),
                ("pass", "Total Pass", WARNA["dingin"]),
                ("tukar", "Total Tukar", WARNA["hangat"]),
                ("optimasi", "Optimasi", WARNA["nyaman"]),
            )
        ):
            strip.columnconfigure(idx, weight=1, uniform="logstat")
            kartu = KartuBulat(
                strip, radius=13, pad_x=14, pad_y=10,
                bg_luar=WARNA["latar"], tinggi_awal=66,
            )
            kartu.grid(row=0, column=idx, sticky="ew", padx=(0, 0 if idx == 3 else 10))

            tk.Label(
                kartu.isi, text=label, font=(FONT_UI, 8),
                fg=WARNA["redup"], bg=WARNA["putih"],
            ).pack(anchor="w")

            var_i = tk.StringVar(value="-")
            self.var_log_info[key] = var_i
            tk.Label(
                kartu.isi, textvariable=var_i, font=(FONT_UI, 12, "bold"),
                fg=warna, bg=WARNA["putih"],
            ).pack(anchor="w", pady=(1, 0))

        kartu_log = KartuBulat(
            hal, radius=16, pad_x=16, pad_y=14,
            bg_luar=WARNA["latar"], expand=True, tinggi_awal=320,
        )
        kartu_log.pack(fill="both", expand=True)

        tk.Label(
            kartu_log.isi, text="Catatan Iterasi Tiap Pass (Bubble Sort)",
            font=(FONT_UI, 10, "bold"), fg=WARNA["teks"], bg=WARNA["putih"],
        ).pack(anchor="w", pady=(0, 8))

        wadah_teks = tk.Frame(
            kartu_log.isi, bg=WARNA["lembut"],
            highlightbackground=WARNA["garis"], highlightthickness=1,
        )
        wadah_teks.pack(fill="both", expand=True)

        self.kotak_log = tk.Text(
            wadah_teks, bg=WARNA["lembut"], fg=WARNA["teks"],
            font=(FONT_MONO, 9), relief="flat", bd=0,
            wrap="none", padx=14, pady=12, state="disabled",
        )
        self.kotak_log.tag_configure(
            "pass", foreground=WARNA["aksi"], font=(FONT_MONO, 9, "bold")
        )
        self.kotak_log.tag_configure("meta", foreground=WARNA["redup"])
        self.kotak_log.tag_configure(
            "stop", foreground=WARNA["ok"], font=(FONT_MONO, 9, "bold")
        )

        scroll = ttk.Scrollbar(
            wadah_teks, orient="vertical", command=self.kotak_log.yview,
            style="Lab.Vertical.TScrollbar",
        )
        self.kotak_log.configure(yscrollcommand=scroll.set)
        self.kotak_log.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        return hal

    # Tab & toggle
    def pilih_tab(self, nama_tab):
        self.tab_aktif = nama_tab
        for key, widget in self.halaman.items():
            if key == nama_tab:
                widget.pack(fill="both", expand=True)
                self.tombol_tab[key].atur_tampilan(
                    warna_isi=WARNA["aksi"],
                    warna_hover=WARNA["aksi_hover"],
                    warna_teks="#ffffff",
                    warna_garis="",
                )
            else:
                widget.pack_forget()
                self.tombol_tab[key].atur_tampilan(
                    warna_isi=WARNA["putih"],
                    warna_hover=WARNA["lembut"],
                    warna_teks=WARNA["redup"],
                    warna_garis="",
                )

        if nama_tab == "ringkasan":
            self.root.after_idle(self.gambar_grafik)
            self.root.after_idle(self.gambar_termometer)
            self.root.after_idle(self.gambar_distribusi)

    def atur_arah(self, naik):
        self.urutan_naik = naik
        self.segarkan_toggle_arah()
        if self.data_asli:
            self.jalankan_analisis()

    def segarkan_toggle_arah(self):
        if self.urutan_naik:
            self.btn_naik.atur_tampilan(
                warna_isi=WARNA["putih"], warna_hover=WARNA["putih"],
                warna_teks=WARNA["aksi"], warna_bayangan=WARNA["bayangan"],
                font=(FONT_UI, 9, "bold"),
            )
            self.btn_turun.atur_tampilan(
                warna_isi=WARNA["track"], warna_hover=WARNA["garis"],
                warna_teks=WARNA["redup"], warna_bayangan="",
                font=(FONT_UI, 9),
            )
        else:
            self.btn_turun.atur_tampilan(
                warna_isi=WARNA["putih"], warna_hover=WARNA["putih"],
                warna_teks=WARNA["aksi"], warna_bayangan=WARNA["bayangan"],
                font=(FONT_UI, 9, "bold"),
            )
            self.btn_naik.atur_tampilan(
                warna_isi=WARNA["track"], warna_hover=WARNA["garis"],
                warna_teks=WARNA["redup"], warna_bayangan="",
                font=(FONT_UI, 9),
            )

    # Interaksi input
    def pasang_placeholder(self):
        self.pakai_placeholder = True
        self.entry_suhu.delete(0, tk.END)
        self.entry_suhu.insert(0, self.teks_placeholder)
        self.entry_suhu.configure(fg=WARNA["redup"])

    def saat_fokus(self, _event):
        self.status_input_warna = WARNA["aksi"]
        self.status_input_tebal = 2
        self._gambar_bingkai_input()
        if self.pakai_placeholder:
            self.entry_suhu.delete(0, tk.END)
            self.entry_suhu.configure(fg=WARNA["teks"])
            self.pakai_placeholder = False

    def saat_keluar_fokus(self, _event):
        self.status_input_warna = WARNA["garis_kuat"]
        self.status_input_tebal = 1
        self._gambar_bingkai_input()
        if not self.entry_suhu.get().strip():
            self.pasang_placeholder()

    def hapus_kolom_input(self):
        self.pakai_placeholder = False
        self.entry_suhu.delete(0, tk.END)
        self.entry_suhu.configure(fg=WARNA["teks"])
        self.entry_suhu.focus_set()

    # Validasi, sorting, dan render hasil
    def proses_data(self):
        mentah = "" if self.pakai_placeholder else self.entry_suhu.get()

        try:
            angka = validasi_suhu(mentah)
        except ValueError as err:
            pesan_pendek = str(err).replace("\n", " ")
            self.perbarui_status("ERROR", pesan_pendek, "error")
            self.status_input_warna = WARNA["error"]
            self.status_input_tebal = 2
            self._gambar_bingkai_input()
            messagebox.showerror("Input Tidak Valid — ThermoTrack", str(err))
            self.entry_suhu.focus_set()
            if not self.pakai_placeholder:
                self.entry_suhu.selection_range(0, tk.END)
            return
        except Exception as err:
            self.perbarui_status("ERROR", f"Kendala sistem: {err}", "error")
            messagebox.showerror("Kesalahan Sistem", str(err))
            self.entry_suhu.focus_set()
            return

        self.status_input_warna = WARNA["aksi"]
        self.status_input_tebal = 1
        self._gambar_bingkai_input()
        self.data_asli = angka
        self.jalankan_analisis()

    def jalankan_analisis(self):
        label_arah = "Naik (ASC)" if self.urutan_naik else "Turun (DESC)"

        try:
            hasil, jml_pass, jml_tukar, awal, jejak = urutkan_bubble(
                self.data_asli, naik=self.urutan_naik
            )
            stats = hitung_ringkasan(hasil)
        except Exception as err:
            self.perbarui_status("ERROR", f"Gagal memproses: {err}", "error")
            messagebox.showerror("Kesalahan Analisis", str(err))
            return

        self.data_urut = hasil
        self.ringkasan = stats

        self.var_asli.set("  ".join(str(x) for x in self.data_asli))
        self.var_urut.set("  ".join(str(x) for x in hasil))
        self.var_subjudul.set(
            f"{stats['jumlah']} data suhu diurutkan {label_arah} • {jml_pass} pass, {jml_tukar} pertukaran"
        )

        # update KPI
        self.var_kpi["total"].set(f"{stats['jumlah']}")
        self.var_kpi_sub["total"].set(f"Pembacaan • {label_arah}")

        kat_min, _, _, _ = tentukan_kategori(stats["min"])
        self.var_kpi["min"].set(f"{stats['min']}°C")
        self.var_kpi_sub["min"].set(f"Kategori: {kat_min}")

        self.var_kpi["rata"].set(f"{stats['rata']:.1f}°C")
        self.var_kpi_sub["rata"].set(f"Median: {format_angka(stats['median'])}°C")

        kat_maks, _, _, _ = tentukan_kategori(stats["maks"])
        self.var_kpi["maks"].set(f"{stats['maks']}°C")
        self.var_kpi_sub["maks"].set(f"Rentang: {stats['rentang']}°C ({kat_maks})")

        self.lbl_info_sort.configure(text=f"Pass: {jml_pass}  •  Pertukaran: {jml_tukar}")

        # update tabel
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)

        rata = stats["rata"]
        for no, (suhu_awal, suhu_urut) in enumerate(zip(self.data_asli, hasil), start=1):
            label_kat, _, _, kunci = tentukan_kategori(suhu_urut)
            selisih = suhu_urut - rata
            teks_selisih = "Rata-rata" if abs(selisih) < 0.05 else f"{selisih:+.1f}°C"
            paritas = "genap" if no % 2 == 0 else "ganjil"
            self.tabel.insert(
                "",
                "end",
                values=(no, f"{suhu_awal}°C", f"{suhu_urut}°C", teks_selisih, f"● {label_kat}"),
                tags=(f"{kunci}_{paritas}",),
            )
        self.lbl_jumlah_baris.configure(text=f"{stats['jumlah']} baris data")

        # update log
        self.var_log_info["arah"].set(label_arah)
        self.var_log_info["pass"].set(f"{jml_pass} pass")
        self.var_log_info["tukar"].set(f"{jml_tukar} tukar")
        self.var_log_info["optimasi"].set("Berhenti Awal" if awal else "Penuh")
        self.tulis_log(jejak, jml_pass)

        # update seluruh grafik
        self.gambar_grafik()
        self.gambar_termometer()
        self.gambar_distribusi()
        self.perbarui_status(
            "VALID",
            f"{stats['jumlah']} suhu berhasil diurutkan ({label_arah}) dalam {jml_pass} pass.",
            "ok",
        )

    def tulis_log(self, jejak, total_pass):
        self.kotak_log.configure(state="normal")
        self.kotak_log.delete("1.0", tk.END)

        if not jejak:
            self.kotak_log.insert(
                tk.END,
                "Belum ada jejak iterasi. Masukkan data suhu terlebih dahulu.\n",
                "meta",
            )
        else:
            for no_pass, deret, tukar, catatan in jejak:
                if no_pass == 0:
                    self.kotak_log.insert(tk.END, f"{catatan} ({deret}°C)\n", "stop")
                    continue
                self.kotak_log.insert(tk.END, f"Pass {no_pass:>2}  ", "pass")
                self.kotak_log.insert(tk.END, f"|  {deret}  ")
                self.kotak_log.insert(tk.END, f"({tukar} tukar)\n", "meta")
                if catatan:
                    self.kotak_log.insert(tk.END, f"         -> {catatan}\n", "stop")

            if total_pass > BATAS_LOG:
                sisa = total_pass - BATAS_LOG
                self.kotak_log.insert(
                    tk.END,
                    f"\n... ({sisa} pass lainnya diringkas agar tampilan tetap ringan)\n",
                    "meta",
                )

        self.kotak_log.configure(state="disabled")

    def perbarui_status(self, judul, pesan, mode="siap"):
        if mode == "ok":
            bg, aksen, badge_bg = WARNA["ok_bg"], WARNA["ok"], WARNA["nyaman_bg"]
            teks_judul = "DATA VALID"
            badge_teks = "VALID"
        elif mode == "error":
            bg, aksen, badge_bg = WARNA["error_bg"], WARNA["error"], WARNA["panas_bg"]
            teks_judul = "INPUT DITOLAK"
            badge_teks = "ERROR"
        else:
            bg, aksen, badge_bg = WARNA["lembut"], WARNA["aksi"], WARNA["aksi_muda"]
            teks_judul = "SIAP ANALISIS"
            badge_teks = "SIAP"

        self.kartu_status.atur_warna(warna_isi=bg, warna_garis=WARNA["garis"])
        self.strip_status.master.configure(bg=bg)
        self.lbl_status_judul.master.configure(bg=bg)
        self.lbl_status_judul.configure(text=teks_judul, fg=aksen, bg=bg)
        self.lbl_status_isi.configure(text=pesan, bg=bg)
        self._gambar_strip_status(aksen, bg)
        self.atur_badge_top(badge_teks, aksen, badge_bg)

    # Visualisasi grafik & termometer
    def gambar_grafik(self):
        cv = self.canvas_grafik
        cv.delete("all")
        self.batang_info = []
        self.hover_idx = None

        lebar = cv.winfo_width()
        tinggi = cv.winfo_height()
        if lebar < 80 or tinggi < 80:
            return

        pad_kiri, pad_kanan = 42, 14
        pad_atas, pad_bawah = 28, 28
        area_w = max(10, lebar - pad_kiri - pad_kanan)
        area_h = max(10, tinggi - pad_atas - pad_bawah)
        dasar_y = pad_atas + area_h

        # tampilan awal saat belum ada data
        if not self.data_urut:
            contoh = (0.30, 0.48, 0.38, 0.65, 0.52, 0.78, 0.45, 0.60, 0.70)
            celah = 12
            l_bar = max(6, (area_w - celah * (len(contoh) + 1)) / len(contoh))
            for i, rasio in enumerate(contoh):
                x0 = pad_kiri + celah + i * (l_bar + celah)
                y0 = dasar_y - (area_h * rasio * 0.72)
                warna_g = WARNA["aksi_muda"] if i == 5 else WARNA["ghost"]
                gambar_batang_bulat(cv, x0, y0, x0 + l_bar, dasar_y, 7, warna_g)

            cv.create_line(pad_kiri, dasar_y, pad_kiri + area_w, dasar_y, fill=WARNA["garis"])
            cv.create_text(
                lebar / 2, tinggi / 2 - 8,
                text="Belum ada grafik suhu",
                fill=WARNA["teks_dua"], font=(FONT_UI, 10, "bold"),
            )
            cv.create_text(
                lebar / 2, tinggi / 2 + 12,
                text="Masukkan angka di panel kiri atau klik 'Contoh Data'",
                fill=WARNA["redup"], font=(FONT_UI, 8),
            )
            return

        maks = self.data_urut[0]
        for nilai in self.data_urut:
            if nilai > maks:
                maks = nilai
        batas_y = hitung_batas_y(maks)

        for step in range(5):
            rasio = step / 4
            y = pad_atas + area_h * (1 - rasio)
            cv.create_line(
                pad_kiri, y, pad_kiri + area_w, y,
                fill=WARNA["garis"], dash=(3, 4) if step > 0 else (), width=1,
            )
            cv.create_text(
                pad_kiri - 8, y, text=format_angka(batas_y * rasio),
                fill=WARNA["redup"], font=(FONT_MONO, 8), anchor="e",
            )

        jumlah = len(self.data_urut)
        celah = max(3, min(14, int(area_w / max(jumlah * 4, 1))))
        lebar_bar = (area_w - celah * (jumlah + 1)) / jumlah
        if lebar_bar < 2:
            lebar_bar = 2
            celah = 0

        radius_bar = min(7, lebar_bar / 2)
        for idx, nilai in enumerate(self.data_urut):
            x0 = pad_kiri + celah + idx * (lebar_bar + celah)
            x1 = x0 + lebar_bar
            tinggi_bar = max(3, (nilai / batas_y) * area_h)
            y0 = dasar_y - tinggi_bar
            label_kat, warna, warna_bg, _ = tentukan_kategori(nilai)

            gambar_batang_bulat(cv, x0, y0, x1, dasar_y, radius_bar, warna, tag="batang")
            self.batang_info.append(
                {
                    "x0": x0, "x1": x1, "atas": pad_atas, "dasar": dasar_y,
                    "idx": idx + 1, "nilai": nilai, "kat": label_kat,
                    "warna": warna, "warna_bg": warna_bg,
                }
            )

            if lebar_bar >= 20:
                cx = (x0 + x1) / 2
                cv.create_text(
                    cx, y0 - 10, text=str(nilai),
                    fill=WARNA["teks"], font=(FONT_MONO, 8, "bold"),
                )
                cv.create_text(
                    cx, dasar_y + 13, text=f"#{idx + 1}",
                    fill=WARNA["redup"], font=(FONT_MONO, 7),
                )

        if self.ringkasan:
            rata = self.ringkasan["rata"]
            y_rata = dasar_y - (rata / batas_y) * area_h
            cv.create_line(
                pad_kiri, y_rata, pad_kiri + area_w, y_rata,
                fill=WARNA["teks"], dash=(5, 4), width=1.2,
            )
            bx0, by0 = pad_kiri + 6, max(4, y_rata - 21)
            gambar_kotak_bulat(
                cv, bx0, by0, bx0 + 88, by0 + 18, radius=9, isi=WARNA["teks"]
            )
            cv.create_text(
                bx0 + 44, by0 + 9, text=f"Rata² {rata:.1f}°C",
                fill="#ffffff", font=(FONT_UI, 7, "bold"),
            )

        cv.create_line(pad_kiri, dasar_y, pad_kiri + area_w, dasar_y, fill=WARNA["garis_kuat"])

    def saat_hover_grafik(self, event):
        if not self.batang_info:
            return

        target = None
        for info in self.batang_info:
            if info["x0"] <= event.x <= info["x1"] and info["atas"] <= event.y <= info["dasar"]:
                target = info
                break

        if not target:
            self.hapus_tooltip()
            return

        cv = self.canvas_grafik
        if self.hover_idx != target["idx"]:
            cv.delete("hover_bg")
            gambar_kotak_bulat(
                cv, target["x0"] - 4, target["atas"],
                target["x1"] + 4, target["dasar"],
                radius=8, isi=target["warna_bg"], tag="hover_bg",
            )
            cv.tag_lower("hover_bg")
            self.hover_idx = target["idx"]

        cv.delete("tooltip")
        teks_tip = f"#{target['idx']}  •  {target['nilai']}°C  ({target['kat']})"
        lebar_tip = max(126, len(teks_tip) * 6 + 18)
        tinggi_tip = 28

        tx = event.x + 14
        ty = event.y - tinggi_tip - 10
        if tx + lebar_tip > cv.winfo_width() - 8:
            tx = event.x - lebar_tip - 14
        if tx < 8:
            tx = 8
        if ty < 8:
            ty = event.y + 14

        gambar_kotak_bulat(
            cv, tx, ty, tx + lebar_tip, ty + tinggi_tip,
            radius=9, isi=WARNA["teks"], tag="tooltip",
        )
        cv.create_text(
            tx + lebar_tip / 2, ty + tinggi_tip / 2,
            text=teks_tip, fill="#ffffff", font=(FONT_UI, 8, "bold"), tags="tooltip",
        )

    def hapus_tooltip(self, _event=None):
        self.canvas_grafik.delete("tooltip")
        self.canvas_grafik.delete("hover_bg")
        self.hover_idx = None

    def gambar_termometer(self):
        """Gambar indikator skala termal horizontal (min, rata-rata, maks)."""
        cv = self.canvas_termo
        cv.delete("all")
        lebar = cv.winfo_width()
        if lebar < 80:
            return

        x0, x1 = 10, lebar - 10
        panjang = x1 - x0
        y_bar = 30

        maks_data = self.ringkasan["maks"] if self.ringkasan else 40
        batas_atas = max(40, ((maks_data // 10) + 1) * 10)

        def ke_x(nilai):
            rasio = max(0.0, min(1.0, nilai / batas_atas))
            return x0 + rasio * panjang

        # background kapsul skala
        gambar_kotak_bulat(cv, x0, y_bar, x1, y_bar + 10, radius=5, isi=WARNA["track"])

        # segmen warna kategori
        segmen = (
            (0, min(20, batas_atas), WARNA["dingin_bg"]),
            (20, min(26, batas_atas), WARNA["nyaman_bg"]),
            (26, min(30, batas_atas), WARNA["hangat_bg"]),
            (30, batas_atas, WARNA["panas_bg"]),
        )
        for a, b, wrn in segmen:
            if b > a:
                gambar_kotak_bulat(cv, ke_x(a), y_bar, ke_x(b), y_bar + 10, radius=4, isi=wrn)

        # label tanda skala tanpa saling bertabrakan
        if batas_atas <= 60:
            titik_skala = (0, 20, 26, 30, batas_atas)
        else:
            titik_skala = (0, batas_atas // 2, batas_atas)
        for angka in titik_skala:
            cx = ke_x(angka)
            anchor = "w" if angka == 0 else ("e" if angka == batas_atas else "center")
            cv.create_text(
                cx, y_bar + 21, text=f"{angka}°",
                fill=WARNA["redup"], font=(FONT_MONO, 7), anchor=anchor,
            )

        if not self.ringkasan:
            cv.create_text(
                lebar / 2, 14, text="Menunggu pembacaan suhu",
                fill=WARNA["redup"], font=(FONT_UI, 8),
            )
            return

        x_min = ke_x(self.ringkasan["min"])
        x_maks = ke_x(self.ringkasan["maks"])
        x_rata = ke_x(self.ringkasan["rata"])
        _, warna_rata, _, _ = tentukan_kategori(self.ringkasan["rata"])

        # garis kapsul rentang min-maks
        if x_maks - x_min > 3:
            gambar_kotak_bulat(
                cv, x_min, y_bar + 2, x_maks, y_bar + 8, radius=3, isi=WARNA["teks_dua"]
            )

        # penanda titik rata-rata + label kapsul di atasnya
        cv.create_oval(
            x_rata - 7, y_bar - 2, x_rata + 7, y_bar + 12,
            fill=warna_rata, outline="#ffffff", width=2,
        )
        teks_pin = f"{self.ringkasan['rata']:.1f}°C"
        lebar_pin = 46
        px = max(x0, min(x1 - lebar_pin, x_rata - lebar_pin / 2))
        gambar_kotak_bulat(cv, px, 4, px + lebar_pin, 22, radius=9, isi=warna_rata)
        cv.create_text(
            px + lebar_pin / 2, 13, text=teks_pin,
            fill="#ffffff", font=(FONT_UI, 7, "bold"),
        )

    def gambar_distribusi(self):
        sebaran = self.ringkasan["sebaran"] if self.ringkasan else None
        total = self.ringkasan["jumlah"] if self.ringkasan else 0

        for key, (lbl_jml, bar_cv, warna) in self.widget_dist.items():
            bar_cv.delete("all")
            lebar = bar_cv.winfo_width()
            tinggi = bar_cv.winfo_height()
            if lebar < 14 or tinggi < 6:
                continue

            gambar_kotak_bulat(bar_cv, 0, 0, lebar - 1, tinggi - 1, radius=5, isi=WARNA["track"])
            if not sebaran or total == 0:
                lbl_jml.configure(text="0 (0%)")
                continue

            jml = sebaran[key]
            persen = round((jml / total) * 100)
            lbl_jml.configure(text=f"{jml} ({persen}%)")
            if jml > 0:
                ujung_x = max(10, (jml / total) * (lebar - 1))
                gambar_kotak_bulat(bar_cv, 0, 0, ujung_x, tinggi - 1, radius=5, isi=warna)

    # Tombol bantu
    def muat_preset(self, nama):
        self.pakai_placeholder = False
        self.entry_suhu.configure(fg=WARNA["teks"])
        self.entry_suhu.delete(0, tk.END)
        self.entry_suhu.insert(0, PRESET_DATA[nama])
        self.proses_data()

    def isi_contoh(self):
        self.pakai_placeholder = False
        self.entry_suhu.configure(fg=WARNA["teks"])
        self.entry_suhu.delete(0, tk.END)
        self.entry_suhu.insert(0, CONTOH_DEFAULT)
        self.proses_data()

    def salin_hasil(self):
        if not self.data_urut:
            self.perbarui_status("ERROR", "Belum ada hasil pengurutan untuk disalin.", "error")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(" ".join(str(x) for x in self.data_urut))
        self.btn_salin.atur_tampilan(
            teks="✓ Tersalin", warna_isi=WARNA["ok_bg"],
            warna_hover=WARNA["ok_bg"], warna_teks=WARNA["ok"],
            warna_garis=WARNA["ok"],
        )
        self.root.after(
            1400,
            lambda: self.btn_salin.atur_tampilan(
                teks="Salin Hasil", warna_isi=WARNA["putih"],
                warna_hover=WARNA["aksi_lembut"], warna_teks=WARNA["teks"],
                warna_garis=WARNA["garis_kuat"],
            ),
        )

    def reset_semua(self):
        self.data_asli = []
        self.data_urut = []
        self.ringkasan = None

        self.var_asli.set("-")
        self.var_urut.set("-")
        self.var_subjudul.set("Siap memvalidasi dan mengurutkan data suhu ruangan (°C)")

        self.var_kpi["total"].set("-")
        self.var_kpi_sub["total"].set("Menunggu input")
        self.var_kpi["min"].set("-")
        self.var_kpi_sub["min"].set("-")
        self.var_kpi["rata"].set("-")
        self.var_kpi_sub["rata"].set("Median: -")
        self.var_kpi["maks"].set("-")
        self.var_kpi_sub["maks"].set("Rentang: -")

        self.lbl_info_sort.configure(text="Pass: -  •  Pertukaran: -")
        self.lbl_jumlah_baris.configure(text="0 baris data")

        for baris in self.tabel.get_children():
            self.tabel.delete(baris)

        for key in ("arah", "pass", "tukar", "optimasi"):
            self.var_log_info[key].set("-")
        self.tulis_log([], 0)

        self.gambar_grafik()
        self.gambar_termometer()
        self.gambar_distribusi()
        self.status_input_warna = WARNA["garis_kuat"]
        self.status_input_tebal = 1
        self._gambar_bingkai_input()
        self.perbarui_status("SIAP", "Formulir direset. Masukkan daftar angka suhu baru.", "siap")
        self.hapus_kolom_input()

def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    root = tk.Tk()
    ThermoTrackApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()