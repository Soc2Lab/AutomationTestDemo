export const SESSION_COOKIE = "session";
export const SESSION_VALUE = "demo";
export const DEMO_USERNAME = "demo";
export const DEMO_PASSWORD = "demo123";

export function hasValidSession(cookieValue: string | undefined): boolean {
  return cookieValue === SESSION_VALUE;
}
