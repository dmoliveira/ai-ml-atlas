// Render the same diagrams as the website. No external assets or browser profile.
import { chromium } from "playwright";
import { labs } from "../src/labs/catalog.js";
import { execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import { writeFile, mkdir } from "node:fs/promises";
import path from "node:path";
const fps = 12,
  dest = "public/video";
const seconds = (file) =>
  Number(
    execFileSync("ffprobe", [
      "-v",
      "error",
      "-of",
      "csv=p=0",
      "-show_entries",
      "format=duration",
      file,
    ]),
  );
function stamp(t) {
  const ms = Math.round(t * 1000);
  return new Date(ms).toISOString().slice(11, 23);
}
const ids = process.argv.slice(2).map(Number);
const browser = await chromium.launch();
try {
  await mkdir(dest, { recursive: true });
  const page = await browser.newPage();
  await page.route("http://localhost/**", (route) => {
    const name = new URL(route.request().url()).pathname;
    if (name === "/")
      return route.fulfill({
        contentType: "text/html",
        body: '<canvas width="1280" height="720"></canvas>',
      });
    if (
      ![
        "/src/labs/catalog.js",
        "/src/labs/draw.js",
        "/src/labs/models.js",
      ].includes(name)
    )
      return route.abort();
    return route.fulfill({
      path: path.resolve("." + name),
      contentType: "text/javascript",
    });
  });
  await page.goto("http://localhost/");
  await page.evaluate(async () => {
    const { draw } = await import("/src/labs/draw.js");
    const { simulate, fmt } = await import("/src/labs/models.js");
    const { labs } = await import("/src/labs/catalog.js");
    const frame = document.querySelector("canvas"),
      c = frame.getContext("2d");
    const chart = document.createElement("canvas");
    chart.width = 1440;
    chart.height = 810;
    function text(s, x, y, size, color = "#ffffff", width = 940, weight = 600) {
      c.font = weight + " " + size + "px Arial, sans-serif";
      c.fillStyle = color;
      c.fillText(s, x, y, width);
    }
    window.render = ([id, shot, t, total]) => {
      const lab = labs[id - 1],
        target = lab.shots[shot][0],
        before = lab.shots[Math.max(0, shot - 1)][0];
      const values = target.map((v, i) => {
        const [, min, , step, , labels] = lab.controls[i];
        const blend = labels
          ? 1
          : (1 - Math.cos(Math.PI * Math.min(1, t * 3))) / 2;
        return Number(
          (
            min +
            step *
              Math.round((before[i] + blend * (v - before[i]) - min) / step)
          ).toFixed(4),
        );
      });
      const data = simulate(id, values);
      draw(
        chart,
        id,
        data,
        -0.6 + 1.25 * total,
        0.49 + 0.08 * Math.sin(6.28 * total),
      );
      c.fillStyle = "#102e36";
      c.fillRect(0, 0, 1280, 720);
      text(
        "AI/ML ATLAS     /     LAB " + String(id).padStart(2, "0"),
        28,
        47,
        20,
        "#7fdfce",
        258,
        700,
      );
      text(lab.name, 316, 48, 29, "white", 706);
      text("STEP  " + (shot + 1) + "  /  4", 1116, 47, 20, "#ffb469");
      c.drawImage(chart, 20, 72, 960, 540);
      text("SETTINGS", 1005, 112, 17, "#88e7d5");
      lab.controls.forEach(([label, min, max, , , labels], i) => {
        const y = 151 + i * 66;
        text(label, 1005, y, 19, "#deefeb", 155);
        const v = labels ? labels[values[i] - min] : fmt(values[i]);
        c.textAlign = "right";
        text(v, 1252, y, 20, "#ffc878", labels ? 116 : 72);
        c.textAlign = "left";
        c.fillStyle = "#41616b";
        c.fillRect(1005, y + 14, 245, 5);
        c.fillStyle = "#ffab55";
        c.fillRect(1005, y + 14, ((values[i] - min) / (max - min)) * 245, 5);
      });
      const top = lab.controls.length === 3 ? 345 : 302;
      text("READINGS", 1005, top, 17, "#88e7d5");
      Object.entries(data.metrics).forEach(([label, v], i) => {
        const y = top + 38 + i * 64;
        text(label, 1005, y, 18, "#bdd5d6", 250, 500);
        text(fmt(v), 1005, y + 29, 26, "#ffffff", 249);
      });
      for (let i = 0; i < 4; i++) {
        c.fillStyle = "#32555b";
        c.fillRect(20 + i * 312, 636, 301, 5);
        c.fillStyle = "#87ddc5";
        c.fillRect(
          20 + i * 312,
          636,
          301 * (i < shot ? 1 : i === shot ? t : 0),
          5,
        );
      }
      return frame.toDataURL("image/jpeg", 0.945).split(",")[1];
    };
  });
  for (const [index, lab] of labs.entries()) {
    const id = index + 1;
    if (ids.length && !ids.includes(id)) continue;
    const clips = lab.shots.map(
      (_, j) => ".work/speech/" + id + "-" + j + ".wav",
    );
    let length = 0,
      vtt = "WEBVTT\n\n";
    const boundaries = [0];
    for (const [j, file] of clips.entries()) {
      const start = length,
        duration = seconds(file);
      length += duration;
      boundaries.push(length);
      const words = lab.shots[j][1].split(" ");
      const n = Math.ceil(words.join(" ").length / 78);
      let partBegin = start;
      for (let k = 0; k < n; k++) {
        const part = words.slice(
          Math.round((k * words.length) / n),
          Math.round(((k + 1) * words.length) / n),
        );
        const end = k === n - 1 ? length : start + (duration * (k + 1)) / n;
        vtt +=
          stamp(partBegin) +
          " --> " +
          stamp(end) +
          "\n" +
          part.join(" ") +
          "\n\n";
        partBegin = end;
      }
    }
    await writeFile(dest + "/" + id + ".vtt", vtt.trim() + "\n");
    const encode = spawn(
      "ffmpeg",
      [
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "image2pipe",
        "-framerate",
        String(fps),
        "-vcodec",
        "mjpeg",
        "-i",
        "pipe:0",
        ...clips.flatMap((file) => ["-i", file]),
        "-filter_complex",
        "[1:a][2:a][3:a][4:a]concat=n=4:v=0:a=1[a]",
        "-map",
        "0:v:0",
        "-map",
        "[a]",
        "-vcodec",
        "libx264",
        "-threads",
        "3",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "fast",
        "-crf",
        "21",
        "-acodec",
        "aac",
        "-b:a",
        "80k",
        "-movflags",
        "+faststart",
        dest + "/" + id + ".mp4",
      ],
      { stdio: ["pipe", "ignore", "inherit"] },
    );
    const done = once(encode, "close");
    for (let frame = 0; frame < Math.ceil(length * fps); frame++) {
      const time = frame / fps,
        j = boundaries.findLastIndex((v) => v <= time);
      const fraction =
        (time - boundaries[j]) / (boundaries[j + 1] - boundaries[j]);
      const jpeg = await page.evaluate(
        (input) => window.render(input),
        [id, j, fraction, time / length],
      );
      if (!encode.stdin.write(Buffer.from(jpeg, "base64")))
        await once(encode.stdin, "drain");
    }
    encode.stdin.end();
    if ((await done)[0] !== 0) throw Error("Video encoding failed for " + id);
    const poster = execFileSync(
      "ffmpeg",
      [
        "-v",
        "error",
        "-y",
        "-ss",
        "2",
        "-i",
        dest + "/" + id + ".mp4",
        "-frames:v",
        "1",
        "-vf",
        "scale=800:-2",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-",
      ],
      { maxBuffer: 8 * 1024 * 1024 },
    );
    execFileSync(
      "cwebp",
      ["-quiet", "-q", "85", "-o", dest + "/" + id + ".webp", "--", "-"],
      { input: poster },
    );
    console.log(id, lab.name, Math.round(length) + " seconds");
  }
} finally {
  await browser.close();
}
