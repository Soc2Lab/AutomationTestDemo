import { cookies } from "next/headers";
import { NextResponse } from "next/server";

import { SESSION_COOKIE, hasValidSession } from "@/lib/auth";
import { createTask, normalizeTitle, readTasks } from "@/lib/tasks";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

async function isAuthorized(): Promise<boolean> {
  const cookieStore = await cookies();
  return hasValidSession(cookieStore.get(SESSION_COOKIE)?.value);
}

export async function GET() {
  if (!(await isAuthorized())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  return NextResponse.json(await readTasks());
}

export async function POST(req: Request) {
  if (!(await isAuthorized())) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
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
  return NextResponse.json(await createTask(title), { status: 201 });
}
