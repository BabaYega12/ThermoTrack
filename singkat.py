import os
import glob
import math
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    from PIL import Image, ImageTk, ImageEnhance, ImageDraw, ImageOps
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

DEFAULT_BG_FILENAME = "Gemini_Generated_Image_z07ehdz07ehdz07e_2.jpeg"
SEARCH_PLACEHOLDER = "Cari ID, nama karakter, atau judul anime..."

CHAR_PALETTES = {
    "jinwoo": ("#160F29", "#7C3AED", "#111827", "#A855F7", "#1F2937"),
    "frieren": ("#0D2833", "#38BDF8", "#F1F5F9", "#34D399", "#F8FAFC"),
    "zoro": ("#0B2922", "#10B981", "#16A34A", "#FBBF24", "#15803D"),
    "gojo": ("#0F1E3D", "#60A5FA", "#F8FAFC", "#38BDF8", "#1E293B"),
    "levi": ("#15242B", "#94A3B8", "#1E293B", "#34D399", "#166534"),
    "tanjiro": ("#2E1216", "#F97316", "#450A0A", "#EF4444", "#059669"),
}

ROLE_PALETTES = {
    "Assassin": ("#1E1035", "#A855F7", "#1E293B", "#C084FC", "#312E81"),
    "Mage": ("#0C243C", "#38BDF8", "#E2E8F0", "#38BDF8", "#1D4ED8"),
    "Swordsman": ("#0D2A26", "#34D399", "#334155", "#10B981", "#0F766E"),
    "Fighter": ("#2D1618", "#F59E0B", "#1F2937", "#FBBF24", "#B91C1C"),
}

DEFAULT_CHARACTERS = [
    {
        "id": "CHR-001", "nama": "Sung Jin-Woo", "anime": "Solo Leveling",
        "role": "Assassin", "rank": "Rank S", "elemen": "Shadow / Dark",
        "portrait_style": "jinwoo", "image_path": "",
        "deskripsi": "Shadow Monarch yang mampu membangkitkan bayangan musuh menjadi pasukan setia.",
        "stats": {"HP": 9500, "ATK": 98, "DEF": 85, "SPD": 99, "MP": 96},
        "equipment": {
            "Senjata Utama": "Kamish's Wrath (Twin Daggers)",
            "Pelindung (Armor)": "Shadow Monarch's Black Armor",
            "Aksesori / Relik": "Demon Monarch's Ring",
            "Jurus Andalan": "Arise (Shadow Extraction)",
        },
    },
    {
        "id": "CHR-002", "nama": "Frieren", "anime": "Sousou no Frieren",
        "role": "Mage", "rank": "Rank SSS", "elemen": "Arcane / Mana",
        "portrait_style": "frieren", "image_path": "",
        "deskripsi": "Penyihir elf berusia lebih dari seribu tahun dengan kapasitas mana luar biasa.",
        "stats": {"HP": 6800, "ATK": 96, "DEF": 78, "SPD": 74, "MP": 100},
        "equipment": {
            "Senjata Utama": "Staff of the Red-Jewel Crescent",
            "Pelindung (Armor)": "White Mage's Travel Coat",
            "Aksesori / Relik": "Mirrored Lotus Ring",
            "Jurus Andalan": "Zoltraak (Ordinary Offensive Magic)",
        },
    },
    {
        "id": "CHR-003", "nama": "Roronoa Zoro", "anime": "One Piece",
        "role": "Swordsman", "rank": "Rank S", "elemen": "Conqueror Haki",
        "portrait_style": "zoro", "image_path": "",
        "deskripsi": "Pendekar tiga pedang dari Bajak Laut Topi Jerami dengan daya tahan fisik ekstrem.",
        "stats": {"HP": 9200, "ATK": 97, "DEF": 91, "SPD": 88, "MP": 65},
        "equipment": {
            "Senjata Utama": "Enma, Wado Ichimonji & Sandai Kitetsu",
            "Pelindung (Armor)": "Green Wano Haori",
            "Aksesori / Relik": "Black Bandana of Determination",
            "Jurus Andalan": "King of Hell: Three-Sword Serpent",
        },
    },
    {
        "id": "CHR-004", "nama": "Satoru Gojo", "anime": "Jujutsu Kaisen",
        "role": "Mage", "rank": "Rank SSS", "elemen": "Limitless / Six Eyes",
        "portrait_style": "gojo", "image_path": "",
        "deskripsi": "Penyihir Jujutsu terkuat yang memanipulasi ruang pada tingkat atom melalui Infinity.",
        "stats": {"HP": 9000, "ATK": 99, "DEF": 99, "SPD": 97, "MP": 100},
        "equipment": {
            "Senjata Utama": "Limitless Cursed Technique",
            "Pelindung (Armor)": "Jujutsu High Dark Uniform",
            "Aksesori / Relik": "Black Blindfold (Six Eyes Limiter)",
            "Jurus Andalan": "Hollow Technique: Purple",
        },
    },
    {
        "id": "CHR-005", "nama": "Levi Ackerman", "anime": "Attack on Titan",
        "role": "Fighter", "rank": "Rank S", "elemen": "Physical / Omni-Gear",
        "portrait_style": "levi", "image_path": "",
        "deskripsi": "Kapten Pasukan Pengintai dengan kecepatan manuver udara dan presisi tebasan tak tertandingi.",
        "stats": {"HP": 8100, "ATK": 95, "DEF": 82, "SPD": 100, "MP": 60},
        "equipment": {
            "Senjata Utama": "Dual Ultrahard Steel Blades",
            "Pelindung (Armor)": "Omni-Directional Mobility Gear (ODM)",
            "Aksesori / Relik": "Survey Corps Green Cloak",
            "Jurus Andalan": "Spinning Slash Blitz",
        },
    },
    {
        "id": "CHR-006", "nama": "Tanjiro Kamado", "anime": "Demon Slayer",
        "role": "Swordsman", "rank": "Rank A", "elemen": "Sun & Water Breathing",
        "portrait_style": "tanjiro", "image_path": "",
        "deskripsi": "Pemburu iblis berhati hangat yang mewarisi teknik Pernapasan Matahari (Hinokami Kagura).",
        "stats": {"HP": 8400, "ATK": 89, "DEF": 84, "SPD": 90, "MP": 82},
        "equipment": {
            "Senjata Utama": "Crimson Black Nichirin Blade",
            "Pelindung (Armor)": "Checkered Haori & Corps Uniform",
            "Aksesori / Relik": "Hanafuda Earrings",
            "Jurus Andalan": "Hinokami Kagura: Thirteenth Form",
        },
    },
]


class AnimeCharacterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Anime Character & Equipment Archive")
        self.root.geometry("1260x750")
        self.root.minsize(1100, 680)
        self.root.configure(bg="#091022")

        self.loaded_photos = {}
        self.thumb_photos = {}
        self.role_icon_photos = {}
        self.bg_cache = {}
        self.row_img_cache = {}
        self.pil_source_cache = {}
        self.row_widgets = {}
        self.table_base_pil = None
        self.selected_char_id = None
        self.hovered_char_id = None
        self.current_portrait_size = (108, 112)
        self.search_has_placeholder = True
        self.bg_image_path = self._find_default_background()

        self.colors = {
            "bg_deep": "#091022", "bg_panel": "#13203E", "bg_card": "#192A4F",
            "bg_card_alt": "#213663", "row_even": "#162647", "row_odd": "#1C2F57",
            "row_hover": "#274175", "row_selected": "#2B6CB0", "border_neon": "#3B6998",
            "border_subtle": "#29466E", "glow_cyan": "#67C5E8", "gold": "#E5B84B",
            "purple": "#9E8CE0", "pink": "#DE85B5", "green": "#4EC99B",
            "red": "#E07A7A", "text_main": "#F1F5F9", "text_muted": "#A6B5C9",
        }

        self.col_widths = {"id": 94, "nama": 195, "anime": 175, "role": 142, "rank": 120}
        self.header_height, self.row_height, self.row_step = 40, 44, 45

        self.characters = [
            {**c, "stats": dict(c["stats"]), "equipment": dict(c["equipment"])}
            for c in DEFAULT_CHARACTERS
        ]
        self.filtered_characters = list(self.characters)

        self._configure_styles()
        self._build_ui()
        self._populate_table()
        if self.filtered_characters:
            self._select_character(self.filtered_characters[0]["id"])

    # --- Helper UI & Utilitas ---
    def _btn(self, parent, text, cmd, bg="#25638E", fg="#FFFFFF", active_bg=None, font_size=9, **kw):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground=active_bg or bg, activeforeground="#FFFFFF",
            relief="flat", font=("Segoe UI", font_size, "bold"), cursor="hand2", **kw,
        )

    def _panel(self, parent, bg=None, border=None, **kw):
        return tk.Frame(
            parent, bg=bg or self.colors["bg_panel"],
            highlightbackground=border or self.colors["border_neon"],
            highlightthickness=1, **kw,
        )

    @staticmethod
    def _fit_text(text: str, max_chars: int) -> str:
        text = str(text or "")
        return text if len(text) <= max_chars else text[: max(1, max_chars - 1)].rstrip() + "…"

    @staticmethod
    def _compute_fitted_size(orig_w: int, orig_h: int, max_w: int, max_h: int, min_side: int = 24) -> tuple[int, int]:
        orig_w, orig_h = max(int(orig_w), 1), max(int(orig_h), 1)
        scale = min(max_w / orig_w, max_h / orig_h)
        return (
            max(min(min_side, max_w), int(round(orig_w * scale))),
            max(min(min_side, max_h), int(round(orig_h * scale))),
        )

    def _find_default_background(self) -> str:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        cwd_dir = os.getcwd()
        dirs = [base_dir] if base_dir == cwd_dir else [base_dir, cwd_dir]
        names = [
            DEFAULT_BG_FILENAME, "Gemini_Generated_Image_z07ehdz07ehdz07e.jpeg",
            "Gemini_Generated_Image_z07ehdz07ehdz07e_2.jpg", "Gemini_Generated_Image_z07ehdz07ehdz07e_2.png",
        ]
        for folder in dirs:
            for fname in names:
                p = os.path.join(folder, fname)
                if os.path.isfile(p):
                    return p
            for pat in ("Gemini_Generated_Image_z07ehdz07ehdz07e*.*", "*z07ehdz07ehdz07e*.*"):
                for match in sorted(glob.glob(os.path.join(folder, pat)), reverse=True):
                    if os.path.isfile(match) and match.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp")):
                        return match
        return ""

    # --- Pemrosesan Background & Efek Frosted Glass ---
    def _build_cropped_pil(self, target_w: int, target_h: int, anchor_y=0.5, brightness=1.0, tint_rgb=(16, 26, 52), tint_alpha=0.25):
        if not HAS_PIL or not self.bg_image_path or not os.path.isfile(self.bg_image_path):
            return None
        target_w, target_h = max(int(target_w), 10), max(int(target_h), 10)
        try:
            src_key = (self.bg_image_path, os.path.getmtime(self.bg_image_path))
            if src_key not in self.pil_source_cache:
                self.pil_source_cache[src_key] = Image.open(self.bg_image_path).convert("RGB")
            src = self.pil_source_cache[src_key]
            scale = max(target_w / src.width, target_h / src.height)
            new_w, new_h = max(int(math.ceil(src.width * scale)), target_w), max(int(math.ceil(src.height * scale)), target_h)
            resample = getattr(Image, "Resampling", Image).LANCZOS
            resized = src.resize((new_w, new_h), resample)
            left = max(0, (new_w - target_w) // 2)
            top = int(max(0, new_h - target_h) * min(max(anchor_y, 0.0), 1.0))
            cropped = resized.crop((left, top, left + target_w, top + target_h))
            if brightness != 1.0:
                cropped = ImageEnhance.Brightness(cropped).enhance(brightness)
            veil = Image.new("RGBA", cropped.size, (*tint_rgb, int(max(0.0, min(1.0, tint_alpha)) * 255)))
            return Image.alpha_composite(cropped.convert("RGBA"), veil).convert("RGB")
        except Exception:
            return None

    def _get_bg_photo(self, target_w: int, target_h: int, anchor_y=0.5, brightness=1.0, tint_rgb=(16, 26, 52), tint_alpha=0.28, left_darken=False):
        if not HAS_PIL:
            return None
        target_w, target_h = max(int(target_w), 10), max(int(target_h), 10)
        mtime = os.path.getmtime(self.bg_image_path) if os.path.isfile(self.bg_image_path) else 0
        key = (self.bg_image_path, mtime, target_w, target_h, round(anchor_y, 2), round(brightness, 2), tint_rgb, round(tint_alpha, 2), left_darken)
        if key in self.bg_cache:
            return self.bg_cache[key]

        blended = self._build_cropped_pil(target_w, target_h, anchor_y, brightness, tint_rgb, tint_alpha)
        if blended is None:
            return None
        if left_darken:
            overlay = Image.new("RGBA", (target_w, target_h), (12, 20, 42, 0))
            grad_w = min(int(target_w * 0.56), target_w)
            alpha_bar = Image.new("L", (grad_w, 1))
            for x in range(grad_w):
                alpha_bar.putpixel((x, 0), int(175 * (1.0 - (x / max(grad_w - 1, 1)) ** 1.25)))
            overlay.paste(Image.new("RGBA", (grad_w, target_h), (12, 20, 42, 255)), (0, 0), alpha_bar.resize((grad_w, target_h)))
            blended = Image.alpha_composite(blended.convert("RGBA"), overlay).convert("RGB")

        if len(self.bg_cache) > 60:
            self.bg_cache.clear()
        self.bg_cache[key] = ImageTk.PhotoImage(blended)
        return self.bg_cache[key]

    def _get_frosted_slice(self, base_pil, x: int, y: int, w: int, h: int, tint_rgba: tuple, border_rgb=None, cache_tag=""):
        if not HAS_PIL or base_pil is None:
            return None
        w, h = max(int(w), 4), max(int(h), 4)
        key = (id(base_pil), x, y, w, h, tint_rgba, border_rgb, cache_tag)
        if key in self.row_img_cache:
            return self.row_img_cache[key]

        bw, bh = base_pil.size
        cx0, cy0 = max(0, min(x, bw - 1)), max(0, min(y, bh - 1))
        patch = base_pil.crop((cx0, cy0, max(cx0 + 1, min(x + w, bw)), max(cy0 + 1, min(y + h, bh))))
        if patch.size != (w, h):
            patch = patch.resize((w, h))
        comp = Image.alpha_composite(patch.convert("RGBA"), Image.new("RGBA", (w, h), tint_rgba))
        if border_rgb:
            ImageDraw.Draw(comp).rectangle([0, 0, w - 1, h - 1], outline=(*border_rgb, 235), width=1)
        if len(self.row_img_cache) > 250:
            self.row_img_cache.clear()
        self.row_img_cache[key] = ImageTk.PhotoImage(comp.convert("RGB"))
        return self.row_img_cache[key]

    @staticmethod
    def _draw_vertical_gradient(canvas: tk.Canvas, w: int, h: int, stops: list, steps: int = 36):
        strip_h = math.ceil(h / max(steps, 1))
        for i in range(steps):
            t = i / max(steps - 1, 1)
            for idx in range(len(stops) - 1):
                t0, c0 = stops[idx]
                t1, c1 = stops[idx + 1]
                if t0 <= t <= t1:
                    lt = (t - t0) / max(t1 - t0, 1e-6)
                    rgb = tuple(int(c0[k] + (c1[k] - c0[k]) * lt) for k in range(3))
                    canvas.create_rectangle(0, i * strip_h, w, (i + 1) * strip_h, fill=f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}", outline="")
                    break

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox", fieldbackground=self.colors["bg_card"], background="#213663",
            foreground=self.colors["text_main"], bordercolor=self.colors["border_neon"],
            arrowcolor=self.colors["glow_cyan"], arrowsize=13, padding=(8, 5, 8, 5),
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.colors["bg_card"]), ("disabled", "#101B36")],
            foreground=[("readonly", self.colors["text_main"]), ("disabled", self.colors["text_muted"])],
            background=[("active", "#2B467D"), ("pressed", "#2B6CB0"), ("readonly", "#213663")],
            selectbackground=[("readonly", self.colors["bg_card"])],
            selectforeground=[("readonly", self.colors["text_main"])],
            bordercolor=[("focus", self.colors["glow_cyan"]), ("hover", self.colors["glow_cyan"])],
        )
        self.root.option_add("*TCombobox*Listbox.background", self.colors["bg_card"])
        self.root.option_add("*TCombobox*Listbox.foreground", self.colors["text_main"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", self.colors["row_selected"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
        self.root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 9, "bold"))

        for orient in ("Vertical", "Horizontal"):
            style.configure(f"{orient}.TScrollbar", troughcolor="#0F1A33", background="#274175", bordercolor="#1A2C52", arrowcolor=self.colors["glow_cyan"], gripcount=0)
            style.map(f"{orient}.TScrollbar", background=[("active", "#3B6998"), ("pressed", self.colors["glow_cyan"])])

    # --- Pembangunan Antarmuka Utama ---
    def _build_ui(self):
        self.bg_canvas = tk.Canvas(self.root, bg=self.colors["bg_deep"], highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_canvas.bind("<Configure>", self._draw_outer_background)

        self.header_canvas = tk.Canvas(self.root, height=80, bg="#0E1832", highlightthickness=0)
        self.header_canvas.pack(fill="x", side="top")
        self.header_canvas.bind("<Configure>", self._draw_header_banner)

        self._btn(
            self.header_canvas, "🎨 Ganti Background", self._change_background_image,
            bg="#1E335C", fg=self.colors["glow_cyan"], active_bg="#2B4982", font_size=8, padx=10, pady=5,
        ).place(relx=1.0, x=-18, y=24, anchor="ne")

        # Panel Kiri
        left_panel = self._panel(self.root, padx=14, pady=12)
        left_panel.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=12)

        self.left_bg_canvas = tk.Canvas(left_panel, bg=self.colors["bg_panel"], highlightthickness=0)
        self.left_bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.left_bg_canvas.bind("<Configure>", self._draw_left_panel_bg)

        hdr_left = tk.Frame(left_panel, bg=self.colors["bg_panel"])
        hdr_left.pack(fill="x", pady=(0, 8))
        tk.Label(hdr_left, text="👥 DAFTAR KARAKTER ANIME", bg=self.colors["bg_panel"], fg=self.colors["glow_cyan"], font=("Segoe UI", 11, "bold")).pack(side="left")
        tk.Label(hdr_left, text="💡 Klik 2x baris untuk edit cepat", bg=self.colors["bg_panel"], fg=self.colors["gold"], font=("Segoe UI", 8, "italic")).pack(side="right")

        filter_frame = tk.Frame(left_panel, bg=self.colors["bg_panel"])
        filter_frame.pack(fill="x", pady=(0, 10))

        search_box = self._panel(filter_frame, bg=self.colors["bg_card"])
        search_box.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(search_box, text="🔍", bg=self.colors["bg_card"], fg=self.colors["glow_cyan"], font=("Segoe UI", 10), padx=8).pack(side="left")

        self.search_var = tk.StringVar(value=SEARCH_PLACEHOLDER)
        self.search_entry = tk.Entry(
            search_box, textvariable=self.search_var, bg=self.colors["bg_card"], fg="#7A8BA6",
            insertbackground=self.colors["glow_cyan"], relief="flat", font=("Segoe UI", 9),
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 8))
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.search_var.trace_add("write", lambda *_: self._apply_filters())

        self.role_var = tk.StringVar(value="Semua Role")
        role_combo = ttk.Combobox(
            filter_frame, textvariable=self.role_var,
            values=["Semua Role", "Assassin", "Mage", "Swordsman", "Fighter"],
            state="readonly", width=15, font=("Segoe UI", 9, "bold"),
        )
        role_combo.pack(side="right", ipady=1)
        role_combo.bind("<<ComboboxSelected>>", lambda _: self._apply_filters())

        table_outer = self._panel(left_panel, bg="#12203E")
        table_outer.pack(fill="both", expand=True)

        self.table_canvas = tk.Canvas(table_outer, bg="#12203E", highlightthickness=0, cursor="hand2")
        y_scroll = ttk.Scrollbar(table_outer, orient="vertical", command=self.table_canvas.yview)
        x_scroll = ttk.Scrollbar(table_outer, orient="horizontal", command=self.table_canvas.xview)
        self.table_canvas.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.table_canvas.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_outer.grid_rowconfigure(0, weight=1)
        table_outer.grid_columnconfigure(0, weight=1)

        self.table_canvas.bind("<Configure>", lambda _e: self._populate_table())
        self.table_canvas.bind("<Button-1>", self._on_table_click)
        self.table_canvas.bind("<Double-1>", self._on_table_double_click)
        self.table_canvas.bind("<Motion>", self._on_table_motion)
        self.table_canvas.bind("<Leave>", self._on_table_leave)
        self.table_canvas.bind("<Enter>", lambda _: self.table_canvas.bind_all("<MouseWheel>", lambda e: self.table_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")))

        crud_frame = tk.Frame(left_panel, bg=self.colors["bg_panel"])
        crud_frame.pack(fill="x", pady=(10, 6))
        self._btn(crud_frame, "➕ Tambah Karakter", lambda: self._open_character_modal(None), bg="#25638E", active_bg="#1E5174", padx=12, pady=6).pack(side="left", padx=(0, 6))
        self._btn(crud_frame, "✎ Edit Terpilih", self._open_edit_modal, bg="#A67428", active_bg="#8A5F1E", padx=12, pady=6).pack(side="left")
        self._btn(crud_frame, "🗑 Hapus Terpilih", self._delete_selected, bg="#9E3B4B", active_bg="#822F3C", padx=12, pady=6).pack(side="right")

        modes_frame = tk.Frame(left_panel, bg=self.colors["bg_panel"])
        modes_frame.pack(fill="x")
        self._btn(modes_frame, "⚔ Arena 1v1 Survival (Juara Bertahan)", self._open_battle_arena_modal, bg="#8B263E", active_bg="#6B1B2E", pady=8).pack(side="left", fill="x", expand=True, padx=(0, 5))
        self._btn(modes_frame, "📊 Bandingkan Statistik (VS)", self._open_compare_modal, bg="#3B4985", active_bg="#2E3A6B", pady=8).pack(side="right", fill="x", expand=True, padx=(5, 0))

        # Panel Kanan
        right_panel = self._panel(self.root, width=500)
        right_panel.pack(side="right", fill="both", expand=False, padx=(8, 16), pady=12)
        right_panel.pack_propagate(False)

        self.right_canvas = tk.Canvas(right_panel, bg=self.colors["bg_panel"], highlightthickness=0)
        self.right_canvas.pack(fill="both", expand=True)
        self.right_canvas.bind("<Configure>", self._draw_right_panel_bg)

        self.portrait_canvas = tk.Canvas(self.right_canvas, width=108, height=112, bg="#101A33", highlightthickness=0)
        self.btn_change_photo = self._btn(self.right_canvas, "📷 Ubah Foto", self._quick_change_photo, bg="#25638E", active_bg="#1E5174", font_size=8)

    def _draw_outer_background(self, _e=None):
        c = self.bg_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 1260), max(c.winfo_height(), 750)
        photo = self._get_bg_photo(w, h, 0.5, 0.72, (12, 20, 40), 0.34)
        if photo:
            c.create_image(0, 0, anchor="nw", image=photo)
        else:
            self._draw_vertical_gradient(c, w, h, [(0.0, (9, 16, 34)), (0.5, (14, 24, 52)), (1.0, (20, 18, 48))], 40)

    def _draw_header_banner(self, _e=None):
        c = self.header_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 1260), 80
        photo = self._get_bg_photo(w, h, 0.14, 0.88, (14, 24, 48), 0.26, left_darken=True)
        if photo:
            c.create_image(0, 0, anchor="nw", image=photo)
        else:
            self._draw_vertical_gradient(c, w, h, [(0.0, (12, 20, 44)), (1.0, (34, 26, 68))], 24)

        c.create_line(w - 135, h, w - 45, 0, fill="#3B6998", width=4)
        c.create_line(w - 110, h, w - 20, 0, fill="#67C5E8", width=2)
        c.create_line(0, h - 2, w, h - 2, fill=self.colors["glow_cyan"], width=2)
        c.create_polygon(38, 12, 62, 39, 38, 66, 14, 39, fill="#192A4F", outline=self.colors["gold"], width=2)
        c.create_text(38, 39, text="⚔", fill=self.colors["gold"], font=("Segoe UI", 16, "bold"))
        c.create_text(78, 27, anchor="w", text="ANIME", fill=self.colors["glow_cyan"], font=("Segoe UI", 16, "bold"))
        c.create_text(156, 27, anchor="w", text="CHARACTER & EQUIPMENT ARCHIVE", fill=self.colors["text_main"], font=("Segoe UI", 16, "bold"))
        c.create_text(78, 52, anchor="w", text="📜 Ensiklopedia Karakter, Potret Hero, Statistik Tempur, Artefak & Arena 1v1 Survival", fill="#CBD5E1", font=("Segoe UI", 9))

    def _draw_left_panel_bg(self, _e=None):
        c = self.left_bg_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 700), max(c.winfo_height(), 640)
        photo = self._get_bg_photo(w, h, 0.52, 0.72, (16, 27, 52), 0.38)
        if photo:
            c.create_image(0, 0, anchor="nw", image=photo)

    def _draw_right_panel_bg(self, _e=None):
        c = self.right_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 500), max(c.winfo_height(), 640)
        base_pil = self._build_cropped_pil(w, h, 0.45, 0.84, (16, 26, 52), 0.26)
        if base_pil:
            p = ImageTk.PhotoImage(base_pil)
            self.bg_cache[("right_full", w, h, id(base_pil))] = p
            c.create_image(0, 0, anchor="nw", image=p)
        else:
            self._draw_vertical_gradient(c, w, h, [(0.0, (15, 25, 50)), (0.55, (20, 30, 64)), (1.0, (28, 24, 68))], 30)

        pad_x, card_w = 14, w - 28
        disp_w, disp_h = self.current_portrait_size
        frame_w, frame_h = disp_w + 4, disp_h + 4

        # 1. Kartu Profil Karakter
        id_y, id_h = 14, max(154, frame_h + 38)
        id_photo = self._get_frosted_slice(base_pil, pad_x, id_y, card_w, id_h, (20, 34, 64, 174), (59, 105, 152), f"id_{id_h}")
        if id_photo:
            c.create_image(pad_x, id_y, anchor="nw", image=id_photo)
        else:
            c.create_rectangle(pad_x, id_y, pad_x + card_w, id_y + id_h, fill=self.colors["bg_card"], outline=self.colors["border_neon"])

        fx, fy = pad_x + 10, id_y + 10
        c.create_rectangle(fx, fy, fx + frame_w, fy + frame_h, fill=self.colors["glow_cyan"], outline="")
        c.create_window(fx + 2, fy + 2, anchor="nw", window=self.portrait_canvas)

        btn_w = max(frame_w, 96)
        c.create_window(fx + (frame_w - btn_w) // 2, fy + frame_h + 4, anchor="nw", width=btn_w, height=20, window=self.btn_change_photo)

        info_x = fx + frame_w + 14
        char = self._get_selected_character()
        badge_w, badge_x = 84, pad_x + card_w - 96
        c.create_text(info_x, id_y + 12, anchor="nw", text=self._fit_text(char["nama"] if char else "Pilih Karakter", max(12, (badge_x - info_x - 8) // 9)), fill=self.colors["text_main"], font=("Segoe UI", 14, "bold"))
        c.create_rectangle(badge_x, id_y + 14, badge_x + badge_w, id_y + 34, fill="#2B3766", outline=self.colors["border_neon"])
        c.create_text(badge_x + badge_w // 2, id_y + 24, text=f"👑 {char['rank'].upper()}" if char else "👑 RANK -", fill=self.colors["gold"], font=("Segoe UI", 8, "bold"))
        c.create_text(info_x, id_y + 42, anchor="nw", text=f"🎬 Anime: {char['anime']}" if char else "🎬 Anime: -", fill=self.colors["glow_cyan"], font=("Segoe UI", 9, "bold"))

        if char:
            self._draw_role_icon(c, info_x + 9, id_y + 68, char["role"], size=18)
            c.create_text(info_x + 24, id_y + 61, anchor="nw", text=f"{char['role']}   |   ✨ {char['elemen']}", fill=self.colors["purple"], font=("Segoe UI", 8, "bold"))
        else:
            c.create_text(info_x, id_y + 61, anchor="nw", text="🛡 Kelas: -   |   ✨ Elemen: -", fill=self.colors["purple"], font=("Segoe UI", 8, "bold"))

        desc = char["deskripsi"] if char else "Klik salah satu karakter pada tabel di sebelah kiri untuk melihat foto, statistik, dan perlengkapannya."
        c.create_text(info_x, id_y + 84, anchor="nw", text=desc, fill=self.colors["text_muted"], font=("Segoe UI", 8), width=max(140, (pad_x + card_w) - info_x - 12))

        # 2. Statistik Tempur
        st_title_y = id_y + id_h + 10
        c.create_text(pad_x, st_title_y, anchor="nw", text="📊 STATISTIK TEMPUR (COMBAT STATS)", fill=self.colors["gold"], font=("Segoe UI", 10, "bold"))
        st_y, st_h = st_title_y + 22, 164
        st_photo = self._get_frosted_slice(base_pil, pad_x, st_y, card_w, st_h, (20, 34, 64, 172), (45, 77, 122), f"st_{st_y}")
        if st_photo:
            c.create_image(pad_x, st_y, anchor="nw", image=st_photo)
        else:
            c.create_rectangle(pad_x, st_y, pad_x + card_w, st_y + st_h, fill=self.colors["bg_card"], outline=self.colors["border_subtle"])

        if char:
            stat_specs = [
                ("♥ HP", char["stats"]["HP"], 10000, self.colors["green"]),
                ("⚔ ATK", char["stats"]["ATK"], 100, self.colors["red"]),
                ("🛡 DEF", char["stats"]["DEF"], 100, self.colors["glow_cyan"]),
                ("⚡ SPD", char["stats"]["SPD"], 100, self.colors["gold"]),
                ("🔮 MP", char["stats"]["MP"], 100, self.colors["purple"]),
            ]
            bar_x, bar_w, row_y = pad_x + 86, card_w - 145, st_y + 13
            for label, val, max_v, col in stat_specs:
                c.create_text(pad_x + 14, row_y + 7, anchor="w", text=label, fill=self.colors["text_main"], font=("Segoe UI", 9, "bold"))
                c.create_rectangle(bar_x, row_y, bar_x + bar_w, row_y + 13, fill="#121E3A", outline="")
                c.create_rectangle(bar_x, row_y, bar_x + int(bar_w * min(max(val / max_v, 0.0), 1.0)), row_y + 13, fill=col, outline="")
                c.create_text(bar_x + bar_w + 12, row_y + 7, anchor="w", text=str(val), fill=self.colors["text_main"], font=("Segoe UI", 9, "bold"))
                row_y += 29

        # 3. Perlengkapan & Artefak
        eq_title_y = st_y + st_h + 12
        c.create_text(pad_x, eq_title_y, anchor="nw", text="🎒 PERLENGKAPAN & ARTEFAK (EQUIPMENT)", fill=self.colors["purple"], font=("Segoe UI", 10, "bold"))
        eq_y, eq_h = eq_title_y + 22, 170
        eq_photo = self._get_frosted_slice(base_pil, pad_x, eq_y, card_w, eq_h, (18, 31, 58, 162), (45, 77, 122), f"eq_{eq_y}")
        if eq_photo:
            c.create_image(pad_x, eq_y, anchor="nw", image=eq_photo)
        else:
            c.create_rectangle(pad_x, eq_y, pad_x + card_w, eq_y + eq_h, fill=self.colors["bg_card"], outline=self.colors["border_subtle"])

        slot_x, slot_w, slot_h, cur_y = pad_x + 10, card_w - 20, 32, eq_y + 9
        for idx, (key, disp_lbl) in enumerate([
            ("Senjata Utama", "🗡 Senjata Utama"), ("Pelindung (Armor)", "🛡 Pelindung"),
            ("Aksesori / Relik", "💍 Aksesori / Relik"), ("Jurus Andalan", "🔥 Jurus Andalan"),
        ]):
            sp = self._get_frosted_slice(base_pil, slot_x, cur_y, slot_w, slot_h, (27, 45, 82, 166), (54, 88, 136), f"slot_{idx}_{cur_y}")
            if sp:
                c.create_image(slot_x, cur_y, anchor="nw", image=sp)
            else:
                c.create_rectangle(slot_x, cur_y, slot_x + slot_w, cur_y + slot_h, fill=self.colors["bg_card_alt"], outline=self.colors["border_subtle"])
            c.create_text(slot_x + 10, cur_y + slot_h // 2, anchor="w", text=f"{disp_lbl}:", fill=self.colors["glow_cyan"], font=("Segoe UI", 9, "bold"))
            c.create_text(slot_x + 150, cur_y + slot_h // 2, anchor="w", text=self._fit_text(char["equipment"].get(key, "-") if char else "-", 34), fill=self.colors["text_main"], font=("Segoe UI", 9, "bold"))
            cur_y += slot_h + 7

    def _change_background_image(self):
        if not HAS_PIL:
            messagebox.showwarning("Pillow Diperlukan", "Instal Pillow terlebih dahulu:\npip install pillow", parent=self.root)
            return
        chosen = filedialog.askopenfilename(title="Pilih Gambar Background Aplikasi", filetypes=[("File Gambar", "*.jpg *.jpeg *.png *.webp *.bmp"), ("Semua File", "*.*")], parent=self.root)
        if chosen:
            self.bg_image_path = chosen
            self.bg_cache.clear()
            self.row_img_cache.clear()
            self.pil_source_cache.clear()
            self._draw_outer_background()
            self._draw_header_banner()
            self._draw_left_panel_bg()
            self._populate_table()
            self._draw_right_panel_bg()

    # --- Ikon Emblem RPG & Thumbnail ---
    def _get_role_badge_photo(self, role: str, size: int = 22):
        if not HAS_PIL:
            return None
        rk = role.strip().lower()
        if (rk, size) in self.role_icon_photos:
            return self.role_icon_photos[(rk, size)]

        scale = 4
        S = size * scale
        cx = cy = S // 2
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        themes = {
            "assassin": ((32, 16, 62, 240), (46, 22, 86, 245), (192, 132, 252, 255), (168, 85, 247, 115)),
            "mage": ((12, 34, 68, 240), (18, 48, 94, 245), (56, 189, 248, 255), (56, 189, 248, 115)),
            "swordsman": ((11, 42, 38, 240), (17, 60, 54, 245), (52, 211, 153, 255), (16, 185, 129, 115)),
            "fighter": ((50, 22, 20, 240), (72, 32, 24, 245), (251, 191, 36, 255), (245, 158, 11, 115)),
        }
        bg, inner, rim, glow = themes.get(rk, ((18, 36, 72, 240), (26, 52, 102, 245), (96, 165, 250, 255), (59, 130, 246, 115)))
        ro, ri = int(S * 0.44), int(S * 0.36)
        d.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=bg, outline=rim, width=max(3, scale))
        d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=inner, outline=glow, width=max(2, scale // 2))

        pt = lambda nx, ny: (int(round(cx + nx * S)), int(round(cy + ny * S)))

        if rk == "assassin":
            for s, blade_col, ridge_col in ((-1, (248, 250, 252, 255), (216, 180, 254, 255)), (1, (226, 232, 240, 255), (192, 132, 252, 255))):
                d.polygon([pt(s * 0.11, 0.11), pt(-s * 0.24, -0.26), pt(-s * 0.27, -0.27), pt(-s * 0.26, -0.24), pt(s * 0.07, 0.15)], fill=blade_col)
                d.line([pt(s * 0.09, 0.13), pt(-s * 0.26, -0.26)], fill=ridge_col, width=max(2, scale // 2))
                d.line([pt(s * 0.18, 0.05), pt(s * 0.02, 0.21)], fill=(251, 191, 36, 255), width=max(4, scale + 1))
                d.line([pt(s * 0.11, 0.13), pt(s * 0.23, 0.25)], fill=(30, 27, 75, 255), width=max(4, scale + 1))
                d.ellipse([pt(min(s * 0.20, s * 0.27), 0.21), pt(max(s * 0.20, s * 0.27), 0.28)], fill=(251, 191, 36, 255))
            d.polygon([pt(0, -0.09), pt(0.03, -0.02), pt(0.09, 0), pt(0.03, 0.02), pt(0, 0.09), pt(-0.03, 0.02), pt(-0.09, 0), pt(-0.03, -0.02)], fill=(243, 232, 255, 240))
        elif rk == "mage":
            rr = int(S * 0.27)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(56, 189, 248, 200), width=max(2, scale // 2))
            d.polygon([pt(0, -0.25), pt(0.25, 0), pt(0, 0.25), pt(-0.25, 0)], outline=(125, 211, 252, 170), width=max(2, scale // 2))
            for r_long, r_short, col in ((0.29, 0.07, (125, 211, 252, 255)), (0.19, 0.04, (255, 255, 255, 255))):
                d.polygon([pt(0, -r_long), pt(r_short, -r_short), pt(r_long, 0), pt(r_short, r_short), pt(0, r_long), pt(-r_short, r_short), pt(-r_long, 0), pt(-r_short, -r_short)], fill=col)
            d.ellipse([pt(-0.22, -0.22), pt(-0.15, -0.15)], fill=(186, 230, 253, 255))
            d.ellipse([pt(0.15, 0.15), pt(0.22, 0.22)], fill=(186, 230, 253, 255))
        elif rk == "swordsman":
            d.arc([pt(-0.30, -0.30), pt(0.30, 0.30)], start=205, end=335, fill=(52, 211, 153, 210), width=max(3, scale))
            for s, blade_col in ((-1, (248, 250, 252, 255)), (1, (226, 232, 240, 255))):
                d.polygon([pt(s * 0.14, 0.14), pt(-s * 0.25, -0.27), pt(-s * 0.28, -0.25), pt(s * 0.10, 0.18)], fill=blade_col)
                d.line([pt(s * 0.20, 0.08), pt(s * 0.05, 0.23)], fill=(251, 191, 36, 255), width=max(4, scale + 1))
                d.line([pt(s * 0.13, 0.16), pt(s * 0.25, 0.28)], fill=(6, 95, 70, 255), width=max(4, scale + 1))
                d.ellipse([pt(min(s * 0.22, s * 0.29), 0.24), pt(max(s * 0.22, s * 0.29), 0.31)], fill=(251, 191, 36, 255))
        elif rk == "fighter":
            d.arc([pt(-0.31, -0.31), pt(0.31, 0.31)], start=195, end=345, fill=(249, 115, 22, 225), width=max(3, scale))
            for idx, kx in enumerate((-0.21, -0.10, 0.01, 0.12)):
                d.rounded_rectangle([pt(kx, -0.18 if idx in (1, 2) else -0.15), pt(kx + 0.09, -0.01)], radius=max(2, scale), fill=(254, 243, 199, 255), outline=(217, 119, 6, 255), width=max(2, scale // 2))
            d.rounded_rectangle([pt(-0.21, 0.0), pt(0.06, 0.11)], radius=max(2, scale), fill=(251, 191, 36, 255), outline=(180, 83, 9, 255), width=max(2, scale // 2))
            d.polygon([pt(-0.16, 0.13), pt(0.16, 0.13), pt(0.13, 0.28), pt(-0.13, 0.28)], fill=(217, 119, 6, 255), outline=(253, 224, 71, 255))
            d.line([pt(-0.14, 0.20), pt(0.14, 0.20)], fill=(254, 243, 199, 255), width=max(2, scale // 2))
        else:
            d.polygon([pt(0, -0.27), pt(0.22, -0.17), pt(0.18, 0.10), pt(0, 0.28), pt(-0.18, 0.10), pt(-0.22, -0.17)], fill=(37, 99, 235, 255), outline=(251, 191, 36, 255), width=max(3, scale))
            d.line([pt(0, -0.20), pt(0, 0.21)], fill=(191, 219, 254, 255), width=max(3, scale))
            d.line([pt(-0.14, -0.04), pt(0.14, -0.04)], fill=(191, 219, 254, 255), width=max(3, scale))

        photo = ImageTk.PhotoImage(img.resize((size, size), getattr(Image, "Resampling", Image).LANCZOS))
        self.role_icon_photos[(rk, size)] = photo
        return photo

    def _draw_role_icon(self, canvas: tk.Canvas, cx: int, cy: int, role: str, size: int = 22):
        badge = self._get_role_badge_photo(role, size=size)
        if badge:
            canvas.create_image(cx, cy, anchor="center", image=badge)
            return
        r = size // 2
        rl = role.strip().lower()
        bg_c, rim_c = {"assassin": ("#241242", "#C084FC"), "mage": ("#0E264A", "#38BDF8"), "swordsman": ("#0D2E2A", "#34D399"), "fighter": ("#361816", "#FBBF24")}.get(rl, ("#14284E", "#60A5FA"))
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=bg_c, outline=rim_c, width=1.5)
        canvas.create_text(cx, cy, text={"assassin": "🗡", "mage": "✦", "swordsman": "⚔", "fighter": "✊"}.get(rl, "🛡"), fill=rim_c, font=("Segoe UI", 9, "bold"))

    def _get_thumbnail_photo(self, char: dict, max_size: int = 26):
        img_path = char.get("image_path", "").strip()
        if img_path and os.path.isfile(img_path):
            try:
                key = f"thumb_{img_path}_{os.path.getmtime(img_path)}_{max_size}"
                if key not in self.thumb_photos:
                    if HAS_PIL:
                        src = ImageOps.exif_transpose(Image.open(img_path)).convert("RGBA")
                        tw, th = self._compute_fitted_size(src.width, src.height, max_size, max_size, 12)
                        self.thumb_photos[key] = ImageTk.PhotoImage(src.resize((tw, th), getattr(Image, "Resampling", Image).LANCZOS))
                    else:
                        tk_img = tk.PhotoImage(file=img_path)
                        f = max(1, math.ceil(max(tk_img.width() / max_size, tk_img.height() / max_size)))
                        self.thumb_photos[key] = tk_img.subsample(f, f) if f > 1 else tk_img
                return self.thumb_photos[key]
            except Exception:
                pass

        sk, role = char.get("portrait_style", "").lower(), char.get("role", "Fighter")
        key = f"avatar_{sk}_{role}_{max_size}"
        if key in self.thumb_photos:
            return self.thumb_photos[key]

        bg_col, border_col, hair_col, eye_col, outfit_col = CHAR_PALETTES.get(sk, ROLE_PALETTES.get(role, ("#172036", "#38BDF8", "#CBD5E1", "#38BDF8", "#334155")))
        if HAS_PIL:
            S = max_size * 3
            cx = S // 2
            img = Image.new("RGBA", (S, S), bg_col)
            d = ImageDraw.Draw(img)
            d.rectangle([0, 0, S - 1, S - 1], outline=border_col, width=3)
            d.polygon([(int(S * 0.16), S), (int(S * 0.24), int(S * 0.72)), (int(S * 0.76), int(S * 0.72)), (int(S * 0.84), S)], fill=outfit_col)
            d.ellipse([cx - int(S * 0.24), int(S * 0.24), cx + int(S * 0.24), int(S * 0.68)], fill="#FDE2D7")
            d.pieslice([cx - int(S * 0.26), int(S * 0.16), cx + int(S * 0.26), int(S * 0.54)], start=180, end=360, fill=hair_col)
            if sk == "gojo":
                d.rectangle([cx - int(S * 0.24), int(S * 0.38), cx + int(S * 0.24), int(S * 0.49)], fill="#090D16")
            else:
                d.ellipse([cx - int(S * 0.14), int(S * 0.41), cx - int(S * 0.05), int(S * 0.49)], fill=eye_col)
                d.ellipse([cx + int(S * 0.05), int(S * 0.41), cx + int(S * 0.14), int(S * 0.49)], fill=eye_col)
            self.thumb_photos[key] = ImageTk.PhotoImage(img.resize((max_size, max_size), getattr(Image, "Resampling", Image).LANCZOS))
            return self.thumb_photos[key]

        img = tk.PhotoImage(width=max_size, height=max_size)
        img.put(bg_col, to=(0, 0, max_size, max_size))
        img.put(outfit_col, to=(4, int(max_size * 0.72), max_size - 4, max_size - 1))
        img.put("#FDE2D7", to=(6, 7, max_size - 6, int(max_size * 0.66)))
        img.put(hair_col, to=(5, 4, max_size - 5, int(max_size * 0.34)))
        self.thumb_photos[key] = img
        return img

    # --- Tabel Karakter ---
    def _populate_table(self):
        c = self.table_canvas
        c.delete("all")
        self.row_widgets.clear()

        min_w = sum(self.col_widths.values())
        total_w = max(c.winfo_width(), min_w)
        view_h = max(c.winfo_height(), 520)

        w_id, w_rank = self.col_widths["id"], self.col_widths["rank"]
        rem_w = max(total_w - w_id - w_rank, 420)
        w_nama, w_anime = int(rem_w * 0.39), int(rem_w * 0.37)
        w_role = rem_w - w_nama - w_anime

        canvas_h = max(view_h, self.header_height + 1 + len(self.filtered_characters) * self.row_step)
        c.configure(scrollregion=(0, 0, total_w, canvas_h))

        self.table_base_pil = self._build_cropped_pil(total_w, canvas_h, 0.72, 0.88, (16, 26, 52), 0.22)
        if self.table_base_pil:
            p = ImageTk.PhotoImage(self.table_base_pil)
            self.bg_cache[("tbl_scene", total_w, canvas_h, id(self.table_base_pil))] = p
            c.create_image(0, 0, anchor="nw", image=p)
        else:
            self._draw_vertical_gradient(c, total_w, canvas_h, [(0.0, (14, 24, 48)), (0.5, (22, 30, 66)), (1.0, (28, 24, 68))], 30)

        x_id, x_nama = 0, w_id
        x_anime = x_nama + w_nama
        x_role = x_anime + w_anime
        x_rank = x_role + w_role

        hdr_p = self._get_frosted_slice(self.table_base_pil, 0, 0, total_w, self.header_height, (18, 31, 58, 214), cache_tag="tbl_hdr")
        if hdr_p:
            c.create_image(0, 0, anchor="nw", image=hdr_p)
        else:
            c.create_rectangle(0, 0, total_w, self.header_height, fill="#192C52", outline="")

        hy = self.header_height // 2
        for hx, anchor, title in [
            (x_id + 16, "w", "#  ID"), (x_nama + 14, "w", "👤 Nama Karakter"),
            (x_anime + 14, "w", "🎬 Judul Anime"), (x_role + 14, "w", "🛡 Kelas / Role"),
            (x_rank + w_rank // 2, "center", "👑 Rank"),
        ]:
            c.create_text(hx, hy, anchor=anchor, text=title, fill=self.colors["glow_cyan"], font=("Segoe UI", 10, "bold"))

        for col_x in (x_nama, x_anime, x_role, x_rank):
            c.create_line(col_x, 9, col_x, self.header_height - 9, fill="#2A4872", width=1)
        c.create_line(0, self.header_height, total_w, self.header_height, fill=self.colors["border_neon"], width=1)

        start_y = self.header_height + 1
        for idx, char in enumerate(self.filtered_characters):
            cid = char["id"]
            y0, cy = start_y + idx * self.row_step, start_y + idx * self.row_step + self.row_height // 2
            is_sel, is_hov = cid == self.selected_char_id, (cid == self.hovered_char_id) and cid != self.selected_char_id
            tint, fb = self._row_style(idx, is_sel, is_hov)

            rp = self._get_frosted_slice(self.table_base_pil, 0, y0, total_w, self.row_height, tint, cache_tag=f"r_{idx}_{is_sel}_{is_hov}")
            bg_item = c.create_image(0, y0, anchor="nw", image=rp) if rp else c.create_rectangle(0, y0, total_w, y0 + self.row_height, fill=fb, outline="")

            if is_sel:
                c.create_rectangle(0, y0, 4, y0 + self.row_height, fill=self.colors["glow_cyan"], outline="")

            c.create_text(x_id + 16, cy, anchor="w", text=cid, fill=self.colors["glow_cyan"] if is_sel else self.colors["text_muted"], font=("Consolas", 10, "bold"))

            slot_cx = x_nama + 29
            c.create_rectangle(slot_cx - 15, cy - 15, slot_cx + 15, cy + 15, fill="#0D1730", outline=self.colors["glow_cyan"] if is_sel else "#2E4D7B", width=1)
            c.create_image(slot_cx, cy, anchor="center", image=self._get_thumbnail_photo(char, 26))

            name_item = c.create_text(x_nama + 52, cy, anchor="w", text=self._fit_text(char["nama"], max(14, (w_nama - 64) // 7)), fill=self.colors["text_main"], font=("Segoe UI", 10, "bold" if is_sel else "normal"))
            c.create_text(x_anime + 14, cy, anchor="w", text=self._fit_text(char["anime"], max(15, (w_anime - 28) // 7)), fill=self.colors["text_main"], font=("Segoe UI", 10))

            self._draw_role_icon(c, x_role + 24, cy, char["role"], size=22)
            c.create_text(x_role + 42, cy, anchor="w", text=self._fit_text(char["role"], max(10, (w_role - 50) // 7)), fill=self.colors["text_main"], font=("Segoe UI", 10, "bold" if is_sel else "normal"))

            ru = char["rank"].upper()
            p_fill, p_out, r_fg = ("#362C1B", "#E5B84B", "#FDE68A") if "SSS" in ru else (("#16324F", "#67C5E8", "#BAE6FD") if "S" in ru else ("#1B3638", "#4EC99B", "#A7F3D0"))
            bx0 = x_rank + (w_rank - 88) // 2
            c.create_rectangle(bx0, cy - 11, bx0 + 88, cy + 11, fill=p_fill, outline=p_out, width=1)
            c.create_text(bx0 + 44, cy, text=char["rank"], fill=r_fg, font=("Segoe UI", 9, "bold"))
            c.create_line(0, y0 + self.row_height, total_w, y0 + self.row_height, fill="#29466E", width=1)

            self.row_widgets[cid] = {"index": idx, "y0": y0, "total_w": total_w, "bg_item": bg_item, "name_item": name_item}

    def _row_style(self, idx: int, is_sel: bool, is_hov: bool):
        if is_sel:
            return (43, 108, 176, 198), self.colors["row_selected"]
        if is_hov:
            return (36, 62, 110, 188), self.colors["row_hover"]
        return ((20, 34, 64, 172), self.colors["row_even"]) if idx % 2 == 0 else ((24, 40, 74, 178), self.colors["row_odd"])

    def _refresh_single_row_visual(self, cid: str):
        info = self.row_widgets.get(cid)
        if not info:
            return
        is_sel, is_hov = cid == self.selected_char_id, (cid == self.hovered_char_id) and cid != self.selected_char_id
        tint, fb = self._row_style(info["index"], is_sel, is_hov)
        rp = self._get_frosted_slice(self.table_base_pil, 0, info["y0"], info["total_w"], self.row_height, tint, cache_tag=f"r_{info['index']}_{is_sel}_{is_hov}")
        if rp:
            self.table_canvas.itemconfigure(info["bg_item"], image=rp)
        else:
            self.table_canvas.itemconfigure(info["bg_item"], fill=fb)
        self.table_canvas.itemconfigure(info["name_item"], font=("Segoe UI", 10, "bold" if is_sel else "normal"))

    def _char_id_at_y(self, event_y: int):
        cy = self.table_canvas.canvasy(event_y)
        start_y = self.header_height + 1
        if cy < start_y:
            return None
        idx = int((cy - start_y) // self.row_step)
        if 0 <= idx < len(self.filtered_characters) and ((cy - start_y) % self.row_step) <= self.row_height:
            return self.filtered_characters[idx]["id"]
        return None

    def _on_table_motion(self, e):
        tid = self._char_id_at_y(e.y)
        if tid != self.hovered_char_id:
            prev, self.hovered_char_id = self.hovered_char_id, tid
            if prev:
                self._refresh_single_row_visual(prev)
            if tid:
                self._refresh_single_row_visual(tid)

    def _on_table_leave(self, _e):
        self.table_canvas.unbind_all("<MouseWheel>")
        if self.hovered_char_id:
            prev, self.hovered_char_id = self.hovered_char_id, None
            self._refresh_single_row_visual(prev)

    def _on_table_click(self, e):
        tid = self._char_id_at_y(e.y)
        if tid:
            self._select_character(tid)

    def _on_table_double_click(self, e):
        tid = self._char_id_at_y(e.y)
        if tid:
            self._select_character(tid)
            self._open_edit_modal()

    def _select_character(self, cid: str):
        prev, self.selected_char_id = self.selected_char_id, cid
        if prev and prev != cid:
            self._refresh_single_row_visual(prev)
        self._refresh_single_row_visual(cid)
        char = self._get_selected_character()
        if char:
            self.current_portrait_size = self._draw_character_portrait(self.portrait_canvas, char, max_w=152, max_h=132)
            self._draw_right_panel_bg()

    def _get_selected_character(self):
        return next((c for c in self.characters if c["id"] == self.selected_char_id), None) if self.selected_char_id else None

    def _on_search_focus_in(self, _e=None):
        if self.search_has_placeholder:
            self.search_has_placeholder = False
            self.search_var.set("")
            self.search_entry.configure(fg=self.colors["text_main"])

    def _on_search_focus_out(self, _e=None):
        if not self.search_var.get().strip():
            self.search_has_placeholder = True
            self.search_entry.configure(fg="#7A8BA6")
            self.search_var.set(SEARCH_PLACEHOLDER)

    def _apply_filters(self):
        kw = "" if self.search_has_placeholder else self.search_var.get().strip().lower()
        role = self.role_var.get()
        self.filtered_characters = [
            c for c in self.characters
            if (kw in c["nama"].lower() or kw in c["anime"].lower() or kw in c["id"].lower())
            and (role == "Semua Role" or c["role"] == role)
        ]
        self._populate_table()

    def _delete_selected(self):
        char = self._get_selected_character()
        if not char:
            messagebox.showwarning("Peringatan", "Pilih karakter yang ingin dihapus terlebih dahulu.")
            return
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus karakter {char['nama']} ({char['id']})?"):
            self.characters = [c for c in self.characters if c["id"] != char["id"]]
            self.selected_char_id = None
            self._apply_filters()
            if self.filtered_characters:
                self._select_character(self.filtered_characters[0]["id"])
            else:
                self.current_portrait_size = (108, 112)
                self._draw_right_panel_bg()

    def _open_edit_modal(self):
        char = self._get_selected_character()
        if not char:
            messagebox.showwarning("Peringatan", "Pilih karakter pada tabel yang ingin diedit terlebih dahulu.")
            return
        self._open_character_modal(edit_char=char)

    def _select_image_file(self, parent) -> str:
        ft = [("Semua File Gambar", "*.png *.jpg *.jpeg *.webp *.gif *.bmp")] if HAS_PIL else [("Gambar PNG / GIF", "*.png *.gif")]
        chosen = filedialog.askopenfilename(title="Pilih Foto Karakter Anime", filetypes=ft, parent=parent)
        if not chosen:
            return ""
        if not HAS_PIL and os.path.splitext(chosen)[1].lower() not in (".png", ".gif"):
            messagebox.showwarning("Format Membutuhkan Pillow", "Tanpa Pillow hanya mendukung .PNG/.GIF. Jalankan 'pip install pillow'.", parent=parent)
            return ""
        return chosen

    def _quick_change_photo(self):
        char = self._get_selected_character()
        if not char:
            messagebox.showwarning("Peringatan", "Pilih karakter terlebih dahulu.")
            return
        chosen = self._select_image_file(self.root)
        if chosen:
            char["image_path"] = chosen
            self._populate_table()
            self._select_character(char["id"])

    # --- Potret Dinamis ---
    def _draw_character_portrait(self, canvas: tk.Canvas, char: dict, max_w: int = 152, max_h: int = 132) -> tuple[int, int]:
        canvas.delete("all")
        img_path = char.get("image_path", "").strip()
        if img_path and os.path.isfile(img_path):
            try:
                mtime = os.path.getmtime(img_path)
                if HAS_PIL:
                    src = ImageOps.exif_transpose(Image.open(img_path)).convert("RGBA")
                    dw, dh = self._compute_fitted_size(src.width, src.height, max_w, max_h, 36)
                    key = f"{img_path}_{mtime}_{dw}x{dh}"
                    if key not in self.loaded_photos:
                        self.loaded_photos[key] = ImageTk.PhotoImage(src.resize((dw, dh), getattr(Image, "Resampling", Image).LANCZOS))
                else:
                    raw = tk.PhotoImage(file=img_path)
                    dw, dh = self._compute_fitted_size(raw.width(), raw.height(), max_w, max_h, 36)
                    key = f"{img_path}_{mtime}_{dw}x{dh}"
                    if key not in self.loaded_photos:
                        f = max(1, math.ceil(max(raw.width() / max(dw, 1), raw.height() / max(dh, 1))))
                        img = raw.subsample(f, f) if f > 1 else raw
                        dw, dh = img.width(), img.height()
                        self.loaded_photos[key] = img
                canvas.configure(width=dw, height=dh)
                canvas.create_image(dw // 2, dh // 2, image=self.loaded_photos[key])
                return dw, dh
            except Exception as err:
                messagebox.showerror("Gagal Memuat Foto", f"Tidak dapat menampilkan foto:\n{err}", parent=self.root)
                char["image_path"] = ""
                self._populate_table()

        w, h = self._compute_fitted_size(108, 112, max_w, max_h, 54)
        canvas.configure(width=w, height=h)
        sk, role = char.get("portrait_style", "").lower(), char.get("role", "Fighter")
        bg_col, aura_col, hair_col, eye_col, outfit_col = CHAR_PALETTES.get(sk, ROLE_PALETTES.get(role, ("#172036", "#38BDF8", "#CBD5E1", "#38BDF8", "#334155")))
        sx, sy, cx = w / 108.0, h / 112.0, w // 2
        px, py = lambda v: int(round(v * sx)), lambda v: int(round(v * sy))

        canvas.create_rectangle(0, 0, w, h, fill=bg_col, outline="")
        canvas.create_oval(px(10), py(10), w - px(10), h - py(14), outline=aura_col, width=2)
        canvas.create_oval(px(20), py(20), w - px(20), h - py(24), fill="#111827", outline="")

        if sk == "zoro":
            for off in (-26, -20, -14):
                canvas.create_line(cx + px(off), py(20), cx + px(18), py(90), fill="#FBBF24", width=2)
        elif sk == "frieren":
            for s in (-1, 1):
                canvas.create_polygon(cx + s * px(26), py(44), cx + s * px(38), py(95), cx + s * px(22), py(92), fill=hair_col, outline="")
                canvas.create_polygon(cx + s * px(19), py(51), cx + s * px(34), py(47), cx + s * px(19), py(59), fill="#FDE6D8", outline="")

        canvas.create_polygon(px(14), h, px(24), py(80), w - px(24), py(80), w - px(14), h, fill=outfit_col, outline=aura_col, width=1)
        if sk == "tanjiro":
            stx, sty = max(6, px(12)), max(6, py(12))
            for bx in range(px(24), w - px(26), stx):
                for by in range(py(82), h - py(4), sty):
                    if ((bx // stx) + (by // sty)) % 2 == 0:
                        canvas.create_rectangle(bx, by, bx + stx - 1, by + sty - 1, fill="#090D16", outline="")
        elif sk == "levi":
            canvas.create_polygon(cx - px(8), py(80), cx + px(8), py(80), cx + px(5), py(96), cx - px(5), py(96), fill="#F8FAFC", outline="")
        elif sk == "frieren":
            canvas.create_line(cx - px(14), py(80), cx, py(96), cx + px(14), py(80), fill="#FBBF24", width=2)

        canvas.create_rectangle(cx - px(7), py(68), cx + px(7), py(82), fill="#F5D0C5", outline="")
        canvas.create_oval(cx - px(20), py(30), cx + px(20), py(72), fill="#FDE2D7", outline="")

        if sk == "gojo":
            canvas.create_rectangle(cx - px(21), py(43), cx + px(21), py(55), fill="#090D16", outline="#38BDF8", width=1)
        else:
            for s in (-1, 1):
                canvas.create_oval(cx + s * px(5), py(47), cx + s * px(13), py(53), fill=eye_col, outline="")
                canvas.create_oval(cx + s * px(7), py(48), cx + s * px(10), py(50), fill="#FFFFFF", outline="")

        if sk == "zoro":
            canvas.create_line(cx + px(9), py(42), cx + px(9), py(58), fill="#991B1B", width=2)
            for ey in (54, 58, 62):
                canvas.create_oval(cx - px(23), py(ey), cx - px(20), py(ey + 3), fill="#FBBF24", outline="")
        elif sk == "tanjiro":
            canvas.create_polygon(cx - px(13), py(35), cx - px(7), py(33), cx - px(9), py(40), fill="#991B1B", outline="")
            for s in (-1, 1):
                canvas.create_rectangle(cx + s * px(19), py(55), cx + s * px(23), py(66), fill="#F8FAFC", outline="#EF4444")

        if sk == "gojo":
            canvas.create_polygon([(cx - px(22), py(42)), (cx - px(25), py(18)), (cx - px(12), py(26)), (cx, py(12)), (cx + px(12), py(26)), (cx + px(25), py(18)), (cx + px(22), py(42))], fill=hair_col, outline="#CBD5E1")
        elif sk == "levi":
            canvas.create_arc(cx - px(22), py(23), cx + px(22), py(54), start=0, extent=180, fill=hair_col, outline="")
            for s in (-1, 1):
                canvas.create_polygon(cx + s * px(21), py(37), cx + s * px(4), py(47), cx + s * px(16), py(48), fill=hair_col, outline="")
        else:
            canvas.create_arc(cx - px(23), py(22), cx + px(23), py(56), start=0, extent=180, fill=hair_col, outline="")
            canvas.create_polygon([(cx - px(22), py(38)), (cx - px(12), py(46)), (cx - px(4), py(37)), (cx + px(4), py(47)), (cx + px(13), py(37)), (cx + px(22), py(40)), (cx + px(16), py(27)), (cx - px(16), py(27))], fill=hair_col, outline="")

        if h >= 95:
            canvas.create_rectangle(0, h - 17, w, h, fill="#090D1A", outline="")
            canvas.create_text(w // 2, h - 8, text=f"★ {char['id']}", fill=aura_col, font=("Segoe UI", 7, "bold"))
        return w, h

    # --- Modal Tambah / Edit Karakter ---
    def _open_character_modal(self, edit_char: dict | None = None):
        is_edit = edit_char is not None
        modal = tk.Toplevel(self.root)
        modal.title(f"✎ Edit Karakter: {edit_char['nama']}" if is_edit else "➕ Tambah Karakter Anime Baru")
        modal.geometry("470x630")
        modal.configure(bg=self.colors["bg_panel"])
        modal.transient(self.root)
        modal.grab_set()

        c = tk.Canvas(modal, bg=self.colors["bg_panel"], highlightthickness=0)
        sb = ttk.Scrollbar(modal, orient="vertical", command=c.yview)
        form = tk.Frame(c, bg=self.colors["bg_panel"], padx=18, pady=12)
        form.bind("<Configure>", lambda _e: c.configure(scrollregion=c.bbox("all")))
        c.create_window((0, 0), window=form, anchor="nw")
        c.configure(yscrollcommand=sb.set)
        c.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        tk.Label(form, text="📷 Foto / Potret Karakter", bg=self.colors["bg_panel"], fg=self.colors["glow_cyan"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
        photo_row = tk.Frame(form, bg=self.colors["bg_panel"])
        photo_row.pack(fill="x", pady=(0, 8))
        photo_var = tk.StringVar(value=edit_char.get("image_path", "") if is_edit else "")
        tk.Entry(photo_row, textvariable=photo_var, bg=self.colors["bg_card"], fg=self.colors["text_main"], relief="flat", width=26, font=("Segoe UI", 8)).pack(side="left", ipady=5, padx=(0, 6))
        self._btn(photo_row, "📁 Pilih Foto", lambda: photo_var.set(self._select_image_file(modal) or photo_var.get()), bg="#25638E", font_size=8, padx=8, pady=4).pack(side="left", padx=(0, 4))
        self._btn(photo_row, "🔄 Default", lambda: photo_var.set(""), bg="#475569", font_size=8, padx=8, pady=4).pack(side="left")

        init = {
            "id": edit_char["id"], "nama": edit_char["nama"], "anime": edit_char["anime"],
            "role": edit_char["role"], "rank": edit_char["rank"], "elemen": edit_char["elemen"],
            "deskripsi": edit_char["deskripsi"], "hp": str(edit_char["stats"]["HP"]),
            "atk": str(edit_char["stats"]["ATK"]), "def": str(edit_char["stats"]["DEF"]),
            "spd": str(edit_char["stats"]["SPD"]), "mp": str(edit_char["stats"]["MP"]),
            "weapon": edit_char["equipment"].get("Senjata Utama", ""),
            "armor": edit_char["equipment"].get("Pelindung (Armor)", ""),
            "accessory": edit_char["equipment"].get("Aksesori / Relik", ""),
            "skill": edit_char["equipment"].get("Jurus Andalan", ""),
        } if is_edit else {}

        entries = {}
        for lbl, key in [
            ("🆔 ID Karakter (mis. CHR-007)", "id"), ("👤 Nama Karakter", "nama"), ("🎬 Judul Anime", "anime"),
            ("🛡 Kelas / Role (Assassin/Mage/Swordsman/Fighter)", "role"), ("👑 Rank (mis. Rank S)", "rank"),
            ("✨ Elemen / Kekuatan", "elemen"), ("📝 Deskripsi Singkat", "deskripsi"),
            ("♥ HP (1 - 10000)", "hp"), ("⚔ ATK (1 - 100)", "atk"), ("🛡 DEF (1 - 100)", "def"),
            ("⚡ SPD (1 - 100)", "spd"), ("🔮 MP (1 - 100)", "mp"), ("🗡 Senjata Utama", "weapon"),
            ("🛡 Pelindung (Armor)", "armor"), ("💍 Aksesori / Relik", "accessory"), ("🔥 Jurus Andalan", "skill"),
        ]:
            tk.Label(form, text=lbl, bg=self.colors["bg_panel"], fg=self.colors["text_muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(6, 2))
            ent = tk.Entry(form, bg=self.colors["bg_card"], fg=self.colors["text_main"], insertbackground=self.colors["glow_cyan"], disabledbackground="#101B36", disabledforeground=self.colors["text_muted"], relief="flat", width=46, font=("Segoe UI", 9))
            ent.pack(anchor="w", ipady=4)
            if is_edit and key in init:
                ent.insert(0, init[key])
                if key == "id":
                    ent.configure(state="disabled")
            entries[key] = ent

        def save():
            cid = edit_char["id"] if is_edit else entries["id"].get().strip().upper()
            nama, anime = entries["nama"].get().strip(), entries["anime"].get().strip()
            if not cid or not nama or not anime:
                messagebox.showerror("Input Tidak Lengkap", "ID, Nama Karakter, dan Judul Anime wajib diisi.", parent=modal)
                return
            if not is_edit and any(x["id"] == cid for x in self.characters):
                messagebox.showerror("Duplikasi ID", f"ID '{cid}' sudah terdaftar.", parent=modal)
                return
            try:
                stats = {k.upper(): int(entries[k].get().strip()) for k in ("hp", "atk", "def", "spd", "mp")}
            except ValueError:
                messagebox.showerror("Format Salah", "Statistik HP, ATK, DEF, SPD, dan MP harus berupa angka bulat.", parent=modal)
                return

            data = {
                "id": cid, "nama": nama, "anime": anime,
                "role": entries["role"].get().strip() or "Fighter",
                "rank": entries["rank"].get().strip() or "Rank A",
                "elemen": entries["elemen"].get().strip() or "Neutral",
                "portrait_style": edit_char.get("portrait_style", "") if is_edit else "",
                "image_path": photo_var.get().strip(),
                "deskripsi": entries["deskripsi"].get().strip() or "Karakter petarung anime.",
                "stats": stats,
                "equipment": {
                    "Senjata Utama": entries["weapon"].get().strip() or "-",
                    "Pelindung (Armor)": entries["armor"].get().strip() or "-",
                    "Aksesori / Relik": entries["accessory"].get().strip() or "-",
                    "Jurus Andalan": entries["skill"].get().strip() or "-",
                },
            }
            if is_edit:
                edit_char.update(data)
            else:
                self.characters.append(data)
            self._apply_filters()
            self._select_character(cid)
            modal.destroy()

        self._btn(form, "💾 Simpan Perubahan" if is_edit else "✅ Simpan Karakter", save, bg="#A67428" if is_edit else "#2C7A62", padx=14, pady=7).pack(anchor="w", pady=(14, 10))

    # --- Arena 1v1 Survival (Otomatis Ganti Petarung, Langsung Bertarung & Klasemen Akhir) ---
    def _open_battle_arena_modal(self):
        if len(self.characters) < 2:
            messagebox.showwarning("Data Kurang", "Minimal diperlukan 2 karakter untuk memulai Arena 1v1 Survival.")
            return

        win = tk.Toplevel(self.root)
        win.title("⚔ Arena 1v1 Survival — Otomatis Estafet Penantang & Klasemen Akhir")
        win.geometry("1240x785")
        win.minsize(1120, 710)
        win.configure(bg=self.colors["bg_deep"])
        win.transient(self.root)
        win.grab_set()

        opts = [f"{c['id']} - {c['nama']} ({c['anime']})" for c in self.characters]
        sel = self._get_selected_character()
        idx_1 = self.characters.index(sel) if sel in self.characters else 0

        speed_levels = [
            ("1x (Normal)", 620, 1050),
            ("2x (Cepat)", 280, 550),
            ("3x (Sangat Cepat)", 110, 260),
        ]

        st = {
            "bout": 1, "round": 1, "turn": 1, "f1": None, "f2": None,
            "p1_size": (108, 112), "p2_size": (108, 112),
            "hp1": 0, "max_hp1": 1, "mp1": 0, "max_mp1": 100, "guard1": False, "streak1": 0,
            "hp2": 0, "max_hp2": 1, "mp2": 0, "max_mp2": 100, "guard2": False,
            "queue": [], "defeated": [], "records": {},
            "bout_over": False, "gauntlet_over": False,
            "auto": False, "speed_idx": 1,
            "auto_job": None, "ai_job": None, "next_job": None,
        }
        auto_next_var = tk.BooleanVar(value=True)

        def get_delays():
            return speed_levels[st["speed_idx"]][1], speed_levels[st["speed_idx"]][2]

        def cancel_timers():
            for k in ("auto_job", "ai_job", "next_job"):
                if st[k] is not None:
                    try:
                        win.after_cancel(st[k])
                    except Exception:
                        pass
                    st[k] = None

        def stop_auto():
            st["auto"] = False
            cancel_timers()
            if win.winfo_exists():
                btn_auto.config(text="⚡ Auto-Play Semua", bg="#434C8A")
                refresh_auto_banner()

        win.protocol("WM_DELETE_WINDOW", lambda: (stop_auto(), win.destroy()))

        # Header & Pemilih Petarung
        hdr = tk.Frame(win, bg="#162647", padx=18, pady=9)
        hdr.pack(fill="x")
        tk.Label(hdr, text="⚔ ARENA 1V1 SURVIVAL — OTOMATIS ESTAFET PENANTANG & KLASEMEN AKHIR", bg="#162647", fg=self.colors["gold"], font=("Segoe UI", 11, "bold")).pack(side="left")
        lbl_q_badge = tk.Label(hdr, text="SISA PENANTANG: 4", bg="#1E3A5F", fg=self.colors["green"], font=("Segoe UI", 9, "bold"), padx=10, pady=4)
        lbl_bout_badge = tk.Label(hdr, text="DUEL #1 • RONDE 1", bg="#2B3766", fg=self.colors["glow_cyan"], font=("Segoe UI", 9, "bold"), padx=12, pady=4)
        lbl_bout_badge.pack(side="right")
        lbl_q_badge.pack(side="right", padx=(0, 6))

        # Banner Status Mode Otomatis
        auto_banner = tk.Frame(win, bg="#122B2E", highlightbackground="#2E6F65", highlightthickness=1, padx=14, pady=5)
        auto_banner.pack(fill="x", padx=16, pady=(8, 0))
        lbl_banner_title = tk.Label(auto_banner, text="", bg="#122B2E", fg="#6EE7B7", font=("Segoe UI", 9, "bold"))
        lbl_banner_title.pack()
        lbl_banner_sub = tk.Label(auto_banner, text="", bg="#122B2E", fg="#A7F3D0", font=("Segoe UI", 8))
        lbl_banner_sub.pack()

        def refresh_auto_banner():
            if not win.winfo_exists():
                return
            an = auto_next_var.get()
            ab = st["auto"]
            if st["gauntlet_over"]:
                auto_banner.configure(bg="#2B2412", highlightbackground=self.colors["gold"])
                lbl_banner_title.configure(bg="#2B2412", fg=self.colors["gold"], text="🏆 GAUNTLET SELESAI — KLASEMEN AKHIR 1V1 SURVIVAL TELAH TERBENTUK!")
                lbl_banner_sub.configure(bg="#2B2412", fg="#FDE68A", text="Seluruh penantang telah bertanding • Lihat peringkat lengkap pada panel Klasemen Akhir di tengah bawah")
            elif ab and an:
                auto_banner.configure(bg="#112E2A", highlightbackground=self.colors["green"])
                lbl_banner_title.configure(bg="#112E2A", fg="#6EE7B7", text="⚡ MODE OTOMATIS PENUH AKTIF: GANTI PETARUNG & LANGSUNG BERTARUNG (AUTO-PLAY ON)")
                lbl_banner_sub.configure(bg="#112E2A", fg="#A7F3D0", text=f"[✓] Otomatis Ganti Petarung & Langsung Bertarung • Kecepatan: {speed_levels[st['speed_idx']][0]}")
            elif an:
                auto_banner.configure(bg="#132544", highlightbackground=self.colors["glow_cyan"])
                lbl_banner_title.configure(bg="#132544", fg=self.colors["glow_cyan"], text="🔄 AUTO-NEXT AKTIF: PENANTANG BARU OTOMATIS MASUK & BERTARUNG SETELAH DUEL SELESAI")
                lbl_banner_sub.configure(bg="#132544", fg="#CBD5E1", text="[✓] Otomatis Ganti Petarung [ON] • Klik '⚡ Auto-Play Semua' jika ingin pertarungan berjalan otomatis penuh")
            else:
                auto_banner.configure(bg="#1A2238", highlightbackground=self.colors["border_subtle"])
                lbl_banner_title.configure(bg="#1A2238", fg=self.colors["text_muted"], text="⏸ MODE MANUAL: KONFIRMASI PERGANTIAN PENANTANG SETIAP DUEL")
                lbl_banner_sub.configure(bg="#1A2238", fg="#94A3B8", text="Centang 'Otomatis Ganti Petarung & Bertarung' untuk estafet penantang otomatis")

        pick_bar = self._panel(win, padx=14, pady=8)
        pick_bar.pack(fill="x", padx=16, pady=(8, 6))
        top_pick = tk.Frame(pick_bar, bg=self.colors["bg_panel"])
        top_pick.pack(fill="x", pady=(0, 5))

        left_p = tk.Frame(top_pick, bg=self.colors["bg_panel"])
        left_p.pack(side="left", fill="x", expand=True)
        tk.Label(left_p, text="👑 JUARA BERTAHAN / PETARUNG 1 (SISI KIRI)", bg=self.colors["bg_panel"], fg=self.colors["glow_cyan"], font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 2))
        var_f1 = tk.StringVar(value=opts[idx_1])
        combo_f1 = ttk.Combobox(left_p, textvariable=var_f1, values=opts, state="readonly", font=("Segoe UI", 9, "bold"))
        combo_f1.pack(fill="x")

        mid_p = tk.Frame(top_pick, bg=self.colors["bg_panel"], padx=14)
        mid_p.pack(side="left")
        self._btn(mid_p, "🎲 Acak Antrean", lambda: (random.shuffle(st["queue"]), refresh_queue(), log("🎲 Urutan antrean penantang diacak!", "sys")) if len(st["queue"]) > 1 else None, bg="#5B4B8A", font_size=8, padx=10, pady=4).pack(pady=(14, 0))

        right_p = tk.Frame(top_pick, bg=self.colors["bg_panel"])
        right_p.pack(side="right", fill="x", expand=True)
        tk.Label(right_p, text="🔥 PENANTANG BARU / PETARUNG 2 (HP 100%)", bg=self.colors["bg_panel"], fg=self.colors["gold"], font=("Segoe UI", 8, "bold")).pack(anchor="e", pady=(0, 2))
        var_f2 = tk.StringVar()
        combo_f2 = ttk.Combobox(right_p, textvariable=var_f2, state="readonly", font=("Segoe UI", 9, "bold"))
        combo_f2.pack(fill="x")

        q_strip = tk.Frame(pick_bar, bg="#0F1B36", padx=10, pady=4)
        q_strip.pack(fill="x")
        lbl_q_list = tk.Label(q_strip, text="📋 Antrean Penantang Berikutnya: -", bg="#0F1B36", fg=self.colors["text_muted"], font=("Segoe UI", 8, "bold"), anchor="w")
        lbl_q_list.pack(fill="x")

        # Panggung Visual
        stage_frame = self._panel(win, bg="#0D1730")
        stage_frame.pack(fill="x", padx=16, pady=(0, 8))
        sc = tk.Canvas(stage_frame, height=255, bg="#0D1730", highlightthickness=0)
        sc.pack(fill="x")
        p1_port = tk.Canvas(sc, width=108, height=112, bg="#090D1A", highlightthickness=0)
        p2_port = tk.Canvas(sc, width=108, height=112, bg="#090D1A", highlightthickness=0)

        def refresh_queue():
            lbl_q_badge.config(text=f"SISA PENANTANG: {len(st['queue'])}")
            names = []
            for idx_q, cid in enumerate(st["queue"], 1):
                ch_q = next((x for x in self.characters if x["id"] == cid), None)
                if ch_q:
                    names.append(f"{idx_q}. {ch_q['nama']} ({ch_q['rank']})")
            lbl_q_list.config(
                text=f"📋 Antrean Penantang Berikutnya:  {'   ➔   '.join(names)}" if names else "📋 Antrean Penantang Berikutnya: (Kosong — Ini penantang terakhir!)",
                fg=self.colors["glow_cyan"] if names else self.colors["gold"],
            )
            f1_id = st["f1"]["id"] if st["f1"] else ""
            combo_f2["values"] = [f"{c['id']} - {c['nama']} ({c['anime']})" for c in self.characters if c["id"] != f1_id and c["id"] not in st["defeated"]]
            if st["f2"]:
                var_f2.set(f"{st['f2']['id']} - {st['f2']['nama']} ({st['f2']['anime']})")

        def draw_hud(x0, y0, title, guard, hp, max_hp, mp, max_mp, note, note_col, outline_col, active):
            sc.create_rectangle(x0, y0, x0 + 365, y0 + 84, fill="#132242", outline=outline_col, width=2 if active else 1)
            sc.create_text(x0 + 12, y0 + 13, anchor="w", text=title, fill=self.colors["text_main"], font=("Segoe UI", 10, "bold"))
            if guard:
                sc.create_text(x0 + 353, y0 + 13, anchor="e", text="🛡 GUARD", fill=self.colors["green"], font=("Segoe UI", 8, "bold"))
            hp_r = max(0.0, min(1.0, hp / max(max_hp, 1)))
            hp_c = self.colors["green"] if hp_r > 0.45 else (self.colors["gold"] if hp_r > 0.2 else self.colors["red"])
            sc.create_rectangle(x0 + 12, y0 + 30, x0 + 238, y0 + 44, fill="#0B1326", outline="")
            sc.create_rectangle(x0 + 12, y0 + 30, x0 + 12 + int(226 * hp_r), y0 + 44, fill=hp_c, outline="")
            sc.create_text(x0 + 244, y0 + 37, anchor="w", text=f"HP {hp}/{max_hp}", fill=self.colors["text_main"], font=("Segoe UI", 8, "bold"))
            mp_r = max(0.0, min(1.0, mp / max(max_mp, 1)))
            sc.create_rectangle(x0 + 12, y0 + 51, x0 + 238, y0 + 63, fill="#0B1326", outline="")
            sc.create_rectangle(x0 + 12, y0 + 51, x0 + 12 + int(226 * mp_r), y0 + 63, fill=self.colors["purple"], outline="")
            sc.create_text(x0 + 244, y0 + 57, anchor="w", text=f"MP {mp}/{max_mp}", fill=self.colors["purple"], font=("Segoe UI", 8, "bold"))
            sc.create_text(x0 + 12, y0 + 75, anchor="w", text=note, fill=note_col, font=("Segoe UI", 7, "italic"))

        def draw_stage(fx_text="", fx_color="#FBBF24", fx_side=0):
            if not win.winfo_exists():
                return
            sc.delete("all")
            w, h = max(sc.winfo_width(), 1180), 255
            bgp = self._get_bg_photo(w, h, 0.58, 0.82, (12, 20, 44), 0.28)
            if bgp:
                sc.create_image(0, 0, anchor="nw", image=bgp)
            else:
                self._draw_vertical_gradient(sc, w, h, [(0.0, (12, 22, 48)), (0.6, (22, 28, 64)), (1.0, (14, 18, 38))], 24)

            sc.create_polygon(60, h, 180, 198, w - 180, 198, w - 60, h, fill="#111C38", outline=self.colors["border_neon"], width=2)
            sc.create_oval(w // 2 - 150, 204, w // 2 + 150, 242, fill="#18294F", outline=self.colors["glow_cyan"], width=1)

            f1, f2 = st["f1"], st["f2"]
            if not f1 or not f2:
                return

            streak = f"RAJA ARENA • {st['streak1']} WINS" if st["gauntlet_over"] and st["hp1"] > 0 else (f"🔥 {st['streak1']} WIN" if st["streak1"] > 0 else "PETARUNG 1")
            draw_hud(18, 10, f"👑 {f1['nama']}  [{streak}]", st["guard1"], st["hp1"], st["max_hp1"], st["mp1"], st["max_mp1"], "⚠ Sisa HP terbawa (tanpa reset / heal)", "#93C5FD", self.colors["glow_cyan"], st["turn"] == 1 and not st["bout_over"])
            draw_hud(w - 383, 10, f"⚡ {f2['nama']}  [PENANTANG]", st["guard2"], st["hp2"], st["max_hp2"], st["mp2"], st["max_mp2"], f"✨ Kondisi Masuk: HP Penuh 100% ({f2['rank']})", "#FDE68A", self.colors["gold"], st["turn"] == 2 and not st["bout_over"])

            for side, f, (pw, ph), port, pcx, col, alive in [
                (1, f1, st["p1_size"], p1_port, 204, self.colors["glow_cyan"], st["hp1"] > 0),
                (2, f2, st["p2_size"], p2_port, w - 204, self.colors["gold"], st["hp2"] > 0),
            ]:
                px0, py0 = pcx - pw // 2, 162 - ph // 2
                sc.create_rectangle(px0 - 3, py0 - 3, px0 + pw + 3, py0 + ph + 3, fill=col if alive else "#475569", outline="")
                sc.create_window(px0, py0, anchor="nw", window=port)
                if not alive:
                    sc.create_rectangle(px0 - 3, py0 + ph - 16, px0 + pw + 3, py0 + ph + 3, fill="#7F1D1D", outline="")
                    sc.create_text(pcx, py0 + ph - 6, text="GUGUR / KO", fill="#FECACA", font=("Segoe UI", 7, "bold"))
                sc.create_text(pcx, py0 + ph + 14, text=f"⚔ {f['stats']['ATK']}   🛡 {f['stats']['DEF']}   ⚡ {f['stats']['SPD']}", fill=col, font=("Segoe UI", 8, "bold"))

            cx = w // 2
            sc.create_oval(cx - 32, 126, cx + 32, 190, fill="#192A4F", outline=self.colors["gold"], width=2)
            sc.create_text(cx, 158, text="FINISH" if st["gauntlet_over"] else "VS", fill=self.colors["gold"], font=("Segoe UI", 12 if st["gauntlet_over"] else 15, "bold"))

            if st["gauntlet_over"] or st["bout_over"]:
                champ = f1 if st["hp1"] > 0 else f2
                rem = st["hp1"] if st["hp1"] > 0 else st["hp2"]
                bcol = self.colors["gold"] if st["gauntlet_over"] else self.colors["green"]
                btxt = f"🏆 RAJA ARENA SURVIVAL: {champ['nama'].upper()} (SISA HP: {rem})!" if st["gauntlet_over"] else f"✔ PEMENANG DUEL #{st['bout']}: {champ['nama']} (SISA HP: {rem})"
                sc.create_rectangle(cx - 235, 84, cx + 235, 118, fill="#101C38", outline=bcol, width=2)
                sc.create_text(cx, 101, text=btxt, fill=bcol, font=("Segoe UI", 9, "bold"))
            else:
                act_f = f1 if st["turn"] == 1 else f2
                sc.create_text(cx, 98, text=f"Giliran Bertindak: {act_f['nama']}", fill=self.colors["glow_cyan"] if st["turn"] == 1 else self.colors["gold"], font=("Segoe UI", 10, "bold"))

            if fx_text:
                tx = (w - 204) if fx_side == 2 else (204 if fx_side == 1 else cx)
                ty = (162 - st["p2_size"][1] // 2) if fx_side == 2 else ((162 - st["p1_size"][1] // 2) if fx_side == 1 else 118)
                if fx_side in (1, 2):
                    sc.create_oval(tx - 40, 126, tx + 40, 198, outline=fx_color, width=3)
                    sc.create_line(tx - 34, 132, tx + 34, 192, fill=fx_color, width=3)
                sc.create_rectangle(tx - 118, ty - 28, tx + 118, ty - 4, fill="#091022", outline=fx_color, width=1)
                sc.create_text(tx, ty - 16, text=fx_text, fill=fx_color, font=("Segoe UI", 9, "bold"))

        # Area Bawah 3 Kolom: Kontrol | Klasemen Akhir | Log Duel
        bot = tk.Frame(win, bg=self.colors["bg_deep"])
        bot.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        # Kolom 1: Kontrol Duel
        ctrl = self._panel(bot, padx=12, pady=9, width=320)
        ctrl.pack(side="left", fill="y", padx=(0, 8))
        ctrl.pack_propagate(False)
        tk.Label(ctrl, text="🎮 KONTROL DUEL 1V1 SURVIVAL", bg=self.colors["bg_panel"], fg=self.colors["glow_cyan"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 3))

        def on_toggle_auto_next():
            if not auto_next_var.get() and not st["auto"] and st["next_job"] is not None:
                try:
                    win.after_cancel(st["next_job"])
                except Exception:
                    pass
                st["next_job"] = None
            refresh_auto_banner()
            update_ctrl()
            if auto_next_var.get() and st["bout_over"] and not st["gauntlet_over"]:
                next_challenger()

        chk_auto_next = tk.Checkbutton(
            ctrl, text="Otomatis Ganti Petarung & Bertarung", variable=auto_next_var,
            command=on_toggle_auto_next,
            bg="#10243E", fg="#6EE7B7", selectcolor="#091022", activebackground="#10243E", activeforeground="#6EE7B7",
            font=("Segoe UI", 8, "bold"), anchor="w", padx=6, pady=3, cursor="hand2",
        )
        chk_auto_next.pack(fill="x", pady=(0, 4))

        lbl_skill = tk.Label(ctrl, text="Jurus Andalan: -", bg=self.colors["bg_panel"], fg=self.colors["gold"], font=("Segoe UI", 8, "bold"), wraplength=296, justify="left")
        lbl_skill.pack(anchor="w", pady=(0, 4))

        btn_basic = self._btn(ctrl, "⚔ Serangan Dasar (+15 MP)", lambda: player_act("basic"), bg="#25638E", active_bg="#1C4E70", font_size=8, pady=5)
        btn_special = self._btn(ctrl, "🔥 Jurus Andalan (Butuh 40 MP)", lambda: player_act("special"), bg="#8B3A62", active_bg="#6E2B4D", font_size=8, pady=5)
        btn_guard = self._btn(ctrl, "🛡 Bertahan & Fokus (+30 MP, -50% DMG)", lambda: player_act("guard"), bg="#2C7A62", active_bg="#22614D", font_size=8, pady=5)
        for b in (btn_basic, btn_special, btn_guard):
            b.pack(fill="x", pady=2)

        btn_next = self._btn(ctrl, "➡ Lawan Penantang Berikutnya (HP Tetap)", lambda: next_challenger(), bg="#1E40AF", active_bg="#1E3A8A", font_size=8, pady=6, state="disabled")
        btn_next.pack(fill="x", pady=(5, 4))

        auto_row = tk.Frame(ctrl, bg=self.colors["bg_panel"])
        auto_row.pack(fill="x", pady=(1, 3))

        def toggle_auto():
            if st["gauntlet_over"]:
                reset_gauntlet()
            if st["auto"]:
                stop_auto()
                update_ctrl()
            else:
                auto_next_var.set(True)
                st["auto"] = True
                btn_auto.config(text="⏸ Hentikan Auto", bg="#9E3B4B")
                refresh_auto_banner()
                if st["bout_over"] and not st["gauntlet_over"]:
                    next_challenger()
                run_auto()

        btn_auto = self._btn(auto_row, "⚡ Auto-Play Semua", toggle_auto, bg="#434C8A", active_bg="#343B6E", font_size=8, pady=5)
        btn_auto.pack(side="left", fill="x", expand=True, padx=(0, 3))
        self._btn(auto_row, "🔄 Reset Survival", lambda: reset_gauntlet(), bg="#475569", active_bg="#334155", font_size=8, pady=5).pack(side="right", fill="x", expand=True, padx=(3, 0))

        def cycle_speed():
            st["speed_idx"] = (st["speed_idx"] + 1) % len(speed_levels)
            btn_speed.config(text=f"⚡ Kecepatan: {speed_levels[st['speed_idx']][0]}")
            refresh_auto_banner()

        btn_speed = self._btn(ctrl, f"⚡ Kecepatan: {speed_levels[st['speed_idx']][0]}", cycle_speed, bg="#1E335C", fg=self.colors["glow_cyan"], active_bg="#2B4982", font_size=8, pady=4)
        btn_speed.pack(fill="x", pady=(1, 0))

        # Kolom 2: Klasemen Akhir 1v1 Survival (Live & Final Standings)
        stand_card = self._panel(bot, border=self.colors["gold"], padx=10, pady=9, width=470)
        stand_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        stand_card.pack_propagate(False)

        stand_hdr = tk.Frame(stand_card, bg=self.colors["bg_panel"])
        stand_hdr.pack(fill="x", pady=(0, 5))
        lbl_stand_title = tk.Label(stand_hdr, text="🏆 KLASEMEN AKHIR 1V1 SURVIVAL", bg=self.colors["bg_panel"], fg=self.colors["gold"], font=("Segoe UI", 9, "bold"))
        lbl_stand_title.pack(side="left")
        btn_podium = self._btn(stand_hdr, "🏅 Podium Akhir", lambda: show_final_standings_modal(), bg="#3B4985", active_bg="#2E3A6B", font_size=7, padx=7, pady=2)
        btn_podium.pack(side="right")

        stand_canvas = tk.Canvas(stand_card, bg="#0D1730", highlightthickness=0)
        stand_sb = ttk.Scrollbar(stand_card, orient="vertical", command=stand_canvas.yview)
        stand_canvas.configure(yscrollcommand=stand_sb.set)
        stand_canvas.pack(side="left", fill="both", expand=True)
        stand_sb.pack(side="right", fill="y")
        stand_canvas.bind("<Enter>", lambda _: stand_canvas.bind_all("<MouseWheel>", lambda e: stand_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")))
        stand_canvas.bind("<Leave>", lambda _: stand_canvas.unbind_all("<MouseWheel>"))

        def get_sorted_standings():
            return sorted(
                st["records"].values(),
                key=lambda r: (
                    1 if r["is_champ"] else 0,
                    1 if (r["elim_duel"] == 0 and r["hp_rem"] > 0) else 0,
                    r["wins"],
                    r["max_streak"],
                    r["elim_duel"],
                    r["hp_rem"],
                    r["damage"],
                ),
                reverse=True,
            )

        def refresh_standings():
            if not win.winfo_exists():
                return
            stand_canvas.delete("all")
            rows = get_sorted_standings()
            cw = max(stand_canvas.winfo_width(), 435)
            hdr_h, rh = 28, 36
            ch = max(stand_canvas.winfo_height(), hdr_h + len(rows) * (rh + 1) + 4)
            stand_canvas.configure(scrollregion=(0, 0, cw, ch))

            stand_canvas.create_rectangle(0, 0, cw, hdr_h, fill="#192C52", outline="")
            cols = [
                (16, "center", "#"),
                (38, "w", "Karakter"),
                (172, "center", "Menang"),
                (222, "center", "Streak"),
                (256, "w", "Status / Hasil"),
                (cw - 8, "e", "Sisa HP"),
            ]
            for cx_pos, anc, title in cols:
                stand_canvas.create_text(cx_pos, hdr_h // 2, anchor=anc, text=title, fill=self.colors["glow_cyan"], font=("Segoe UI", 8, "bold"))
            stand_canvas.create_line(0, hdr_h, cw, hdr_h, fill=self.colors["border_neon"], width=1)

            for idx, rec in enumerate(rows, 1):
                y0 = hdr_h + 1 + (idx - 1) * (rh + 1)
                cy = y0 + rh // 2
                ch_obj = rec["char"]
                is_elim = rec["elim_duel"] > 0
                if idx == 1 and (rec["is_champ"] or rec["wins"] > 0):
                    bg_r, border_r = "#2B2618", self.colors["gold"]
                elif idx == 2:
                    bg_r, border_r = "#1E2B42", "#94A3B8"
                elif idx == 3:
                    bg_r, border_r = "#242129", "#D97706"
                else:
                    bg_r, border_r = ("#111C36" if is_elim else "#162647"), "#233B63"

                stand_canvas.create_rectangle(0, y0, cw, y0 + rh, fill=bg_r, outline="")
                if idx == 1:
                    stand_canvas.create_rectangle(0, y0, 3, y0 + rh, fill=self.colors["gold"], outline="")

                rank_lbl = {1: "🥇1", 2: "🥈2", 3: "🥉3"}.get(idx, f"{idx}.")
                rank_col = {1: "#FDE047", 2: "#E2E8F0", 3: "#FDBA74"}.get(idx, self.colors["text_muted"])
                stand_canvas.create_text(16, cy, text=rank_lbl, fill=rank_col, font=("Segoe UI", 8, "bold"))

                stand_canvas.create_text(38, y0 + 11, anchor="w", text=self._fit_text(ch_obj["nama"], 18), fill="#94A3B8" if is_elim else self.colors["text_main"], font=("Segoe UI", 8, "bold"))
                stand_canvas.create_text(38, y0 + 25, anchor="w", text=self._fit_text(f"{ch_obj['anime']} • {ch_obj['role']}", 22), fill="#64748B" if is_elim else self.colors["text_muted"], font=("Segoe UI", 7))

                stand_canvas.create_text(172, cy, text=str(rec["wins"]), fill=self.colors["green"] if rec["wins"] > 0 else self.colors["text_muted"], font=("Segoe UI", 8, "bold"))
                stand_canvas.create_text(222, cy, text=str(rec["max_streak"]), fill=self.colors["gold"] if rec["max_streak"] > 0 else self.colors["text_muted"], font=("Segoe UI", 8, "bold"))

                st_col = self.colors["gold"] if rec["is_champ"] else (self.colors["glow_cyan"] if not is_elim else "#F87171")
                stand_canvas.create_text(256, cy, anchor="w", text=self._fit_text(rec["status"], 18), fill=st_col, font=("Segoe UI", 7, "bold"))

                hp_txt = f"{rec['hp_rem']}/{rec['max_hp']}"
                hp_col = self.colors["green"] if rec["hp_rem"] > 0 else "#64748B"
                stand_canvas.create_text(cw - 8, cy, anchor="e", text=hp_txt, fill=hp_col, font=("Consolas", 8, "bold"))
                stand_canvas.create_line(0, y0 + rh, cw, y0 + rh, fill=border_r, width=1)

            lbl_stand_title.config(
                text="🏆 KLASEMEN AKHIR 1V1 SURVIVAL (FINAL)" if st["gauntlet_over"] else "📊 KLASEMEN SEMENTARA 1V1 SURVIVAL"
            )
            btn_podium.config(bg="#A67428" if st["gauntlet_over"] else "#3B4985")

        def show_final_standings_modal():
            rows = get_sorted_standings()
            dlg = tk.Toplevel(win)
            dlg.title("🏆 Ringkasan Klasemen Akhir Arena 1v1 Survival")
            dlg.geometry("760x440")
            dlg.configure(bg=self.colors["bg_deep"])
            dlg.transient(win)
            dlg.grab_set()

            top_b = tk.Frame(dlg, bg="#162647", padx=16, pady=10)
            top_b.pack(fill="x")
            title_txt = "🏆 KLASEMEN AKHIR ARENA 1V1 SURVIVAL (FINAL STANDINGS)" if st["gauntlet_over"] else "📊 KLASEMEN SEMENTARA ARENA 1V1 SURVIVAL"
            tk.Label(top_b, text=title_txt, bg="#162647", fg=self.colors["gold"], font=("Segoe UI", 11, "bold")).pack(side="left")

            box = self._panel(dlg, padx=12, pady=10)
            box.pack(fill="both", expand=True, padx=14, pady=12)

            headers = ["Peringkat", "Karakter", "Anime", "Role", "Menang", "Max Streak", "Total DMG", "Sisa HP", "Status Akhir"]
            widths = [8, 17, 16, 10, 7, 10, 10, 11, 22]
            hdr_f = tk.Frame(box, bg="#192C52", pady=6)
            hdr_f.pack(fill="x")
            for h_txt, w_c in zip(headers, widths):
                tk.Label(hdr_f, text=h_txt, width=w_c, bg="#192C52", fg=self.colors["glow_cyan"], font=("Segoe UI", 8, "bold"), anchor="w").pack(side="left", padx=2)

            for idx, rec in enumerate(rows, 1):
                c_obj = rec["char"]
                r_bg = "#2B2618" if idx == 1 else ("#162647" if idx % 2 == 1 else "#1C2F57")
                rf = tk.Frame(box, bg=r_bg, pady=5)
                rf.pack(fill="x", pady=1)
                medal = {1: "🥇 #1", 2: "🥈 #2", 3: "🥉 #3"}.get(idx, f"#{idx}")
                vals = [
                    medal, self._fit_text(c_obj["nama"], 16), self._fit_text(c_obj["anime"], 15),
                    c_obj["role"], str(rec["wins"]), str(rec["max_streak"]),
                    f"{rec['damage']:,}", f"{rec['hp_rem']}/{rec['max_hp']}", rec["status"],
                ]
                for v_txt, w_c in zip(vals, widths):
                    fg_c = self.colors["gold"] if idx == 1 else self.colors["text_main"]
                    tk.Label(rf, text=v_txt, width=w_c, bg=r_bg, fg=fg_c, font=("Segoe UI", 8, "bold" if idx == 1 else "normal"), anchor="w").pack(side="left", padx=2)

            self._btn(dlg, "✔ Tutup Klasemen", dlg.destroy, bg="#25638E", padx=16, pady=6).pack(pady=(0, 12))

        # Kolom 3: Log Pertarungan
        log_card = self._panel(bot, border=self.colors["border_subtle"], padx=10, pady=9, width=390)
        log_card.pack(side="right", fill="both", expand=False)
        log_card.pack_propagate(False)
        tk.Label(log_card, text="📜 LOG DUEL 1V1 SURVIVAL & ESTAFET JUARA", bg=self.colors["bg_panel"], fg=self.colors["gold"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))

        log_box = tk.Frame(log_card, bg="#0C152B")
        log_box.pack(fill="both", expand=True)
        log_txt = tk.Text(log_box, bg="#0C152B", fg=self.colors["text_main"], font=("Consolas", 8), relief="flat", wrap="word", state="disabled", padx=7, pady=5)
        log_sb = ttk.Scrollbar(log_box, orient="vertical", command=log_txt.yview)
        log_txt.configure(yscrollcommand=log_sb.set)
        log_txt.pack(side="left", fill="both", expand=True)
        log_sb.pack(side="right", fill="y")
        for tag, fg in [("sys", "#67C5E8"), ("p1", "#7DD3FC"), ("p2", "#FCD34D"), ("crit", "#F87171"), ("skill", "#C084FC"), ("carry", "#FB923C"), ("win", "#4EC99B")]:
            log_txt.tag_configure(tag, foreground=fg)

        def log(msg: str, tag: str = "sys"):
            if win.winfo_exists():
                log_txt.configure(state="normal")
                log_txt.insert("end", msg + "\n", tag)
                log_txt.see("end")
                log_txt.configure(state="disabled")

        def update_ctrl():
            if not win.winfo_exists():
                return
            lbl_bout_badge.config(text=f"DUEL #{st['bout']} • RONDE {st['round']}")
            if st["gauntlet_over"] or st["bout_over"]:
                for b in (btn_basic, btn_special, btn_guard):
                    b.config(state="disabled")
                if st["gauntlet_over"]:
                    btn_next.config(state="disabled", text="🏁 Seluruh Penantang Selesai", bg="#1E293B")
                    lbl_skill.config(text="🏆 Survival selesai! Cek Klasemen Akhir di tengah atau klik 'Reset Survival'.", fg=self.colors["gold"])
                else:
                    nc = next((c for c in self.characters if c["id"] == st["queue"][0]), None) if st["queue"] else None
                    if auto_next_var.get():
                        btn_next.config(state="normal", text=f"⏩ Otomatis Masuk: {nc['nama']}..." if nc else "⏩ Penantang Berikutnya...", bg="#25638E")
                        lbl_skill.config(text=f"🔄 Otomatis mengganti ke {nc['nama']} & langsung bertarung..." if nc else "Memproses...", fg="#6EE7B7")
                    else:
                        btn_next.config(state="normal", text=f"➡ Lawan {nc['nama']} (HP Tetap)" if nc else "➡ Penantang Berikutnya", bg="#25638E")
                        lbl_skill.config(text="Duel selesai! Klik tombol biru di bawah untuk memasukkan penantang baru.", fg=self.colors["glow_cyan"])
                return

            btn_next.config(state="disabled", text="➡ Menunggu Hasil Duel...", bg="#1E293B")
            is_p1 = st["turn"] == 1
            act_c = st["f1"] if is_p1 else st["f2"]
            act_mp = st["mp1"] if is_p1 else st["mp2"]
            sk_name = act_c["equipment"].get("Jurus Andalan", "Ultimate Strike")
            if is_p1 and not st["auto"]:
                lbl_skill.config(text=f"🔵 Giliran Anda ({act_c['nama']}) • Jurus: {sk_name}", fg=self.colors["glow_cyan"])
                btn_basic.config(state="normal")
                btn_guard.config(state="normal")
                btn_special.config(state="normal" if act_mp >= 40 else "disabled", text=f"🔥 {self._fit_text(sk_name, 24)} (40 MP)" if act_mp >= 40 else f"🔥 Jurus Andalan (MP {act_mp}/40)", bg="#8B3A62" if act_mp >= 40 else "#3B2A3E")
            else:
                lbl_skill.config(text=f"⚡ Giliran {act_c['nama']} sedang bertindak...", fg=self.colors["gold"])
                for b in (btn_basic, btn_special, btn_guard):
                    b.config(state="disabled")

        ai_act = lambda p1: "special" if (st["mp1"] if p1 else st["mp2"]) >= 40 else ("guard" if (st["hp1"] if p1 else st["hp2"]) < (st["max_hp1"] if p1 else st["max_hp2"]) * 0.28 and random.random() < 0.3 else "basic")

        def exec_turn(action: str):
            if st["bout_over"] or st["gauntlet_over"] or not win.winfo_exists():
                return
            is_p1 = st["turn"] == 1
            atk_c, def_c = (st["f1"], st["f2"]) if is_p1 else (st["f2"], st["f1"])
            tag, t_side = ("p1", 2) if is_p1 else ("p2", 1)
            st["guard1" if is_p1 else "guard2"] = False
            guarded = st["guard2" if is_p1 else "guard1"]
            prefix = f"[D{st['bout']}-R{st['round']}]"
            turn_delay, next_delay = get_delays()

            if action == "guard":
                st["guard1" if is_p1 else "guard2"] = True
                mp_k, max_k = ("mp1", "max_mp1") if is_p1 else ("mp2", "max_mp2")
                st[mp_k] = min(st[max_k], st[mp_k] + 30)
                log(f"{prefix} {atk_c['nama']} bertahan (-50% DMG) & +30 MP.", tag)
                draw_stage("🛡 SIAGA & +30 MP", "#4EC99B", 1 if is_p1 else 2)
            elif action == "special" and st["mp1" if is_p1 else "mp2"] >= 40:
                st["mp1" if is_p1 else "mp2"] -= 40
                dmg = max(180, int(round(atk_c["stats"]["ATK"] * 18.5 * random.uniform(0.95, 1.12) * (100.0 / (100.0 + def_c["stats"]["DEF"] * 0.45)) * (0.5 if guarded else 1.0))))
                hp_k = "hp2" if is_p1 else "hp1"
                st[hp_k] = max(0, st[hp_k] - dmg)
                st["records"][atk_c["id"]]["damage"] += dmg
                log(f"{prefix} 🔥 {atk_c['nama']} -> '{atk_c['equipment'].get('Jurus Andalan', 'Jurus')}' ({def_c['nama']} -{dmg} HP)!", "skill")
                draw_stage(f"🔥 -{dmg} HP!", "#C084FC", t_side)
            else:
                mp_k, max_k = ("mp1", "max_mp1") if is_p1 else ("mp2", "max_mp2")
                st[mp_k] = min(st[max_k], st[mp_k] + 15)
                if random.random() < max(0.04, min(0.24, (def_c["stats"]["SPD"] - atk_c["stats"]["SPD"]) * 0.006 + 0.06)):
                    log(f"{prefix} {atk_c['nama']} menyerang, {def_c['nama']} menghindar!", tag)
                    draw_stage("💨 DODGE / MELESET!", "#94A3B8", t_side)
                else:
                    crit = random.random() < max(0.10, min(0.45, atk_c["stats"]["SPD"] * 0.0032))
                    dmg = max(90, int(round(atk_c["stats"]["ATK"] * 10.5 * random.uniform(0.92, 1.08) * (1.55 if crit else 1.0) * (100.0 / (100.0 + def_c["stats"]["DEF"] * 0.65)) * (0.5 if guarded else 1.0))))
                    hp_k = "hp2" if is_p1 else "hp1"
                    st[hp_k] = max(0, st[hp_k] - dmg)
                    st["records"][atk_c["id"]]["damage"] += dmg
                    cl = " ⚡CRIT!" if crit else ""
                    log(f"{prefix} {atk_c['nama']} menyerang -> {dmg} DMG{cl} (+15 MP).", "crit" if crit else tag)
                    draw_stage(f"💥 -{dmg} HP{cl}", "#F87171" if crit else ("#67C5E8" if is_p1 else "#E5B84B"), t_side)

            if st["f1"] and st["f2"]:
                st["records"][st["f1"]["id"]]["hp_rem"] = st["hp1"]
                st["records"][st["f2"]["id"]]["hp_rem"] = st["hp2"]

            if st["hp1"] <= 0 or st["hp2"] <= 0:
                st["bout_over"] = True
                p1_won = st["hp1"] > 0
                winner, loser = (st["f1"], st["f2"]) if p1_won else (st["f2"], st["f1"])
                rem, mx = (st["hp1"], st["max_hp1"]) if p1_won else (st["hp2"], st["max_hp2"])
                if loser["id"] not in st["defeated"]:
                    st["defeated"].append(loser["id"])
                st["streak1"] = (st["streak1"] + 1) if p1_won else 1

                w_rec, l_rec = st["records"][winner["id"]], st["records"][loser["id"]]
                w_rec["wins"] += 1
                w_rec["streak"] += 1
                w_rec["max_streak"] = max(w_rec["max_streak"], w_rec["streak"])
                w_rec["hp_rem"] = rem

                l_rec["hp_rem"] = 0
                l_rec["streak"] = 0
                l_rec["elim_duel"] = st["bout"]
                l_rec["status"] = f"Gugur vs {winner['nama']} (D#{st['bout']})"

                log(f"🏆 DUEL #{st['bout']} DIMENANGKAN {winner['nama'].upper()}! (Sisa HP: {rem}/{mx})", "win")
                if not st["queue"]:
                    st["gauntlet_over"] = True
                    w_rec["is_champ"] = True
                    w_rec["status"] = "👑 RAJA ARENA (JUARA)"
                    stop_auto()
                    log("=" * 48, "win")
                    log(f"👑 RAJA ARENA SURVIVAL: {winner['nama'].upper()} (SISA HP: {rem}/{mx})!", "win")
                    log("🏆 KLASEMEN AKHIR 1V1 SURVIVAL TELAH TERBENTUK!", "win")
                    log("=" * 48, "win")
                else:
                    w_rec["status"] = f"🔥 Bertahan ({w_rec['wins']}W)"
                    log(f"⚠ SURVIVAL: {winner['nama']} lanjut dengan sisa HP {rem}/{mx}!", "carry")
                    if auto_next_var.get() or st["auto"]:
                        st["next_job"] = win.after(next_delay, next_challenger)

                refresh_standings()
                refresh_auto_banner()
                draw_stage()
                update_ctrl()
                return

            refresh_standings()
            if st["turn"] == 2:
                st["round"] += 1
            st["turn"] = 2 if st["turn"] == 1 else 1
            update_ctrl()
            if st["turn"] == 2 and not st["auto"] and not st["bout_over"]:
                st["ai_job"] = win.after(max(220, int(turn_delay * 0.8)), lambda: exec_turn(ai_act(False)))

        def player_act(action: str):
            if st["turn"] == 1 and not st["bout_over"] and not st["gauntlet_over"]:
                exec_turn(action)

        def setup_bout(f1, f2, carry_hp=None, carry_max_hp=None, carry_mp=None, carry_max_mp=None):
            st.update({
                "round": 1, "bout_over": False, "f1": f1, "f2": f2,
                "hp1": carry_hp if carry_hp is not None else max(100, int(f1["stats"]["HP"])),
                "max_hp1": carry_max_hp if carry_max_hp is not None else max(100, int(f1["stats"]["HP"])),
                "mp1": carry_mp if carry_mp is not None else min(100, max(20, int(f1["stats"]["MP"] // 2))),
                "max_mp1": carry_max_mp if carry_max_mp is not None else max(100, int(f1["stats"]["MP"])),
                "guard1": False,
                "hp2": max(100, int(f2["stats"]["HP"])), "max_hp2": max(100, int(f2["stats"]["HP"])),
                "mp2": min(100, max(20, int(f2["stats"]["MP"] // 2))), "max_mp2": max(100, int(f2["stats"]["MP"])),
                "guard2": False,
            })
            st["turn"] = 1 if f1["stats"]["SPD"] >= f2["stats"]["SPD"] else 2
            var_f1.set(f"{f1['id']} - {f1['nama']} ({f1['anime']})")
            st["p1_size"] = self._draw_character_portrait(p1_port, f1, 130, 106)
            st["p2_size"] = self._draw_character_portrait(p2_port, f2, 130, 106)

            if f1["id"] in st["records"]:
                st["records"][f1["id"]]["hp_rem"] = st["hp1"]
                st["records"][f1["id"]]["status"] = f"🔥 Bertanding ({st['records'][f1['id']]['wins']}W)" if st["bout"] > 1 else "⚔ Bertanding"
            if f2["id"] in st["records"]:
                st["records"][f2["id"]]["hp_rem"] = st["hp2"]
                st["records"][f2["id"]]["status"] = "⚔ Penantang Aktif"

            refresh_queue()
            refresh_standings()

        def next_challenger():
            if not st["bout_over"] or not st["queue"] or not win.winfo_exists():
                return
            if st["next_job"] is not None:
                try:
                    win.after_cancel(st["next_job"])
                except Exception:
                    pass
                st["next_job"] = None

            p1_won = st["hp1"] > 0
            winner = st["f1"] if p1_won else st["f2"]
            c_hp, c_mhp = (st["hp1"], st["max_hp1"]) if p1_won else (st["hp2"], st["max_hp2"])
            c_mp, c_mmp = (st["mp1"], st["max_mp1"]) if p1_won else (st["mp2"], st["max_mp2"])
            next_id = st["queue"].pop(0)
            challenger = next((c for c in self.characters if c["id"] == next_id), None)
            if not challenger:
                return
            st["bout"] += 1
            setup_bout(winner, challenger, c_hp, c_mhp, c_mp, c_mmp)
            log("-" * 48, "sys")
            log(f"[AUTO-NEXT] Penantang baru masuk: {challenger['nama']} (HP 100%)!", "sys")
            log(f"⚔ DUEL #{st['bout']}: {winner['nama']} [SISA HP: {c_hp}/{c_mhp}] VS {challenger['nama']} [HP: {st['hp2']}/{st['max_hp2']}]", "carry")
            draw_stage()
            update_ctrl()
            if st["turn"] == 2 and not st["auto"]:
                st["ai_job"] = win.after(max(240, int(get_delays()[0] * 0.8)), lambda: exec_turn(ai_act(False)))

        def run_auto():
            if not st["auto"] or st["gauntlet_over"] or not win.winfo_exists():
                stop_auto()
                return
            if not st["bout_over"]:
                exec_turn(ai_act(st["turn"] == 1))
            if st["auto"] and not st["gauntlet_over"] and win.winfo_exists():
                turn_d, next_d = get_delays()
                st["auto_job"] = win.after(next_d + 80 if st["bout_over"] else turn_d, run_auto)

        def swap_challenger(_e=None):
            if st["gauntlet_over"]:
                return
            cid = var_f2.get().split(" - ")[0]
            if not st["f1"] or cid == st["f1"]["id"] or (st["f2"] and cid == st["f2"]["id"]):
                return
            nc = next((c for c in self.characters if c["id"] == cid), None)
            if not nc:
                return
            was_auto = st["auto"]
            cancel_timers()

            if st["bout_over"] and st["hp1"] <= 0 and st["f2"]:
                champ_f1 = st["f2"]
                c_hp, c_mhp, c_mp, c_mmp = st["hp2"], st["max_hp2"], st["mp2"], st["max_mp2"]
                st["bout"] += 1
            else:
                champ_f1 = st["f1"]
                c_hp, c_mhp, c_mp, c_mmp = st["hp1"], st["max_hp1"], st["mp1"], st["max_mp1"]
                old = st["f2"]
                if old and old["id"] not in st["defeated"] and old["id"] not in st["queue"]:
                    st["queue"].append(old["id"])
                    st["records"][old["id"]]["status"] = "Menunggu Antrean"

            if cid in st["queue"]:
                st["queue"].remove(cid)
            setup_bout(champ_f1, nc, c_hp, c_mhp, c_mp, c_mmp)
            log(f"🔄 Penantang diganti menjadi {nc['nama']} (HP Penuh {st['hp2']})!", "sys")
            draw_stage()
            update_ctrl()
            if was_auto:
                run_auto()
            elif st["turn"] == 2:
                st["ai_job"] = win.after(450, lambda: exec_turn(ai_act(False)))

        def reset_gauntlet(_e=None):
            stop_auto()
            id1 = var_f1.get().split(" - ")[0]
            f1 = next((c for c in self.characters if c["id"] == id1), self.characters[0])
            others = [c["id"] for c in self.characters if c["id"] != f1["id"]]
            f2 = next((c for c in self.characters if c["id"] == others[0]), self.characters[1])
            records = {
                c["id"]: {
                    "char": c, "wins": 0, "streak": 0, "max_streak": 0, "damage": 0,
                    "hp_rem": int(c["stats"]["HP"]), "max_hp": int(c["stats"]["HP"]),
                    "status": "Menunggu Antrean", "elim_duel": 0, "is_champ": False,
                }
                for c in self.characters
            }
            st.update({"bout": 1, "streak1": 0, "queue": others[1:], "defeated": [], "records": records, "gauntlet_over": False})
            setup_bout(f1, f2)
            log_txt.configure(state="normal")
            log_txt.delete("1.0", "end")
            log_txt.configure(state="disabled")
            log(f"=== ARENA 1V1 SURVIVAL DIMULAI ({len(self.characters)} PETARUNG) ===", "sys")
            log("📌 Aturan: Pemenang lanjut dengan SISA HP terakhir (tanpa reset/heal).", "carry")
            log(f"⚔ DUEL #1: {f1['nama']} ({st['hp1']} HP) VS {f2['nama']} ({st['hp2']} HP)!", "sys")
            refresh_auto_banner()
            draw_stage()
            update_ctrl()
            if st["turn"] == 2:
                st["ai_job"] = win.after(480, lambda: exec_turn(ai_act(False)))

        combo_f1.bind("<<ComboboxSelected>>", reset_gauntlet)
        combo_f2.bind("<<ComboboxSelected>>", swap_challenger)
        sc.bind("<Configure>", lambda _e: draw_stage())
        stand_canvas.bind("<Configure>", lambda _e: refresh_standings())
        win.after(60, reset_gauntlet)

    # --- Mode Komparasi Statistik (VS Mode) ---
    def _open_compare_modal(self):
        if len(self.characters) < 2:
            messagebox.showwarning("Data Kurang", "Minimal diperlukan 2 karakter untuk melakukan perbandingan.")
            return

        win = tk.Toplevel(self.root)
        win.title("⚔ Mode Perbandingan Statistik Karakter (VS Mode)")
        win.geometry("980x690")
        win.minsize(920, 640)
        win.configure(bg=self.colors["bg_deep"])
        win.transient(self.root)
        win.grab_set()

        top = tk.Frame(win, bg="#162647", padx=18, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="⚔ ARENA PERBANDINGAN STATISTIK & PERLENGKAPAN KARAKTER", bg="#162647", fg=self.colors["gold"], font=("Segoe UI", 12, "bold")).pack(side="left")

        opts = [f"{c['id']} - {c['nama']} ({c['anime']})" for c in self.characters]
        sel = self._get_selected_character()
        i1 = self.characters.index(sel) if sel in self.characters else 0
        i2 = 1 if i1 == 0 else 0

        sel_bar = self._panel(win, padx=16, pady=12)
        sel_bar.pack(fill="x", padx=16, pady=(12, 8))

        def build_picker(side, border_col, title, default_idx):
            box = tk.Frame(sel_bar, bg=self.colors["bg_panel"])
            box.pack(side=side, fill="x", expand=True)
            pb = tk.Frame(box, bg=border_col, padx=2, pady=2)
            pb.pack(side=side, padx=(0, 10) if side == "left" else (10, 0))
            pc = tk.Canvas(pb, width=72, height=82, bg="#090D1A", highlightthickness=0)
            pc.pack()
            ctrl = tk.Frame(box, bg=self.colors["bg_panel"])
            ctrl.pack(side=side, fill="x", expand=True)
            tk.Label(ctrl, text=title, bg=self.colors["bg_panel"], fg=border_col, font=("Segoe UI", 8, "bold")).pack(anchor="w" if side == "left" else "e", pady=(4, 4))
            var = tk.StringVar(value=opts[default_idx])
            cb = ttk.Combobox(ctrl, textvariable=var, values=opts, state="readonly", font=("Segoe UI", 9, "bold"))
            cb.pack(fill="x")
            return pc, var, cb

        c1_port, var_c1, cb1 = build_picker("left", self.colors["glow_cyan"], "🔵 KARAKTER 1 (SISI KIRI)", i1)
        tk.Label(sel_bar, text="⚡ VS ⚡", bg=self.colors["bg_panel"], fg=self.colors["red"], font=("Segoe UI", 14, "bold"), padx=18).pack(side="left")
        c2_port, var_c2, cb2 = build_picker("right", self.colors["gold"], "🟡 KARAKTER 2 (SISI KANAN)", i2)

        cc = tk.Canvas(win, height=240, bg=self.colors["bg_panel"], highlightbackground=self.colors["border_subtle"], highlightthickness=1)
        cc.pack(fill="x", padx=16, pady=(0, 10))

        cards = tk.Frame(win, bg=self.colors["bg_deep"])
        cards.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        def build_card(side, col):
            card = self._panel(cards, border=col, padx=14, pady=10)
            card.pack(side=side, fill="both", expand=True, padx=(0, 6) if side == "left" else (6, 0))
            lt = tk.Label(card, text="-", bg=self.colors["bg_panel"], fg=col, font=("Segoe UI", 11, "bold"), anchor="w")
            lt.pack(fill="x")
            lm = tk.Label(card, text="-", bg=self.colors["bg_panel"], fg=self.colors["text_muted"], font=("Segoe UI", 8, "bold"), anchor="w")
            lm.pack(fill="x", pady=(2, 8))
            rows = {}
            for k, lbl in [("Senjata Utama", "🗡 Senjata"), ("Pelindung (Armor)", "🛡 Pelindung"), ("Aksesori / Relik", "💍 Aksesori"), ("Jurus Andalan", "🔥 Jurus")]:
                r = tk.Frame(card, bg=self.colors["bg_card"], padx=8, pady=4)
                r.pack(fill="x", pady=2)
                tk.Label(r, text=f"{lbl}:", bg=self.colors["bg_card"], fg=self.colors["text_muted"], font=("Segoe UI", 8, "bold"), width=13, anchor="w").pack(side="left")
                v = tk.Label(r, text="-", bg=self.colors["bg_card"], fg=self.colors["text_main"], font=("Segoe UI", 8, "bold"), anchor="w", wraplength=260, justify="left")
                v.pack(side="left", fill="x", expand=True)
                rows[k] = v
            return lt, lm, rows

        c1_t, c1_m, c1_r = build_card("left", self.colors["glow_cyan"])
        c2_t, c2_m, c2_r = build_card("right", self.colors["gold"])
        role_icons = {"Assassin": "🗡 Assassin", "Mage": "🔮 Mage", "Swordsman": "⚔ Swordsman", "Fighter": "🥊 Fighter"}

        def refresh(_e=None):
            c1 = next((c for c in self.characters if c["id"] == var_c1.get().split(" - ")[0]), self.characters[0])
            c2 = next((c for c in self.characters if c["id"] == var_c2.get().split(" - ")[0]), self.characters[1])
            self._draw_character_portrait(c1_port, c1, 96, 84)
            self._draw_character_portrait(c2_port, c2, 96, 84)

            p1 = round(c1["stats"]["HP"] / 100 + sum(c1["stats"][k] for k in ("ATK", "DEF", "SPD", "MP")), 1)
            p2 = round(c2["stats"]["HP"] / 100 + sum(c2["stats"][k] for k in ("ATK", "DEF", "SPD", "MP")), 1)

            cc.delete("all")
            cc.update_idletasks()
            cx = max(cc.winfo_width(), 930) // 2
            max_bw = cx - 144

            cc.create_text(cx - 62, 20, anchor="e", text=f"{'🏆 ' if p1 > p2 else ''}{c1['nama']}  [Power: {p1}]", fill=self.colors["glow_cyan"], font=("Segoe UI", 10, "bold"))
            cc.create_text(cx + 62, 20, anchor="w", text=f"[Power: {p2}]  {c2['nama']}{' 🏆' if p2 > p1 else ''}", fill=self.colors["gold"], font=("Segoe UI", 10, "bold"))

            y = 46
            for lbl, key, mx in [("♥ HP", "HP", 10000), ("⚔ ATK", "ATK", 100), ("🛡 DEF", "DEF", 100), ("⚡ SPD", "SPD", 100), ("🔮 MP", "MP", 100)]:
                v1, v2 = c1["stats"][key], c2["stats"][key]
                w1, w2 = int(max_bw * min(max(v1 / mx, 0.0), 1.0)), int(max_bw * min(max(v2 / mx, 0.0), 1.0))
                cc.create_rectangle(cx - 42, y, cx + 42, y + 18, fill="#101B36", outline=self.colors["border_subtle"])
                cc.create_text(cx, y + 9, text=lbl, fill=self.colors["text_main"], font=("Segoe UI", 8, "bold"))
                cc.create_rectangle(cx - 62 - max_bw, y + 2, cx - 62, y + 16, fill="#101B36", outline="")
                cc.create_rectangle(cx - 62 - w1, y + 2, cx - 62, y + 16, fill=self.colors["glow_cyan"], outline="")
                cc.create_text(cx - 70 - max_bw, y + 9, anchor="e", text=f"★ {v1}" if v1 > v2 else str(v1), fill=self.colors["green"] if v1 > v2 else self.colors["text_main"], font=("Segoe UI", 9, "bold"))
                cc.create_rectangle(cx + 62, y + 2, cx + 62 + max_bw, y + 16, fill="#101B36", outline="")
                cc.create_rectangle(cx + 62, y + 2, cx + 62 + w2, y + 16, fill=self.colors["gold"], outline="")
                cc.create_text(cx + 70 + max_bw, y + 9, anchor="w", text=f"{v2} ★" if v2 > v1 else str(v2), fill=self.colors["green"] if v2 > v1 else self.colors["text_main"], font=("Segoe UI", 9, "bold"))
                y += 37

            for ch, lt, lm, rows in [(c1, c1_t, c1_m, c1_r), (c2, c2_t, c2_m, c2_r)]:
                lt.config(text=f"👑 {ch['nama']} ({ch['rank']})")
                lm.config(text=f"🎬 {ch['anime']}  •  {role_icons.get(ch['role'], '🛡 ' + ch['role'])}  •  ✨ {ch['elemen']}")
                for slot, widget in rows.items():
                    widget.config(text=ch["equipment"].get(slot, "-"))

        cb1.bind("<<ComboboxSelected>>", refresh)
        cb2.bind("<<ComboboxSelected>>", refresh)
        win.after(60, refresh)


if __name__ == "__main__":
    root = tk.Tk()
    AnimeCharacterApp(root)
    root.mainloop()