# CONTEXT.md — Technical Context

## Purpose
The app was built to inspect log/data files where each line is a JSON object (JSONL format), specifically to surface the human-readable content buried inside `message.content` without having to manually parse or format the file.

## Data Shape Expected

Panel 4 is designed for JSON rows that follow this structure:

```json
{
  "message": {
    "content": "plain text here"
  }
}
```

or with an array value:

```json
{
  "message": {
    "content": [
      { "text": "human readable message" }
    ]
  }
}
```

or with escaped context:

```json
{
  "message": {
    "content": [
      { "content": "line one\\nline two\\nline three" }
    ]
  }
}
```

In the last case, `\\n` is a literal backslash-n in the stored string (double-escaped in the JSON source). Panel 4 expands these so each logical line is on its own visual line while keeping the `\n` marker visible.

## Design Decisions

### Single file
The entire app is one file (`app.py`) to keep it easy to share, copy, and run without a project structure or virtualenv.

### Standard library only
`tkinter` ships with CPython on Windows and macOS. No `pip install` step means the tool works immediately on any machine with Python.

### Lazy directory loading
`os.scandir` on large directories (thousands of files) is fast but inserting every entry into the Treeview at once causes a visible freeze. Each directory node gets a single placeholder child; real children are inserted only when the node is expanded.

### DISABLED Text widgets
Panels 3 and 4 use `tk.Text` in read-only mode (`state=tk.DISABLED`). This prevents accidental edits and disables the cursor, giving a cleaner appearance. Writing to a DISABLED widget requires temporarily switching to NORMAL.

### Tag-based JSON highlighting
tkinter's `Text.tag_add(tag, start, end)` is used for syntax colouring. Keys are detected first with a dedicated regex (string followed by `:`), then the general token regex runs over the rest. Key tags take visual priority because they are applied first and the string pass skips positions already tagged.

## File Structure

```
json_tree/
├── app.py          # entire application
├── CLAUDE.md       # instructions for Claude Code
├── README.md       # end-user documentation
├── CONTEXT.md      # this file — technical background
└── MEMORY.md       # project memory index
```

## Event Flow

```
Open Folder
  └── _open_folder()
        └── _lazy_insert(root, path)          # Panel 1 populated

Click text file in Panel 1
  └── _on_tree_select()
        └── _load_file(path)                  # Panel 2 populated

Click row in Panel 2
  └── _on_row_select()
        ├── highlight_json() → Panel 3        # Panel 3 populated
        └── _populate_panel4(data)            # Panel 4 populated
```

## Known Limitations
- Very large files (100k+ lines) may feel slow to load into Panel 2 because all rows are inserted synchronously.
- JSON highlighting is regex-based and not a full parser; edge cases with deeply nested escape sequences in strings may colour incorrectly.
- Panel 4 only looks at the first matching element in a `content` array; subsequent elements are ignored.
