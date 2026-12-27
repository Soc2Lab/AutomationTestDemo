import { cookies } from "next/headers";
import { NextResponse } from "next/server";

import { SESSION_COOKIE, hasValidSession } from "@/lib/auth";
import { deleteTask, normalizeTitle, updateTask } from "@/lib/tasks";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

async function isAuthorized(): Promise<boolean> {
  const cookieStore = await cookies();
  return hasValidSession(cookieStore.get(SESSION_COOKIE)?.value);
}

export async function PUT(
  req: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  if (!(await isAuthorized())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  const { id } = await params;
  let body: { title?: unknown };
  try {
    body = await req.json();
  } catch {
    body = {};
  }
  const title = normalizeTitle(body.title);
  if (title === null) {
    return NextResponse.json({ error: "Title is required" }, { status: 400 });
  }
  const updated = await updateTask(id, title);
  if (!updated) {
    return NextResponse.json({ error: "Task not found" }, { status: 404 });
  }
  return NextResponse.json(updated);
}

export async function DELETE(
  _req: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  if (!(await isAuthorized())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  const { id } = await params;
  const deleted = await deleteTask(id);
  if (!deleted) {
    return NextResponse.json({ error: "Task not found" }, { status: 404 });
  }
  return NextResponse.json({ ok: true });
}
