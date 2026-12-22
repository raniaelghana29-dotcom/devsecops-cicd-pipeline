"use strict";

const apiStatus = document.getElementById("api-status");
const form = document.getElementById("task-form");
const feedback = document.getElementById("form-feedback");
const tasksList = document.getElementById("tasks-list");
const filterSeverity = document.getElementById("filter-severity");

const statTotal = document.getElementById("stat-total");
const statCritical = document.getElementById("stat-critical");
const statHigh = document.getElementById("stat-high");
const statResolved = document.getElementById("stat-resolved");

function showFeedback(message, isError = false) {
  feedback.textContent = message;
  feedback.classList.toggle("err", isError);
}

async function checkHealth() {
  try {
    const res = await fetch("/health");
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    apiStatus.textContent = `API : OK (v${data.version})`;
    apiStatus.classList.add("ok");
    apiStatus.classList.remove("err");
  } catch {
    apiStatus.textContent = "API : indisponible";
    apiStatus.classList.add("err");
    apiStatus.classList.remove("ok");
  }
}

async function loadStats() {
  const res = await fetch("/api/stats");
  if (!res.ok) return;
  const stats = await res.json();
  statTotal.textContent = String(stats.total ?? 0);
  statCritical.textContent = String(stats.by_severity?.critical ?? 0);
  statHigh.textContent = String(stats.by_severity?.high ?? 0);
  statResolved.textContent = String(stats.by_status?.resolved ?? 0);
}

function buildTaskElement(task) {
  const item = document.createElement("article");
  item.className = "task-item";

  const main = document.createElement("div");
  main.className = "task-main";

  const title = document.createElement("p");
  title.className = "task-title";
  title.textContent = task.title;

  const desc = document.createElement("p");
  desc.className = "task-desc";
  desc.textContent = task.description || "Aucune description.";

  const meta = document.createElement("div");
  meta.className = "task-meta";

  const sevBadge = document.createElement("span");
  sevBadge.className = `badge badge-${task.severity}`;
  sevBadge.textContent = task.severity;

  const statusBadge = document.createElement("span");
  statusBadge.className = "badge badge-status";
  statusBadge.textContent = task.status;

  meta.append(sevBadge, statusBadge);
  main.append(title, desc, meta);

  const actions = document.createElement("div");
  actions.className = "task-actions";

  if (task.status !== "resolved") {
    const resolveBtn = document.createElement("button");
    resolveBtn.type = "button";
    resolveBtn.className = "btn-ghost";
    resolveBtn.textContent = "Résoudre";
    resolveBtn.addEventListener("click", () => updateStatus(task.id, "resolved"));
    actions.appendChild(resolveBtn);
  }

  const delBtn = document.createElement("button");
  delBtn.type = "button";
  delBtn.className = "btn-danger";
  delBtn.textContent = "Supprimer";
  delBtn.addEventListener("click", () => deleteTask(task.id));
  actions.appendChild(delBtn);

  item.append(main, actions);
  return item;
}

async function loadTasks() {
  const sev = filterSeverity.value;
  const query = sev ? `?severity=${encodeURIComponent(sev)}` : "";
  const res = await fetch(`/api/tasks${query}`);
  if (!res.ok) {
    tasksList.textContent = "Impossible de charger les tâches.";
    return;
  }
  const tasks = await res.json();
  tasksList.replaceChildren();

  if (tasks.length === 0) {
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = "Aucune tâche enregistrée pour le moment.";
    tasksList.appendChild(empty);
    return;
  }

  for (const task of tasks) {
    tasksList.appendChild(buildTaskElement(task));
  }
}

async function refreshAll() {
  await Promise.all([loadStats(), loadTasks()]);
}

async function updateStatus(id, newStatus) {
  const res = await fetch(`/api/tasks/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: newStatus }),
  });
  if (!res.ok) {
    showFeedback("Échec de la mise à jour.", true);
    return;
  }
  showFeedback("Tâche mise à jour.");
  await refreshAll();
}

async function deleteTask(id) {
  const res = await fetch(`/api/tasks/${id}`, { method: "DELETE" });
  if (!res.ok) {
    showFeedback("Échec de la suppression.", true);
    return;
  }
  showFeedback("Tâche supprimée.");
  await refreshAll();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    title: form.title.value.trim(),
    description: form.description.value.trim(),
    severity: form.severity.value,
  };

  try {
    const res = await fetch("/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      showFeedback("Vérifiez les champs saisis (titre min. 3 caractères).", true);
      return;
    }
    form.reset();
    showFeedback("Tâche ajoutée avec succès.");
    await refreshAll();
  } catch {
    showFeedback("Erreur réseau lors de la création.", true);
  }
});

filterSeverity.addEventListener("change", loadTasks);

checkHealth();
refreshAll();
