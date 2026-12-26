// New worker per run. No authored exercise needs a third-party package.
import { loadPyodide } from "./runtime/pyodide.mjs";
self.onmessage = async ({ data }) => {
  let output = "",
    lines = 0;
  function capture(line) {
    if (++lines > 300 || output.length + line.length > 16000)
      throw Error("Output limit reached");
    output += line + "\n";
  }
  try {
    const testing = typeof data === "object" && !!data.task;
    let checker;
    if (testing) {
      const file = await fetch(
        new URL("./python/grader.py", self.location.href),
      );
      if (!file.ok)
        throw new Error(
          "Could not load the Python test helper. Check the connection and retry.",
        );
      checker = await file.text();
    }
    const py = await loadPyodide({
      indexURL: new URL("./runtime/", self.location.href).href,
      stdout: capture,
      stderr: capture,
      stdin: () => null,
      jsglobals: Object.create(null),
    });
    self.postMessage({ ready: true });
    if (testing) {
      py.globals.set("_submission", data.source);
      py.globals.set("_task_json", JSON.stringify(data.task));
      py.runPython(checker);
      const tests = JSON.parse(
        py.runPython("evaluate_json(_submission, _task_json)"),
      );
      self.postMessage({ tests, output: output.trimEnd() });
      return;
    }
    // 'exec' semantics match running a downloaded file. Do not echo a final expression.
    const value = py.runPython(data);
    value?.destroy?.();
    self.postMessage({
      output: output.trimEnd() || "Finished with no printed output.",
    });
  } catch (error) {
    const reason = String(error.message || error);
    const trace = reason
      .split("\n")
      .filter((s) => !s.includes("/lib/python") && !s.includes("_pyodide"))
      .slice(-9)
      .join("\n");
    self.postMessage({ error: true, output: (output + trace).slice(-16000) });
  }
};
