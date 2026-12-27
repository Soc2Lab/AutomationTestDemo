import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { SESSION_COOKIE, hasValidSession } from "@/lib/auth";

export default async function Home() {
  const cookieStore = await cookies();
  if (!hasValidSession(cookieStore.get(SESSION_COOKIE)?.value)) {
    redirect("/login");
  }
  return <main className="p-8">Task Manager</main>;
}
