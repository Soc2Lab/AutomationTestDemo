import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { TaskBoard } from "@/components/task-board";
import { SESSION_COOKIE, hasValidSession } from "@/lib/auth";

export default async function Home() {
  const cookieStore = await cookies();
  if (!hasValidSession(cookieStore.get(SESSION_COOKIE)?.value)) {
    redirect("/login");
  }
  return (
    <main className="mx-auto max-w-2xl p-6">
      <TaskBoard />
    </main>
  );
}
