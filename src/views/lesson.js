import { lessons, chapter, lessonById, byKey, pad, repo } from "../data.js";
import { state, toggle, due, answer } from "../study.js";
import {
  i,
  $,
  $$,
  esc,
  link,
  ext,
  button,
  iconbtn,
  crumb,
  progress,
  eyebrow,
  count,
  actions,
  lessonLink,
  notify,
  persist,
  copy,
  date,
  download,
  learningCard,
} from "../ui.js";

const displayTime = (t) =>
  Number.isFinite(t)
    ? Math.floor(t / 60) + ":" + pad(Math.floor(t % 60))
    : "0:00";
function audioPlayer(l) {
  return (
    '<section class="listen" aria-label="Listen to the explanation"><audio id="voice" preload="metadata" src="./audio/' +
    l.slug +
    '.mp3"></audio>' +
    '<button class="play-btn" type="button" aria-label="Play audio" id="speech-toggle">' +
    i("Play", 18) +
    "</button>" +
    '<div class="track"><div><strong>' +
    i("Headphones", 16) +
    ' Listen to the explanation</strong><span id="audio-time">0:00</span></div><input id="seek" type="range" min="0" max="1000" value="0" aria-label="Audio position"></div>' +
    '<label class="speed"><span class="sr">Playback speed</span><select id="speed">' +
    [0.75, 1, 1.25, 1.5, 2]
      .map(
        (v) =>
          '<option value="' +
          v +
          '" ' +
          (v === 1 ? "selected" : "") +
          ">" +
          v +
          "×</option>",
      )
      .join("") +
    "</select></label>" +
    '<a href="./audio/' +
    l.slug +
    '.mp3" download aria-label="Download audio" title="Download audio">' +
    i("Download", 18) +
    "</a></section>"
  );
}
function setupVoice() {
  const audio = $("#voice"),
    play = $("#speech-toggle"),
    seek = $("#seek"),
    time = $("#audio-time");
  const events = ["timeupdate", "loadedmetadata", "play", "pause", "ended"];
  const paint = () => {
    play.innerHTML = i(audio.paused ? "Play" : "Pause", 18);
    play.setAttribute(
      "aria-label",
      audio.paused ? "Play audio" : "Pause audio",
    );
    time.textContent =
      displayTime(audio.currentTime) +
      (Number.isFinite(audio.duration)
        ? " / " + displayTime(audio.duration)
        : "");
    seek.value = Math.round((1000 * audio.currentTime) / (audio.duration || 1));
    seek.setAttribute("aria-valuetext", displayTime(audio.currentTime));
  };
  play.onclick = async () => {
    if (audio.paused) {
      $$("video,audio")
        .filter((el) => el !== audio)
        .forEach((el) => el.pause());
      try {
        await audio.play();
      } catch {
        if (audio.isConnected)
          notify("Could not play audio. The transcript follows below.");
      }
    } else audio.pause();
  };
  for (const ev of events) audio.addEventListener(ev, paint);
  seek.oninput = () => {
    if (Number.isFinite(audio.duration))
      audio.currentTime = (audio.duration * seek.value) / 1000;
  };
  $("#speed").onchange = (e) => {
    audio.playbackRate = Number(e.target.value);
  };
  paint();
  return () => {
    for (const ev of events) audio.removeEventListener(ev, paint);
    audio.pause();
    audio.removeAttribute("src");
    audio.load();
  };
}
function editor(l) {
  return (
    '<section id="code" class="lesson-section"><h2>' +
    i("SquareTerminal", 23) +
    " Try it in Python</h2><p>Predict the output, run the code, then change one thing.</p>" +
    '<div class="editor"><div class="editor-top"><span>' +
    i("CodeXml", 18) +
    " " +
    esc(l.slug) +
    ".py</span><span>" +
    iconbtn("copy-code", "Copy", "Copy Python code", "", 17) +
    iconbtn("download-code", "Download", "Download Python file", "", 17) +
    iconbtn("reset-code", "RotateCcw", "Restore example", "", 17) +
    "</span></div>" +
    '<textarea id="python" aria-label="Editable Python code" autocapitalize="off" autocomplete="off" autocorrect="off" spellcheck="false" wrap="off" rows="' +
    (l.code.trimEnd().split("\n").length + 1) +
    '">' +
    esc(l.code) +
    "</textarea>" +
    '<div class="editor-bar"><small>Python · Runs in this tab</small>' +
    button(
      "run-code",
      i("Play", 16) + " Run code",
      "btn primary small",
      'id="run-code" title="Ctrl or Command + Enter"',
    ) +
    "</div>" +
    '<pre class="output" id="output" role="status" tabindex="0" hidden></pre></div>' +
    '<p class="hint">' +
    i("Info", 16) +
    "<span>First run loads about 15 MB of Python files. Use the standard library here. Only run code you trust. Download your edits before leaving.</span></p>" +
    '<div class="try"><b>' +
    i("Lightbulb", 19) +
    " Your turn</b><p>" +
    esc(l.tryIt) +
    "</p></div></section>"
  );
}
function setupEditor(l) {
  const input = $("#python"),
    run = $("#run-code"),
    result = $("#output");
  let worker, timer;
  const stop = () => {
    worker?.terminate();
    worker = null;
    clearTimeout(timer);
    run.innerHTML = i("Play", 16) + " Run code";
    run.classList.remove("stopping");
  };
  const finish = (message, failed = false) => {
    stop();
    result.textContent = message;
    result.hidden = false;
    result.classList.toggle("failed", failed);
  };
  const execute = () => {
    if (worker) {
      finish("Run stopped.");
      return;
    }
    result.hidden = false;
    result.classList.remove("failed");
    result.textContent = "Preparing Python…";
    run.innerHTML = i("Square", 16) + " Stop";
    run.classList.add("stopping");
    try {
      const w = new Worker(new URL("./python-worker.js", document.baseURI), {
        type: "module",
        name: "Atlas Python",
      });
      worker = w;
      w.onmessage = ({ data }) => {
        if (worker !== w) return;
        if (data?.ready) {
          result.textContent = "Running…";
          clearTimeout(timer);
          timer = setTimeout(
            () =>
              finish(
                "Stopped after 12 seconds. Check your loop or download the script to run a larger job.",
                true,
              ),
            12000,
          );
        } else if (typeof data?.output === "string")
          finish(data.output.slice(0, 16000), !!data.error);
      };
      w.onerror = () => {
        if (worker === w)
          finish(
            "The Python runtime could not load. Check the connection or download the script for local use.",
            true,
          );
      };
      timer = setTimeout(
        () =>
          finish(
            "Python took too long to load. Retry or download the script.",
            true,
          ),
        90000,
      );
      w.postMessage(input.value);
    } catch {
      finish(
        "This browser could not start Python. Download the script to run it locally.",
        true,
      );
    }
  };
  run.onclick = execute;
  input.onkeydown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      execute();
    }
  };
  $('[data-act="copy-code"]').onclick = () =>
    copy(input.value, "Python code copied");
  $('[data-act="download-code"]').onclick = () =>
    download(input.value, l.slug + ".py", "text/x-python");
  $('[data-act="reset-code"]').onclick = () => {
    if (
      input.value !== l.code &&
      !confirm("Replace your edits with the original example?")
    )
      return;
    stop();
    input.value = l.code;
    result.hidden = true;
    input.focus();
  };
  return stop;
}
function quiz(l) {
  const order = [0, 1, 2];
  const index = (l.idx * 7 + l.slug.length) % 3;
  order.splice(0, 1);
  order.splice(index, 0, 0);
  return (
    '<div class="question panel"><div class="q-meta">' +
    eyebrow("Concept check") +
    '<span id="quiz-score">' +
    (state.solved.includes(l.slug + ":quiz") ? "Solved" : "") +
    "</span></div><h3>" +
    esc(l.question) +
    '</h3><div class="answers">' +
    order
      .map((n, j) =>
        button(
          "answer",
          "<span>" +
            String.fromCharCode(65 + j) +
            "</span>" +
            esc(l.choices[n]),
          "answer",
          'data-choice="' + n + '"',
        ),
      )
      .join("") +
    '</div><p role="status" id="quiz-feedback" hidden></p></div>'
  );
}
function setupQuiz(l) {
  const feedback = $("#quiz-feedback");
  $$("[data-choice]").forEach(
    (btn) =>
      (btn.onclick = () => {
        const passed = btn.dataset.choice === "0";
        if (passed) {
          $$("[data-choice]").forEach((b) => (b.disabled = true));
          $("#quiz-score").textContent = "Solved";
        }
        btn.classList.add(passed ? "pass" : "miss");
        btn.disabled = true;
        answer(state, l.slug, "quiz", passed);
        persist();
        feedback.hidden = false;
        feedback.className = passed ? "good" : "retry";
        feedback.textContent =
          (passed ? "Correct. " : "Try again. ") + l.reason;
      }),
  );
}
function setupDrill(l, reviewMode = false, initial) {
  const holder = $("#drill");
  let idx = initial ?? state.reviews[l.slug]?.variant ?? 0;
  function paint(focus) {
    const [prompt, result, reason] = l.drills[idx];
    let revealed = false,
      finished = false;
    holder.innerHTML =
      '<div class="q-meta">' +
      eyebrow("Numerical practice") +
      "<span>Problem " +
      (idx + 1) +
      " of 4</span></div><h3>" +
      esc(prompt) +
      "</h3>" +
      '<form id="number-form"><label><span class="sr">Your numeric answer</span><input id="number" type="text" inputmode="text" required maxlength="45" placeholder="Your answer" autocomplete="off"></label><button class="btn primary" type="submit">Check answer</button></form>' +
      '<p class="hint">Use decimals, with at least three places if needed. For 25%, enter 25.</p>' +
      '<p id="number-feedback" role="status" hidden></p><div class="q-links">' +
      button("reveal", "Show solution", "text-link") +
      button("variant", "New problem " + i("RefreshCw", 15), "more") +
      "</div>";
    const input = $("#number"),
      feedback = $("#number-feedback"),
      show = $('[data-act="reveal"]'),
      form = $("#number-form");
    if (focus) input.focus({ preventScroll: true });
    const respond = (text, cls) => {
      feedback.hidden = false;
      feedback.className = cls;
      feedback.textContent = text;
    };
    const record = (right) => {
      answer(state, l.slug, "number", right, idx);
      persist();
      if (reviewMode) updateReviewNav(l);
    };
    form.onsubmit = (e) => {
      e.preventDefault();
      if (finished) return;
      const raw = input.value.trim().replace("−", "-").replace(",", ".");
      const guess = Number(raw);
      if (!raw || !Number.isFinite(guess)) {
        respond("Enter a number, such as 0.75 or −2.", "retry");
        return;
      }
      const right = Math.abs(guess - result) <= 0.00051;
      record(right && !revealed);
      if (!right) {
        respond(
          "Try again. Check the units, sign and denominator or open the worked solution.",
          "retry",
        );
        input.focus();
        input.select();
        return;
      }
      finished = true;
      const r = state.reviews[l.slug];
      form.querySelector("button").disabled = true;
      input.readOnly = true;
      show.hidden = true;
      respond(
        (revealed
          ? "That matches the solution. Try a fresh problem to earn credit. "
          : "Correct. ") +
          reason +
          (r?.stage && !revealed ? " Review on " + date(r.due) + "." : ""),
        "good",
      );
    };
    show.onclick = () => {
      if (!finished) {
        revealed = true;
        record(false);
      }
      respond(
        reason +
          " Answer = " +
          Number(result.toFixed(6)) +
          ". Try another problem without the solution.",
        "solution",
      );
      show.hidden = true;
    };
    $('[data-act="variant"]').onclick = () => {
      idx = (idx + 1) % l.drills.length;
      paint(true);
    };
  }
  paint(false);
}
function updateReviewNav(l) {
  const rest = due(state).filter((s) => s !== l.slug);
  const next = rest[0] ?? lessons[(l.idx + 1) % lessons.length].slug;
  $("#review-next").innerHTML =
    link("learning", "Back to my learning", "btn outline") +
    link(
      "review?lesson=" + next,
      (rest.length ? "Next due problem" : "Practice next lesson") +
        i("ArrowRight"),
      "btn primary",
    );
  $("#review-count").textContent = due(state).length + " due";
}
export function review(params) {
  const l =
    lessonById.get(params.get("lesson")) ||
    lessonById.get(due(state)[0]) ||
    lessonById.get(state.recent[0]) ||
    lessons[0];
  $("#main").innerHTML =
    '<div class="frame narrow">' +
    crumb(["learning", "My learning"], [null, "Practice"]) +
    '<div class="section-head"><h1>Review practice</h1><span id="review-count" class="label"></span></div>' +
    '<p class="subtitle">A correct answer schedules another review. Missed or revealed problems stay due. A correct early answer keeps the scheduled date.</p>' +
    '<section class="review-head">' +
    eyebrow(chapter(l.chapter).title) +
    "<h2>" +
    link("lesson/" + l.slug, esc(l.title) + i("ArrowUpRight", 18)) +
    "</h2></section>" +
    '<div id="drill" class="question panel"></div><div id="review-next" class="next-row"></div></div>';
  setupDrill(l, true);
  updateReviewNav(l);
}
function chapterNav(l) {
  const c = chapter(l.chapter);
  return (
    '<nav id="chapter-nav" class="panel" aria-label="Chapter lessons"><div class="section-head">' +
    link("chapter/" + c.id, eyebrow("Chapter " + pad(c.id))) +
    '<span class="muted">' +
    count(c) +
    " / 6</span></div><h2>" +
    link("chapter/" + c.id, esc(c.title)) +
    "</h2>" +
    progress(count(c), 6, c.title) +
    c.lessons.map((a) => lessonLink(a, l.slug === a.slug)).join("") +
    link("lab/" + c.id, i("FlaskConical", 17) + " Open chapter lab", "more") +
    "</nav>"
  );
}
export function lesson(l) {
  const c = chapter(l.chapter),
    next = lessons[l.idx + 1];
  state.recent = [l.slug, ...state.recent.filter((s) => s !== l.slug)].slice(
    0,
    8,
  );
  persist();
  const completion = () => {
    const done = state.done.includes(l.slug);
    return button(
      "complete",
      i(done ? "CircleCheck" : "Check") +
        (done ? "Lesson completed" : "Mark complete"),
      "btn " + (done ? "soft" : "outline"),
      'id="complete" aria-pressed="' + done + '"',
    );
  };
  const studyPath = l.no === 6 ? "lab/" + c.id : "lesson/" + next.slug;
  const discussion =
    repo +
    "/discussions/new?category=q-a&title=" +
    encodeURIComponent("Question about " + l.title);
  $("#main").innerHTML =
    '<div class="frame inner">' +
    crumb(
      ["curriculum", "Curriculum"],
      ["chapter/" + c.id, c.title],
      [null, "Lesson " + l.no],
    ) +
    '<div class="lesson-layout"><aside class="chapter-side">' +
    button(
      "chapter-menu",
      i("PanelLeft", 18) + " Chapter lessons " + i("ChevronDown", 17),
      "btn outline",
      'aria-controls="chapter-nav" aria-expanded="false"',
    ) +
    chapterNav(l) +
    "</aside>" +
    '<article class="lesson"><div class="topline">' +
    eyebrow("Lesson " + pad(l.no) + " of 06 · Year " + c.year) +
    actions("lesson/" + l.slug) +
    "</div><h1>" +
    esc(l.title) +
    "</h1>" +
    '<div class="jumps">' +
    [
      ["read", "Read"],
      ["code", "Code"],
      ["practice", "Practice"],
      ["notes", "Notes"],
    ]
      .map(([id, t]) => button("jump", t, "", 'data-to="' + id + '"'))
      .join("") +
    "</div>" +
    '<section id="read">' +
    audioPlayer(l) +
    '<p class="lead">' +
    esc(l.lead) +
    "</p><p>" +
    esc(l.why) +
    '</p><div class="rule">' +
    esc(l.rule) +
    "</div>" +
    '<div class="worked"><h2>' +
    i("PenLine", 21) +
    " Worked example</h2><p>" +
    esc(l.worked) +
    "</p></div></section>" +
    editor(l) +
    '<section id="practice" class="lesson-section"><h2>' +
    i("ClipboardCheck", 23) +
    " Check your understanding</h2>" +
    quiz(l) +
    '<div id="drill" class="question panel"></div></section>' +
    '<section id="notes" class="lesson-section"><div class="section-head"><h2>' +
    i("NotebookPen", 22) +
    ' My notes</h2><span id="saved-note" class="muted">Saved in this browser</span></div>' +
    '<textarea aria-label="Lesson notes" rows="4" maxlength="4000" id="note" placeholder="What surprised you? What would you test next?">' +
    esc(state.notes[l.slug] || "") +
    "</textarea></section>" +
    '<div class="lesson-end"><div id="completion">' +
    completion() +
    "</div>" +
    link(
      studyPath,
      (l.no === 6 ? "Go to the lab" : "Next lesson") + i("ArrowRight", 18),
      "btn primary",
    ) +
    "</div>" +
    '<div class="related panel"><h2>Keep exploring</h2>' +
    learningCard(byKey.get("lab/" + c.id), i("ChevronRight", 18)) +
    learningCard(byKey.get("project/" + c.id), i("ChevronRight", 18)) +
    '<div class="inline">' +
    ext(discussion, i("MessagesSquare", 18) + " Ask the community", "more") +
    link("chapter/" + c.id, i("Library", 18) + " Chapter resources", "more") +
    "</div></div></article></div></div>";
  const voice = setupVoice(),
    editorCleanup = setupEditor(l);
  setupQuiz(l);
  setupDrill(l);
  $$("[data-to]").forEach(
    (b) =>
      (b.onclick = () => {
        const target = $("#" + b.dataset.to);
        target.setAttribute("tabindex", "-1");
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: "start" });
      }),
  );
  const menu = $('[data-act="chapter-menu"]');
  menu.onclick = () => {
    const open = $(".chapter-side").classList.toggle("open");
    menu.setAttribute("aria-expanded", String(open));
  };
  $("#note").oninput = (e) => {
    if (e.target.value.trim()) state.notes[l.slug] = e.target.value;
    else delete state.notes[l.slug];
    persist();
    $("#saved-note").textContent = $("#storage-warning").hidden
      ? "Notes saved"
      : "Temporary note";
  };
  $("#completion").onclick = (e) => {
    if (!e.target.closest("#complete")) return;
    const done = toggle(state.done, l.slug);
    persist();
    $("#completion").innerHTML = completion();
    $("#chapter-nav").outerHTML = chapterNav(l);
    $("#complete").focus({ preventScroll: true });
    notify(done ? "Lesson marked complete" : "Completion removed");
  };
  return () => {
    voice();
    editorCleanup();
  };
}
