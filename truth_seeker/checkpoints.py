"""Short, optional reading guides tied to adopted nodes."""

import base64
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

from .model import ensure
from .typography import missing_display_glyphs, text_lines

PORTRAITS = ("intro", "explain", "notice", "compare", "discover", "organize", "recap")


def load(run, data):
    path = Path(run) / "checkpoints.json"
    if not path.is_file():
        return [], {}
    entries = json.loads(path.read_text(encoding="utf-8"))
    nodes = {n["id"] for n in data["nodes"] if n["adoption_status"] == "adopted"}
    ensure(isinstance(entries, list), "checkpoints: expected a list of notes")
    used = set()
    portraits = {}
    notes = []
    for entry in entries:
        ensure(isinstance(entry, dict), "checkpoints: expected a note object")
        node, text, portrait = (entry.get(key) for key in ("node_id", "text", "portrait"))
        ensure(
            isinstance(node, str) and node in nodes and node not in used,
            "checkpoints: each note must refer to a different adopted node",
        )
        ensure(
            isinstance(text, str)
            and 0 < len(text.strip()) <= 90
            and text.splitlines() == [text]
            and not missing_display_glyphs(text),
            f"checkpoints: {node} requires one short line in the map font",
        )
        ensure(portrait in PORTRAITS, f"checkpoints: {node} has an unknown portrait")
        used.add(node)
        notes.append({"node_id": node, "text": text.strip(), "portrait": portrait})
        if portrait not in portraits:
            path = Path(__file__).with_name("portraits") / f"{portrait}.png"
            buffer = io.BytesIO()
            # The downloaded originals stay intact. Only the display copy enters the scene.
            with Image.open(path) as image:
                image = image.convert("RGBA")
                image.thumbnail((192, 192), Image.Resampling.LANCZOS)
                image.save(buffer, format="PNG", optimize=True)
            portraits[portrait] = base64.b64encode(buffer.getvalue()).decode("ascii")
    return notes, portraits


def fingerprint(entries, portraits):
    return hashlib.sha256(json.dumps([entries, portraits], sort_keys=True).encode()).hexdigest()


def place(entries, nodes, width, top):
    if not entries:
        return [], [], top
    entries = sorted(
        entries,
        key=lambda entry: (
            nodes[entry["node_id"]]["anchor_year"] is None,
            nodes[entry["node_id"]]["anchor_year"] or 0,
        ),
    )
    heading = text_lines(
        "案内役と読むチェックポイント", 44, top, width - 88, 13, "#243747", "guide_heading"
    )
    columns = max(1, int((width - 88 + 16) // 355))
    card_width = (width - 88 - 16 * (columns - 1)) / columns
    top = heading[-1]["bbox"][1] + heading[-1]["bbox"][3] + 9
    cards = []
    for start in range(0, len(entries), columns):
        row = []
        for col, entry in enumerate(entries[start : start + columns]):
            node = nodes[entry["node_id"]]
            ordinal = start + col + 1
            x = 44 + col * (card_width + 16)
            left = x + 61
            room = card_width - 72
            title = f"{ordinal}. {node['date_label']}  {node['label']}".strip()
            title_lines = text_lines(title, left, top + 9, room, 10, "#243747", "guide_title")
            text_top = title_lines[-1]["bbox"][1] + title_lines[-1]["bbox"][3] + 4
            note_lines = text_lines(entry["text"], left, text_top, room, 10, "#243747", "guide_note")
            bottom = note_lines[-1]["bbox"][1] + note_lines[-1]["bbox"][3] + 9
            row.append(
                {
                    **entry,
                    "title": title,
                    "bbox": [x, top, card_width, max(63, bottom - top)],
                    "portrait_bbox": [x + 8, top + 8, 45, 45],
                    "text_lines": title_lines + note_lines,
                }
            )
        height = max(card["bbox"][3] for card in row)
        for card in row:
            card["bbox"][3] = height
        cards.extend(row)
        top += height + 10
    return heading, cards, top
