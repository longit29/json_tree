# CLAUDE.md — Project Instructions for Claude Code

## Project Overview
Single-file Python desktop app (`app.py`) using only the standard library (`tkinter`, `json`, `re`, `os`). No external dependencies.

## Running the App
```bash
python app.py
```
Requires Python 3.8+ with tkinter (included in standard CPython distributions on Windows).

## Architecture
Everything lives in `app.py`:
- **Module-level helpers**: `is_text_file()`, `try_parse_json()`, `highlight_json()`
- **`App(tk.Tk)`**: single class, one method per panel/concern
- **Colour palette**: top-level constants (`BG`, `FG_*`, etc.) — Catppuccin Mocha theme

## Panel Layout (left → right)
| Panel | Title | Widget | Trigger |
|-------|-------|--------|---------|
| 1 | Directory | `ttk.Treeview` (tree mode) | Folder selection |
| 2 | File Content | `ttk.Treeview` (table mode) | Clicking a text file in P1 |
| 3 | JSON Viewer | `tk.Text` (read-only) | Clicking any row in P2 |
| 4 | Message Content | `tk.Text` (read-only) | Populated alongside P3 when JSON contains `message.content` |

## Key Behaviours
- **Lazy loading**: directory tree loads children only when a node is expanded (`<<TreeviewOpen>>`). Placeholder child `tags=["__ph__"]` signals unexpanded nodes.
- **Text file detection**: `is_text_file()` reads first 8 KB, rejects binary (null bytes or non-UTF-8).
- **JSON row highlighting**: rows where the line parses as valid JSON get `tag="json"` (green background).
- **Panel 4 logic** (`_populate_panel4`):
  - `message.content` is a **string** → display as-is
  - `message.content` is an **array** → walk elements, use first that has `"text"` (display as-is) or `"content"` (replace literal `\n` with `\n` + real newline)

## Conventions
- All private methods prefixed `_`
- `_build_panelN()` — creates widgets, called once in `__init__`
- `_clear_*()` — resets a panel's widget(s) to empty
- `_populate_*()` / `_load_*()` — fills a panel with data
- Panel inner content frame accessed via `panel._inner`

## What NOT to Change Without Reason
- The ttk `"clam"` theme base — other themes break the colour overrides
- `state=tk.DISABLED` on Text widgets in P3/P4 — prevents accidental editing; always toggle NORMAL before writing, DISABLED after
- `iid="__root__"` on the directory tree root — used as a stable anchor

## Colour Reference (Catppuccin Mocha)
```
BG        #1e1e2e   base
BG_PANEL  #181825   mantle
FG        #cdd6f4   text
FG_KEY    #89b4fa   blue  (JSON keys, directory names)
FG_STR    #a6e3a1   green (JSON strings, text files)
FG_NUM    #fab387   peach (JSON numbers)
FG_BOOL   #f38ba8   red   (true/false/null)
FG_BRACKET #89dceb  sky   (brackets/braces)
ACCENT    #cba6f7   mauve (panel titles, button)
```
