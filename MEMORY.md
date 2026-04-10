# MEMORY.md — Project Memory Index

Quick-reference index of decisions, changes, and context accumulated during development.
Each entry links to the relevant doc or describes the fact inline.

---

## Architecture

- Single file: `app.py` — no packages, no build step, runs with `python app.py`
- UI framework: `tkinter` + `ttk` (standard library), theme base `"clam"`
- Theme: Catppuccin Mocha — constants defined at module top in `app.py`
- 4 horizontal panels in a `ttk.PanedWindow`; all dividers are user-resizable

## Panel Responsibilities

| # | Name | Source widget | Populated by |
|---|------|---------------|--------------|
| 1 | Directory | `ttk.Treeview` tree | `_open_folder` → `_lazy_insert` |
| 2 | File Content | `ttk.Treeview` table | `_load_file` |
| 3 | JSON Viewer | `tk.Text` read-only | `_on_row_select` |
| 4 | Message Content | `tk.Text` read-only | `_populate_panel4` |

## Panel 4 — Decision Log

| Date | Change |
|------|--------|
| Initial | Two sub-panels: `message.content.text` (top) and `message.content.context` (bottom) |
| Rev 1 | Collapsed to single panel; source key changed to `message.content` |
| Rev 1 | Logic: string → display as-is; array → first elem with `"text"` (as-is) or `"content"` (`\n` expanded) |

### Current `_populate_panel4` logic
```
message.content
  ├── str          → display as-is                          label: [text]
  └── list
        └── first elem with:
              "text"    → display value as-is               label: content[0].text
              "content" → replace "\\n" → "\\n\n"           label: content[0].content [\n expanded]
```

## Escape Expansion Rule
Literal two-char sequence `\n` (backslash + n) in a string value
→ replaced with `\n` + real newline character before display.

In Python: `value.replace("\\n", "\\n\n")`

## Lazy Loading
Directory nodes carry a single `tags=["__ph__"]` placeholder child.
`_on_tree_open` replaces it with real children on first expand.
Avoids blocking UI on large directories.

## Text File Detection
`is_text_file(path)` reads first 8 KB:
- Rejects if null bytes found (binary)
- Rejects if chunk fails UTF-8 decode
- Text files shown green in Panel 1; binary shown grey and are not openable

## Docs
- `CLAUDE.md`  — coding conventions and instructions for Claude Code
- `README.md`  — end-user usage guide
- `CONTEXT.md` — data shape, design decisions, event flow, known limits
- `MEMORY.md`  — this file
