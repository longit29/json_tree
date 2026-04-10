# JSON Tree Viewer

A lightweight desktop file browser that drills from folders → file rows → JSON → extracted message content, all in one window.

## Requirements

- Python 3.8 or newer (tkinter is included with standard CPython on Windows)
- No third-party packages needed

## Usage

```bash
python app.py
```

Click **Open Folder** in the toolbar, then navigate the four panels left-to-right.

## Panels

### Panel 1 — Directory
Displays the folder tree. Directories expand on click (lazy-loaded). Files detected as text are highlighted in green; binary files are shown in grey and cannot be opened.

### Panel 2 — File Content
Shows each line of the selected file as a table row. Rows where the entire line is valid JSON are highlighted with a green background. Click any row to inspect it.

### Panel 3 — JSON Viewer
Displays the selected row's content as pretty-printed JSON with full syntax highlighting:

| Token | Colour |
|-------|--------|
| Keys | Blue |
| Strings | Green |
| Numbers | Peach/orange |
| `true` / `false` / `null` | Red |
| Brackets & braces | Cyan |

If the row is not valid JSON, the raw text is shown instead.

### Panel 4 — Message Content
Extracts and renders `message.content` from the JSON:

| `message.content` type | Behaviour |
|------------------------|-----------|
| String | Displayed as-is |
| Array — first element has key `"text"` | Value shown as-is |
| Array — first element has key `"content"` | Literal `\n` sequences expanded to `\n` + real newline for readability |

The info bar at the top of the panel shows which key path was resolved.

## Interface

- All panels are resizable by dragging the dividers between them
- Dark theme (Catppuccin Mocha palette)
- Scrollbars on every panel (horizontal and/or vertical as needed)
