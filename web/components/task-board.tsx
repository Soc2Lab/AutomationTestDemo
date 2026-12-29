"use client";

import { useEffect, useRef, useState } from "react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import type { Task } from "@/lib/tasks";

export function TaskBoard() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const deletedIds = useRef<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [newTitle, setNewTitle] = useState("");
  const [addError, setAddError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editError, setEditError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const res = await fetch("/api/tasks");
      if (cancelled) return;
      if (res.status === 401) {
        window.location.assign("/login");
        return;
      }
      if (res.ok) {
        const loaded: Task[] = await res.json();
        if (cancelled) return;
        // Merge instead of replacing so tasks added/edited while this initial
        // request was in flight are not wiped out by a stale response.
        setTasks((prev) => {
          const byId = new Map<string, Task>();
          for (const task of loaded) {
            if (!deletedIds.current.has(task.id)) byId.set(task.id, task);
          }
          for (const task of prev) byId.set(task.id, task);
          return [...byId.values()].sort((a, b) =>
            a.createdAt.localeCompare(b.createdAt),
          );
        });
      }
      setLoading(false);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  async function handleLogout() {
    await fetch("/api/logout", { method: "POST" });
    window.location.assign("/login");
  }

  async function handleAdd(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (newTitle.trim() === "") {
      setAddError("Title is required");
      return;
    }
    const res = await fetch("/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: newTitle }),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setAddError(data.error ?? "Could not add task");
      return;
    }
    const created: Task = await res.json();
    setTasks((prev) => [...prev, created]);
    setNewTitle("");
    setAddError(null);
  }

  function startEdit(task: Task) {
    setEditingId(task.id);
    setEditTitle(task.title);
    setEditError(null);
  }

  function cancelEdit() {
    setEditingId(null);
    setEditError(null);
  }

  async function saveEdit(task: Task) {
    if (editTitle.trim() === "") {
      setEditError("Title is required");
      return;
    }
    const res = await fetch(`/api/tasks/${task.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: editTitle }),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setEditError(data.error ?? "Could not update task");
      return;
    }
    const updated: Task = await res.json();
    setTasks((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    setEditingId(null);
    setEditError(null);
  }

  async function deleteTask(id: string) {
    deletedIds.current.add(id);
    const res = await fetch(`/api/tasks/${id}`, { method: "DELETE" });
    if (!res.ok) {
      deletedIds.current.delete(id);
      return;
    }
    setTasks((prev) => prev.filter((t) => t.id !== id));
  }

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>My Tasks</CardTitle>
        <Button
          data-testid="logout-button"
          variant="outline"
          onClick={handleLogout}
        >
          Log Out
        </Button>
      </CardHeader>
      <CardContent className="space-y-4">
        <form onSubmit={handleAdd} className="flex gap-2">
          <Input
            data-testid="new-task-input"
            placeholder="What needs to be done?"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
          />
          <Button data-testid="add-task-button" type="submit">
            Add Task
          </Button>
        </form>
        {addError && (
          <Alert data-testid="task-error" variant="destructive">
            {addError}
          </Alert>
        )}

        {!loading && tasks.length === 0 && (
          <p data-testid="empty-state" className="text-sm text-muted-foreground">
            No tasks yet. Add your first task above.
          </p>
        )}

        <ul className="space-y-2">
          {tasks.map((task) => {
            const isEditing = editingId === task.id;
            return (
              <li
                key={task.id}
                data-testid="task-item"
                data-task-id={task.id}
                className="rounded-md border border-border p-3"
              >
                {isEditing ? (
                  <div className="space-y-2">
                    <div className="flex gap-2">
                      <Input
                        data-testid="edit-task-input"
                        value={editTitle}
                        onChange={(e) => setEditTitle(e.target.value)}
                      />
                      <Button
                        data-testid="save-task-button"
                        size="sm"
                        onClick={() => saveEdit(task)}
                      >
                        Save
                      </Button>
                      <Button
                        data-testid="cancel-edit-button"
                        variant="ghost"
                        size="sm"
                        onClick={cancelEdit}
                      >
                        Cancel
                      </Button>
                    </div>
                    {editError && (
                      <Alert data-testid="task-error" variant="destructive">
                        {editError}
                      </Alert>
                    )}
                  </div>
                ) : (
                  <div className="flex items-center justify-between gap-2">
                    <span data-testid="task-title">{task.title}</span>
                    <div className="flex gap-2">
                      <Button
                        data-testid="edit-task-button"
                        variant="ghost"
                        size="sm"
                        onClick={() => startEdit(task)}
                      >
                        Edit
                      </Button>
                      <Button
                        data-testid="delete-task-button"
                        variant="destructive"
                        size="sm"
                        onClick={() => deleteTask(task.id)}
                      >
                        Delete
                      </Button>
                    </div>
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      </CardContent>
    </Card>
  );
}
