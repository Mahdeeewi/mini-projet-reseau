# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox
import ipaddress

class IPv6AnalyzerPro:
    def __init__(self, root):
        self.root = root
        self.root.title("IPv6 Analyzer")
        self.root.geometry("480x820")
        self.root.configure(bg="#f6f6f8") # Fond gris clair

        # Palette de couleurs moderne inspirée du design
        self.colors = {
            "primary": "#135bec",      # Bleu principal
            "bg": "#f6f6f8",           # Arrière-plan
            "surface": "#ffffff",      # Cartes et en-tête
            "text": "#111318",         # Texte principal
            "secondary": "#64748b",    # Labels et état neutre
            "placeholder": "#94a3b8", # Texte d'exemple
            "border": "#e2e8f0",       # Bordures fines
            "valid": "#15803d",        # Vert (Succès)
            "valid_bg": "#dcfce7",     # Fond vert clair
            "invalid": "#b91c1c",      # Rouge (Erreur)
            "invalid_bg": "#fee2e2",   # Fond rouge clair
            "tip_bg": "#fff7ed",       # Fond orange (Astuce)
            "tip_text": "#9a3412"      # Texte orange
        }
        
        # Texte d'exemple pour le placeholder
        self.placeholder_text = "2001:0db8:0000:0000:0000:0000:0000:0001"
        self.setup_ui()

    def setup_ui(self):
        # --- EN-TÊTE (Header) ---
        header = tk.Frame(self.root, bg=self.colors["surface"], height=60, bd=0, highlightthickness=1, highlightbackground=self.colors["border"])
        header.pack(fill="x", side="top")
        tk.Label(header, text="IPv6 Analyzer", font=("Segoe UI", 14, "bold"), bg=self.colors["surface"], fg=self.colors["text"]).pack(pady=15, padx=20, side="left")

        # --- CONTENEUR PRINCIPAL ---
        main = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=20)
        main.pack(fill="both", expand=True)

        # Zone de saisie
        tk.Label(main, text="Enter IPv6 Address", font=("Segoe UI", 10, "bold"), bg=self.colors["bg"], fg=self.colors["text"]).pack(anchor="w", pady=(0, 5))
        
        self.input_text = tk.Text(main, height=3, font=("Consolas", 10), padx=10, pady=10, bg=self.colors["surface"], relief="flat", highlightthickness=1, highlightbackground=self.colors["border"])
        self.input_text.pack(fill="x", pady=(0, 5))
        
        # Initialisation du placeholder
        self.show_placeholder()

        # Événements de focus et de validation en temps réel
        self.input_text.bind("<FocusIn>", self.clear_placeholder)
        self.input_text.bind("<FocusOut>", self.restore_placeholder)
        self.input_text.bind("<KeyRelease>", self.check_validation)

        # --- BOUTONS D'ACTION (Grid) ---
        btn_frame = tk.Frame(main, bg=self.colors["bg"])
        btn_frame.pack(fill="x", pady=10)
        
        self.create_btn(btn_frame, "Compress", self.process_compress, False).grid(row=0, column=0, sticky="ew", padx=2)
        self.create_btn(btn_frame, "Expand", self.process_expand, False).grid(row=0, column=1, sticky="ew", padx=2)
        self.create_btn(btn_frame, "Analyze", self.process_analyze, True).grid(row=0, column=2, sticky="ew", padx=2)
        btn_frame.columnconfigure((0, 1, 2), weight=1)

        # --- SECTION RÉSULTATS ---
        res_card = tk.Frame(main, bg=self.colors["surface"], padx=15, pady=15, highlightthickness=1, highlightbackground=self.colors["border"])
        res_card.pack(fill="both", expand=True, pady=10)

        # En-tête des résultats + Badge dynamique
        top_res = tk.Frame(res_card, bg=self.colors["surface"])
        top_res.pack(fill="x", pady=(0, 10))
        tk.Label(top_res, text="Analysis Results", font=("Segoe UI", 10, "bold"), bg=self.colors["surface"]).pack(side="left")
        
        # Badge initialisé en mode "Waiting"
        self.valid_badge = tk.Label(top_res, text="Waiting...", font=("Segoe UI", 8, "bold"), fg=self.colors["secondary"], bg=self.colors["border"], padx=8, pady=2)
        self.valid_badge.pack(side="right")

        # Champs de sortie avec boutons de copie
        self.comp_field = self.create_output_group(res_card, "Compressed Address")
        self.exp_field = self.create_output_group(res_card, "Expanded Address (Full form)")
        self.type_field = self.create_output_group(res_card, "Address Type")

        # --- SECTION ASTUCE ---
        tip = tk.Frame(main, bg=self.colors["tip_bg"], padx=12, pady=12, highlightthickness=1, highlightbackground="#ffedd5")
        tip.pack(fill="x", side="bottom")
        tk.Label(tip, text="💡 Did you know?", font=("Segoe UI", 9, "bold"), bg=self.colors["tip_bg"], fg=self.colors["tip_text"]).pack(anchor="w")
        tk.Label(tip, text="Consecutive sections of zeros can be replaced with (::). This can only happen once to avoid ambiguity.", 
                 font=("Segoe UI", 8), bg=self.colors["tip_bg"], fg=self.colors["tip_text"], wraplength=380, justify="left").pack(anchor="w")

    # --- LOGIQUE DU PLACEHOLDER ---
    def show_placeholder(self):
        self.input_text.insert("1.0", self.placeholder_text)
        self.input_text.config(fg=self.colors["placeholder"])

    def clear_placeholder(self, event):
        if self.input_text.get("1.0", "end-1c") == self.placeholder_text:
            self.input_text.delete("1.0", "end")
            self.input_text.config(fg=self.colors["text"])

    def restore_placeholder(self, event):
        if not self.input_text.get("1.0", "end-1c").strip():
            self.show_placeholder()
            self.check_validation() # Reset le badge

    # --- VALIDATION DYNAMIQUE ---
    def check_validation(self, event=None):
        raw = self.input_text.get("1.0", "end-1c").strip()
        
        if not raw or raw == self.placeholder_text:
            self.valid_badge.config(text="Waiting...", fg=self.colors["secondary"], bg=self.colors["border"])
            return

        try:
            ipaddress.IPv6Address(raw)
            self.valid_badge.config(text="✓ Valid IPv6", fg=self.colors["valid"], bg=self.colors["valid_bg"])
        except:
            self.valid_badge.config(text="✕ Invalid", fg=self.colors["invalid"], bg=self.colors["invalid_bg"])

    # --- CRÉATION DE WIDGETS ---
    def create_btn(self, parent, text, cmd, primary=False):
        bg = self.colors["primary"] if primary else self.colors["surface"]
        fg = "white" if primary else self.colors["text"]
        return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, font=("Segoe UI", 9, "bold"), relief="flat", pady=10, cursor="hand2", highlightthickness=1 if not primary else 0, highlightbackground=self.colors["border"])

    def create_output_group(self, parent, label):
        tk.Label(parent, text=label.upper(), font=("Segoe UI", 7, "bold"), bg=self.colors["surface"], fg=self.colors["secondary"]).pack(anchor="w", pady=(8, 2))
        frame = tk.Frame(parent, bg="#f8fafc", highlightthickness=1, highlightbackground=self.colors["border"])
        frame.pack(fill="x")
        
        entry = tk.Entry(frame, font=("Consolas", 10), bg="#f8fafc", borderwidth=0, relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=10, ipady=8)
        
        btn_copy = tk.Button(frame, text="📋", font=("Segoe UI", 10), bg="white", relief="flat", command=lambda: self.copy_to_clipboard(entry.get()))
        btn_copy.pack(side="right", fill="y", ipadx=5)
        return entry

    def copy_to_clipboard(self, text):
        if text.strip():
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("Copied", "Text copied to clipboard!")

    # --- TRAITEMENT RÉSEAU ---
    def get_ip(self):
        raw = self.input_text.get("1.0", "end-1c").strip()
        if not raw or raw == self.placeholder_text:
            return None
        try:
            return ipaddress.IPv6Address(raw)
        except ValueError:
            messagebox.showerror("Error", "Adresse IPv6 invalide.")
            return None

    def update_results(self, c="", e="", t=""):
        for field, val in [(self.comp_field, c), (self.exp_field, e), (self.type_field, t)]:
            field.config(state="normal")
            field.delete(0, tk.END)
            field.insert(0, val)
            field.config(state="readonly")

    def process_compress(self):
        ip = self.get_ip()
        if ip: self.update_results(c=str(ip))

    def process_expand(self):
        ip = self.get_ip()
        if ip: self.update_results(e=ip.exploded)

    def process_analyze(self):
        ip = self.get_ip()
        if ip:
            # Identification des types CCNA
            t = "Global Unicast"
            if ip.is_multicast: t = "Multicast"
            elif ip.is_link_local: t = "Link-Local"
            elif ip.is_loopback: t = "Loopback"
            elif ip.is_unspecified: t = "Unspecified"
            self.update_results(c=str(ip), e=ip.exploded, t=t)

if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    app = IPv6AnalyzerPro(root)
    root.mainloop()