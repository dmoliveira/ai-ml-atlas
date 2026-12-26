import { experimentIntro, observations } from "./session.js";
import { href } from "../urls.js";
import { state } from "../study.js";
import {
  $,
  esc,
  i,
  iconbtn,
  button,
  copy,
  download,
  persist,
  link,
} from "../ui.js";

export function codeBox() {
  return (
    '<div class="editor"><div class="editor-top"><span>' +
    i("CodeXml", 18) +
    '<span id="filename"></span></span><span>' +
    iconbtn("copy-code", "Copy", "Copy Python code", "", 17) +
    iconbtn("download-code", "Download", "Download Python file", "", 17) +
    iconbtn("reset-code", "RotateCcw", "Reset code", "", 17) +
    "</span></div>" +
    '<textarea id="python" aria-label="Editable Python code" autocapitalize="off" autocomplete="off" autocorrect="off" spellcheck="false" wrap="off" rows="8"></textarea>' +
    '<div class="editor-bar"><small id="editor-label">Python · Runs in this tab</small>' +
    button(
      "run-code",
      i("Play", 16) + " Run code",
      "btn primary small",
      'id="run-code" title="Ctrl or Command + Enter" aria-keyshortcuts="Meta+Enter Control+Enter"',
    ) +
    "</div>" +
    '<pre class="output" id="output" role="status" tabindex="0" hidden></pre></div>' +
    '<p class="hint">' +
    i("Info", 16) +
    "<span>First run loads about 13 MB of Python. Use the standard library and only run code you trust. Download edits to keep them after closing this tab.</span></p>"
  );
}

export function editor(l) {
  const t = l.exercise;
  const experiment = l.session?.experiment;
  return (
    '<section id="code" class="lesson-section"><h2>' +
    i("SquareTerminal", 23) +
    " Try it in Python</h2>" +
    '<div class="code-modes"><div class="tabs" role="group" aria-label="Python activity">' +
    button("example", "Example", "", "aria-pressed=true") +
    (experiment
      ? button("experiment", "Experiment", "", "aria-pressed=false")
      : "") +
    button("exercise", "Coding exercise", "", "aria-pressed=false") +
    '</div><span id="code-credit"></span></div>' +
    '<p id="example-intro">Predict the output, run the code, then change one thing.</p>' +
    (experiment
      ? `<div id="experiment" hidden>${experimentIntro(experiment)}</div>`
      : "") +
    '<div id="exercise-intro" hidden><p>' +
    esc(t.goal) +
    "</p>" +
    '<div class="sample-call"><code>' +
    esc(t.cases[0].call) +
    "</code>" +
    i("ArrowRight", 16) +
    "<code>" +
    esc(t.cases[0].display) +
    "</code></div>" +
    '<details class="code-tip"><summary>Get a hint</summary><p>' +
    esc(t.hint) +
    "</p></details></div>" +
    codeBox() +
    (experiment
      ? `<div id="experiment-results" hidden>${observations(experiment)}</div>`
      : "") +
    '<div class="try"><b>' +
    i("Lightbulb", 19) +
    ' Your turn</b><p id="example-change">' +
    esc(l.tryIt) +
    "</p>" +
    (experiment
      ? `<p id="experiment-change" hidden>${esc(experiment.change)}</p>`
      : "") +
    button(
      "start-exercise",
      "Write a function " + i("ArrowRight", 17),
      "more",
    ) +
    "</div>" +
    '<div id="exercise-checks" hidden><div class="section-head"><h3>Test cases</h3><strong id="pass-count"></strong></div>' +
    '<ol class="case-list"></ol>' +
    '<details class="code-tip solution-tip"><summary>Compare with one solution</summary>' +
    '<pre tabindex="0">' +
    esc(t.solution) +
    "</pre><p>Try another input, or write a different solution. Passing these examples is evidence for the tested inputs only.</p></details>" +
    link(
      "learning?tab=code",
      "All coding exercises " + i("ArrowRight", 17),
      "more",
    ) +
    "</div></section>"
  );
}

// Keep drafts in this tab, separate from portable study records. Code never runs on import or selection.
function draftsFor(l) {
  const originals = [
    l.code,
    l.exercise
      ? l.exercise.starter
      : l.code.replace(l.edit.before, () => l.edit.after),
  ];
  // Keep the two original draft keys stable for existing tabs.
  if (l.session) originals.push(l.session.experiment.code);
  const key = (mode) => "atlas-draft-" + l.slug + "-" + mode;
  const values = originals.map((v, j) => {
    try {
      return sessionStorage.getItem(key(j)) ?? v;
    } catch {
      return v;
    }
  });
  return {
    originals,
    values,
    update(mode, value) {
      values[mode] = value;
      try {
        if (value === originals[mode]) sessionStorage.removeItem(key(mode));
        else if (value.length <= 64000)
          sessionStorage.setItem(key(mode), value);
        else {
          sessionStorage.removeItem(key(mode));
          return false;
        }
        return true;
      } catch {
        return false;
      }
    },
  };
}
export function setupEditor(l, params, onReport) {
  const task = l.exercise,
    drafts = draftsFor(l);
  const input = $("#python"),
    run = $("#run-code"),
    result = $("#output"),
    section = $("#code");
  const openExercise = task && params.get("exercise") === "1";
  const openExperiment =
    l.session &&
    (params.get("experiment") === "1" || location.hash === "#experiment");
  let mode = openExercise ? 1 : openExperiment ? 2 : 0,
    worker,
    timer;
  const credit = () => {
    $("#code-credit").innerHTML = state.coding.includes(l.slug)
      ? i("CircleCheck", 16) + " Exercise passed"
      : "";
  };
  const testing = () => mode === 1 && !!task;
  const filename = () =>
    l.slug + ["", task ? "-exercise" : "-changed", "-experiment"][mode] + ".py";
  function tests(rows) {
    const cases = task.cases,
      passed = rows?.filter((r) => r.passed).length;
    $("#pass-count").textContent = rows
      ? passed + " / " + cases.length + " passed"
      : "";
    $(".case-list").innerHTML = cases
      .map((sample, j) => {
        const row = rows?.[j];
        const icon = !row ? "CircleHelp" : row.passed ? "CircleCheck" : "X";
        return (
          '<li class="' +
          (!row ? "" : row.passed ? "passed" : "failed") +
          '">' +
          i(icon, 19) +
          "<div><code>" +
          esc(sample.call) +
          "</code>" +
          "<div>Expected <code>" +
          esc(sample.display) +
          "</code></div>" +
          (row
            ? "<div><b>" +
              (row.passed ? "Passed" : "Check this") +
              "</b> · Got <code>" +
              esc(row.actual) +
              "</code></div>"
            : "") +
          "</div></li>"
        );
      })
      .join("");
    return passed;
  }
  function record(rows, output) {
    const n = tests(rows),
      total = task.cases.length;
    const ok = n === total && rows.length === total;
    if (ok && !state.coding.includes(l.slug)) {
      state.coding.push(l.slug);
      persist();
      credit();
    }
    const status = ok
      ? "All " + total + " cases passed. Exercise complete."
      : n + " of " + total + " passed. Compare your return values below.";
    finish(status + (output ? "\n\nPrinted output\n" + output : ""), !ok);
  }
  const stop = () => {
    worker?.terminate();
    worker = null;
    clearTimeout(timer);
    run.innerHTML = i("Play", 16) + (testing() ? " Run tests" : " Run code");
    run.classList.remove("stopping");
  };
  function finish(text, failed = false) {
    stop();
    result.textContent = text;
    result.hidden = false;
    result.classList.toggle("failed", failed);
  }
  function hydrate() {
    input.value = drafts.values[mode];
    input.rows = Math.min(
      25,
      Math.max(mode ? 6 : 5, input.value.trimEnd().split("\n").length + 1),
    );
    input.style.height = "";
    $("#filename").textContent = filename();
    $("#editor-label").textContent =
      input.value === drafts.originals[mode]
        ? "Python · Runs in this tab"
        : "Edited draft in this tab";
    result.hidden = true;
    if (task) tests();
    onReport?.(null);
  }
  function select(next, writeURL = true) {
    mode = next;
    stop();
    if (!task) {
      $("[data-act=baseline]").setAttribute("aria-pressed", String(!mode));
      $("[data-act=variant]").setAttribute("aria-pressed", String(!!mode));
      hydrate();
      return;
    }
    for (const [index, action] of [
      "example",
      "exercise",
      "experiment",
    ].entries()) {
      $("[data-act=" + action + "]")?.setAttribute(
        "aria-pressed",
        String(index === mode),
      );
    }
    $("#exercise-intro").hidden = $("#exercise-checks").hidden = !testing();
    $(".try").hidden = testing();
    $("#example-intro").hidden = $("#example-change").hidden = mode !== 0;
    if (l.session) {
      $("#experiment").hidden =
        $("#experiment-results").hidden =
        $("#experiment-change").hidden =
          mode !== 2;
    }
    hydrate();
    credit();
    if (writeURL) {
      const route = href(
        "lesson/" + l.slug + ["", "?exercise=1", "?experiment=1"][mode],
      );
      history.replaceState(null, "", route);
    }
  }
  function execute() {
    if (worker) {
      finish("Run stopped.");
      return;
    }
    if (testing()) tests();
    onReport?.(null);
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
          result.textContent = testing() ? "Checking test cases…" : "Running…";
          clearTimeout(timer);
          timer = setTimeout(
            () =>
              finish(
                "Stopped after 12 seconds. Check your loop or download the script to run a larger job.",
                true,
              ),
            12000,
          );
        } else if (testing() && Array.isArray(data?.tests))
          record(data.tests, data.output);
        else if (typeof data?.output === "string") {
          const text = data.output.slice(0, 16000);
          finish(text, !!data.error);
          if (!data.error) onReport?.(text);
        }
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
      w.postMessage(
        testing()
          ? {
              source: input.value,
              task: { entry: task.entry, cases: task.cases },
            }
          : input.value,
      );
    } catch {
      finish(
        "This browser could not start Python. Download the script to run it locally.",
        true,
      );
    }
  }
  run.onclick = execute;
  input.oninput = () => {
    if (worker) stop();
    result.hidden = true;
    if (testing()) tests();
    onReport?.(null);
    const saved = drafts.update(mode, input.value);
    $("#editor-label").textContent = !saved
      ? "Download to keep edits"
      : input.value === drafts.originals[mode]
        ? "Python · Runs in this tab"
        : "Edited draft in this tab";
  };
  input.onkeydown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      execute();
    }
    // Preserve Python indentation. Tab remains available for keyboard navigation.
    else if (e.key === "Enter" && !e.isComposing && !e.shiftKey) {
      const before = input.value
        .slice(0, input.selectionStart)
        .split("\n")
        .at(-1);
      const indent =
        before.match(/^[ \t]*/)[0] +
        (before.trimEnd().endsWith(":") ? "    " : "");
      if (indent) {
        e.preventDefault();
        input.setRangeText(
          "\n" + indent,
          input.selectionStart,
          input.selectionEnd,
          "end",
        );
        input.dispatchEvent(new Event("input"));
      }
    }
  };
  $("[data-act=copy-code]").onclick = () =>
    copy(input.value, "Python code copied");
  $("[data-act=download-code]").onclick = () =>
    download(input.value, filename(), "text/x-python");
  $("[data-act=reset-code]").onclick = () => {
    if (
      input.value !== drafts.originals[mode] &&
      !confirm("Replace your edits with the original code?")
    )
      return;
    stop();
    drafts.update(mode, drafts.originals[mode]);
    hydrate();
    input.focus();
  };
  if (!task) {
    $("[data-act=baseline]").onclick = () => {
      if (mode) select(0);
    };
    $("[data-act=variant]").onclick = () => {
      if (!mode) select(1);
    };
    select(0);
    return stop;
  }
  $("[data-act=exercise]").onclick = () => {
    if (mode !== 1) select(1);
  };
  $("[data-act=example]").onclick = () => {
    if (mode) select(0);
  };
  const show = () => {
    section.scrollIntoView({ block: "start" });
    $("[data-act=" + (mode === 1 ? "exercise" : "experiment") + "]").focus({
      preventScroll: true,
    });
  };
  if (l.session) {
    $("[data-act=experiment]").onclick = () => {
      if (mode !== 2) select(2);
    };
    $("[data-act=open-experiment]").onclick = () => {
      if (mode !== 2) select(2);
      show();
    };
  }
  $("[data-act=start-exercise]").onclick = () => {
    select(1);
    show();
  };
  select(mode, false);
  if (openExercise || openExperiment)
    requestAnimationFrame(() => {
      if (section.isConnected) show();
    });
  return stop;
}
