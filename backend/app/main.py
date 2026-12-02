from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

todos = [
    {"id": 1, "title": "Запустить minikube", "done": True},
    {"id": 2, "title": "Проверить self-healing в Kubernetes", "done": False},
]

HTML_PAGE = """
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <title>ToDo App — Kubernetes Lab 7</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 560px; margin: 40px auto; padding: 0 16px; background: #f6f8fa; }
    .card { background: #fff; padding: 24px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }
    h1 { margin-top: 0; font-size: 22px; }
    form { display: flex; gap: 8px; margin-bottom: 16px; }
    input { flex: 1; padding: 10px; border: 1px solid #d0d7de; border-radius: 8px; }
    button { padding: 10px 16px; border: none; border-radius: 8px; background: #0969da; color: #fff; cursor: pointer; }
    ul { list-style: none; padding: 0; margin: 0; }
    li { padding: 10px 12px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; }
    .meta { font-size: 12px; color: #57606a; margin-top: 12px; }
  </style>
</head>
<body>
  <div class="card">
    <h1>ToDo List (Kubernetes Backend)</h1>
    <form id="todo-form">
      <input id="title" placeholder="Новая задача..." required />
      <button type="submit">Добавить</button>
    </form>
    <ul id="list"></ul>
    <div class="meta">Health check: <a href="/health">/health</a> | API: <a href="/todos">/todos</a></div>
  </div>
  <script>
    async function loadTodos() {
      const res = await fetch('/todos');
      const items = await res.json();
      const ul = document.getElementById('list');
      ul.innerHTML = items.map(t => `<li><span>#${t.id} — ${t.title}</span><span>${t.done ? '✅' : '⏳'}</span></li>`).join('');
    }
    document.getElementById('todo-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const input = document.getElementById('title');
      await fetch('/todos', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({title: input.value})
      });
      input.value = '';
      loadTodos();
    });
    loadTodos();
  </script>
</body>
</html>
"""

@app.get("/")
def index():
    return render_template_string(HTML_PAGE)

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/todos")
def list_todos():
    return jsonify(todos)

@app.post("/todos")
def add_todo():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title is required"), 400
    todo = {"id": len(todos) + 1, "title": title, "done": False}
    todos.append(todo)
    return jsonify(todo), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
