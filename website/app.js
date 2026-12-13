"use strict";
const $ = (id) => document.getElementById(id);
let study,
  selected,
  policy = "gate",
  position = 0,
  timer = null;
const labels = {
  direct: "Direct",
  existence: "Existence only",
  gate: "Existence gate",
  review: "Self-review",
};
function stop() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "Replay saved calls";
}
function noteKey() {
  return "api-attestation-note/" + selected.id;
}
function noteText() {
  try {
    return localStorage.getItem(noteKey()) || "";
  } catch {
    return "";
  }
}
function callableName(c) {
  return c.module + "." + c.attribute;
}
function checkName() {
  if (!study) return;
  const value = $("api-name").value.trim();
  const module = Object.keys(study.modules)
    .sort((a, b) => b.length - a.length)
    .find((m) => value.startsWith(m + "."));
  $("nearby").replaceChildren();
  $("lookup-evidence").hidden = false;
  $("lookup-title").textContent = value || "Enter a callable name";
  if (!module) {
    $("lookup-status").textContent = "Outside this catalogue";
    $("lookup-detail").textContent =
      "Choose one of the 16 listed modules. This saved lookup cannot establish availability in other packages or versions.";
    return;
  }
  const attr = value.slice(module.length + 1);
  if (!/^[A-Za-z][A-Za-z0-9_]*$/.test(attr)) {
    $("lookup-status").textContent = "Enter a public callable name";
    $("lookup-detail").textContent =
      "Use module.attribute, without parentheses, arguments or an expression. Nothing you type is executed.";
    return;
  }
  const names = study.modules[module].public_callables,
    found = names.includes(attr);
  $("lookup-status").textContent = found
    ? "Listed as a public callable"
    : "Not listed as a public callable";
  $("lookup-detail").textContent = found
    ? value +
      " is in the saved CPython 3.12.12 public-callable inventory. That establishes name presence, not task suitability or successful execution."
    : value +
      " is not in this module’s saved public-callable inventory. This does not prove that an attribute or concept does not exist elsewhere.";
  const nearby = [...names]
    .sort((a, b) => distance(attr, a) - distance(attr, b) || a.localeCompare(b))
    .filter((n) => n !== attr)
    .slice(0, 3);
  const p = document.createElement("p");
  p.textContent = "Nearby spellings, not automatic corrections:";
  $("nearby").append(p);
  nearby.forEach((n) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = module + "." + n;
    b.onclick = () => {
      $("api-name").value = b.textContent;
      checkName();
    };
    $("nearby").append(b);
  });
}
function distance(a, b) {
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const next = [i];
    for (let j = 1; j <= b.length; j++)
      next[j] = Math.min(
        next[j - 1] + 1,
        prev[j] + 1,
        prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1),
      );
    prev = next;
  }
  return prev[b.length];
}
function modules() {
  $("modules").replaceChildren();
  $("module-filter").replaceChildren(new Option("All modules", "all"));
  Object.entries(study.modules).forEach(([name, details]) => {
    $("module-filter").append(new Option(name, name));
    const b = document.createElement("button");
    b.textContent = name;
    const small = document.createElement("small");
    small.textContent = details.public_callables.length + " public callables";
    b.append(small);
    b.onclick = () => {
      $("api-name").value = name + "." + details.public_callables[0];
      checkName();
      $("module-filter").value = name;
      listCases();
    };
    $("modules").append(b);
  });
}
function listCases() {
  const subset = study.cases.filter(
    (c) =>
      ($("module-filter").value === "all" ||
        c.module === $("module-filter").value) &&
      ($("case-filter").value === "all" ||
        ($("case-filter").value === "real"
          ? c.available
          : $("case-filter").value === "absent"
            ? !c.available
            : c.decisions && c.decisions.gate !== c.decisions.review)),
  );
  $("cases").replaceChildren();
  subset.forEach((c) => {
    const b = document.createElement("button");
    b.textContent = c.attribute;
    b.setAttribute("aria-label", callableName(c));
    b.setAttribute("aria-pressed", String(selected === c));
    const s = document.createElement("small");
    s.textContent =
      c.module +
      " · " +
      (c.available ? "Native callable" : "Blended absent name");
    b.append(s);
    b.onclick = () => {
      stop();
      selected = c;
      position = 0;
      listCases();
      render();
    };
    $("cases").append(b);
  });
  $("case-count").textContent = subset.length + " cases";
  if (!subset.length) {
    stop();
    selected = null;
    $("case-title").textContent = "No cases match";
    $("native-truth").textContent = "Change a filter to continue.";
    $("decision").textContent = "";
    $("trace").replaceChildren();
    $("raw").textContent = "";
    $("review").disabled =
      $("export").disabled =
      $("play").disabled =
      $("next").disabled =
        true;
    return;
  }
  if (!subset.includes(selected)) {
    selected = subset[0];
    position = 0;
    listCases();
    render();
  }
}
function stages() {
  if (!selected?.model_calls) return [];
  const order =
    policy === "direct"
      ? ["direct"]
      : policy === "existence"
        ? ["existence"]
        : policy === "gate"
          ? ["existence", "direct"]
          : ["direct", "review"];
  return order.map((arm) => ({ arm, call: selected.model_calls[arm] }));
}
function render() {
  if (!selected) return;
  $("case-title").textContent = callableName(selected);
  $("native-truth").textContent = selected.available
    ? "Native oracle: exact public callable present."
    : "Native oracle: the blended exact attribute is absent from the specified module.";
  document
    .querySelectorAll("[data-policy]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.policy === policy)),
    );
  const ready = Boolean(selected.decisions && selected.model_calls);
  $("decision").textContent = ready
    ? labels[policy] + ": " + selected.decisions[policy]
    : "Model finding pending. Native input evidence is available.";
  $("trace").replaceChildren();
  const calls = stages();
  calls.forEach(({ arm, call }, i) => {
    const div = document.createElement("div");
    div.className = "call-step" + (position === i + 1 ? " current" : "");
    const h = document.createElement("h4");
    h.textContent =
      i +
      1 +
      ". " +
      (arm === "existence"
        ? "Check existence"
        : arm === "review"
          ? "Review the direct answer"
          : "Answer the attribute question");
    div.append(h);
    const status = document.createElement("p");
    status.textContent =
      i < position ? "Saved call revealed" : "Saved call not yet revealed";
    div.append(status);
    if (i < position) {
      const reason = document.createElement("p");
      reason.className = "reason";
      reason.textContent = call.response.message.content;
      div.append(reason);
      const caution = document.createElement("p");
      caution.className = "small";
      caution.textContent =
        "Raw model output. Its explanation has not been fact-checked.";
      div.append(caution);
    }
    $("trace").append(div);
  });
  $("trace-status").textContent = ready
    ? position +
      " / " +
      calls.length +
      " saved calls revealed. Replay makes no new model requests."
    : "The fixed native inputs are shown while collection and reproduction finish.";
  $("raw").textContent = ready
    ? JSON.stringify(selected.model_calls, null, 2)
    : "No final saved model study is projected yet.";
  $("review").disabled = $("export").disabled = !ready;
  $("next").disabled = !ready || position >= calls.length;
  $("play").disabled =
    !ready ||
    position >= calls.length ||
    matchMedia("(prefers-reduced-motion: reduce)").matches;
  const url = new URL(location.href);
  url.searchParams.set("case", selected.id);
  url.searchParams.set("policy", policy);
  history.replaceState(null, "", url);
}
function step() {
  const calls = stages();
  if (position < calls.length) {
    position++;
    render();
  }
  if (position >= calls.length) stop();
}
function aggregate() {
  if (!study.summary) {
    $("finding").textContent =
      "The registered model study is collecting. No model finding is claimed yet.";
    $("study-status").textContent =
      "Native catalogue ready; model results pending completion, independent checks and fresh reproduction.";
    return;
  }
  const s = study.summary;
  const replication = study.reproduction;
  $("reproduction-detail").textContent =
    "The first collection was interrupted after 66 calls and recovered without replacing those calls. " +
    "Fresh collection: " +
    replication.raw_text_comparison.equal +
    " of 576 raw model responses identical; " +
    replication.policy_decision_comparison.equal +
    " of 768 original direct/existence/gate/review decisions identical. " +
    "Fresh gate-minus-review accuracy: " +
    replication.fresh_summary.primary_gate_minus_review_pp.toFixed(2) +
    " percentage points. Both runs are retained; no third run selected. All frozen files remained unchanged.";

  const sameExistence = study.cases.every(
    (c) => c.decisions.gate === c.decisions.existence,
  );
  $("finding").textContent =
    "The gate accepted " +
    s.metrics.gate.false_accepts +
    " absent names, but rejected " +
    s.metrics.gate.false_rejects +
    " real callables. Direct accuracy was " +
    (100 * s.metrics.direct.strict_balanced_accuracy).toFixed(2) +
    "% versus " +
    (100 * s.metrics.gate.strict_balanced_accuracy).toFixed(2) +
    "% for the gate." +
    (sameExistence
      ? " Existence-only decisions matched the gate with one call."
      : "");
  $("study-status").textContent =
    "Both collections independently checked. See reproduction details for any response or decision differences.";
  $("aggregate").replaceChildren();
  const text = document.createElement("p");
  text.className = "summary-line";
  text.textContent =
    "Registered gate minus self-review accuracy: " +
    s.primary_gate_minus_review_pp.toFixed(2) +
    " percentage points. Descriptive 95% module-bootstrap interval: [" +
    s.descriptive_module_bootstrap_95pct.map((x) => x.toFixed(2)).join(", ") +
    "] percentage points.";
  $("aggregate").append(text);
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 800 335");
  svg.setAttribute("role", "img");
  svg.setAttribute(
    "aria-label",
    "Strict availability accuracy: " +
      ["direct", "existence", "gate", "review"]
        .map(
          (a) =>
            labels[a] +
            " " +
            (100 * s.metrics[a].strict_balanced_accuracy).toFixed(2) +
            " percent",
        )
        .join("; "),
  );
  ["direct", "existence", "gate", "review"].forEach((arm, i) => {
    const y = 35 + i * 75,
      score = 100 * s.metrics[arm].strict_balanced_accuracy;
    const label = document.createElementNS(svg.namespaceURI, "text");
    label.setAttribute("x", "8");
    label.setAttribute("y", y + 20);
    label.setAttribute("fill", "currentColor");
    label.textContent = labels[arm];
    svg.append(label);
    const rect = document.createElementNS(svg.namespaceURI, "rect");
    rect.setAttribute("x", "180");
    rect.setAttribute("y", y);
    rect.setAttribute("width", Math.max(0, score * 4.8));
    rect.setAttribute("height", "32");
    rect.setAttribute("rx", "4");
    rect.setAttribute("fill", arm === "gate" ? "#934957" : "#365b78");
    svg.append(rect);
    const value = document.createElementNS(svg.namespaceURI, "text");
    value.setAttribute("x", 190 + score * 4.8);
    value.setAttribute("y", y + 22);
    value.setAttribute("fill", "currentColor");
    value.textContent = score.toFixed(2) + "%";
    svg.append(value);
  });
  $("aggregate").append(svg);
}
async function init() {
  stop();
  $("review").disabled = $("export").disabled = true;
  try {
    $("study-status").textContent = "Loading saved evidence…";
    const r = await fetch("study.json", { cache: "no-store" });
    if (!r.ok) throw Error("Study data returned HTTP " + r.status);
    study = await r.json();
    if (study.cases.length !== 192 || Object.keys(study.modules).length !== 16)
      throw Error("Incomplete study manifest");
    const params = new URL(location.href).searchParams;
    selected =
      study.cases.find((c) => c.id === params.get("case")) || study.cases[0];
    policy = Object.hasOwn(labels, params.get("policy"))
      ? params.get("policy")
      : "gate";
    position = 0;
    modules();
    listCases();
    render();
    aggregate();
    checkName();
    $("retry").hidden = true;
  } catch (e) {
    study = null;
    selected = null;
    $("study-status").textContent =
      e.message + ". Review and export are unavailable.";
    $("retry").hidden = false;
    $("lookup-status").textContent = "Catalogue unavailable";
    $("lookup-evidence").hidden = true;
    $("selected").hidden = true;
  }
  if (study) $("selected").hidden = false;
}
$("lookup-form").onsubmit = (e) => {
  e.preventDefault();
  checkName();
};
$("module-filter").onchange = $("case-filter").onchange = () => {
  stop();
  listCases();
};
document.querySelectorAll("[data-policy]").forEach(
  (b) =>
    (b.onclick = () => {
      stop();
      policy = b.dataset.policy;
      position = 0;
      render();
    }),
);
$("next").onclick = () => {
  stop();
  step();
};
$("reset").onclick = () => {
  stop();
  position = 0;
  render();
};
$("play").onclick = () => {
  if (timer) {
    stop();
    return;
  }
  $("play").textContent = "Pause";
  timer = setInterval(step, 850);
};
$("retry").onclick = init;
function openNote() {
  if (!selected?.decisions) return;
  stop();
  $("note-context").textContent = callableName(selected);
  $("note").value = noteText();
  $("ui-editor-modal").showModal();
  $("note").focus();
}
$("review").onclick = openNote;
$("save").onclick = (e) => {
  try {
    localStorage.setItem(noteKey(), $("note").value);
    $("export-status").textContent = "Note saved locally.";
  } catch {
    e.preventDefault();
    $("note-context").textContent =
      "Browser storage unavailable. Copy your note before closing.";
  }
};
$("export").onclick = () => {
  if (!selected?.decisions) return;
  stop();
  const payload = {
    schema: 1,
    case: selected,
    policy,
    cohort_sha256: study.cohort_sha256,
    note: noteText(),
    scope:
      "Pinned CPython3.12.12 callable presence; generated reasons unverified",
  };
  const blob = new Blob([JSON.stringify(payload, null, 2) + "\n"], {
      type: "application/json",
    }),
    url = URL.createObjectURL(blob),
    a = document.createElement("a");
  a.href = url;
  a.download = "api-attestation-" + selected.id + "-" + policy + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  $("export-status").textContent =
    "Exported the saved case, native truth, model calls, policy and note.";
};
$("text-size").onclick = () => {
  const large =
    document.documentElement.style.getPropertyValue("--font-scale") === "1.25";
  document.documentElement.style.setProperty(
    "--font-scale",
    large ? "1" : "1.25",
  );
  $("text-size").textContent = large ? "Larger text" : "Normal text";
};
$("theme").onclick = () => {
  document.body.classList.toggle("dark");
  $("theme").textContent = document.body.classList.contains("dark")
    ? "Light view"
    : "Dark view";
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
matchMedia("(prefers-reduced-motion: reduce)").addEventListener(
  "change",
  () => {
    stop();
    render();
  },
);
document.addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key === "e") {
    e.preventDefault();
    openNote();
  }
  if (e.key === "Escape") stop();
});
init();
