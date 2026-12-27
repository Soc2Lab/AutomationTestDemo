import type { Metadata } from "next";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { LoginForm } from "@/components/login-form";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { SESSION_COOKIE, hasValidSession } from "@/lib/auth";

export const metadata: Metadata = { title: "Sign in - Task Manager" };

export default async function LoginPage() {
  const cookieStore = await cookies();
  if (hasValidSession(cookieStore.get(SESSION_COOKIE)?.value)) {
    redirect("/");
  }
  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle>Sign in</CardTitle>
        </CardHeader>
        <CardContent>
          <LoginForm />
        </CardContent>
      </Card>
    </main>
  );
}
