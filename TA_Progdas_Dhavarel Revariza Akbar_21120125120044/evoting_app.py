import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from PIL import Image, ImageTk

# ---------------------------
# Models
# ---------------------------
class User:
    def __init__(self, username, password, role="voter", voted=False, voted_for=None):
        self.username = username
        self.password = password
        self.role = role
        self.voted = voted
        self.voted_for = voted_for

    def to_dict(self):
        return {"username": self.username, "password": self.password, "role": self.role, "voted": self.voted, "voted_for": self.voted_for}

    @staticmethod
    def from_dict(d):
        return User(d["username"], d["password"], d.get("role", "voter"), d.get("voted", False), d.get("voted_for"))

class Candidate:
    def __init__(self, cid, name, description=""):
        self.id = cid
        self.name = name
        self.description = description
        self.votes = 0

    def to_dict(self):
        return {"id": self.id, "name": self.name, "description": self.description, "votes": self.votes}

    @staticmethod
    def from_dict(d):
        c = Candidate(d["id"], d["name"], d.get("description", ""))
        c.votes = d.get("votes", 0)
        return c

# ---------------------------
# Voting System
# ---------------------------
class VotingSystem:
    USERS_FILE = "ev_users.json"
    CANDIDATES_FILE = "ev_candidates.json"

    def __init__(self):
        self.users = {}
        self.candidates = {}
        self._load_or_init()

    def _load_or_init(self):
        # Load or create users
        if os.path.exists(self.USERS_FILE):
            with open(self.USERS_FILE, "r") as f:
                users_data = json.load(f)
                self.users = {u["username"]: User.from_dict(u) for u in users_data}
        else:
            self.users = {
                "admin": User("admin", "admin", "admin")
            }
            self._save_users()

        # Load or create candidates
        if os.path.exists(self.CANDIDATES_FILE):
            with open(self.CANDIDATES_FILE, "r") as f:
                cands_data = json.load(f)
                self.candidates = {c["id"]: Candidate.from_dict(c) for c in cands_data}
        else:
            self.candidates = {
                1: Candidate(1, "Ir. Garox", "Visi: Mendapatkan MBG"),
                2: Candidate(2, "H. Jokowi", "Visi: Penggundulan Hutan"),
                3: Candidate(3, "Mister Wowo", "Visi: Makan, Makan, Makan")
            }
            self._save_candidates()

    def _save_users(self):
        with open(self.USERS_FILE, "w") as f:
            json.dump([u.to_dict() for u in self.users.values()], f, indent=2)

    def _save_candidates(self):
        with open(self.CANDIDATES_FILE, "w") as f:
            json.dump([c.to_dict() for c in self.candidates.values()], f, indent=2)

    def authenticate(self, username, password):
        user = self.users.get(username)
        return user if user and user.password == password else None

    def vote(self, username, candidate_id):
        user = self.users.get(username)
        cand = self.candidates.get(candidate_id)
        if not user or user.voted or not cand:
            raise ValueError("Invalid vote")
        cand.votes += 1
        user.voted = True
        user.voted_for = candidate_id  # ← Critical fix!
        self._save_candidates()
        self._save_users()

    def tally(self):
        return sorted(self.candidates.values(), key=lambda c: c.votes, reverse=True)

    def reset_votes(self):
        for c in self.candidates.values():
            c.votes = 0
        for u in self.users.values():
            if u.role == "voter":
                u.voted = False
                u.voted_for = None
        self._save_candidates()
        self._save_users()

    def register_voter(self, username, password):
        if username in self.users:
            raise ValueError("Username already registered.")
        self.users[username] = User(username, password)
        self._save_users()

# ---------------------------
# Main App
# ---------------------------
class EvoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("E-Voting System")
        self.geometry("1000x750")
        self.configure(bg="white")
        self.vs = VotingSystem()
        self.current_user = None

        container = tk.Frame(self, bg="white")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (LoginFrame, VoteFrame, AdminFrame):
            frame = F(container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginFrame")

    def show_frame(self, name):
        frame = self.frames[name]
        frame.tkraise()
        if hasattr(frame, "on_show"):
            frame.on_show()

    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            self.current_user = None
            self.show_frame("LoginFrame")

# ---------------------------
# Login Frame
# ---------------------------
class LoginFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f7")
        self.controller = controller

        # Card
        card_width, card_height = 420, 540  # Adjusted height (removed "forgot password")
        card = tk.Frame(self, bg="white", bd=0, relief="flat")
        card.place(relx=0.5, rely=0.5, anchor="center", width=card_width, height=card_height)

        shadow = tk.Frame(self, bg="#d0d0d0", bd=0)
        shadow.place(relx=0.5, rely=0.5, anchor="center", width=card_width+6, height=card_height+6)
        shadow.lower(card)

        # Title
        tk.Label(card, text="🗳️ E-Voting", font=("Segoe UI", 32, "bold"),
                 bg="white", fg="#2c3e50").pack(pady=(30, 5))
        tk.Label(card, text="Sistem Pemungutan Suara Digital", font=("Segoe UI", 12),
                 fg="#7f8c8d", bg="white").pack(pady=(0, 5))
        tk.Label(card, text="Pilihanmu Sangat Berarti", font=("Segoe UI", 14, "italic"),
                 fg="#3498db", bg="white").pack(pady=(0, 25))

        # Username with icon
        user_frame = tk.Frame(card, bg="white")
        user_frame.pack(fill="x", padx=60, pady=(0, 15))
        tk.Label(user_frame, text="👤", font=("Segoe UI", 14), bg="white", fg="#7f8c8d").pack(side="left")
        tk.Label(user_frame, text="Username", font=("Segoe UI", 12, "bold"),
                 bg="white", fg="#2c3e50").pack(anchor="w", padx=(10, 0))

        self.ent_user = tk.Entry(card, font=("Segoe UI", 14), relief="flat",
                                 bg="#ecf0f1", fg="#2c3e50", insertbackground="#2c3e50",
                                 highlightthickness=1, highlightbackground="#bdc3c7")
        self.ent_user.pack(padx=60, pady=(0, 20), ipady=8, fill="x")

        # Password with icon
        pass_frame = tk.Frame(card, bg="white")
        pass_frame.pack(fill="x", padx=60, pady=(0, 15))
        tk.Label(pass_frame, text="🔒", font=("Segoe UI", 14), bg="white", fg="#7f8c8d").pack(side="left")
        tk.Label(pass_frame, text="Password", font=("Segoe UI", 12, "bold"),
                 bg="white", fg="#2c3e50").pack(anchor="w", padx=(10, 0))

        self.ent_pass = tk.Entry(card, font=("Segoe UI", 14), show="●", relief="flat",
                                 bg="#ecf0f1", fg="#2c3e50", insertbackground="#2c3e50",
                                 highlightthickness=1, highlightbackground="#bdc3c7")
        self.ent_pass.pack(padx=60, pady=(0, 25), ipady=8, fill="x")

        # Login Button
        login_btn = tk.Button(card, text="MASUK", font=("Segoe UI", 14, "bold"),
                              bg="#3498db", fg="white", relief="flat", cursor="hand2",
                              command=self.try_login)
        login_btn.pack(padx=60, pady=(10, 20), ipady=10, fill="x")
        self.add_hover_effect(login_btn, "#2980b9", "#3498db")

        # Divider
        divider = tk.Frame(card, bg="#ecf0f1", height=1)
        divider.pack(fill="x", padx=60, pady=10)
        tk.Label(card, text="ATAU", bg="white", fg="#95a5a6", font=("Segoe UI", 9)).pack()

        # Login hints
        social = tk.Frame(card, bg="white")
        social.pack(pady=10)
        tk.Label(social, text="Login sebagai:", bg="white", fg="#7f8c8d",
                 font=("Segoe UI", 10)).pack()
        tk.Label(social, text="• Admin: admin / admin", bg="white", fg="#27ae60",
                 font=("Segoe UI", 9)).pack()
        tk.Label(social, text="• Pemilih: daftar lewat admin", bg="white", fg="#e74c3c",
                 font=("Segoe UI", 9)).pack()

        # Footer buttons
        footer = tk.Frame(card, bg="white")
        footer.pack(pady=20)
        
        tk.Button(footer, text="Keluar", bg="#e74c3c", fg="white", relief="flat",
                  command=self.controller.destroy, cursor="hand2", padx=15, pady=5).pack()
        self.add_hover_effect(footer.winfo_children()[-1], "#c0392b", "#e74c3c")

        # Keyboard support
        self.ent_user.focus_set()
        self.ent_user.bind("<Return>", lambda e: self.ent_pass.focus_set())
        self.ent_pass.bind("<Return>", lambda e: self.try_login())

    def add_hover_effect(self, widget, hover_color, normal_color):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover_color))
        widget.bind("<Leave>", lambda e: widget.config(bg=normal_color))

    def try_login(self):
        u, p = self.ent_user.get().strip(), self.ent_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Ups!", "Isi username & password dulu")
            return
        user = self.controller.vs.authenticate(u, p)
        if not user:
            messagebox.showerror("Gagal", "Username/password salah!")
            return
        self.controller.current_user = user
        self.ent_user.delete(0, tk.END)
        self.ent_pass.delete(0, tk.END)
        self.controller.show_frame("AdminFrame" if user.role == "admin" else "VoteFrame")

# ---------------------------
# Vote Frame
# ---------------------------
class VoteFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f7")
        self.controller = controller

        # === 1. TITLE ===
        title = tk.Label(
            self,
            text="🗳️ Pemilihan Pemimpin Dunia",
            font=("Segoe UI", 28, "bold"),
            bg="#f5f5f7",
            fg="#2c3e50"
        )
        title.pack(pady=(30, 20))

        # === 2. FOOTER — PACK BEFORE EXPANDING CONTENT! ===
        # Top border for visual separation
        footer_border = tk.Frame(self, height=2, bg="#cccccc")
        footer_border.pack(side="bottom", fill="x", padx=40)

        footer = tk.Frame(self, bg="#f8f9fa", height=60)
        footer.pack(side="bottom", fill="x", padx=40, pady=(0, 15))
        footer.pack_propagate(False)  # Keep height

        self.status = tk.Label(
            footer,
            text="",
            bg="#f8f9fa",
            fg="#212529",
            font=("Segoe UI", 12, "bold")
        )
        self.status.pack(side="left", padx=10)

        logout_btn = tk.Button(
            footer,
            text="🚪 Logout",
            font=("Segoe UI", 11, "bold"),
            bg="#dc3545",
            fg="white",
            activebackground="#c82333",
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=5,
            command=self.controller.logout
        )
        logout_btn.pack(side="right", padx=10)

        # === 3. CARD CONTAINER — NOW PACKED LAST ===
        self.card_container = tk.Frame(self, bg="#f5f5f7")
        self.card_container.pack(expand=True, fill="both", padx=40)  # ← fills remaining space

    def on_show(self):
        user = self.controller.current_user
        if not user:
            self.controller.show_frame("LoginFrame")
            return
        status = "✓ Sudah voting" if user.voted else "⏳ Belum voting"
        self.status.config(text=f"Login sebagai: {user.username} • Status: {status}")
        self.load_candidates()

    def load_candidates(self):
        # Clear previous cards
        for widget in self.card_container.winfo_children():
            widget.destroy()

        candidates = list(self.controller.vs.candidates.values())
        if not candidates:
            # Show message in same container — no layout change
            tk.Label(self.card_container, text="Tidak ada kandidat", 
                     bg="#f5f5f7", fg="#7f8c8d", font=("Segoe UI", 14)).pack()
            return

        # 👇 EXACT SAME LAYOUT AS YOUR ORIGINAL 👇
        cards_frame = tk.Frame(self.card_container, bg="#f5f5f7")
        cards_frame.pack(pady=20)

        for idx, c in enumerate(candidates):
            # Card: white background, subtle border (was black, now gray)
            card = tk.Frame(cards_frame, bg="white", bd=0, relief="flat",
                            highlightbackground="#cccccc", highlightthickness=1)
            card.grid(row=0, column=idx, padx=35, pady=20)

            # Image — same as before
            try:
                img = Image.open(f"img/kandidat{c.id}.jpg").resize((280, 280))
                photo = ImageTk.PhotoImage(img)
                img_label = tk.Label(card, image=photo, bg="white")
                img_label.image = photo
                img_label.pack(pady=15, padx=15)
            except Exception:
                # Cleaner placeholder, but same size
                tk.Label(card, bg="#f0f0f0", width=36, height=18).pack(pady=15, padx=15)

            # Name & Description — updated fonts/colors only
            tk.Label(card, text=c.name, font=("Segoe UI", 15, "bold"), 
                     bg="white", fg="#2c3e50").pack(pady=8)
            tk.Label(card, text=c.description, font=("Segoe UI", 10), 
                     fg="#7f8c8d", bg="white", 
                     wraplength=280, justify="center").pack(pady=(0, 12))

            # Button — same size, better text & color
            if self.controller.current_user.voted:
                btn = tk.Button(card, text="✓ Sudah Dipilih", 
                               font=("Segoe UI", 11, "bold"),
                               bg="#95a5a6", fg="white", 
                               width=15, height=2, state="disabled")
            else:
                btn = tk.Button(card, text="🗳️ PILIH", 
                               font=("Segoe UI", 11, "bold"),
                               bg="#4caf50", fg="white", 
                               width=15, height=2,
                               command=lambda cid=c.id: self.cast_vote(cid))
                # Add hover effect
                btn.bind("<Enter>", lambda e: e.widget.config(bg="#45a049"))
                btn.bind("<Leave>", lambda e: e.widget.config(bg="#4caf50"))
            btn.pack(pady=(0, 15))

    def cast_vote(self, cid):
        if self.controller.current_user.voted:
            return
        cand = self.controller.vs.candidates[cid]
        if messagebox.askyesno("Konfirmasi", f"Pilih {cand.name}?"):
            self.controller.vs.vote(self.controller.current_user.username, cid)
            self.show_celebration()
            self.on_show()

    def show_celebration(self):
        top = tk.Toplevel(self)
        top.title("Sukses!")
        top.geometry("300x200")
        top.configure(bg="white")
        top.transient(self.controller)
        top.grab_set()
        label = tk.Label(top, text="🎉 Terima Kasih!\nSuaramu Telah Dihitung!", 
                        font=("Segoe UI", 16, "bold"), bg="white", fg="#4caf50")
        label.pack(expand=True)
        top.after(5000, top.destroy)
# ---------------------------
# Admin Frame
# ---------------------------
# ---------------------------
# Admin Frame
# ---------------------------
class AdminFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f7")
        self.controller = controller

        # Header
        tk.Label(self, text="🔐 Admin Panel", font=("Segoe UI", 24, "bold"),
                 bg="#f5f5f7", fg="#2c3e50").pack(pady=20)

        # Style Notebook
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TNotebook", background="#f5f5f7", borderwidth=0)
        style.configure("TNotebook.Tab", background="#d0d0d0", foreground="#2c3e50",
                        padding=[20, 8], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#4caf50")],
                  foreground=[("selected", "white")])

        notebook = ttk.Notebook(self, style="TNotebook")
        notebook.pack(fill="both", expand=True, padx=30, pady=10)

        # Tabs
        results_tab = tk.Frame(notebook, bg="#f5f5f7")
        voters_tab = tk.Frame(notebook, bg="#f5f5f7")
        notebook.add(results_tab, text=" 📊 Hasil Voting ")
        notebook.add(voters_tab, text=" 👥 Kelola Pemilih ")

        self.setup_results_tab(results_tab)
        self.setup_voters_tab(voters_tab)

    def setup_results_tab(self, parent):
        tk.Label(parent, text="Hasil Pemungutan Suara", font=("Segoe UI", 16, "bold"),
                 bg="#f5f5f7", fg="#2c3e50").pack(pady=15)

        # Style Treeview
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", foreground="#2c3e50",
                        fieldbackground="#ffffff", rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#4caf50", foreground="white")
        style.map("Treeview", background=[("selected", "#e8f5e9")])

        self.tree = ttk.Treeview(parent, columns=("name", "votes"), show="headings")
        self.tree.heading("name", text="Kandidat")
        self.tree.heading("votes", text="Jumlah Suara")
        self.tree.column("name", anchor="center", width=200)
        self.tree.column("votes", anchor="center", width=120)
        self.tree.pack(pady=10, padx=20, fill="both", expand=True)

        # Buttons
        btns = tk.Frame(parent, bg="#f5f5f7")
        btns.pack(pady=15)

        refresh_btn = tk.Button(btns, text="🔄 Refresh", font=("Segoe UI", 10, "bold"),
                                bg="#3498db", fg="white", relief="flat", cursor="hand2",
                                command=self.load_results)
        refresh_btn.pack(side="left", padx=5)
        self.add_hover_effect(refresh_btn, "#2980b9", "#3498db")

        reset_btn = tk.Button(btns, text="🗑️ Reset Vote", font=("Segoe UI", 10, "bold"),
                              bg="#e74c3c", fg="white", relief="flat", cursor="hand2",
                              command=self.reset)
        reset_btn.pack(side="left", padx=5)
        self.add_hover_effect(reset_btn, "#c0392b", "#e74c3c")

        logout_btn = tk.Button(btns, text="🚪 Logout", font=("Segoe UI", 10, "bold"),
                               bg="#95a5a6", fg="white", relief="flat", cursor="hand2",
                               command=self.controller.logout)
        logout_btn.pack(side="left", padx=5)
        self.add_hover_effect(logout_btn, "#7f8c8d", "#95a5a6")

    def setup_voters_tab(self, parent):
        # Add voter form
        add_frame = tk.LabelFrame(parent, text=" ✚ Tambah Pemilih ", bg="#f5f5f7",
                                  font=("Segoe UI", 10, "bold"), fg="#2c3e50", padx=15, pady=15)
        add_frame.pack(pady=10, padx=20, fill="x")

        tk.Label(add_frame, text="Username:", bg="#f5f5f7", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.user_entry = tk.Entry(add_frame, font=("Segoe UI", 10), relief="solid", bd=1)
        self.user_entry.grid(row=0, column=1, padx=10, sticky="ew")

        tk.Label(add_frame, text="Password:", bg="#f5f5f7", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.pass_entry = tk.Entry(add_frame, show="●", font=("Segoe UI", 10), relief="solid", bd=1)
        self.pass_entry.grid(row=1, column=1, padx=10, sticky="ew")

        add_frame.columnconfigure(1, weight=1)

        add_btn = tk.Button(add_frame, text="✅ Tambah", font=("Segoe UI", 10, "bold"),
                            bg="#4caf50", fg="white", relief="flat", cursor="hand2",
                            command=self.add_voter)
        add_btn.grid(row=2, column=1, pady=15, sticky="e")
        self.add_hover_effect(add_btn, "#45a049", "#4caf50")

        # Voter list
        list_frame = tk.Frame(parent, bg="#f5f5f7")
        list_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # Style Treeview for voters
        style = ttk.Style()
        style.configure("Voter.Treeview", background="#ffffff", foreground="#2c3e50",
                        fieldbackground="#ffffff", rowheight=28, font=("Segoe UI", 9))
        style.configure("Voter.Treeview.Heading", font=("Segoe UI", 9, "bold"),
                        background="#3498db", foreground="white")

        self.voters_tree = ttk.Treeview(list_frame, style="Voter.Treeview",
                                        columns=("user", "status", "voted_for", "role"), show="headings")
        headings = [("user", "Username"), ("status", "Status"), ("voted_for", "Memilih"), ("role", "Role")]
        for col, txt in headings:
            self.voters_tree.heading(col, text=txt)
            self.voters_tree.column(col, anchor="center", width=100)
        self.voters_tree.pack(fill="both", expand=True)

        # Bottom buttons
        btns = tk.Frame(parent, bg="#f5f5f7")
        btns.pack(pady=10)

        refresh_btn = tk.Button(btns, text="🔄 Refresh", font=("Segoe UI", 10, "bold"),
                                bg="#3498db", fg="white", relief="flat", cursor="hand2",
                                command=self.load_voters)
        refresh_btn.pack(side="left", padx=5)
        self.add_hover_effect(refresh_btn, "#2980b9", "#3498db")

        delete_btn = tk.Button(btns, text="🗑️ Hapus", font=("Segoe UI", 10, "bold"),
                               bg="#e74c3c", fg="white", relief="flat", cursor="hand2",
                               command=self.delete_voter)
        delete_btn.pack(side="left", padx=5)
        self.add_hover_effect(delete_btn, "#c0392b", "#e74c3c")

        # ✅ TOMBOL EDIT NAMA — BARU DITAMBAHKAN
        edit_btn = tk.Button(btns, text="✏️ Edit Nama", font=("Segoe UI", 10, "bold"),
                             bg="#f39c12", fg="white", relief="flat", cursor="hand2",
                             command=self.edit_voter)
        edit_btn.pack(side="left", padx=5)
        self.add_hover_effect(edit_btn, "#d68910", "#f39c12")

    def add_hover_effect(self, widget, hover_color, normal_color):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover_color))
        widget.bind("<Leave>", lambda e: widget.config(bg=normal_color))

    def on_show(self):
        if not self.controller.current_user or self.controller.current_user.role != "admin":
            self.controller.show_frame("LoginFrame")
            return
        self.load_results()
        self.load_voters()

    def load_results(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for c in self.controller.vs.tally():
            self.tree.insert("", "end", values=(c.name, c.votes))

    def load_voters(self):
        for i in self.voters_tree.get_children():
            self.voters_tree.delete(i)
        for u in self.controller.vs.users.values():
            status = "✓ Sudah" if u.voted else "⏳ Belum"
            voted_for = "-"
            if u.voted and u.voted_for:
                cand = self.controller.vs.candidates.get(u.voted_for)
                voted_for = cand.name if cand else "-"
            self.voters_tree.insert("", "end", values=(u.username, status, voted_for, u.role))

    def add_voter(self):
        u, p = self.user_entry.get().strip(), self.pass_entry.get().strip()
        if not u or not p or len(p) < 4:
            messagebox.showwarning("Error", "Username & password (min 4 karakter) wajib diisi!")
            return
        try:
            self.controller.vs.register_voter(u, p)
            messagebox.showinfo("Sukses", f"Pemilih '{u}' berhasil ditambahkan!")
            self.user_entry.delete(0, tk.END)
            self.pass_entry.delete(0, tk.END)
            self.load_voters()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def delete_voter(self):
        sel = self.voters_tree.selection()
        if not sel:
            messagebox.showwarning("Error", "Pilih pemilih terlebih dahulu!")
            return
        username = self.voters_tree.item(sel[0])["values"][0]
        if username == "admin":
            messagebox.showerror("Error", "Tidak bisa menghapus akun admin!")
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus akun '{username}'?"):
            del self.controller.vs.users[username]
            self.controller.vs._save_users()
            self.load_voters()
            messagebox.showinfo("Sukses", f"Akun '{username}' berhasil dihapus!")

    # ✅ FUNGSI EDIT VOTER — BARU DITAMBAHKAN
    def edit_voter(self):
        sel = self.voters_tree.selection()
        if not sel:
            messagebox.showwarning("Error", "Pilih pemilih yang ingin diedit!")
            return

        old_username = self.voters_tree.item(sel[0])["values"][0]

        if old_username == "admin":
            messagebox.showerror("Error", "Tidak bisa mengedit akun admin!")
            return

        new_username = simpledialog.askstring(
            "Edit Nama User",
            f"Edit username untuk '{old_username}':",
            initialvalue=old_username,
            parent=self
        )

        if new_username is None:
            return  # Dibatalkan

        new_username = new_username.strip()
        if not new_username:
            messagebox.showwarning("Error", "Username tidak boleh kosong!")
            return

        if new_username == old_username:
            return  # Tidak ada perubahan

        if new_username in self.controller.vs.users:
            messagebox.showerror("Error", f"Username '{new_username}' sudah digunakan!")
            return

        # Update data user
        user = self.controller.vs.users[old_username]
        user.username = new_username
        del self.controller.vs.users[old_username]
        self.controller.vs.users[new_username] = user

        self.controller.vs._save_users()
        self.load_voters()
        messagebox.showinfo("Sukses", f"Username berhasil diubah menjadi '{new_username}'!")

    def reset(self):
        if messagebox.askyesno("Konfirmasi Reset", "Yakin ingin reset semua suara?\nTindakan ini tidak bisa dikembalikan!"):
            self.controller.vs.reset_votes()
            self.load_results()
            self.load_voters()
            messagebox.showinfo("Sukses", "Semua suara telah direset!")

# ---------------------------
# Run
# ---------------------------
if __name__ == "__main__":
    app = EvoteApp()
    app.mainloop()