const data = window.KANJI_DATA || [];

const HIRA_ROMAJI = {
  あ: "a", い: "i", う: "u", え: "e", お: "o",
  か: "ka", き: "ki", く: "ku", け: "ke", こ: "ko",
  さ: "sa", し: "shi", す: "su", せ: "se", そ: "so",
  た: "ta", ち: "chi", つ: "tsu", て: "te", と: "to",
  な: "na", に: "ni", ぬ: "nu", ね: "ne", の: "no",
  は: "ha", ひ: "hi", ふ: "fu", へ: "he", ほ: "ho",
  ま: "ma", み: "mi", む: "mu", め: "me", も: "mo",
  や: "ya", ゆ: "yu", よ: "yo",
  ら: "ra", り: "ri", る: "ru", れ: "re", ろ: "ro",
  わ: "wa", を: "o", ん: "n",
  が: "ga", ぎ: "gi", ぐ: "gu", げ: "ge", ご: "go",
  ざ: "za", じ: "ji", ず: "zu", ぜ: "ze", ぞ: "zo",
  だ: "da", ぢ: "ji", づ: "zu", で: "de", ど: "do",
  ば: "ba", び: "bi", ぶ: "bu", べ: "be", ぼ: "bo",
  ぱ: "pa", ぴ: "pi", ぷ: "pu", ぺ: "pe", ぽ: "po",
  ぁ: "a", ぃ: "i", ぅ: "u", ぇ: "e", ぉ: "o",
};

const YOON_ROMAJI = {
  きゃ: "kya", きゅ: "kyu", きょ: "kyo",
  しゃ: "sha", しゅ: "shu", しょ: "sho",
  ちゃ: "cha", ちゅ: "chu", ちょ: "cho",
  にゃ: "nya", にゅ: "nyu", にょ: "nyo",
  ひゃ: "hya", ひゅ: "hyu", ひょ: "hyo",
  みゃ: "mya", みゅ: "myu", みょ: "myo",
  りゃ: "rya", りゅ: "ryu", りょ: "ryo",
  ぎゃ: "gya", ぎゅ: "gyu", ぎょ: "gyo",
  じゃ: "ja", じゅ: "ju", じょ: "jo",
  びゃ: "bya", びゅ: "byu", びょ: "byo",
  ぴゃ: "pya", ぴゅ: "pyu", ぴょ: "pyo",
};

function kanaToRomaji(text = "") {
  const hira = text.replace(/[ァ-ン]/g, (char) => String.fromCharCode(char.charCodeAt(0) - 0x60));
  let out = "";
  let geminate = false;
  for (let index = 0; index < hira.length; index += 1) {
    const char = hira[index];
    if (char === "っ") {
      geminate = true;
      continue;
    }
    const pair = hira.slice(index, index + 2);
    let romaji = YOON_ROMAJI[pair];
    if (romaji) {
      index += 1;
    } else {
      romaji = HIRA_ROMAJI[char];
    }
    if (!romaji) {
      out += /[一-龯々]/.test(char) ? char : char === "。" ? "." : char === "、" ? ", " : char;
      continue;
    }
    if (geminate) {
      romaji = romaji[0] + romaji;
      geminate = false;
    }
    out += romaji;
  }
  return out.replace(/\s+/g, " ").trim();
}

const CHAPTERS = [
  {
    level: "N5",
    title: "N5: Numbers, Time, and First Verbs",
    description: "Core counting, dates, money, direction, and everyday action kanji.",
    range: [1, 30],
  },
  {
    level: "N5",
    title: "N5: Place, Family, and School",
    description: "Position, family, learning, time words, transport, and weather basics.",
    range: [31, 60],
  },
  {
    level: "N5",
    title: "N5: Nature, Language, and Movement",
    description: "Nature, vehicles, communication, eating, reading, countries, and direction words.",
    range: [61, 90],
  },
  {
    level: "N5",
    title: "N5: Body, Home, and Community",
    description: "Body kanji, home life, shops, society, quantity, new/old, and simple descriptions.",
    range: [91, 120],
  },
  {
    level: "N4",
    title: "N4: Week, Making, and Thought",
    description: "Weekdays, making, using, waiting, strength, sound, art, money, and thinking kanji.",
    range: [121, 145],
  },
  {
    level: "N4",
    title: "N4: Work, Travel, and Family",
    description: "Speed, family, world, work, factories, places, travel, movement, study, and siblings.",
    range: [146, 170],
  },
  {
    level: "N4",
    title: "N4: Places, Seasons, and Objects",
    description: "Generations, use, self, places, maps, halls, English/Japan words, taste, seasons, and objects.",
    range: [171, 195],
  },
  {
    level: "N4",
    title: "N4: Health, Photos, and Learning",
    description: "Medicine, people, illness, urgency, seasons, photos, transport, questions, answers, and learning.",
    range: [196, 220],
  },
  {
    level: "N4",
    title: "N4: Action, Tests, Clothes, and Food",
    description: "Teaching, waking, dying, returning, opening, gathering, singing, wearing, borrowing, animals, clothes, and food.",
    range: [221, 245],
  },
  {
    level: "N4",
    title: "N4: Exams, Public Places, and Decisions",
    description: "Research, exams, inside/body, public places, convenience, head, rooms, seats, and weather feelings.",
    range: [246, 270],
  },
  {
    level: "N4",
    title: "N4: Change, Practice, and Cities",
    description: "Transmission, deciding, returning, swimming, forgetting, opening/closing, pushing, receiving, changing, riding, and city words.",
    range: [271, 295],
  },
  {
    level: "N4",
    title: "N4: Nature, Medicine, and Direction",
    description: "Continuing practice, sleeping, falling, face and voice, regions, villages, production, forests, water places, gates, medicine, washing, progress, darkness, light, and lines.",
    range: [296, 320],
  },
];

const grid = document.querySelector("#kanjiGrid");
const searchInput = document.querySelector("#searchInput");
const shownCount = document.querySelector("#shownCount");
const resultLabel = document.querySelector("#resultLabel");
const sortSelect = document.querySelector("#sortSelect");
const chapterSelect = document.querySelector("#chapterSelect");
const chapterKicker = document.querySelector("#chapterKicker");
const chapterTitle = document.querySelector("#chapterTitle");
const chapterDescription = document.querySelector("#chapterDescription");
const chapterCount = document.querySelector("#chapterCount");
const chapterPanel = document.querySelector(".chapterPanel");
const quizPanel = document.querySelector("#quizPanel");
const studyPanel = document.querySelector("#studyPanel");
const previousKanji = document.querySelector("#previousKanji");
const nextKanji = document.querySelector("#nextKanji");
const studyProgress = document.querySelector("#studyProgress");
const kanjiNotes = document.querySelector("#kanjiNotes");
const notesStatus = document.querySelector("#notesStatus");
const quizPrompt = document.querySelector("#quizPrompt");
const quizChoices = document.querySelector("#quizChoices");
const quizScore = document.querySelector("#quizScore");
const quizFeedback = document.querySelector("#quizFeedback");
const nextQuestion = document.querySelector("#nextQuestion");
const restartQuiz = document.querySelector("#restartQuiz");
const nextLesson = document.querySelector("#nextLesson");
const testSizeSelect = document.querySelector("#testSizeSelect");
const levelButtons = [...document.querySelectorAll("[data-level]")];
const modeButtons = [...document.querySelectorAll("[data-mode]")];
const specialTestButtons = [...document.querySelectorAll("[data-special-test]")];
const themeButtons = [...document.querySelectorAll("[data-theme]")];

let level = "all";
let mode = "learn";
let selectedChapter = 0;
let currentCardIndex = 0;
let currentQuestion = null;
let activeTest = null;
let quizAnswered = false;
let quizTotal = 0;
let quizCorrect = 0;
let quizQueue = [];
let retryQueue = [];
let masteredNumbers = new Set();
let masteredTargetCount = 0;

function chapterItems(index = selectedChapter) {
  const chapter = CHAPTERS[index];
  const [start, end] = chapter.range;
  return data.filter((item) => item.number >= start && item.number <= end);
}

function activeQuizItems() {
  if (!activeTest) return chapterItems();
  const pool = activeTest === "N5"
    ? data.filter((item) => item.level === "N5")
    : activeTest === "N4"
      ? data.filter((item) => item.level === "N4")
      : data;
  if (activeTest === "allFull") return pool;
  return shuffle(pool).slice(0, Math.min(Number(testSizeSelect.value), pool.length));
}

function activeTestTitle() {
  const sampleSize = testSizeSelect.value;
  if (activeTest === "N5") return `N5 Random ${sampleSize} Kanji Test`;
  if (activeTest === "N4") return `N4 Random ${sampleSize} Kanji Test`;
  if (activeTest === "all") return `All Kanji Random ${sampleSize} Test`;
  if (activeTest === "allFull") return "Every Kanji Test";
  return `Chapter ${selectedChapter + 1} Test`;
}

function searchBlob(item) {
  return [
    item.kanji, item.meaning, item.kun, item.kunRomaji, item.on, item.onRomaji,
    ...item.usage.flatMap((u) => [u.word, u.reading, u.romaji, u.meaning, u.sentence])
  ].join(" ").toLowerCase();
}

function readingText(kana, romaji) {
  return `<strong>${romaji || "none listed"}</strong><small>${kana || ""}</small>`;
}

function noteKey(item) {
  return `kanji-note-${item.number}`;
}

function loadNote(item) {
  kanjiNotes.value = localStorage.getItem(noteKey(item)) || "";
  notesStatus.textContent = "Saved automatically";
}

function saveCurrentNote() {
  const current = getFiltered()[currentCardIndex];
  if (!current) return;
  localStorage.setItem(noteKey(current), kanjiNotes.value);
  notesStatus.textContent = "Saved";
}

function cardTemplate(item) {
  const usage = item.usage.slice(0, 2).map((u) => `
    <li>
      <div class="usageWord">
        <span>${u.word || item.kanji}</span>
        <small>${u.romaji || u.reading}</small>
      </div>
      <p class="sentence">${u.meaning ? `${u.meaning}: ` : ""}${u.sentence || ""}</p>
      <p class="sentenceRomaji">${u.sentenceRomaji || kanaToRomaji(u.sentence || "")}</p>
    </li>
  `).join("");
  const usageBlock = usage ? `<ul class="usageList">${usage}</ul>` : "";

  return `
    <article class="card" tabindex="0" data-number="${item.number}" data-level="${item.level}">
      <div class="cardHead">
        <div class="glyph">${item.kanji}</div>
        <span class="badge">${item.level} #${item.number}</span>
      </div>
      <div class="cardSummary">
        <p class="romajiLead">${mainReading(item)}</p>
        <p class="meaning">${item.meaning || item.usage[0]?.meaning || "Meaning not listed"}</p>
      </div>
      <div>
        <div class="readings">
          <div class="readingBox"><span>Kun</span>${readingText(item.kun, item.kunRomaji)}</div>
          <div class="readingBox"><span>On</span>${readingText(item.on, item.onRomaji)}</div>
        </div>
        ${usageBlock}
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

function renderChapter() {
  const chapter = CHAPTERS[selectedChapter];
  const items = chapterItems();
  chapterKicker.textContent = `${chapter.level} Chapter ${selectedChapter + 1}`;
  chapterTitle.textContent = chapter.title;
  chapterDescription.textContent = chapter.description;
  chapterCount.textContent = items.length;
}

function renderCards() {
  const result = getFiltered();
  shownCount.textContent = result.length;
  resultLabel.textContent = level === "all" ? `All ${data.length} kanji` : `${level} kanji`;
  grid.innerHTML = result.length ? result.map(cardTemplate).join("") : `<div class="empty">No kanji match that search.</div>`;
}

function renderMode() {
  document.body.classList.toggle("testMode", mode === "test");
  quizPanel.hidden = mode !== "test";
  studyPanel.hidden = mode === "test";
  chapterPanel.hidden = mode === "test";
  document.querySelector(".toolbar").hidden = mode === "test";
  if (mode === "test") {
    grid.innerHTML = "";
    if (!currentQuestion) startQuiz();
  }
}

function shuffle(items) {
  return [...items].sort(() => Math.random() - 0.5);
}

function questionAnswer(item, type) {
  if (type === "meaning") return item.meaning || item.usage[0]?.meaning || "Meaning not listed";
  if (type === "kun") return item.kunRomaji || item.kun || "none listed";
  return item.onRomaji || item.on || "none listed";
}

function mainReading(item) {
  return item.kunRomaji || item.onRomaji || item.usage[0]?.romaji || "none listed";
}

function makeQuestion() {
  if (!quizQueue.length && retryQueue.length) {
    quizQueue = retryQueue.splice(0);
  }
  const item = quizQueue.shift();
  const answer = mainReading(item);
  const label = "main reading in romaji";
  const wrong = shuffle(data.filter((candidate) => candidate.number !== item.number))
    .map((candidate) => mainReading(candidate))
    .filter((value) => value && value !== "none listed" && value !== answer);
  const choices = shuffle([answer, ...[...new Set(wrong)].slice(0, 3)]);
  return { item, label, answer, choices };
}

function renderQuestion() {
  if (!quizQueue.length && !retryQueue.length) {
    currentQuestion = null;
    quizAnswered = true;
    quizPanel.querySelector(".panelLabel").textContent = activeTestTitle();
    quizPrompt.innerHTML = activeTest
      ? "You did everything right. You completed this special test."
      : "You did everything right. You are ready to go for the next lesson.";
    quizChoices.innerHTML = "";
    quizFeedback.textContent = "";
    nextQuestion.hidden = true;
    nextLesson.hidden = Boolean(activeTest) || selectedChapter >= CHAPTERS.length - 1;
    renderScore();
    return;
  }
  currentQuestion = makeQuestion();
  quizAnswered = false;
  quizFeedback.textContent = "";
  nextQuestion.hidden = false;
  nextLesson.hidden = true;
  nextQuestion.disabled = true;
  quizPanel.querySelector(".panelLabel").textContent = activeTestTitle();
  quizPrompt.innerHTML = `What is the ${currentQuestion.label} of <span>${currentQuestion.item.kanji}</span>?`;
  quizChoices.innerHTML = currentQuestion.choices.map((choice, index) => `
    <button type="button" data-choice-index="${index}">${choice}</button>
  `).join("");
  quizChoices.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => chooseAnswer(button));
  });
  renderScore();
}

function chooseAnswer(button) {
  if (quizAnswered) return;
  quizAnswered = true;
  quizTotal += 1;
  const selectedChoice = currentQuestion.choices[Number(button.dataset.choiceIndex)];
  const isCorrect = selectedChoice === currentQuestion.answer;
  if (isCorrect) quizCorrect += 1;
  if (isCorrect) {
    masteredNumbers.add(currentQuestion.item.number);
  } else {
    const retryPosition = Math.min(3, quizQueue.length);
    quizQueue.splice(retryPosition, 0, currentQuestion.item);
  }
  quizChoices.querySelectorAll("button").forEach((choice) => {
    choice.disabled = true;
    const choiceValue = currentQuestion.choices[Number(choice.dataset.choiceIndex)];
    choice.classList.toggle("correct", choiceValue === currentQuestion.answer);
    choice.classList.toggle("wrong", choice === button && !isCorrect);
  });
  quizFeedback.textContent = isCorrect
    ? `Correct. ${currentQuestion.item.kanji} = ${currentQuestion.answer}.`
    : `Answer: ${currentQuestion.answer}. This kanji will come again after a few more questions.`;
  nextQuestion.disabled = false;
  renderScore();
}

function renderScore() {
  const chapterTotal = masteredTargetCount;
  quizScore.textContent = `${masteredNumbers.size} / ${chapterTotal}`;
  quizScore.nextElementSibling.textContent = "right so far / total kanji";
}

function startQuiz() {
  quizTotal = 0;
  quizCorrect = 0;
  masteredNumbers = new Set();
  retryQueue = [];
  quizQueue = shuffle(activeQuizItems().filter((item) => mainReading(item) !== "none listed"));
  masteredTargetCount = quizQueue.length;
  renderQuestion();
}

function render() {
  renderChapter();
  renderCards();
  renderMode();
}

chapterSelect.innerHTML = `
  <optgroup label="N5 Chapters">
    ${CHAPTERS.map((chapter, index) => ({ chapter, index }))
      .filter(({ chapter }) => chapter.level === "N5")
      .map(({ chapter, index }) => {
        const [start, end] = chapter.range;
        return `<option value="${index}">Chapter ${index + 1}: ${chapter.title} (${start}-${end})</option>`;
      }).join("")}
  </optgroup>
  <optgroup label="N4 Chapters">
    ${CHAPTERS.map((chapter, index) => ({ chapter, index }))
      .filter(({ chapter }) => chapter.level === "N4")
      .map(({ chapter, index }) => {
        const [start, end] = chapter.range;
        return `<option value="${index}">Chapter ${index + 1}: ${chapter.title} (${start}-${end})</option>`;
      }).join("")}
  </optgroup>
`;

function selectChapter() {
  selectedChapter = Number(chapterSelect.value);
  currentCardIndex = 0;
  currentQuestion = null;
  activeTest = null;
  render();
}

chapterSelect.addEventListener("input", selectChapter);
chapterSelect.addEventListener("change", selectChapter);

levelButtons.forEach((button) => {
  button.addEventListener("click", () => {
    level = button.dataset.level;
    currentCardIndex = 0;
    levelButtons.forEach((b) => b.classList.toggle("active", b === button));
    render();
  });
});

modeButtons.forEach((button) => {
  button.addEventListener("click", () => {
    mode = button.dataset.mode;
    activeTest = null;
    currentQuestion = null;
    modeButtons.forEach((b) => b.classList.toggle("active", b === button));
    render();
  });
});

specialTestButtons.forEach((button) => {
  button.addEventListener("click", () => {
    activeTest = button.dataset.specialTest;
    mode = "test";
    currentQuestion = null;
    modeButtons.forEach((b) => b.classList.toggle("active", b.dataset.mode === "test"));
    render();
  });
});

[searchInput, sortSelect].forEach((el) => el.addEventListener("input", () => {
  currentCardIndex = 0;
  render();
}));
previousKanji.addEventListener("click", () => {
  currentCardIndex -= 1;
  renderCards();
});
nextKanji.addEventListener("click", () => {
  currentCardIndex += 1;
  renderCards();
});
kanjiNotes.addEventListener("input", saveCurrentNote);
nextQuestion.addEventListener("click", renderQuestion);
restartQuiz.addEventListener("click", startQuiz);
nextLesson.addEventListener("click", () => {
  if (selectedChapter >= CHAPTERS.length - 1) return;
  selectedChapter += 1;
  chapterSelect.value = String(selectedChapter);
  activeTest = null;
  currentQuestion = null;
  startQuiz();
});

function setTheme(theme) {
  document.body.dataset.theme = theme;
  localStorage.setItem("kanji-theme", theme);
  themeButtons.forEach((button) => {
    button.classList.toggle("active", button.dataset.theme === theme);
  });
}

themeButtons.forEach((button) => {
  button.addEventListener("click", () => setTheme(button.dataset.theme));
});

setTheme(localStorage.getItem("kanji-theme") || "light");

render();
