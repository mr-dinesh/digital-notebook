#!/usr/bin/python3
"""Small Tk front end for `postimage`: pick an image, add caption + alt text,
choose networks, preview with a dry run, then post. Posts are public."""
import os, subprocess, threading, tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from PIL import Image, ImageTk

POSTIMAGE = os.path.expanduser("~/.local/bin/postimage")
NETS = ["mastodon", "bluesky", "tumblr"]
LIMIT = 300  # Bluesky


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Post image to Mastodon, Bluesky, Tumblr")
        self.geometry("760x820")
        self.path = None
        self.posted = set()  # image paths already posted this session
        pad = {"padx": 10, "pady": 4}

        top = ttk.Frame(self); top.pack(fill="x", **pad)
        ttk.Button(top, text="Choose image…", command=self.choose).pack(side="left")
        self.pathlbl = ttk.Label(top, text="no image selected"); self.pathlbl.pack(side="left", padx=8)

        self.preview = ttk.Label(self, anchor="center"); self.preview.pack(**pad)

        ttk.Label(self, text="Caption").pack(anchor="w", padx=10)
        self.text = tk.Text(self, height=4, wrap="word"); self.text.pack(fill="x", **pad)
        self.text.bind("<<Modified>>", self.count)
        self.counter = ttk.Label(self, text=f"0 / {LIMIT} (Bluesky limit)"); self.counter.pack(anchor="e", padx=10)

        ttk.Label(self, text="Alt text (describe the image)").pack(anchor="w", padx=10)
        self.alt = tk.Text(self, height=4, wrap="word"); self.alt.pack(fill="x", **pad)

        nets = ttk.Frame(self); nets.pack(anchor="w", **pad)
        self.vars = {}
        for n in NETS:
            self.vars[n] = tk.BooleanVar(value=True)
            ttk.Checkbutton(nets, text=n.capitalize(), variable=self.vars[n]).pack(side="left", padx=6)

        btns = ttk.Frame(self); btns.pack(**pad)
        self.dry = ttk.Button(btns, text="Dry run (post nothing)", command=lambda: self.run(True)); self.dry.pack(side="left", padx=6)
        self.go = ttk.Button(btns, text="Post for real", command=self.confirm); self.go.pack(side="left", padx=6)

        self.log = scrolledtext.ScrolledText(self, height=8, state="disabled"); self.log.pack(fill="both", expand=True, **pad)

    def count(self, _=None):
        self.text.edit_modified(False)
        n = len(self.text.get("1.0", "end-1c"))
        self.counter.config(text=f"{n} / {LIMIT} (Bluesky limit)", foreground="red" if n > LIMIT else "")

    def choose(self):
        p = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Downloads"),
            filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.webp"), ("All", "*.*")])
        if not p: return
        self.path = p
        self.pathlbl.config(text=os.path.basename(p))
        img = Image.open(p); img.thumbnail((320, 320))
        self.tkimg = ImageTk.PhotoImage(img); self.preview.config(image=self.tkimg)

    def say(self, s):
        self.log.config(state="normal"); self.log.insert("end", s + "\n"); self.log.see("end"); self.log.config(state="disabled")

    def args(self, dry):
        a = [POSTIMAGE, self.path, "-t", self.text.get("1.0", "end-1c").strip(),
             "-a", self.alt.get("1.0", "end-1c").strip(),
             "--only", ",".join(n for n in NETS if self.vars[n].get())]
        return a + (["--dry-run"] if dry else [])

    def check(self):
        if not self.path: messagebox.showwarning("No image", "Choose an image first."); return False
        if not self.text.get("1.0", "end-1c").strip(): messagebox.showwarning("No caption", "Write a caption."); return False
        if not self.alt.get("1.0", "end-1c").strip(): messagebox.showwarning("No alt text", "Add alt text."); return False
        if not any(v.get() for v in self.vars.values()): messagebox.showwarning("No network", "Tick at least one network."); return False
        return True

    def confirm(self):
        if not self.check(): return
        if self.path in self.posted:
            messagebox.showerror("Already posted", "This image was already posted in this session."); return
        nets = ", ".join(n for n in NETS if self.vars[n].get())
        if messagebox.askyesno("Post publicly?", f"Post {os.path.basename(self.path)} to {nets}?\nPosts are public."):
            self.run(False)

    def run(self, dry):
        if not self.check(): return
        self.go.config(state="disabled"); self.dry.config(state="disabled")
        self.say("--- dry run ---" if dry else "--- posting ---")
        def work():
            p = subprocess.run(self.args(dry), capture_output=True, text=True)
            out = (p.stdout + p.stderr).strip()
            def done():
                self.say(out or "(no output)")
                if p.returncode == 0 and not dry: self.posted.add(self.path)
                if p.returncode != 0: self.say(f"exit code {p.returncode}")
                self.go.config(state="normal"); self.dry.config(state="normal")
            self.after(0, done)
        threading.Thread(target=work, daemon=True).start()


App().mainloop()
