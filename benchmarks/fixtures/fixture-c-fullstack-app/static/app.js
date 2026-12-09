export async function submitTask(baseUrl, title, dueDate = '') {
  const res = await fetch(`${baseUrl}/api/tasks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, due_date: dueDate }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || `HTTP ${res.status}`);
  }
  return data.task;
}

export async function approveTask(baseUrl, id) {
  const res = await fetch(`${baseUrl}/api/tasks/${id}/approve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: '{}',
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || `HTTP ${res.status}`);
  }
  return data.task;
}

export async function loadTasks(baseUrl) {
  const res = await fetch(`${baseUrl}/api/tasks`);
  const data = await res.json();
  return data.tasks || [];
}

export function renderTaskList(tasks) {
  return tasks
    .map((t) => `<li class="task-item">${t.title} [${t.due_date || 'none'}] (${t.approved ? 'approved' : 'pending'})</li>`)
    .join('\n');
}
