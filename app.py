import tkinter as tk
from tkinter import ttk, filedialog
import os
import json
import re


# ── Colour palette ────────────────────────────────────────────────────────────
BG          = "#1e1e2e"
BG_PANEL    = "#181825"
BG_ROW_ALT  = "#24243a"
BG_SEL      = "#313152"
BG_JSON_ROW = "#1e3a2a"
FG          = "#cdd6f4"
FG_DIM      = "#6c7086"
FG_KEY      = "#89b4fa"   # blue
FG_STR      = "#a6e3a1"   # green
FG_NUM      = "#fab387"   # peach
FG_BOOL     = "#f38ba8"   # red
FG_NULL     = "#cba6f7"   # mauve
FG_BRACKET  = "#89dceb"   # sky
ACCENT      = "#cba6f7"
BORDER      = "#313244"
FONT_MONO   = ("Consolas", 10)
FONT_UI     = ("Segoe UI", 10)
FONT_TITLE  = ("Segoe UI", 10, "bold")


def is_text_file(path: str, sample: int = 8192) -> bool:
    try:
        with open(path, "rb") as f:
            chunk = f.read(sample)
        if b"\x00" in chunk:
            return False
        chunk.decode("utf-8")
        return True
    except Exception:
        return False


def try_parse_json(text: str):
    s = text.strip()
    if not s or s[0] not in ("{", "[", '"', "t", "f", "n", "0123456789-"):
        return None, False
    try:
        return json.loads(s), True
    except json.JSONDecodeError:
        return None, False


# ── JSON syntax highlighter ───────────────────────────────────────────────────
_TOKEN_RE = re.compile(
    r'("(?:[^"\\]|\\.)*")'          # string
    r'|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)'   # number
    r'|(true|false|null)'           # keyword
    r'|([{}\[\],:])'                # structural
)

def highlight_json(widget: tk.Text):
    widget.tag_remove("key",     "1.0", tk.END)
    widget.tag_remove("str",     "1.0", tk.END)
    widget.tag_remove("num",     "1.0", tk.END)
    widget.tag_remove("kw",      "1.0", tk.END)
    widget.tag_remove("bracket", "1.0", tk.END)

    content = widget.get("1.0", tk.END)
    # Detect keys: strings followed by ':'
    key_re = re.compile(r'("(?:[^"\\]|\\.)*")(\s*:)')
    for m in key_re.finditer(content):
        start_idx = f"1.0+{m.start()}c"
        end_idx   = f"1.0+{m.end(1)}c"
        widget.tag_add("key", start_idx, end_idx)

    for m in _TOKEN_RE.finditer(content):
        s, e = m.start(), m.end()
        si, ei = f"1.0+{s}c", f"1.0+{e}c"
        if m.group(1):   # string – skip if already tagged as key
            if "key" not in widget.tag_names(si):
                widget.tag_add("str", si, ei)
        elif m.group(2):
            widget.tag_add("num", si, ei)
        elif m.group(3):
            widget.tag_add("kw",  si, ei)
        elif m.group(4):
            widget.tag_add("bracket", si, ei)


# ── Main Application ──────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("JSON Tree Viewer")
        self.geometry("1900x860")
        self.minsize(1100, 600)
        self.configure(bg=BG)

        self._style_ttk()
        self._build_ui()

    # ── TTK theme ─────────────────────────────────────────────────────────────
    def _style_ttk(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure(".",
            background=BG, foreground=FG,
            troughcolor=BG_PANEL, bordercolor=BORDER,
            darkcolor=BORDER, lightcolor=BORDER,
            selectbackground=BG_SEL, selectforeground=FG,
            font=FONT_UI)

        s.configure("Treeview",
            background=BG_PANEL, foreground=FG,
            fieldbackground=BG_PANEL, rowheight=24,
            borderwidth=0, font=FONT_MONO)
        s.map("Treeview",
            background=[("selected", BG_SEL)],
            foreground=[("selected", FG)])

        s.configure("Treeview.Heading",
            background=BG, foreground=ACCENT,
            relief="flat", font=FONT_TITLE)
        s.map("Treeview.Heading", relief=[("active", "flat")])

        s.configure("TPanedwindow", background=BORDER)
        s.configure("Sash", sashthickness=4, sashrelief="flat",
                    background=BORDER)

        s.configure("TScrollbar",
            background=BG, troughcolor=BG_PANEL,
            arrowcolor=FG_DIM, borderwidth=0)

        s.configure("Panel.TFrame", background=BG_PANEL, relief="flat")
        s.configure("TLabel", background=BG, foreground=FG, font=FONT_UI)
        s.configure("Toolbar.TFrame", background=BG)
        s.configure("TButton",
            background=ACCENT, foreground=BG,
            font=FONT_TITLE, padding=(12, 5),
            relief="flat", borderwidth=0)
        s.map("TButton",
            background=[("active", FG_KEY), ("pressed", FG_STR)])

    # ── UI construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        # Toolbar
        toolbar = ttk.Frame(self, style="Toolbar.TFrame", padding=(8, 6))
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(toolbar, text="Open Folder",
                   command=self._open_folder).pack(side=tk.LEFT)
        self._path_var = tk.StringVar(value="No folder selected")
        ttk.Label(toolbar, textvariable=self._path_var,
                  foreground=FG_DIM).pack(side=tk.LEFT, padx=12)

        sep = tk.Frame(self, height=1, bg=BORDER)
        sep.pack(fill=tk.X)

        # PanedWindow
        pw = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        pw.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self._panel1 = self._make_panel(pw, "  Directory")
        self._panel2 = self._make_panel(pw, "  File Content")
        self._panel3 = self._make_panel(pw, "  JSON Viewer")
        self._panel4 = self._make_panel(pw, "  Message Content")

        pw.add(self._panel1, weight=1)
        pw.add(self._panel2, weight=2)
        pw.add(self._panel3, weight=2)
        pw.add(self._panel4, weight=2)

        self._build_panel1()
        self._build_panel2()
        self._build_panel3()
        self._build_panel4()

    def _make_panel(self, parent, title: str) -> ttk.Frame:
        outer = ttk.Frame(parent, style="Panel.TFrame")
        hdr = tk.Frame(outer, bg=BG, height=32)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text=title, bg=BG, fg=ACCENT,
                 font=FONT_TITLE, anchor="w").pack(fill=tk.X, padx=8, pady=6)
        tk.Frame(outer, bg=BORDER, height=1).pack(fill=tk.X)
        inner = ttk.Frame(outer, style="Panel.TFrame")
        inner.pack(fill=tk.BOTH, expand=True)
        outer._inner = inner
        return outer

    # ── Panel 1: Directory Tree ───────────────────────────────────────────────
    def _build_panel1(self):
        f = self._panel1._inner
        self._dir_tree = ttk.Treeview(f, show="tree", selectmode="browse")
        sy = ttk.Scrollbar(f, orient=tk.VERTICAL,   command=self._dir_tree.yview)
        sx = ttk.Scrollbar(f, orient=tk.HORIZONTAL, command=self._dir_tree.xview)
        self._dir_tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        sx.pack(side=tk.BOTTOM, fill=tk.X)
        sy.pack(side=tk.RIGHT,  fill=tk.Y)
        self._dir_tree.pack(fill=tk.BOTH, expand=True)

        # Tags
        self._dir_tree.tag_configure("dir",  foreground=FG_KEY)
        self._dir_tree.tag_configure("file", foreground=FG)
        self._dir_tree.tag_configure("text", foreground=FG_STR)

        self._dir_tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self._dir_tree.bind("<<TreeviewOpen>>",   self._on_tree_open)

    def _open_folder(self):
        path = filedialog.askdirectory()
        if not path:
            return
        self._path_var.set(path)
        # Reset panels 2, 3, 4
        self._clear_content()
        self._clear_json()
        self._clear_panel4()
        # Reload tree
        for item in self._dir_tree.get_children():
            self._dir_tree.delete(item)
        node = self._dir_tree.insert(
            "", tk.END, iid="__root__",
            text=f"  {os.path.basename(path) or path}",
            values=[path], open=True, tags=["dir"])
        self._lazy_insert(node, path)

    def _lazy_insert(self, parent: str, path: str):
        try:
            entries = sorted(os.scandir(path),
                             key=lambda e: (not e.is_dir(), e.name.lower()))
        except PermissionError:
            return

        for e in entries:
            if e.is_dir():
                node = self._dir_tree.insert(
                    parent, tk.END,
                    text=f"  {e.name}",
                    values=[e.path], tags=["dir"])
                # placeholder for lazy load
                self._dir_tree.insert(node, tk.END, text="", tags=["__ph__"])
            else:
                tag = "text" if is_text_file(e.path) else "file"
                self._dir_tree.insert(
                    parent, tk.END,
                    text=f"  {e.name}",
                    values=[e.path], tags=[tag])

    def _on_tree_open(self, _event):
        item = self._dir_tree.focus()
        children = self._dir_tree.get_children(item)
        if (len(children) == 1
                and "file" not in self._dir_tree.item(children[0], "tags")
                and "text" not in self._dir_tree.item(children[0], "tags")
                and "__ph__" in self._dir_tree.item(children[0], "tags")):
            self._dir_tree.delete(children[0])
            path = self._dir_tree.item(item, "values")[0]
            self._lazy_insert(item, path)

    def _on_tree_select(self, _event):
        sel = self._dir_tree.selection()
        if not sel:
            return
        item = sel[0]
        tags = self._dir_tree.item(item, "tags")
        if "text" not in tags:
            return
        path = self._dir_tree.item(item, "values")[0]
        self._load_file(path)

    # ── Panel 2: File content rows ────────────────────────────────────────────
    def _build_panel2(self):
        f = self._panel2._inner
        cols = ("ln", "content")
        self._content_tree = ttk.Treeview(
            f, columns=cols, show="headings", selectmode="browse")
        self._content_tree.heading("ln",      text="#",       anchor="e")
        self._content_tree.heading("content", text="Content", anchor="w")
        self._content_tree.column("ln",      width=52, stretch=False, anchor="e")
        self._content_tree.column("content", width=500, anchor="w")

        sy = ttk.Scrollbar(f, orient=tk.VERTICAL,   command=self._content_tree.yview)
        sx = ttk.Scrollbar(f, orient=tk.HORIZONTAL, command=self._content_tree.xview)
        self._content_tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        sx.pack(side=tk.BOTTOM, fill=tk.X)
        sy.pack(side=tk.RIGHT,  fill=tk.Y)
        self._content_tree.pack(fill=tk.BOTH, expand=True)

        self._content_tree.tag_configure("odd",  background=BG_PANEL)
        self._content_tree.tag_configure("even", background=BG_ROW_ALT)
        self._content_tree.tag_configure("json", background=BG_JSON_ROW,
                                         foreground=FG_STR)

        self._content_tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def _clear_content(self):
        for i in self._content_tree.get_children():
            self._content_tree.delete(i)

    def _load_file(self, path: str):
        self._clear_content()
        self._clear_json()
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                lines = fh.readlines()
        except Exception as ex:
            self._content_tree.insert("", tk.END,
                values=("!", f"Cannot read file: {ex}"), tags=("odd",))
            return

        for i, raw in enumerate(lines, 1):
            line = raw.rstrip("\n\r")
            _, ok = try_parse_json(line)
            if ok:
                tag = "json"
            elif i % 2 == 0:
                tag = "even"
            else:
                tag = "odd"
            self._content_tree.insert("", tk.END,
                values=(i, line), tags=(tag,))

    def _on_row_select(self, _event):
        sel = self._content_tree.selection()
        if not sel:
            return
        item = sel[0]
        vals = self._content_tree.item(item, "values")
        content = vals[1] if len(vals) > 1 else ""
        data, ok = try_parse_json(content)
        self._clear_json()
        self._clear_panel4()
        if ok:
            formatted = json.dumps(data, indent=2, ensure_ascii=False)
            self._json_text.configure(state=tk.NORMAL)
            self._json_text.insert("1.0", formatted)
            highlight_json(self._json_text)
            self._json_text.configure(state=tk.DISABLED)
            self._populate_panel4(data)
        else:
            self._json_text.configure(state=tk.NORMAL)
            self._json_text.insert("1.0", content or "(not JSON)")
            self._json_text.configure(state=tk.DISABLED)

    # ── Panel 3: JSON viewer ──────────────────────────────────────────────────
    def _build_panel3(self):
        f = self._panel3._inner
        self._json_text = tk.Text(
            f, wrap=tk.NONE,
            font=FONT_MONO,
            bg=BG_PANEL, fg=FG,
            insertbackground=FG,
            selectbackground=BG_SEL,
            relief="flat", borderwidth=0,
            state=tk.DISABLED,
            padx=10, pady=8)

        sy = ttk.Scrollbar(f, orient=tk.VERTICAL,   command=self._json_text.yview)
        sx = ttk.Scrollbar(f, orient=tk.HORIZONTAL, command=self._json_text.xview)
        self._json_text.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        sx.pack(side=tk.BOTTOM, fill=tk.X)
        sy.pack(side=tk.RIGHT,  fill=tk.Y)
        self._json_text.pack(fill=tk.BOTH, expand=True)

        # Syntax-highlight tags
        self._json_text.tag_configure("key",     foreground=FG_KEY)
        self._json_text.tag_configure("str",     foreground=FG_STR)
        self._json_text.tag_configure("num",     foreground=FG_NUM)
        self._json_text.tag_configure("kw",      foreground=FG_BOOL)
        self._json_text.tag_configure("bracket", foreground=FG_BRACKET)

    def _clear_json(self):
        self._json_text.configure(state=tk.NORMAL)
        self._json_text.delete("1.0", tk.END)
        self._json_text.configure(state=tk.DISABLED)

    # ── Panel 4: message.content ──────────────────────────────────────────────
    def _build_panel4(self):
        f = self._panel4._inner

        # Info bar: shows which key/mode was detected
        self._p4_info_var = tk.StringVar(value="")
        info_bar = tk.Frame(f, bg=BG_ROW_ALT, height=26)
        info_bar.pack(fill=tk.X)
        info_bar.pack_propagate(False)
        tk.Label(info_bar, textvariable=self._p4_info_var,
                 bg=BG_ROW_ALT, fg=FG_NUM,
                 font=FONT_TITLE, anchor="w").pack(fill=tk.X, padx=8, pady=4)

        self._p4_box = tk.Text(
            f, wrap=tk.WORD,
            font=FONT_MONO, bg=BG_PANEL, fg=FG,
            insertbackground=FG, selectbackground=BG_SEL,
            relief="flat", borderwidth=0,
            state=tk.DISABLED, padx=10, pady=8)
        sy = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self._p4_box.yview)
        self._p4_box.configure(yscrollcommand=sy.set)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        self._p4_box.pack(fill=tk.BOTH, expand=True)

    def _clear_panel4(self):
        self._p4_info_var.set("")
        self._p4_box.configure(state=tk.NORMAL)
        self._p4_box.delete("1.0", tk.END)
        self._p4_box.configure(state=tk.DISABLED)

    def _populate_panel4(self, data: dict):
        # Navigate message.content safely
        try:
            content = data["message"]["content"]
        except (KeyError, TypeError):
            return

        display_text = None
        label = "message.content"

        if isinstance(content, str):
            # Case 1: plain string → display as-is
            display_text = content
            label = "message.content  [text]"

        elif isinstance(content, list):
            # Case 2: array → find first element that has "text" or "content" key
            for elem in content:
                if not isinstance(elem, dict):
                    continue
                if "text" in elem:
                    display_text = str(elem["text"])
                    label = "message.content[0].text"
                    break
                if "content" in elem:
                    # Replace literal \n (backslash+n) → \n + real newline
                    display_text = str(elem["content"]).replace("\\n", "\\n\n")
                    label = "message.content[0].content  [\\n expanded]"
                    break

        if display_text is None:
            return

        self._p4_info_var.set(f"  {label}")
        self._p4_box.configure(state=tk.NORMAL)
        self._p4_box.insert("1.0", display_text)
        self._p4_box.configure(state=tk.DISABLED)


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
