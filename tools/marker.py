"""Marker text for the phase-5 build: every line shows its own id and fills its measured box exactly."""
from __future__ import annotations

import fit
import font_en
import insert

FILLER = "The quick brown fox jumps over the lazy dog, while Wendy waxes 128 magnums in Milliways. "

ROW = fit.limits()  # box group -> px of one row
FIXED = {
    "ui/name/label_surname": "[label_surname] Enter a surname.",
    "ui/name/label_given": "[label_given] Enter a given name.",
    "ui/name/prompt_a": "[prompt_a] Enter a surname.",
    "ui/name/prompt_b": "[prompt_b] Enter a given name.",
    "ui/name/prompt_suffix": " ",
    "ui/name/max_chars": "[max_chars] Up to 7 letters.",
    "ui/start_choices": "[start_choices] Restart#[start] From %d/%d",
    "ui/saveload/load_title": "[title]",
    "ui/saveload/load_verb": "[load]",
    "ui/saveload/save_verb": "[save]",
    "ui/saveload/arc_suffix": " [arc]",
    "ui/saveload/slash": "/",
    "ui/saveload/hellgate": "[hellgate]",
    "ui/thanks/000": "[thanks0] Thanks for",
    "ui/thanks/001": "[thanks1] playing!",
    "protag/7/surname": "S7WWWWW",
    "protag/7/given": "G7WWWWW",
    "protag/8/surname": "S8WWWWW",
    "protag/8/given": "G8WWWWW",
    "protag/9/surname": "S9WWWWW",
    "protag/9/given": "G9WWWWW",
}


def fill(prefix: str, px: int, widths: dict[str, int], max_len: int = 999) -> str:
    """prefix + filler, cut at the last character that still fits px."""
    text = prefix + " "
    for ch in FILLER * 4:
        if font_en.width(text + ch, widths) > px + 1 or len(text) >= max_len:
            break
        text += ch
    return text.rstrip(" ")


def marker(entry: dict, widths: dict[str, int]) -> str:
    eid = entry["id"]
    if eid in FIXED:
        return FIXED[eid]
    tag = f"[{eid}]"
    if entry.get("op") == "dialogue":
        # Three rows to the edge: words picked so the engine's own wrap gives the rows wrap() predicts.
        # Odd lines take one row: 527 full boxes would push a file past its 16-bit size field.
        text, words = tag, (FILLER * 4).split()
        most = 1 if int(eid[-1]) % 2 else insert.DIALOGUE_ROWS
        for w in words:
            rows = font_en.wrap(text + " " + w, widths, insert.DIALOGUE_W)
            if len(rows) > most:
                break
            text += " " + w
        return text
    if entry.get("op") == "choice":
        n = entry["jp"].count("#") + 1
        # four full rows would pass the 256-byte parser buffer
        return "#".join(fill(f"{tag}{'abcd'[i]}", ROW["choice"], widths, 60) for i in range(n))
    group = fit.group_of(entry)
    if group == "ui_digits" or entry.get("status") == "data":
        return ""
    if group == "nickname":
        return tag
    if group in ("profile", "confirm_word"):  # the full id takes the whole field
        tag = eid[-3:]
    if group == "save_slot":
        tag = eid.split("/")[-1]
    if group == "speaker":
        return fill(tag, ROW["speaker"], widths, 31)
    if group == "credits":
        rows = entry["jp"].split("{nl}")
        out = []
        for i, r in enumerate(rows):
            codes = "".join(c for c in ("{color_hi}", "{color_norm}") if c in r)
            out.append(codes + (fill(f"{tag}{i}", ROW["credits"], widths) if insert.TOKEN.sub("", r).strip() else ""))
        return "{nl}".join(out)
    rows = entry["jp"].split("{nl}")
    px = ROW[group]
    return "{nl}".join(fill(f"{tag}{i}", px, widths) if r else "" for i, r in enumerate(rows))
