import { NextResponse } from "next/server";

import {
  DEMO_PASSWORD,
  DEMO_USERNAME,
  SESSION_COOKIE,
  SESSION_VALUE,
} from "@/lib/auth";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: Request) {
  let body: { username?: unknown; password?: unknown };
  try {
    body = await req.json();
  } catch {
    body = {};
  }
  if (body.username === DEMO_USERNAME && body.password === DEMO_PASSWORD) {
    const res = NextResponse.json({ ok: true });
    res.cookies.set(SESSION_COOKIE, SESSION_VALUE, {
      httpOnly: true,
      sameSite: "lax",
      path: "/",
    });
    return res;
  }
  return NextResponse.json(
    { error: "Invalid username or password" },
    { status: 401 }
  );
}
