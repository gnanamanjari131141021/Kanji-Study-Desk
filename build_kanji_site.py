import json
import re
from pathlib import Path

from pypdf import PdfReader


PDF_PATH = Path(r"C:\Users\gnana\Downloads\nihongo\N5 & N4 kanji PDF .pdf")
OUT_DIR = Path(__file__).resolve().parent


HIRAGANA = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "を": "o", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
}

YOON = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
}

KATA_TO_HIRA = str.maketrans(
    "".join(chr(i) for i in range(0x30A1, 0x30F7)),
    "".join(chr(i - 0x60) for i in range(0x30A1, 0x30F7)),
)


def kana_to_romaji(text: str) -> str:
    text = text.replace("★", "")
    text = text.translate(KATA_TO_HIRA)
    text = text.replace("（", "(").replace("）", ")").replace("、", ", ")
    out = []
    i = 0
    geminate = False
    while i < len(text):
        char = text[i]
        if char == "っ":
            geminate = True
            i += 1
            continue
        if char == "ー":
            if out:
                vowel = next((c for c in reversed(out[-1]) if c in "aeiou"), "")
                out.append(vowel)
            i += 1
            continue
        pair = text[i:i + 2]
        if pair in YOON:
            rom = YOON[pair]
            i += 2
        else:
            rom = HIRAGANA.get(char, char)
            i += 1
        if geminate and rom and rom[0].isalpha():
            rom = rom[0] + rom
            geminate = False
        out.append(rom)
    return "".join(out)


def is_on_reading(text: str) -> bool:
    probe = re.sub(r"[★☆（）()＝= A-Za-z0-9、,・ー\s]", "", text)
    return bool(probe) and all("ァ" <= char <= "ヺ" for char in probe)


def clean_line(line: str) -> str:
    return re.sub(r"\s+", " ", line.strip())


def parse_kanji_list(reader: PdfReader) -> dict[int, str]:
    text = reader.pages[2].extract_text() or ""
    found = {}
    for number, kanji in re.findall(r"\b(\d{1,3})\s+([一-龯々])\b", text):
        n = int(number)
        if 1 <= n <= 320:
            found[n] = kanji
    return dict(sorted(found.items()))


def split_entries(reader: PdfReader, kanji_by_number: dict[int, str]) -> dict[int, list[str]]:
    lines = []
    for page in reader.pages[3:]:
        lines.extend((page.extract_text() or "").splitlines())

    entries = {}
    i = 0
    while i < len(lines):
        line = clean_line(lines[i])
        if re.fullmatch(r"\d{1,3}", line):
            number = int(line)
            if number in kanji_by_number:
                j = i + 1
                while j < len(lines) and not clean_line(lines[j]):
                    j += 1
                if j < len(lines) and clean_line(lines[j]) == kanji_by_number[number]:
                    start = i
                    k = j + 1
                    while k < len(lines):
                        possible = clean_line(lines[k])
                        if re.fullmatch(r"\d{1,3}", possible):
                            possible_number = int(possible)
                            m = k + 1
                            while m < len(lines) and not clean_line(lines[m]):
                                m += 1
                            if (
                                possible_number in kanji_by_number
                                and m < len(lines)
                                and clean_line(lines[m]) == kanji_by_number[possible_number]
                            ):
                                break
                        k += 1
                    entries[number] = [clean_line(x) for x in lines[start:k] if clean_line(x)]
                    i = k
                    continue
        i += 1
    return entries


def parse_usage(lines: list[str]) -> list[dict[str, str]]:
    if not any(line.startswith("□") for line in lines):
        return []
    usage_text = "\n".join(lines[lines.index(next(l for l in lines if l.startswith("□"))):])
    chunks = [chunk.strip() for chunk in usage_text.split("□") if chunk.strip()]
    items = []
    for chunk in chunks[:5]:
        compact = re.sub(r"\s+", " ", chunk.replace("◆", "").replace("★", "")).strip()
        compact = compact.replace(" ：", "：").replace(":", "：")
        before, _, after = compact.partition("：")
        match = re.match(r"(.+?)\s+([ぁ-ゖァ-ヺー ょゅゃっゎゐゑヮヶ]+)\s+([A-Za-z][A-Za-z0-9 ’'(),./-]*(?: [A-Za-z0-9’'(),./-]+)*)$", before)
        if match:
            word, reading, meaning = match.groups()
        else:
            bits = before.split()
            word = bits[0] if bits else before
            reading = bits[1] if len(bits) > 1 else ""
            meaning = " ".join(bits[2:]) if len(bits) > 2 else ""
        items.append({
            "word": word.strip(),
            "reading": reading.strip(),
            "romaji": kana_to_romaji(reading.strip()),
            "meaning": meaning.strip(),
            "sentence": after.strip(),
        })
    return items


def parse_entries(reader: PdfReader) -> list[dict[str, object]]:
    kanji_by_number = parse_kanji_list(reader)
    blocks = split_entries(reader, kanji_by_number)
    data = []
    for number, kanji in kanji_by_number.items():
        block = blocks.get(number, [])
        readings = []
        if block:
            try:
                symbol_index = block.index(kanji)
            except ValueError:
                symbol_index = 1
            for line in block[symbol_index + 1:]:
                if line.startswith("□"):
                    break
                if not re.fullmatch(r"[１２３４５0-9 ]+", line):
                    readings.append(line)
        readings = [reading.replace("★", "").strip() for reading in readings]
        if len(readings) == 1 and is_on_reading(readings[0]):
            kun, on = "", readings[0]
        else:
            kun = readings[0] if readings else ""
            on = readings[1] if len(readings) > 1 else ""
        usage = parse_usage(block)
        meaning = usage[0]["meaning"] if usage else ""
        data.append({
            "number": number,
            "level": "N5" if number <= 120 else "N4",
            "kanji": kanji,
            "meaning": meaning,
            "kun": kun,
            "kunRomaji": kana_to_romaji(kun),
            "on": on,
            "onRomaji": kana_to_romaji(on),
            "usage": usage,
        })
    return data


def write_site(data: list[dict[str, object]]) -> None:
    (OUT_DIR / "kanji-data.js").write_text(
        "window.KANJI_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    # Keep hand-edited site files intact when regenerating the PDF data.
    # The constants below are preserved only as starter templates for a fresh folder.
    for filename, content in {
        "index.html": INDEX_HTML,
        "styles.css": STYLES_CSS,
        "app.js": APP_JS,
    }.items():
        path = OUT_DIR / filename
        if not path.exists():
            path.write_text(content, encoding="utf-8")


INDEX_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>N5 and N4 Kanji Study</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <header class="topbar">
    <div>
      <p class="eyebrow">JLPT N5 + N4</p>
      <h1>Kanji Study Desk</h1>
    </div>
    <div class="stats">
      <span id="shownCount">0</span>
      <small>cards shown</small>
    </div>
  </header>

  <main class="layout">
    <aside class="controls">
      <label class="search">
        <span>Search</span>
        <input id="searchInput" type="search" placeholder="kanji, meaning, reading, romaji">
      </label>

      <div class="segmented" aria-label="Level filter">
        <button class="active" data-level="all">All</button>
        <button data-level="N5">N5</button>
        <button data-level="N4">N4</button>
      </div>

      <label class="toggle">
        <input id="romajiOnly" type="checkbox">
        <span>Show romaji first</span>
      </label>

      <section class="focusPanel">
        <p class="panelLabel">Selected Kanji</p>
        <div id="focusKanji" class="focusKanji">人</div>
        <h2 id="focusMeaning">person</h2>
        <dl>
          <div><dt>Kun reading</dt><dd id="focusKun"></dd></div>
          <div><dt>On reading</dt><dd id="focusOn"></dd></div>
        </dl>
      </section>
    </aside>

    <section>
      <div class="toolbar">
        <p id="resultLabel">All kanji</p>
        <select id="sortSelect" aria-label="Sort kanji">
          <option value="number">PDF order</option>
          <option value="meaning">Meaning</option>
          <option value="level">Level</option>
        </select>
      </div>
      <div id="kanjiGrid" class="kanjiGrid"></div>
    </section>
  </main>

  <script src="kanji-data.js"></script>
  <script src="app.js"></script>
</body>
</html>
"""


STYLES_CSS = """:root {
  color-scheme: light;
  --ink: #202124;
  --muted: #657075;
  --line: #d9dedf;
  --paper: #fbfaf7;
  --panel: #ffffff;
  --mint: #dff3ed;
  --coral: #f7d8c8;
  --indigo: #30446c;
  --gold: #f3c95f;
  --shadow: 0 16px 40px rgba(32, 33, 36, 0.1);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
}

.topbar {
  min-height: 168px;
  padding: 32px clamp(18px, 5vw, 64px) 24px;
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 24px;
  background:
    linear-gradient(115deg, rgba(223, 243, 237, 0.96), rgba(247, 216, 200, 0.86)),
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='320' height='160' viewBox='0 0 320 160'%3E%3Ctext x='20' y='112' font-size='96' font-family='serif' fill='%2330446c' fill-opacity='.12'%3E漢字%3C/text%3E%3Ctext x='190' y='70' font-size='42' font-family='serif' fill='%23202124' fill-opacity='.1'%3E日本語%3C/text%3E%3C/svg%3E");
  border-bottom: 1px solid var(--line);
}

.eyebrow {
  margin: 0 0 8px;
  color: var(--indigo);
  font-weight: 800;
  letter-spacing: 0;
  text-transform: uppercase;
}

h1 {
  margin: 0;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(2.4rem, 7vw, 5.8rem);
  line-height: 0.94;
  letter-spacing: 0;
}

.stats {
  min-width: 118px;
  padding: 16px;
  border: 1px solid rgba(48, 68, 108, 0.25);
  background: rgba(255, 255, 255, 0.58);
  text-align: center;
}

.stats span {
  display: block;
  font-size: 2rem;
  font-weight: 850;
}

.stats small {
  color: var(--muted);
}

.layout {
  width: min(1440px, 100%);
  margin: 0 auto;
  padding: 24px clamp(14px, 4vw, 48px) 56px;
  display: grid;
  grid-template-columns: minmax(240px, 320px) 1fr;
  gap: 24px;
}

.controls {
  position: sticky;
  top: 16px;
  align-self: start;
  display: grid;
  gap: 16px;
}

.search,
.focusPanel {
  background: var(--panel);
  border: 1px solid var(--line);
  box-shadow: var(--shadow);
}

.search {
  display: grid;
  gap: 8px;
  padding: 16px;
}

.search span,
.panelLabel,
dt,
.toolbar {
  color: var(--muted);
  font-size: 0.78rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0;
}

input,
select {
  width: 100%;
  min-height: 44px;
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 0 12px;
  color: var(--ink);
  background: #fff;
  font: inherit;
}

.segmented {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border: 1px solid var(--line);
  background: #fff;
}

.segmented button {
  min-height: 42px;
  border: 0;
  border-right: 1px solid var(--line);
  background: transparent;
  font-weight: 800;
  cursor: pointer;
}

.segmented button:last-child { border-right: 0; }
.segmented button.active { background: var(--indigo); color: #fff; }

.toggle {
  display: flex;
  gap: 10px;
  align-items: center;
  color: var(--muted);
  font-weight: 700;
}

.toggle input { width: 18px; min-height: 18px; }

.focusPanel {
  padding: 18px;
}

.focusKanji {
  margin-top: 8px;
  font-family: "Yu Mincho", "Hiragino Mincho ProN", "MS Mincho", serif;
  font-size: 8rem;
  line-height: 1;
}

.focusPanel h2 {
  margin: 4px 0 18px;
  font-size: 1.3rem;
}

dl { margin: 0; display: grid; gap: 12px; }
dt { margin-bottom: 3px; }
dd { margin: 0; font-weight: 760; }

.toolbar {
  min-height: 48px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.toolbar p { margin: 0; }
.toolbar select { max-width: 180px; }

.kanjiGrid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 14px;
}

.card {
  min-height: 324px;
  padding: 16px;
  border: 1px solid var(--line);
  border-left: 6px solid var(--mint);
  background: var(--panel);
  display: grid;
  grid-template-rows: auto auto 1fr;
  gap: 12px;
  cursor: pointer;
  transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease;
}

.card:hover,
.card:focus-visible {
  transform: translateY(-2px);
  box-shadow: var(--shadow);
  outline: none;
}

.card[data-level="N4"] { border-left-color: var(--coral); }

.cardHead {
  display: flex;
  justify-content: space-between;
  align-items: start;
  gap: 12px;
}

.glyph {
  font-family: "Yu Mincho", "Hiragino Mincho ProN", "MS Mincho", serif;
  font-size: 4.5rem;
  line-height: 0.95;
}

.badge {
  padding: 6px 8px;
  border-radius: 999px;
  background: var(--gold);
  font-size: 0.76rem;
  font-weight: 850;
}

.meaning {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 850;
}

.readings {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.readingBox {
  min-width: 0;
  padding: 10px;
  background: #f4f6f4;
  border: 1px solid #e2e7e3;
}

.readingBox span {
  display: block;
  color: var(--muted);
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
}

.readingBox strong,
.readingBox small {
  display: block;
  overflow-wrap: anywhere;
}

.readingBox small { color: var(--muted); margin-top: 2px; }

.usageList {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 8px;
}

.usageList li {
  padding-top: 8px;
  border-top: 1px solid #edf0ee;
}

.usageWord {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-weight: 820;
}

.usageWord small {
  color: var(--muted);
  font-weight: 700;
  text-align: right;
}

.sentence {
  margin: 4px 0 0;
  color: #3e4548;
  font-size: 0.92rem;
  line-height: 1.45;
}

.empty {
  padding: 48px;
  border: 1px dashed var(--line);
  background: #fff;
  text-align: center;
  color: var(--muted);
}

@media (max-width: 860px) {
  .topbar { align-items: start; flex-direction: column; }
  .layout { grid-template-columns: 1fr; }
  .controls { position: static; }
}

@media (max-width: 520px) {
  .kanjiGrid { grid-template-columns: 1fr; }
  .readings { grid-template-columns: 1fr; }
  .focusKanji { font-size: 6rem; }
}
"""


APP_JS = """const data = window.KANJI_DATA || [];

const grid = document.querySelector("#kanjiGrid");
const searchInput = document.querySelector("#searchInput");
const shownCount = document.querySelector("#shownCount");
const resultLabel = document.querySelector("#resultLabel");
const sortSelect = document.querySelector("#sortSelect");
const romajiOnly = document.querySelector("#romajiOnly");
const levelButtons = [...document.querySelectorAll("[data-level]")];

const focus = {
  kanji: document.querySelector("#focusKanji"),
  meaning: document.querySelector("#focusMeaning"),
  kun: document.querySelector("#focusKun"),
  on: document.querySelector("#focusOn"),
};

let level = "all";

function searchBlob(item) {
  return [
    item.kanji, item.meaning, item.kun, item.kunRomaji, item.on, item.onRomaji,
    ...item.usage.flatMap((u) => [u.word, u.reading, u.romaji, u.meaning, u.sentence])
  ].join(" ").toLowerCase();
}

function readingText(kana, romaji) {
  if (romajiOnly.checked) {
    return `<strong>${romaji || "none listed"}</strong><small>${kana || ""}</small>`;
  }
  return `<strong>${kana || "none listed"}</strong><small>${romaji || ""}</small>`;
}

function setFocus(item) {
  focus.kanji.textContent = item.kanji;
  focus.meaning.textContent = item.meaning || "Meaning from vocabulary examples";
  focus.kun.textContent = `${item.kun || "none listed"}${item.kunRomaji ? `  ·  ${item.kunRomaji}` : ""}`;
  focus.on.textContent = `${item.on || "none listed"}${item.onRomaji ? `  ·  ${item.onRomaji}` : ""}`;
}

function cardTemplate(item) {
  const usage = item.usage.slice(0, 3).map((u) => `
    <li>
      <div class="usageWord">
        <span>${u.word || item.kanji}</span>
        <small>${u.romaji || u.reading}</small>
      </div>
      <p class="sentence">${u.meaning ? `${u.meaning}: ` : ""}${u.sentence || ""}</p>
    </li>
  `).join("");

  return `
    <article class="card" tabindex="0" data-number="${item.number}" data-level="${item.level}">
      <div class="cardHead">
        <div class="glyph">${item.kanji}</div>
        <span class="badge">${item.level} #${item.number}</span>
      </div>
      <p class="meaning">${item.meaning || "Study from examples"}</p>
      <div>
        <div class="readings">
          <div class="readingBox"><span>Kun</span>${readingText(item.kun, item.kunRomaji)}</div>
          <div class="readingBox"><span>On</span>${readingText(item.on, item.onRomaji)}</div>
        </div>
        <ul class="usageList">${usage}</ul>
      </div>
    </article>
  `;
}

function getFiltered() {
  const query = searchInput.value.trim().toLowerCase();
  let result = data.filter((item) => (level === "all" || item.level === level));
  if (query) result = result.filter((item) => searchBlob(item).includes(query));

  const sort = sortSelect.value;
  result = [...result].sort((a, b) => {
    if (sort === "meaning") return (a.meaning || "").localeCompare(b.meaning || "");
    if (sort === "level") return a.level.localeCompare(b.level) || a.number - b.number;
    return a.number - b.number;
  });
  return result;
}

function render() {
  const result = getFiltered();
  shownCount.textContent = result.length;
  resultLabel.textContent = level === "all" ? "All kanji" : `${level} kanji`;
  grid.innerHTML = result.length ? result.map(cardTemplate).join("") : `<div class="empty">No kanji match that search.</div>`;
  grid.querySelectorAll(".card").forEach((card) => {
    card.addEventListener("click", () => setFocus(data.find((item) => item.number === Number(card.dataset.number))));
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        setFocus(data.find((item) => item.number === Number(card.dataset.number)));
      }
    });
  });
  if (result[0]) setFocus(result[0]);
}

levelButtons.forEach((button) => {
  button.addEventListener("click", () => {
    level = button.dataset.level;
    levelButtons.forEach((b) => b.classList.toggle("active", b === button));
    render();
  });
});

[searchInput, sortSelect, romajiOnly].forEach((el) => el.addEventListener("input", render));

render();
"""


def main() -> None:
    reader = PdfReader(str(PDF_PATH))
    data = parse_entries(reader)
    write_site(data)
    print(f"Wrote {len(data)} kanji cards to {OUT_DIR}")


if __name__ == "__main__":
    main()
