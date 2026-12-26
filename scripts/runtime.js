// Only copy the runtime needed by the standard-library worker. No CDN dependency.
import { copyFile, mkdir } from "node:fs/promises";
const assets = [
  "pyodide.mjs",
  "pyodide.asm.mjs",
  "pyodide.asm.wasm",
  "python_stdlib.zip",
  "pyodide-lock.json",
];
await mkdir("public/runtime", { recursive: true });
await Promise.all(
  assets.map((name) =>
    copyFile("node_modules/pyodide/" + name, "public/runtime/" + name),
  ),
);
