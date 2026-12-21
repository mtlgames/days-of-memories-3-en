"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500]   work/tl/bNNN.tsv and build/terms_bNNN.txt for untranslated JP
    python -X utf8 tools/batches.py check [bNNN ...] [--overflow-out FILE]   a batch's output; with no batch, all
                                                          shipped English; FILE: only the lines over their box
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite]   check, then write the English into script/
    python -X utf8 tools/batches.py fix FILE [--dry] [--since PAIRS]   review fixes, id<TAB>English rows from any
                                                          batches: check, then overwrite (--dry: check only); --since:
                                                          skip and list rows whose English changed after that pairs file
                                                          (default: the work/review/ one FILE is named after;
                                                          `--since none` turns it off)
    python -X utf8 tools/batches.py lint                  whole script: check, and every JP line has English or a
                                                          script/keep_jp.txt line "id reason" (the one-command check)
    python -X utf8 tools/batches.py pairs bNNN ... --out FILE   reviewer pairs file, +-2 context lines
    python -X utf8 tools/batches.py chapters [--synopsis docs/synopsis.md] [--out work/qa/story/chapters]
                                                          one story-pass file per chapter, in story order
    python -X utf8 tools/batches.py fit "text" --id ID    rows and widths in that entry's box, and every check
    python -X utf8 tools/batches.py terms                 names and term families in 2+ batches missing from glossary.md
    python -X utf8 tools/batches.py refresh-terms         rewrite build/terms_bNNN.txt from the current glossary

From the skill's assets/batches.py by way of days-of-memories-en, adapted to this repo's script/ (tools/insert.py holds
the English format, tools/fit.py the boxes). A line that repeats an earlier one word for word in the same game is not
batched again: merge and fix copy the English to every repeat.
Batch TSV: id, speaker, box limit (blank = dialogue), JP; `#` rows are context. Output: work/tl/bNNN.out.tsv,
id<TAB>English, every id once, same order.
"""
import hashlib
import json
import re
import sys
import time
from collections import Counter
from functools import cache
from pathlib import Path

import fit as boxes
import font_en
import insert

ROOT = Path(__file__).resolve().parents[1]
TL = ROOT / "work/tl"
SCRIPT = ROOT / "script"
GLOSSARY = ROOT / "glossary.md"
MAX_ENTRIES = 200
REPEAT_MIN = 6  # a repeated line shorter than this depends on its context: translate each
JAPANESE = re.compile(r"[぀-ヺー-ヿ一-鿿]")
BLANK = " 　"
TOKEN = insert.TOKEN
FREE = {"{nl}", "{cr}"}
VARIABLE = r"\{(?:surname|given|nick:..)\}"
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdiouxXeEfgGs]")
HONORIFICS = {"さん": "-san", "くん": "-kun", "君": "-kun", "ちゃん": "-chan", "さま": "-sama", "様": "-sama",
              "先輩": "-senpai"}
AFTER_NAME = ("さん", "くん", "ちゃん", "さま", "先生", "先輩", "君", "様", "達", "家")  # a name still ends before these
ASCII_ONLY = set("…–‘’“”")  # in the font, but the script writes ... - ' " so that it stays consistent
GLYPHS = {ch for ch, _, _ in font_en.EXTRA} - ASCII_ONLY
MARKS = str.maketrans("！？　（）", "!? ()")
limits, load_widths = cache(boxes.limits), cache(font_en.load_widths)
arm9_table = cache(lambda: insert.Table.load(ROOT / "tbl/en_arm9.tbl"))
PEOPLE = set()


def docs():
    """(path, doc) per script file: ARM9 tables, then the scenario files in event order."""
    for path in sorted((SCRIPT / "arm9").glob("*.json")) + sorted((SCRIPT / "sbd").rglob("*.json")):
        yield path, json.loads(path.read_text(encoding="utf-8"))


def write_doc(path, doc):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for left in range(20, -1, -1):  # Windows refuses while a parallel agent reads the file
        try:
            tmp.replace(path)
            return
        except OSError:
            if not left:
                raise
            time.sleep(0.25)


def src(entry):
    """The Japanese a translator sees: no frame codes, no outer brackets (the engine doesn't draw those)."""
    if entry.get("op") != "dialogue":
        return entry["jp"]
    return re.sub(r"^[「『]|[」』]$", "", insert.frame(entry["jp"])[1])


@cache
def speaker_names(game):
    doc = json.loads((SCRIPT / f"arm9/speakers_{game}.json").read_text(encoding="utf-8"))
    return [e["en"] or e["jp"] for e in doc["entries"]]


def speaker(entry):
    if entry.get("op") == "choice":
        return "CHOICE"
    m = re.match(r"\{spk:(..)\}", entry["jp"])
    if not m:
        return ""
    n = int(m[1], 16)
    return "PLAYER" if n < 2 else speaker_names(entry["id"][0])[n]


def needs_english(entry):
    if entry.get("status") == "data" or entry["group"] == "ui_digits" or entry.get("en"):
        return False
    text = src(entry)
    return bool(re.search(VARIABLE, text) or TOKEN.sub("", text).strip(BLANK))


def repeat_key(entry):
    """Lines with the same key share one translation."""
    text = src(entry)
    return (entry["id"][0], entry["jp"]) if entry.get("op") and len(TOKEN.sub("", text)) >= REPEAT_MIN else None


def width_problems(entry, en):
    out = boxes.problems([entry], lambda e: en, load_widths(), limits())
    return [p.split(": ", 1)[1] for p in out]


def story(synopsis):
    """[(chapter, [entries in story order])]: each `## heading` of the synopsis with a `scripts: GLOB ..` line."""
    out = []
    for line in synopsis.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            out.append((line[3:].strip(), []))
        elif out and line.lower().startswith("scripts:"):
            for g in line.split(":", 1)[1].split():
                for path in sorted(SCRIPT.glob(g)):
                    out[-1][1].extend(json.loads(path.read_text(encoding="utf-8"))["entries"])
    return [c for c in out if c[1]]


def kind(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング, くも isn't in ぼくも."""
    if term not in jp:  # the usual case, and much cheaper than the regex
        return False
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if (a == 0 or kind(jp[a - 1]) != kind(term[0])) and (
                b == len(jp) or kind(jp[b]) != kind(term[-1]) or jp.startswith(AFTER_NAME, b)):
            return True
    return False


def glossary():
    """[(JP forms, EN forms, avoid forms)] from glossary.md's | JP | EN | max | notes | Avoid | tables."""
    rows = []
    phrasing = people = False
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            phrasing = line.strip() == "## Phrasing (from play)"
            people = line.strip() == "## Characters"
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if phrasing:
            if line.startswith("|") and cells[0] not in ("Avoid", "") and not set(cells[0]) <= set("-: "):
                rows.append(([], [cells[1]] if len(cells) > 1 and cells[1] else [],
                             [x.strip() for x in cells[0].split("/") if x.strip()]))
            continue
        if line.startswith("|") and len(cells) >= 2 and cells[0] not in ("JP", "") and not set(cells[0]) <= set("-: "):
            avoid = [x.strip() for x in re.split(r"[/,]", cells[4]) if x.strip()] if len(cells) > 4 else []
            jps = [x.strip() for x in cells[0].split("/")]
            rows.append((jps, [x.strip() for x in cells[1].split("/")], avoid))
            if people:  # only people need their honorific in English: 舞妓さん is "a maiko"
                PEOPLE.update(jps)
    return rows


def problems(entry, en, terms):
    """Every rule, on one line of English."""
    jp = src(entry)
    if en == " " and not entry.get("op"):
        return []  # a UI piece blanked on purpose (ui/name/prompt_suffix: the label holds the whole sentence)
    if not en.strip():
        return ["empty English"] if TOKEN.sub("", jp).strip(BLANK) else []
    out = []
    plain = TOKEN.sub("", en)
    if JAPANESE.search(plain):
        out.append("Japanese left in the English")
    if bad := sorted({c for c in plain if not (" " <= c <= "~" or c in GLYPHS or JAPANESE.match(c))}):
        out.append(f"characters outside the English font set {bad}")
    if "--" in plain:
        out.append("write — for --")
    if entry.get("op") and en != en.strip():
        out.append("blank at the start or end")
    if re.search(r"\\u[0-9a-fA-F]{4}", en) or "\t" in en:
        out.append("escape sequence or tab in the English")
    if entry.get("op") and "  " in en:  # not `plain`: "a {given} b" is one space on each side
        out.append("double space")
    if entry.get("op") == "dialogue":
        if "{nl}" in en and "{nl}" not in jp:
            out.append("{nl} in dialogue (the engine wraps by itself)")
        if re.fullmatch(r'"[^"]*"', plain):
            out.append("the game draws no quotes around speech: drop them")
    want = Counter(t for t in TOKEN.findall(jp) if t not in FREE)
    have = Counter(t for t in TOKEN.findall(en) if t not in FREE)
    if want != have:
        out.append(f"control codes differ: JP {dict(want)} EN {dict(have)}")
    if jp.count("#") != en.count("#") and entry.get("op") == "choice":
        out.append(f"{en.count('#') + 1} options, JP {jp.count('#') + 1}")
    if (fmt := [c[-1] for c in PRINTF.findall(jp)]) and fmt != [c[-1] for c in PRINTF.findall(en)]:
        out.append("printf conversions differ")
    if re.search(VARIABLE + r"(st|nd|rd|th)\b", en):
        out.append("ordinal suffix after a variable")
    jp_plain = TOKEN.sub("", jp)
    en_terms = " ".join(TOKEN.sub(lambda m: " " if m[0] in FREE else m[0], en).split()).lower()
    for jps, ens, avoid in terms:
        if not jps:
            out += [f"phrasing Avoid: {a}" + (f" (prefer {ens[0]})" if ens else "") for a in avoid
                    if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", en, re.I)]
            continue
        hit = next((k for k, j in enumerate(jps) if has_term(jp_plain, j)), None)
        if hit is not None and not any(e.lower() in en_terms for e in ens):
            out.append(f"glossary: {jps[hit]} -> {ens[hit] if len(ens) == len(jps) else ' / '.join(ens)}")
        out += [f"glossary Avoid: {a}" for a in avoid if hit is not None and re.search(rf"\b{re.escape(a)}\b", en)]
    names = [j for jps, _, _ in terms for j in jps if j in PEOPLE]
    for jp_form, en_form in HONORIFICS.items():
        if jp_form in jp_plain and en_form not in en.lower() and any(
                n + jp_form in jp_plain and n + jp_form not in names for n in names):
            out.append(f"honorific {jp_form} needs {en_form}")
    if not entry.get("op"):
        try:
            insert.check_arm9(entry, arm9_table().encode(en))
        except ValueError as err:
            out.append(str(err))
    return out + width_problems(entry, en)


def index():
    return {e["id"]: e for _, doc in docs() for e in doc["entries"]}


def read_tsv(path):
    return [ln.split("\t") for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and ln[0] != "#"]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def limit_label(entry):
    return "" if entry.get("op") == "dialogue" else f"{limits()[boxes.group_of(entry)]}px"


def split(size):
    """Numbers on from the last batch and leaves out ids already batched, so a repeat run can't duplicate work."""
    merge({i: re.sub("‥‥|‥|…", "...", src(e)).translate(MARKS).strip() for i, e in index().items()
           if needs_english(e) and e.get("op") and re.fullmatch(r"[‥…！？　（）]+", src(e))}, False)
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    seen, batches, cur, count, chars = set(), [], [], 0, 0
    game = None
    for path, doc in docs():
        head, name = False, path.relative_to(SCRIPT).with_suffix("").as_posix()
        if count and (chars > size * 0.7 or path.parent != game):  # a batch prefers to start at a file
            batches.append(cur)
            cur, count, chars = [], 0, 0
        game = path.parent
        for e in doc["entries"]:
            jp, key = src(e), repeat_key(e)
            todo = needs_english(e) and e["id"] not in taken and (key is None or key not in seen)
            seen.add(key)
            if not head:
                cur.append(f"# {name}")
                head = True
            if not todo:
                if e.get("op"):
                    cur.append(f"#\t{speaker(e)}\t{jp}")
                continue
            if chars + len(jp) > size or count >= MAX_ENTRIES:
                batches.append(cur)
                cur, count, chars = [f"# {name} (continued)"], 0, 0
            cur.append(f"{e['id']}\t{speaker(e)}\t{limit_label(e)}\t{jp}")
            count += 1
            chars += len(TOKEN.sub("", jp))
    if count:
        batches.append(cur)
    terms = glossary()
    for rows in batches:
        n += 1
        path = TL / f"b{n:03d}.tsv"
        if path.exists():
            sys.exit(f"{path} already exists")
        path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        write_terms(path.stem, " ".join(TOKEN.sub("", r[-1]) for r in read_tsv(path)), terms)
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def write_terms(name, jps, terms):
    """build/terms_<name>.txt: the glossary rows whose JP occurs in the batch, plus the phrasing Avoid list."""
    used = [(j, ens[k] if len(ens) == len(jpl) else " / ".join(ens)) for jpl, ens, _ in terms
            for k, j in enumerate(jpl) if has_term(jps, j)]
    never = [f"never write\t{a}" + (f"  (write: {ens[0]})" if ens else "") for jpl, ens, av in terms if not jpl
             for a in av]
    (ROOT / f"build/terms_{name}.txt").write_text(
        "".join(f"{j}\t{e}\n" for j, e in used) + "".join(f"{x}\n" for x in never)
        or "(no glossary terms in this batch)\n", encoding="utf-8", newline="\n")


def refresh_terms():
    terms = glossary()
    (ROOT / "build").mkdir(exist_ok=True)
    for p in existing():
        write_terms(p.stem, " ".join(TOKEN.sub("", r[-1]) for r in read_tsv(p)), terms)
    print(f"{len(existing())} terms files rewritten")
    return 0


def read_out(batch):
    path = TL / f"{batch}.out.tsv"
    return [(r[0], "\t".join(r[1:])) for r in read_tsv(path)] if path.exists() else []


def check_batch(batch, entries, terms):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = read_out(batch)
    bad = []
    got = [r[0] for r in rows]
    if got != want:
        dup = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.append(f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                   f"duplicate {dup[:8]} (order must match too)")
    keep = keep_jp()
    rows = [r for r in rows if r[0] not in keep]
    for eid, en in rows:
        if eid in entries:
            bad += [f"{eid}: {p}: {en!r}" for p in problems(entries[eid], en, terms)]
    return bad, dict(rows)


def keep_jp():
    """ids listed in script/keep_jp.txt ("id reason" lines)."""
    path = SCRIPT / "keep_jp.txt"
    rows = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    return {ln.split()[0] for ln in rows if ln.strip() and not ln.startswith("#")}


def merge(new, overwrite):
    """Refuses to replace different English unless told to, before anything is written. Repeats follow their line."""
    loaded = list(docs())
    entries = [e for _, doc in loaded for e in doc["entries"]]
    old = {}  # repeat key -> (English before, English now)
    for e in entries:
        if e["id"] in new:
            if not overwrite and e["en"] and e["en"] != new[e["id"]]:
                sys.exit(f"{e['id']} would lose {e['en']!r}: pass --overwrite if that is meant")
            if key := repeat_key(e):
                old[key] = (e["en"], new[e["id"]])
    full = dict(new)
    for e in entries:
        key = repeat_key(e)
        if e["id"] not in new and key in old and e["en"] in ("", old[key][0]):
            full[e["id"]] = old[key][1]
    changed = 0
    for path, doc in loaded:
        touched = False
        for e in doc["entries"]:
            if e["id"] in full and e["en"] != full[e["id"]]:
                e["en"], e["status"] = full[e["id"]], "done"
                touched = True
                changed += 1
        if touched:
            write_doc(path, doc)
    print(f"merged: {changed} entries changed")


def check_all(entries, terms, strict):
    """All shipped English; strict (lint) also fails JP with no English unless script/keep_jp.txt lists it."""
    bad = [f"{i}: {p}: {e['en']!r}" for i, e in entries.items() if e.get("en") for p in problems(e, e["en"], terms)]
    if strict:
        keep = keep_jp()
        bad += [f"{i}: no English (if meant, add `{i} <reason>` to script/keep_jp.txt)" for i, e in entries.items()
                if needs_english(e) and i not in keep]
    print(f"{len(entries)} entries, {len(bad)} problems")
    print("\n".join(bad[:200]))
    return 1 if bad else 0


def overflow(path, rows, entries):
    """id, limit, problem, JP, English for each line over its box."""
    out = [f"{i}\t{limit_label(entries[i])}\t{'; '.join(w)}\t{src(entries[i])}\t{en}" for i, en in rows
           if i in entries and en and (w := width_problems(entries[i], en))]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(r + "\n" for r in out), encoding="utf-8", newline="\n")
    print(f"{len(out)} lines over their box to {path}")


def digest(en):
    return hashlib.sha1(en.encode("utf-8")).hexdigest()[:10]


def stale(rows, since):
    seen = dict(r[:2] for r in read_tsv(ROOT / f"{since}.hashes"))
    now = {k: v for p in existing() for k, v in read_out(p.stem)}
    now.update((k, e["en"]) for k, e in index().items() if e.get("en"))
    old = [r for r in rows if r[0] in seen and now.get(r[0], "") != r[1] and digest(now.get(r[0], "")) != seen[r[0]]]
    return old, [r for r in rows if r not in old]


def reviewed(name):
    """The pairs file a fix file's name points to (fix_b012.tsv -> work/review/b012.txt), or None."""
    stems = [p.name[:-len(".txt.hashes")] for p in (ROOT / "work/review").glob("*.txt.hashes")]
    hits = [s for s in stems if re.search(rf"(?<![A-Za-z0-9]){re.escape(s)}(?![A-Za-z0-9-])", Path(name).stem)]
    return f"work/review/{max(hits, key=len)}.txt" if hits else None


def pairs(names, out):
    """Reviewer pairs file: `>> id | speaker | JP` / EN for each batch entry, neighbours within 2 lines as context."""
    want, new = set(), {}
    for b in names:
        want |= {r[0] for r in read_tsv(TL / f"{b}.tsv")}
        new.update(read_out(b))
    text, shown = [], {}
    for path, doc in docs():
        entries = doc["entries"]
        hits = [n for n, e in enumerate(entries) if e["id"] in want]
        show = sorted({j for n in hits for j in range(max(0, n - 2), min(len(entries), n + 3))})
        if show:
            text.append(f"## {path.relative_to(SCRIPT).as_posix()}")
        for j, n in enumerate(show):
            if j and n != show[j - 1] + 1:
                text.append("   ...")
            e = entries[n]
            en = new.get(e["id"], e["en"])
            text.append(f"{'>>' if e['id'] in want else '  '} {e['id']} | {speaker(e)} | {src(e)}")
            text.append(f"   {en}")
            if e["id"] in want:
                shown[e["id"]] = en
    text.append(f"## END - {len(want)} entries")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    (out.parent / f"{out.name}.hashes").write_text("".join(f"{k}\t{digest(v)}\n" for k, v in sorted(shown.items())),
                                                   encoding="utf-8", newline="\n")
    print(f"{len(want)} entries to {out}")
    return 0


def chapters(synopsis, out):
    """One file per chapter for the story pass, `>> id | speaker | JP` / EN in story order."""
    out.mkdir(parents=True, exist_ok=True)
    placed, written = set(), set()
    for n, (name, entries) in enumerate(story(synopsis), 1):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "chapter"
        path = out / f"{n:02d}_{slug}.txt"
        rows = [f">> {e['id']} | {speaker(e)} | {src(e)}\n   {e['en']}\n" for e in entries if e["jp"]]
        path.write_text("".join(rows) + f"## END - {len(rows)} entries\n", encoding="utf-8", newline="\n")
        placed |= {e["id"] for e in entries}
        written.add(path.name)
    lost = [k for k, e in index().items() if e.get("op") and k not in placed]
    stray = sorted(p.name for p in out.glob("*.txt") if p.name not in written)
    print(f"{len(written)} chapters in {out}")
    if stray:
        print(f"warning: old chapter files not written this run: {stray[:8]}")
    if lost:
        print(f"{len(lost)} entries in no chapter (add `scripts:` globs to {synopsis}): {lost[:8]}")
    return 1 if lost or not written else 0


def fit(text, key):
    entry = index().get(key)
    if entry is None:
        sys.exit(f"no entry {key!r}")
    limit = limits()[boxes.group_of(entry)]
    for row in boxes.rows_of(entry, text, load_widths(), limit):
        print(f"{font_en.width(row, load_widths()):5}  {row}")
    bad = problems(entry, text, glossary())
    print(f"limit {limit}px: " + ("; ".join(bad) or "OK"))
    return 1 if bad else 0


def terms():
    """Katakana runs and quoted names in 2+ batches that glossary.md lacks."""
    known = {j for jps, _, _ in glossary() for j in jps}
    seen = {}
    for p in existing():
        jp = "\n".join(r[-1] for r in read_tsv(p))
        found = {t.strip("・") for t in re.findall(r"[ァ-ヺ][ァ-ヺー・]{2,}", jp)}
        found |= {a or b for a, b in re.findall(r"『([^』\n]{1,12})』|「([^」。、！？…\n]{1,12})」", jp)}
        for t in found - known:
            seen.setdefault(t, set()).add(p.stem)
    rows = sorted(((len(b), t, sorted(b)) for t, b in seen.items() if len(b) > 1), key=lambda r: (-r[0], r[1]))
    for n, t, b in rows:
        print(f"{t}\t{n} batches\t{' '.join(b[:6])}")
    print(f"{len(rows)} terms in 2+ batches missing from {GLOSSARY.name}")
    return 0


def opt(args, flag, default=None):
    if flag not in args:
        return default
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    if not argv or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if argv else 1
    cmd, args = argv[0], list(argv[1:])
    if cmd == "split":
        return split(int(opt(args, "--size", 3500)))
    if cmd == "terms":
        return terms()
    if cmd == "refresh-terms":
        return refresh_terms()
    if cmd == "fit":
        key = opt(args, "--id")
        return fit(" ".join(args), key)
    if cmd == "chapters":
        return chapters(ROOT / opt(args, "--synopsis", "docs/synopsis.md"),
                        ROOT / opt(args, "--out", "work/qa/story/chapters"))
    if cmd == "pairs":
        out = opt(args, "--out")
        if not out or not args:
            sys.exit(__doc__)
        return pairs(args, ROOT / out)
    if cmd == "fix":
        dry, since = "--dry" in args, opt(args, "--since")
        names = [a for a in args if a != "--dry"]
        if len(names) != 1:
            sys.exit(__doc__)
        rows = [(r[0], "\t".join(r[1:])) for r in read_tsv(ROOT / names[0])]
        since = since or reviewed(names[0])
        if since and since != "none":
            old, rows = stale(rows, since)
            if old:
                print(f"{len(old)} rows skipped, English changed since {since} was reviewed (review them again; "
                      "--since none writes them anyway):")
                print("\n".join(f"  {i}" for i, _ in old))
        entries, terms_ = index(), glossary()
        bad = [f"{i}: {p}: {en!r}" for i, en in rows
               for p in (problems(entries[i], en, terms_) if i in entries else ["unknown id"])]
        print(f"{names[0]}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if not bad and not dry:
            merge(dict(rows), True)
        return 1 if bad else 0
    overwrite = "--overwrite" in args
    over = opt(args, "--overflow-out")
    names = [a for a in args if a != "--overwrite"]
    entries, terms_ = index(), glossary()
    if over:
        overflow(ROOT / over, [r for b in names for r in read_out(b)] if names else
                 [(i, e.get("en", "")) for i, e in entries.items()], entries)
    if cmd == "lint" or cmd == "check" and not names:
        return check_all(entries, terms_, cmd == "lint")
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed, good = 0, {}
    for batch in names:
        bad, rows = check_batch(batch, entries, terms_)
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if not bad:
            good |= rows
    if cmd == "merge" and good:
        merge(good, overwrite)  # one pass over script/ for all the batches
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
