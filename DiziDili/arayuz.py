import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, ttk
import subprocess
import re
import webbrowser

# --- AYARLAR VE RENKLER ---
ANAHTAR_KELIMELER = ["tam_sayi", "metin", "mantik", "dizi", "boyut_", "cikti_ver", "girdi_al", "tahti_devret", "gece_nobeti", "eger", "degilse", "gorev_baslat", "gorevi_yap", "Valar_morghulis_", "dogru", "yanlis"]
TEMALAR = {
    "Karanlık": {"bg": "#1e1e1e", "fg": "#d4d4d4", "sidebar": "#333333", "top": "#2d2d2d", "line": "#858585"},
    "Aydınlık": {"bg": "#ffffff", "fg": "#000000", "sidebar": "#f3f3f3", "top": "#e1e1e1", "line": "#a0a0a0"}
}

class LineNumbers(tk.Canvas):
    def __init__(self, *args, **kwargs):
        tk.Canvas.__init__(self, *args, **kwargs)
        self.textwidget = None

    def redraw(self, *args):
        self.delete("all")
        if not self.textwidget: return
        i = self.textwidget.index("@0,0")
        while True:
            dline = self.textwidget.dlineinfo(i)
            if dline is None: break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.create_text(2, y, anchor="nw", text=linenum, fill="#858585", font=("Consolas", 10))
            i = self.textwidget.index("%s+1line" % i)

class EssosIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("Essos IDE V8.0 Master Pro")
        self.root.geometry("1200x850")
        self.current_font_size = 13
        self.current_theme = "Karanlık"
        self.setup_ui()
        self.setup_events()
        self.renklendir()

    def setup_ui(self):
        # SIDEBAR
        self.sidebar = tk.Frame(self.root, bg=TEMALAR[self.current_theme]["sidebar"], width=60)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.create_sidebar_btn("📄", self.yeni_dosya)
        self.create_sidebar_btn("📂", self.dosya_ac)
        self.create_sidebar_btn("💾", self.dosya_kaydet)
        self.create_sidebar_btn("⚙️", self.ayarlar_penceresi)

        # ÜST PANEL
        self.ust = tk.Frame(self.root, bg=TEMALAR[self.current_theme]["top"], height=45)
        self.ust.pack(side=tk.TOP, fill=tk.X)
        tk.Label(self.ust, text="⚔️ ESSOS MASTER PRO", bg=self.ust["bg"], fg="white", font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT, padx=15)
        tk.Button(self.ust, text="▶ RUN", command=self.kodu_calistir, bg="#4CAF50", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=20).pack(side=tk.RIGHT, padx=15, pady=8)

        # EDİTÖR & TERMİNAL
        self.paned = tk.PanedWindow(self.root, orient=tk.VERTICAL, bg="#252526", sashwidth=4)
        self.paned.pack(fill=tk.BOTH, expand=True)

        self.editor_frame = tk.Frame(self.paned, bg="#1e1e1e")
        self.paned.add(self.editor_frame, height=550)

        self.line_numbers = LineNumbers(self.editor_frame, width=35, bg="#1e1e1e", bd=0, highlightthickness=0)
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        self.editor = scrolledtext.ScrolledText(self.editor_frame, bg="#1e1e1e", fg="#d4d4d4", insertbackground="white", font=("Consolas", self.current_font_size), borderwidth=0, undo=True)
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.line_numbers.textwidget = self.editor

        self.terminal = scrolledtext.ScrolledText(self.paned, bg="#000000", fg="#4ec9b0", font=("Consolas", 10), state=tk.DISABLED)
        self.paned.add(self.terminal, height=150)
        
        self.suggestion_list = tk.Listbox(self.root, bg="#2d2d2d", fg="white", font=("Consolas", 10), height=5)

    def ayarlar_penceresi(self):
        win = tk.Toplevel(self.root)
        win.title("Ayarlar")
        win.geometry("300x200")
        win.configure(bg="#2d2d2d")

        tk.Label(win, text="Yazı Boyutu:", bg="#2d2d2d", fg="white").pack(pady=5)
        fs = tk.Spinbox(win, from_=8, to=30, command=lambda: self.font_degistir(fs.get()))
        fs.delete(0, "end"); fs.insert(0, self.current_font_size)
        fs.pack()

        tk.Label(win, text="Tema Seçimi:", bg="#2d2d2d", fg="white").pack(pady=5)
        theme_btn = tk.Button(win, text="Tema Değiştir", command=self.tema_degistir)
        theme_btn.pack()

    def font_degistir(self, size):
        self.current_font_size = int(size)
        self.editor.configure(font=("Consolas", self.current_font_size))
        self.line_numbers.redraw()

    def tema_degistir(self):
        self.current_theme = "Aydınlık" if self.current_theme == "Karanlık" else "Karanlık"
        t = TEMALAR[self.current_theme]
        self.editor.configure(bg=t["bg"], fg=t["fg"], insertbackground="white" if self.current_theme == "Karanlık" else "black")
        self.sidebar.configure(bg=t["sidebar"])
        self.ust.configure(bg=t["top"])
        self.line_numbers.configure(bg=t["bg"])
        self.line_numbers.redraw()

    def create_sidebar_btn(self, text, func):
        btn = tk.Label(self.sidebar, text=text, bg=self.sidebar["bg"], fg="#858585", font=("Arial", 20), pady=15, cursor="hand2")
        btn.pack(); btn.bind("<Button-1>", lambda e: func())
        return btn

    def setup_events(self):
        self.editor.bind("<KeyRelease>", self.on_key_release)
        self.editor.bind("<Button-3>", self.show_context_menu)
        self.editor.bind("<Tab>", self.complete_word)
        self.editor.bind("<MouseWheel>", lambda e: self.line_numbers.redraw())
        self.editor.tag_config("degisken", foreground="#569cd6")
        self.editor.tag_config("kontrol", foreground="#c586c0")
        self.editor.tag_config("komut", foreground="#ce9178")
        self.editor.tag_config("yorum", foreground="#6a9955")
        self.editor.tag_config("metin", foreground="#d69d85")

    def on_key_release(self, event):
        self.renklendir(); self.line_numbers.redraw()
        if event.keysym in ["BackSpace", "Return", "space", "Escape"]: self.suggestion_list.place_forget(); return
        word = self.get_current_word()
        if len(word) >= 2:
            matches = [w for w in ANAHTAR_KELIMELER if w.startswith(word)]
            if matches:
                self.suggestion_list.delete(0, "end")
                for w in matches: self.suggestion_list.insert("end", w)
                pos = self.editor.bbox(tk.INSERT)
                if pos: self.suggestion_list.place(x=pos[0]+100, y=pos[1]+100)
            else: self.suggestion_list.place_forget()
        else: self.suggestion_list.place_forget()

    def get_current_word(self):
        try:
            pos = self.editor.index(tk.INSERT)
            start = self.editor.index(f"{pos} wordstart")
            return self.editor.get(start, pos).strip()
        except: return ""

    def complete_word(self, event=None):
        if self.suggestion_list.winfo_viewable():
            sel = self.suggestion_list.get(tk.ACTIVE)
            if sel:
                pos = self.editor.index(tk.INSERT)
                start = self.editor.index(f"{pos} wordstart")
                self.editor.delete(start, pos); self.editor.insert(start, sel)
                self.suggestion_list.place_forget(); self.renklendir()
            return "break"
        return None

    def renklendir(self):
        kod = self.editor.get("1.0", tk.END)
        for tag in ["degisken", "kontrol", "komut", "yorum", "metin"]: self.editor.tag_remove(tag, "1.0", tk.END)
        for m in re.finditer(r"Valar_morghulis_.*", kod): self.editor.tag_add("yorum", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        for k in ["tam_sayi", "dizi", "metin", "mantik"]:
            for m in re.finditer(r"\b"+k+r"\b", kod): self.editor.tag_add("degisken", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        for k in ["gece_nobeti", "eger", "degilse", "gorev_baslat", "gorevi_yap"]:
            for m in re.finditer(r"\b"+k+r"\b", kod): self.editor.tag_add("kontrol", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        for k in ["cikti_ver", "tahti_devret", "girdi_al"]:
            for m in re.finditer(r"\b"+k+r"\b", kod): self.editor.tag_add("komut", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        for m in re.finditer(r"\"(.*?)\"", kod): self.editor.tag_add("metin", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")

    def show_context_menu(self, event):
        m = tk.Menu(self.root, tearoff=0, bg="#2d2d2d", fg="white")
        m.add_command(label="Kes", command=lambda: self.editor.event_generate("<<Cut>>"))
        m.add_command(label="Kopyala", command=lambda: self.editor.event_generate("<<Copy>>"))
        m.add_command(label="Yapıştır", command=lambda: self.editor.event_generate("<<Paste>>"))
        m.add_separator()
        m.add_command(label="Yorum Yap/Kaldır", command=self.yorum_toggle)
        m.add_command(label="Google'da Ara", command=lambda: webbrowser.open(f"https://www.google.com/search?q={self.editor.get('sel.first', 'sel.last').strip()}"))
        m.tk_popup(event.x_root, event.y_root)

    def yorum_toggle(self):
        try:
            start_line = int(self.editor.index("sel.first").split('.')[0])
            end_line = int(self.editor.index("sel.last").split('.')[0])
            for n in range(start_line, end_line + 1):
                if self.editor.get(f"{n}.0", f"{n}.16") == "Valar_morghulis_": self.editor.delete(f"{n}.0", f"{n}.16")
                else: self.editor.insert(f"{n}.0", "Valar_morghulis_")
            self.renklendir()
        except: pass

    def kodu_calistir(self):
        with open("deneme.tr", "w", encoding="utf-8") as f: f.write(self.editor.get("1.0", tk.END).strip())
        self.terminal.config(state=tk.NORMAL); self.terminal.insert(tk.END, ">> Baslatiliyor...\n"); self.terminal.config(state=tk.DISABLED); self.terminal.see(tk.END)
        subprocess.Popen(["start", "cmd", "/k", "motor.exe"], shell=True)

    def yeni_dosya(self):
        if messagebox.askyesno("Yeni", "Silinsin mi?"): self.editor.delete("1.0", "end"); self.editor.insert("1.0", "Valar_morghulis_Giris\n\ntahti_devret 0"); self.renklendir()

    def dosya_ac(self):
        yol = filedialog.askopenfilename()
        if yol:
            with open(yol, "r", encoding="utf-8") as f: self.editor.delete("1.0", "end"); self.editor.insert("1.0", f.read()); self.renklendir()

    def dosya_kaydet(self):
        yol = filedialog.asksaveasfilename(defaultextension=".tr")
        if yol:
            with open(yol, "w", encoding="utf-8") as f: f.write(self.editor.get("1.0", "end"))
            messagebox.showinfo("Başarılı", "Kaydedildi.")

if __name__ == "__main__":
    root = tk.Tk(); app = EssosIDE(root); root.mainloop()