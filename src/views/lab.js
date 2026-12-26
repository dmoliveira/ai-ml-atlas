import { href } from "../urls.js";
import { byKey, pad } from "../data.js";
import { state, validControls } from "../study.js";
import { calculate } from "../labs/calculations.js";
import { targets } from "../labs/targets.js";
import { draw } from "../labs/draw.js";
import { readings, dataCSV } from "../labs/tables.js";
import { simulate, fmt } from "../labs/models.js";
import {
  $,
  staticPage,
  $$,
  i,
  esc,
  button,
  iconbtn,
  crumb,
  pageHead,
  actions,
  eyebrow,
  notify,
  persist,
  learningCard,
  copy,
  download,
} from "../ui.js";

const fixed = (n) => Number(n.toFixed(5));
const labelValue = (ctrl, v) => ctrl[5]?.[v - ctrl[1]] ?? fmt(v);
function controls(lab) {
  return lab.controls
    .map(
      ([name, min, max, step, initial], j) =>
        '<label class="slider"><span>' +
        esc(name) +
        '<output for="value-' +
        j +
        '" id="out-' +
        j +
        '"></output></span><input type="range" aria-label="' +
        esc(name) +
        '" id="value-' +
        j +
        '" data-control="' +
        j +
        '" min="' +
        min +
        '" max="' +
        max +
        '" step="' +
        step +
        '" value="' +
        initial +
        '"></label>',
    )
    .join("");
}
export function walkthrough(c) {
  return (
    '<section class="panel watch"><h2>' +
    i("Video", 22) +
    " Watch the experiment</h2>" +
    '<video controls playsinline preload="none" poster="./video/' +
    c.id +
    '.webp" aria-label="' +
    esc(c.lab.name) +
    ' walkthrough" src="./video/' +
    c.id +
    '.mp4">' +
    '<track default kind="captions" srclang="en" label="English" src="./video/' +
    c.id +
    '.vtt"></video><details><summary>Transcript and presets</summary>' +
    (staticPage
      ? ""
      : "<p>Choose a step to load its settings in the lab.</p>") +
    c.lab.shots
      .map(
        ([, text], j) =>
          '<div class="cue">' +
          (staticPage
            ? "<b>Step " + (j + 1) + "</b>"
            : button(
                "preset",
                "Step " + (j + 1),
                "btn soft small",
                'data-shot="' + j + '"',
              )) +
          "<p>" +
          esc(text) +
          "</p></div>",
      )
      .join("") +
    "</details></section>"
  );
}
function calculationView() {
  return (
    '<details class="panel dataset" id="calculation"><summary>Show the math</summary>' +
    "<p>Each step uses the current settings. Displayed numbers are rounded. Open the data table to check the intermediate values.</p>" +
    '<ol class="calculation-steps"></ol><div class="inline">' +
    button(
      "download-math",
      i("Download", 17) + " Save worked example",
      "btn outline",
    ) +
    button("back-controls", "Change settings " + i("ArrowRight", 16), "more") +
    "</div></details>"
  );
}
function fillCalculation(id, model, values) {
  $(".calculation-steps").innerHTML = calculationSteps(id, model, values);
}
export function calculationSteps(id, model, values) {
  return calculate(id, model, values)
    .map(
      ([label, expression, why]) =>
        "<li><b>" +
        esc(label) +
        "</b><code>" +
        esc(expression) +
        "</code><p>" +
        esc(why) +
        "</p></li>",
    )
    .join("");
}
function numericView(id) {
  const filename = "atlas-lab-" + pad(id) + ".csv";
  return (
    '<details class="panel dataset" id="live-data"><summary>Inspect the data</summary><p>Table values are rounded. Download the full precision CSV, including the control settings, to analyze this run in Python.</p>' +
    '<div class="data-grid" tabindex="0" role="region" aria-label="Numerical results"></div>' +
    button("csv", i("Download", 17) + " Download CSV", "btn outline") +
    '<div class="snippet"><pre>import pandas as pd\ndf = pd.read_csv("' +
    filename +
    '")\nprint(df.head())</pre></div></details>'
  );
}
function fillTable(id, model) {
  const { caption, columns, rows } = readings(id, model);
  $(".data-grid").innerHTML =
    "<table><caption>" +
    esc(caption) +
    "</caption><thead><tr>" +
    columns.map((col) => '<th scope="col">' + esc(col) + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (row) =>
          "<tr>" +
          row.map((value) => "<td>" + esc(fmt(value)) + "</td>").join("") +
          "</tr>",
      )
      .join("") +
    "</tbody></table>";
}
function goalCard(target) {
  return (
    '<section class="panel lab-target"><div><h2>' +
    i("Target", 21) +
    ' Lab challenge</h2><span class="goal-status" role="status"></span></div><p>' +
    esc(target.goal) +
    "</p><details><summary>Get a hint</summary><p>" +
    esc(target.hint) +
    '</p></details><div class="reflection" hidden><b>Compare and explain</b><p>' +
    esc(target.reflect) +
    "</p></div></section>"
  );
}

function runHistory(c) {
  const runs = state.runs[c.id] ?? [];
  const rows = runs
    .map((r, j) => {
      const data = simulate(c.id, r.values);
      const desc = c.lab.controls
        .map(
          (ctrl, n) => esc(ctrl[0]) + " " + esc(labelValue(ctrl, r.values[n])),
        )
        .join(" · ");
      return (
        '<div class="saved-run"><div><b>' +
        desc +
        "</b>" +
        (targets[c.id - 1].reached(data, r.values)
          ? '<span class="reached">' +
            i("CircleCheck", 15) +
            " Target reached</span>"
          : "") +
        "<p>" +
        Object.entries(data.metrics)
          .map(([k, v]) => esc(k) + " " + esc(fmt(v)))
          .join(" · ") +
        '</p></div><div class="action-row">' +
        button(
          "load-run",
          "Load",
          "btn outline small",
          'data-load="' + j + '" aria-label="Load run ' + (j + 1) + '"',
        ) +
        iconbtn(
          "remove-run",
          "Trash2",
          "Remove run " + (j + 1),
          'data-remove="' + j + '"',
          17,
        ) +
        "</div></div>"
      );
    })
    .join("");
  return (
    '<div class="section-head"><h2>' +
    i("ChartNoAxesColumn", 22) +
    ' Compare runs</h2><span class="muted">' +
    runs.length +
    " / 8</span></div>" +
    (rows ||
      '<p class="muted">Predict what will happen, then save two settings to compare. Your latest eight runs are kept in this browser.</p>')
  );
}
export function lab(c, params) {
  const { id, lab: l } = c;
  const target = targets[id - 1];
  const defaults = l.controls.map((t) => t[4]);
  const requested = params
    .get("v")
    ?.split(",")
    .map((n) => (n.trim() === "" ? NaN : Number(n)));
  let values = validControls(id, requested) ? requested : [...defaults];
  let angle = -0.4,
    pitch = 0.53,
    drag = null,
    frame = 0,
    started = 0;
  $("#main").innerHTML =
    '<div class="frame lab-page">' +
    crumb(
      ["labs", "Labs"],
      ["chapter/" + id, c.title],
      [null, "Lab " + pad(id)],
    ) +
    pageHead(
      eyebrow(
        (l.spatial ? "3D" : "2D") + " experiment · Year " + c.year,
        l.spatial ? "Box" : "FlaskConical",
      ),
      l.name,
      l.question,
      actions("lab/" + id),
    ) +
    '<section id="experiment" class="instrument panel"><div class="instrument-main"><div class="plot-wrap"><canvas id="scene" width="1440" height="810" ' +
    (l.spatial ? 'tabindex="0" aria-describedby="camera-hint"' : "") +
    ' role="img"></canvas><div class="plot-tools"><span id="camera-hint">' +
    (l.spatial
      ? i("Rotate3d", 17) + " Drag or use arrow keys to rotate"
      : id === 6
        ? i("MousePointer2", 17) + " Select a position to move the query"
        : id === 10
          ? i("MousePointer2", 17) + " Select an output cell to inspect it"
          : i("SlidersHorizontal", 16) + " Live simulation") +
    '</span><div class="action-row">' +
    (l.spatial
      ? iconbtn("rotate-left", "ChevronLeft", "Rotate left") +
        iconbtn("rotate-right", "ChevronRight", "Rotate right")
      : "") +
    iconbtn("save-plot", "Download", "Download plot") +
    iconbtn("enlarge", "Maximize2", "Expand experiment") +
    "</div></div></div>" +
    '<div class="control-panel"><div class="section-head"><h2>Controls</h2>' +
    button("reset", i("RotateCcw", 16) + " Reset", "more") +
    "</div>" +
    controls(l) +
    '<div class="inline">' +
    button("animate", i("Play", 16) + " Play", "btn outline") +
    button("save-run", i("Save", 16) + " Save run", "btn primary") +
    "</div>" +
    button("share-settings", i("Share2", 16) + " Copy settings link", "more") +
    "</div></div>" +
    '<div class="readouts" role="status"></div></section><div class="lab-details"><div class="stack">' +
    goalCard(target) +
    calculationView() +
    numericView(c.id) +
    '<section class="panel" id="run-history" aria-live="polite">' +
    runHistory(c) +
    '</section></div><div class="stack">' +
    walkthrough(c) +
    '<section class="panel"><h2>' +
    i("Compass", 21) +
    " How to read the lab</h2><p>" +
    esc(l.model) +
    "</p></section>" +
    "</div></div>" +
    '<div class="pair panel">' +
    learningCard(byKey.get("lesson/" + l.concept), i("ArrowRight", 18)) +
    learningCard(byKey.get("project/" + id), i("ArrowRight", 18)) +
    "</div></div>";
  const canvas = $("#scene"),
    experiment = $("#experiment"),
    play = $('[data-act="animate"]'),
    expand = $('[data-act="enlarge"]');
  const video = $("video"),
    inputs = $$("[data-control]");
  const math = $("#calculation");
  math.ontoggle = () => {
    if (math.open) fillCalculation(id, simulate(id, values), values);
  };
  $('[data-act="back-controls"]').onclick = () => update(values, true);
  const settingsURL = () => {
    const url = new URL(
      href("lab/" + id + "?v=" + values.join(",")),
      document.baseURI,
    );
    return url.href;
  };
  $('[data-act="download-math"]').onclick = () => {
    stop();
    const steps = calculate(id, simulate(id, values), values);
    const text = [
      "# " + l.name,
      "",
      "[Reopen these settings](" + settingsURL() + ")",
      "",
      ...l.controls.map(
        (ctrl, j) => "- " + ctrl[0] + " = " + labelValue(ctrl, values[j]),
      ),
      "",
      l.model,
      "",
      "Displayed values are rounded.",
      "",
      ...steps.flatMap(([label, expression, why], j) => [
        "## " + (j + 1) + ". " + label,
        "",
        "    " + expression.replaceAll("\n", "\n    "),
        "",
        why,
        "",
      ]),
      "## Compare and explain",
      "",
      target.reflect,
      "",
    ].join("\n");
    download(text, "atlas-lab-" + pad(id) + "-math.md", "text/markdown");
  };
  const dataset = $("#live-data");
  dataset.ontoggle = () => {
    if (dataset.open) fillTable(id, simulate(id, values));
  };
  $('[data-act="csv"]').onclick = () => {
    stop();
    download(
      dataCSV(id, simulate(id, values), values),
      "atlas-lab-" + pad(id) + ".csv",
      "text/csv;charset=utf-8",
    );
  };
  const status = $(".goal-status"),
    reflection = $(".reflection");
  let met;
  function paint() {
    const model = simulate(id, values);
    const achieved = target.reached(model, values);
    if (achieved !== met) {
      met = achieved;
      status.innerHTML = met
        ? i("CircleCheck", 16) + " Target reached"
        : "In progress";
      status.classList.toggle("reached", met);
      // Keep the comparison visible while the student tries a second setting.
      if (met) reflection.hidden = false;
    }
    draw(canvas, id, model, angle, pitch);
    if (dataset.open && !drag) fillTable(id, model);
    if (math.open && !drag) fillCalculation(id, model, values);
    const metrics = Object.entries(model.metrics);
    const readouts = $(".readouts");
    readouts.innerHTML = metrics
      .map(
        ([name, v]) =>
          "<div><span>" +
          esc(name) +
          "</span><strong>" +
          esc(fmt(v)) +
          "</strong></div>",
      )
      .join("");
    canvas.setAttribute(
      "aria-label",
      l.name +
        ". " +
        l.model +
        " " +
        metrics.map(([name, v]) => name + " " + fmt(v)).join(". "),
    );
    inputs.forEach((el, j) => {
      const text = labelValue(l.controls[j], values[j]);
      el.value = values[j];
      el.setAttribute("aria-valuetext", text);
      $("#out-" + j).textContent = text;
    });
  }
  function stop() {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    play.innerHTML = i("Play", 16) + " Play";
    play.setAttribute("aria-pressed", "false");
    $(".readouts").setAttribute("aria-live", "polite");
    status.setAttribute("aria-live", "polite");
  }
  function update(v, focus = false) {
    stop();
    values = [...v];
    paint();
    if (focus) {
      experiment.scrollIntoView({ block: "center" });
      inputs[0].focus({ preventScroll: true });
    }
  }
  function animate(now) {
    if (!started) started = now;
    const t = Math.min(1, (now - started) / 11000);
    const j = l.play,
      [, lo, hi, step] = l.controls[j];
    const v = fixed(lo + step * Math.round(((hi - lo) * t) / step));
    if (values[j] !== v) {
      values[j] = v;
      paint();
    }
    if (t === 1) {
      stop();
      return;
    }
    frame = requestAnimationFrame(animate);
  }
  play.onclick = () => {
    if (frame) {
      stop();
      return;
    }
    started = 0;
    $(".readouts").setAttribute("aria-live", "off");
    status.setAttribute("aria-live", "off");
    frame = requestAnimationFrame(animate);
    play.innerHTML = i("Pause", 16) + " Pause";
    play.setAttribute("aria-pressed", "true");
  };
  inputs.forEach(
    (el, j) =>
      (el.oninput = () => {
        stop();
        values[j] = el.valueAsNumber;
        paint();
      }),
  );
  $('[data-act="reset"]').onclick = () => {
    angle = -0.4;
    pitch = 0.53;
    update(defaults);
  };
  const share = () => copy(settingsURL(), "Settings link copied");
  $('[data-act="share-settings"]').onclick = share;
  const topShare = $('[data-act="copy-link"]');
  topShare.onclick = (e) => {
    e.stopPropagation();
    share();
  };
  $('[data-act="save-plot"]').onclick = () => {
    const a = document.createElement("a");
    a.download = "atlas-lab-" + pad(id) + ".png";
    a.href = canvas.toDataURL("image/png");
    a.click();
  };
  const full = (on) => {
    experiment.classList.toggle("expanded", on);
    document.body.classList.toggle("lab-open", on);
    expand.innerHTML = i(on ? "Minimize2" : "Maximize2", 19);
    expand.title = on ? "Exit expanded view" : "Expand experiment";
    expand.setAttribute("aria-label", expand.title);
    for (const el of [
      $("header"),
      $("footer"),
      ...$$(".lab-page > :not(#experiment)"),
    ])
      el.inert = on;
    if (!on) experiment.scrollIntoView({ block: "center" });
    expand.focus({ preventScroll: true });
  };
  expand.onclick = () => full(!experiment.classList.contains("expanded"));
  const handleKeys = (e) => {
    if (
      e.key === "Escape" &&
      experiment.classList.contains("expanded") &&
      !$("#dialog").open
    )
      full(false);
  };
  window.addEventListener("keydown", handleKeys);
  $('[data-act="save-run"]').onclick = () => {
    stop();
    const list = (state.runs[id] ??= []);
    const repeated = list.findIndex((r) =>
      r.values.every((v, j) => v === values[j]),
    );
    if (repeated >= 0) list.splice(repeated, 1);
    list.unshift({ ts: Date.now(), values: [...values] });
    if (list.length > 8) list.pop();
    persist();
    $("#run-history").innerHTML = runHistory(c);
    notify(
      met
        ? "Target reached · Run saved"
        : repeated >= 0
          ? "Saved run refreshed"
          : "Run saved in My learning",
    );
  };
  $("#run-history").onclick = (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    if (btn.dataset.load !== undefined)
      update(state.runs[id][+btn.dataset.load].values, true);
    if (btn.dataset.remove !== undefined) {
      const removed = state.runs[id].splice(+btn.dataset.remove, 1)[0];
      persist();
      $("#run-history").innerHTML =
        runHistory(c) +
        button("undo-run", i("Undo2", 16) + " Undo removal", "more");
      $('[data-act="undo-run"]').onclick = () => {
        state.runs[id].splice(+btn.dataset.remove, 0, removed);
        persist();
        $("#run-history").innerHTML = runHistory(c);
      };
    }
  };
  $$("[data-shot]").forEach(
    (b) =>
      (b.onclick = () => {
        video.pause();
        update(l.shots[+b.dataset.shot][0], true);
      }),
  );
  if (l.spatial) {
    const turn = (a, b) => {
      angle += a;
      pitch = Math.max(0.12, Math.min(0.75, pitch + b));
      paint();
    };
    canvas.classList.add("spatial");
    canvas.onpointerdown = (e) => {
      stop();
      drag = [e.clientX, e.clientY];
      canvas.setPointerCapture(e.pointerId);
    };
    canvas.onpointermove = (e) => {
      if (!drag) return;
      turn(0.009 * (e.clientX - drag[0]), 0.006 * (e.clientY - drag[1]));
      drag = [e.clientX, e.clientY];
    };
    canvas.onlostpointercapture = () => {
      drag = null;
    };
    canvas.onkeydown = (e) => {
      const move = {
        ArrowLeft: [-0.16, 0],
        ArrowRight: [0.16, 0],
        ArrowUp: [0, 0.08],
        ArrowDown: [0, -0.08],
      }[e.key];
      if (move) {
        e.preventDefault();
        turn(...move);
      }
    };
    $('[data-act="rotate-left"]').onclick = () => turn(-0.18, 0);
    $('[data-act="rotate-right"]').onclick = () => turn(0.18, 0);
  } else if (id === 6 || id === 10) {
    canvas.style.cursor = "crosshair";
    canvas.onclick = (e) => {
      const bounds = canvas.getBoundingClientRect();
      const x = ((e.clientX - bounds.left) * 960) / bounds.width,
        y = ((e.clientY - bounds.top) * 540) / bounds.height;
      if (id === 6 && x >= 103 && x <= 853 && y >= 38 && y <= 488)
        update([
          values[0],
          Math.round((x - 103) / 7.5) / 10,
          Math.round((488 - y) / 7.5) / 10,
        ]);
      if (id === 10 && x >= 604 && x < 916 && y >= 115 && y < 427)
        update([
          Math.floor((x - 604) / 52),
          Math.floor((y - 115) / 52),
          values[2],
        ]);
    };
  }
  paint();
  return () => {
    stop();
    video.pause();
    if (experiment.classList.contains("expanded")) full(false);
    window.removeEventListener("keydown", handleKeys);
  };
}
