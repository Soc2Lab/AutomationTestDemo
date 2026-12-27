# Web demo Next.js + UI test Katalon — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dựng web quản lý công việc bằng Next.js (đăng nhập + thêm/sửa/xóa task) và bộ UI test Katalon Studio 11.8 chạy được bằng GUI hoặc dòng lệnh, theo đúng stack Opal Align.

**Architecture:** `web/` là app Next.js 15 App Router (TypeScript, Tailwind 3, component kiểu shadcn/ui), dữ liệu task lưu file JSON, phiên đăng nhập bằng cookie httpOnly. `test-automation/TaskManager/` là project Katalon Studio 11.8 (Groovy `WebUI.*`, Object Repository `.rs`, Test Case `.tc`, Test Suite `.ts`, Profiles `.glbl`) trỏ vào `baseUrl` khai báo trong profile. Web và test giao tiếp qua hợp đồng `data-testid` cố định.

**Tech Stack:** Next.js 15.5, React 19, TypeScript 5.9, Tailwind CSS 3.4, class-variance-authority/clsx/tailwind-merge, pnpm (qua `corepack pnpm`), Katalon Studio 11.8 (`katalon.exe`), Chrome.

**Spec:** `docs/superpowers/specs/2026-12-27-nextjs-katalon-demo-design.md`

## Global Constraints

- Mọi lệnh pnpm chạy bằng `corepack pnpm` (pnpm không có trong PATH). Node 24.18.
- Web demo: tiếng Anh, cổng mặc định 3000 (đổi bằng `PORT`), dữ liệu ở `DATA_FILE` (mặc định `web/data/tasks.json`).
- Tài khoản demo: username `demo`, password `demo123`.
- Không hardcode địa chỉ web trong script Katalon — dùng `GlobalVariable.baseUrl`.
- Selector test dùng `data-testid`, không dùng chữ hiển thị/class CSS.
- Không làm workflow GitHub Actions, Docker, database (ngoài phạm vi).
- Thư mục gốc chưa là git repo → Task 1 khởi tạo git repo local (không push).
- Thông báo lỗi cố định: đăng nhập sai `Invalid username or password`; tiêu đề rỗng `Title is required`; danh sách rỗng `No tasks yet. Add your first task above.`.

Hợp đồng `data-testid` (không được đổi tên):

| Màn | testid |
|---|---|
| /login | `login-username`, `login-password`, `login-button`, `login-error` |
| / | `logout-button`, `new-task-input`, `add-task-button`, `task-error`, `empty-state` |
| mỗi dòng task | `task-item` (kèm `data-task-id`), `task-title`, `edit-task-button`, `delete-task-button` |
| dòng task khi sửa | `edit-task-input`, `save-task-button`, `cancel-edit-button` |

## Review Focus

- Mở `/` khi đã đăng nhập nhưng cookie bị sửa thành giá trị khác `demo` → vẫn phải coi là chưa đăng nhập, chuyển về `/login`. (test trong Task 2 + case 3)
- Tiêu đề task chỉ gồm dấu cách → bị coi là rỗng, báo `Title is required`, không tạo task. (test trong Task 2 + case 5)
- Sửa task giữ tiêu đề rỗng hoặc dấu cách → báo `Title is required`, task cũ giữ nguyên. (test trong Task 2)
- Gọi API task khi chưa đăng nhập hoặc với cookie sai → 401, không đọc/ghi dữ liệu. (test trong Task 2)
- File dữ liệu chưa tồn tại (lần chạy đầu, `DATA_FILE` trỏ thư mục mới) → trả danh sách rỗng, tự tạo file khi thêm task, không lỗi 500. (test trong Task 2)

---

### Task 1: Khởi tạo git repo và khung Next.js trong `web/`

**Files:**
- Create: `.gitignore` (gốc)
- Create: `web/package.json`, `web/next.config.ts`, `web/tsconfig.json`, `web/postcss.config.mjs`, `web/tailwind.config.ts`, `web/next-env.d.ts` (do next build sinh, không sửa tay), `web/.gitignore`
- Create: `web/app/layout.tsx`, `web/app/globals.css`, `web/app/page.tsx` (tạm), `web/lib/utils.ts`
- Create: `web/components/ui/button.tsx`, `web/components/ui/input.tsx`, `web/components/ui/card.tsx`, `web/components/ui/alert.tsx`
- Create: `web/data/.gitkeep`

**Interfaces:**
- Produces: `cn(...inputs: ClassValue[]): string` trong `web/lib/utils.ts`; các component UI `Button` (props `variant?: 'default' | 'outline' | 'destructive' | 'ghost'`, `size?: 'default' | 'sm'`, còn lại như `<button>`), `Input`, `Card` (`Card`, `CardHeader`, `CardTitle`, `CardContent`), `Alert` (props `variant?: 'default' | 'destructive'`). Tất cả nhận và truyền tiếp `data-testid` qua props.

- [ ] **Step 1: Khởi tạo git repo**

```bash
cd "C:/Users/quynv/Desktop/Automation-Testing"
git init
```
Tạo `.gitignore` gốc:
```
node_modules/
.next/
```

- [ ] **Step 2: Viết `web/package.json` và cấu hình**

`web/package.json` (tên gói `task-manager`, phiên bản giống `FrontEnd` tham chiếu):
```json
{
  "name": "task-manager",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev --turbo",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "class-variance-authority": "^0.7.1",
    "clsx": "^2.1.1",
    "next": "^15.5.22",
    "react": "^19.1.1",
    "react-dom": "^19.1.1",
    "tailwind-merge": "^2.6.0"
  },
  "devDependencies": {
    "@types/node": "^22.18.6",
    "@types/react": "^19.1.13",
    "@types/react-dom": "^19.1.9",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.5.6",
    "tailwindcss": "^3.4.17",
    "typescript": "^5.9.2"
  }
}
```
`web/next.config.ts`: `const nextConfig = {}; export default nextConfig;`
`web/tsconfig.json`: chuẩn Next.js (`target ES2017`, `lib ["dom","dom.iterable","esnext"]`, `strict true`, `plugins [{name:"next"}]`, `paths {"@/*":["./*"]}`, `include ["next-env.d.ts","**/*.ts","**/*.tsx",".next/types/**/*.ts"]`, `exclude ["node_modules"]`).
`web/postcss.config.mjs`: `export default { plugins: { tailwindcss: {}, autoprefixer: {} } };`
`web/tailwind.config.ts`: `content: ['./app/**/*.{ts,tsx}','./components/**/*.{ts,tsx}']`, theme extend colors dùng biến CSS kiểu shadcn (`background`, `foreground`, `primary`, `muted`, `destructive`, `border`, `card`).
`web/globals.css`: `@tailwind base; @tailwind components; @tailwind utilities;` + `:root` khai báo biến màu HSL (nền trắng, chữ gần đen, primary xanh đậm, destructive đỏ) và `body { @apply bg-background text-foreground; }`.
`web/.gitignore`: `.next/`, `node_modules/`, `data/tasks.json`, `*.tsbuildinfo`.

- [ ] **Step 3: Viết `web/lib/utils.ts` và các component UI kiểu shadcn**

`web/lib/utils.ts`:
```ts
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"
export function cn(...inputs: ClassValue[]) { return twMerge(clsx(inputs)) }
```
`web/components/ui/button.tsx`: dùng `cva` như chuẩn shadcn (variant default/outline/destructive/ghost, size default/sm), `React.forwardRef<HTMLButtonElement, ButtonProps>`, truyền `...props`.
`web/components/ui/input.tsx`: `React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>`, class chuẩn shadcn.
`web/components/ui/card.tsx`: `Card`, `CardHeader`, `CardTitle`, `CardContent` — div đơn giản với class Tailwind.
`web/components/ui/alert.tsx`: `Alert` với `variant` (`destructive` → chữ đỏ, nền đỏ nhạt), `role="alert"` mặc định, truyền `...props` (để `data-testid` đi qua).

- [ ] **Step 4: `layout.tsx`, trang tạm, cài và build**

`web/app/layout.tsx`: export `metadata = { title: "Task Manager", description: "Demo task manager" }`; `<html lang="en"><body>{children}</body></html>`.
`web/app/page.tsx` tạm: `export default function Home() { return <main className="p-8">Task Manager</main> }`.
Tạo `web/data/.gitkeep`.

Chạy:
```bash
cd "C:/Users/quynv/Desktop/Automation-Testing/web"
corepack pnpm install
corepack pnpm build
```
Expected: build thành công, không lỗi TypeScript.

- [ ] **Step 5: Commit**

```bash
cd "C:/Users/quynv/Desktop/Automation-Testing"
git add .gitignore Requiment.md docs web
git commit -m "chore: scaffold Next.js demo web"
```

---

### Task 2: Lớp dữ liệu, phiên đăng nhập và API routes

**Files:**
- Create: `web/lib/tasks.ts`
- Create: `web/lib/auth.ts`
- Create: `web/app/api/login/route.ts`, `web/app/api/logout/route.ts`, `web/app/api/tasks/route.ts`, `web/app/api/tasks/[id]/route.ts`

**Interfaces:**
- Produces (`web/lib/tasks.ts`):
  - `export type Task = { id: string; title: string; createdAt: string }`
  - `export function getDataFile(): string` — `process.env.DATA_FILE` hoặc `path.join(process.cwd(), "data", "tasks.json")`
  - `export async function readTasks(): Promise<Task[]>` — file chưa có → `[]`
  - `export async function writeTasks(tasks: Task[]): Promise<void>` — tự tạo thư mục cha
  - `export async function createTask(title: string): Promise<Task>` — `id = crypto.randomUUID()`, `createdAt = new Date().toISOString()`, append cuối mảng
  - `export async function updateTask(id: string, title: string): Promise<Task | null>` — không có id → `null`
  - `export async function deleteTask(id: string): Promise<boolean>`
  - `export function normalizeTitle(title: unknown): string | null` — trim; không phải string hoặc rỗng → `null`
  - `readTasks` trả về sắp xếp theo `createdAt` tăng dần.
- Produces (`web/lib/auth.ts`):
  - `export const SESSION_COOKIE = "session"`, `export const SESSION_VALUE = "demo"`, `export const DEMO_USERNAME = "demo"`, `export const DEMO_PASSWORD = "demo123"`
  - `export function hasValidSession(cookieValue: string | undefined): boolean` — chỉ `true` khi đúng `SESSION_VALUE`
- API:
  - `POST /api/login` body `{ username, password }` → đúng: 200 `{ ok: true }` + `Set-Cookie: session=demo; HttpOnly; SameSite=Lax; Path=/`; sai: 401 `{ error: "Invalid username or password" }`
  - `POST /api/logout` → 200 `{ ok: true }`, xóa cookie
  - `GET /api/tasks` → 401 `{ error: "Unauthorized" }` nếu cookie không hợp lệ; 200 `Task[]`
  - `POST /api/tasks` body `{ title }` → 401; 400 `{ error: "Title is required" }`; 201 `Task`
  - `PUT /api/tasks/[id]` body `{ title }` → 401; 400 `Title is required`; 404 `{ error: "Task not found" }`; 200 `Task`
  - `DELETE /api/tasks/[id]` → 401; 404; 200 `{ ok: true }`

- [ ] **Step 1: Viết `web/lib/auth.ts` và `web/lib/tasks.ts`**

Trong route luôn lấy cookie bằng `const cookieStore = await cookies()` (Next 15, `next/headers`) và kiểm tra `hasValidSession(cookieStore.get(SESSION_COOKIE)?.value)`.
`readTasks`/`writeTasks` dùng `node:fs/promises`; `readTasks` bắt lỗi `ENOENT` → `[]`; `writeTasks` ghi qua file tạm cùng thư mục rồi `rename` để tránh file ghi dở. Các route khai báo `export const runtime = "nodejs"` và `export const dynamic = "force-dynamic"`.

- [ ] **Step 2: Viết 4 route files**

`app/api/login/route.ts`: so sánh `username === DEMO_USERNAME && password === DEMO_PASSWORD`; đặt cookie qua `NextResponse.json(...)` rồi `response.cookies.set(SESSION_COOKIE, SESSION_VALUE, { httpOnly: true, sameSite: "lax", path: "/" })`.
`app/api/logout/route.ts`: `response.cookies.set(SESSION_COOKIE, "", { httpOnly: true, sameSite: "lax", path: "/", maxAge: 0 })`.
`app/api/tasks/[id]/route.ts`: chữ ký Next 15 — `export async function PUT(req: NextRequest, { params }: { params: Promise<{ id: string }> })` rồi `const { id } = await params`.

- [ ] **Step 3: Kiểm chứng API bằng curl**

Build và chạy nền với file dữ liệu tạm:
```bash
cd "C:/Users/quynv/Desktop/Automation-Testing/web"
corepack pnpm build
DATA_FILE="C:/Users/quynv/AppData/Local/Temp/tm-api-check/tasks.json" PORT=3100 corepack pnpm start &
```
(rồi chạy `curl`, dùng `-c /tmp/tm-cookies.txt` cho phiên đăng nhập). Kỳ vọng từng lệnh:
- `curl -s -o /dev/null -w "%{http_code}" http://localhost:3100/api/tasks` → `401` (chưa đăng nhập)
- `curl -s -o /dev/null -w "%{http_code}" -H "Cookie: session=wrong" http://localhost:3100/api/tasks` → `401` (cookie sai)
- `curl -s -w "\n%{http_code}" -X POST -H "Content-Type: application/json" -d '{"username":"demo","password":"wrong"}' http://localhost:3100/api/login` → `{"error":"Invalid username or password"}` + `401`
- `curl -s -c /tmp/tm-cookies.txt -X POST -H "Content-Type: application/json" -d '{"username":"demo","password":"demo123"}' http://localhost:3100/api/login` → `{"ok":true}`
- `curl -s -b /tmp/tm-cookies.txt http://localhost:3100/api/tasks` → `[]` (file chưa có)
- `curl -s -w "\n%{http_code}" -b /tmp/tm-cookies.txt -H "Content-Type: application/json" -d '{"title":"   "}' http://localhost:3100/api/tasks` → `{"error":"Title is required"}` + `400`
- `curl -s -b /tmp/tm-cookies.txt -H "Content-Type: application/json" -d '{"title":"First task"}' http://localhost:3100/api/tasks` → `{"id":"...","title":"First task","createdAt":"..."}`; lấy `id` rồi:
  - `PUT /api/tasks/<id>` với `{"title":"   "}` → `400` `Title is required`
  - `PUT /api/tasks/<id>` với `{"title":"Updated"}` → `200` title `Updated`
  - `DELETE /api/tasks/<id>` → `200` `{"ok":true}`; `PUT` lại id đó → `404`
- Dừng server nền sau khi kiểm tra.

- [ ] **Step 4: Commit**

```bash
git add web/lib web/app/api
git commit -m "feat(web): task storage, session helpers and API routes"
```

---

### Task 3: Trang đăng nhập, chặn truy cập và đăng xuất ở tầng trang

**Files:**
- Modify: `web/app/page.tsx`
- Create: `web/app/login/page.tsx`, `web/components/login-form.tsx`

**Interfaces:**
- Consumes: `SESSION_COOKIE`, `hasValidSession`, `DEMO_USERNAME` từ `@/lib/auth`.
- Produces: `LoginForm` client component (`"use client"`) không cần props; dùng `useRouter` từ `next/navigation`.

- [ ] **Step 1: `web/app/login/page.tsx`**

Server component: `const cookieStore = await cookies()`; nếu `hasValidSession(...)` → `redirect("/")`; ngược lại render `<main className="...">` chứa `Card` với `CardTitle` "Sign in" và `<LoginForm />`. Xuất `metadata = { title: "Sign in - Task Manager" }`.

- [ ] **Step 2: `web/components/login-form.tsx`**

Client component, state `username`, `password`, `error`. Form:
- `<Input data-testid="login-username" name="username" autoComplete="username" ... />`
- `<Input data-testid="login-password" type="password" name="password" autoComplete="current-password" ... />`
- `<Button data-testid="login-button" type="submit" className="w-full">Log In</Button>`
- khi `error`: `<Alert data-testid="login-error" variant="destructive">{error}</Alert>`

Submit: `fetch("/api/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ username, password }) })`; nếu `res.ok` → `router.push("/")` và `router.refresh()`; không → `setError((await res.json()).error ?? "Invalid username or password")`.

- [ ] **Step 3: `web/app/page.tsx`**

Server component: đọc cookie; không hợp lệ → `redirect("/login")`; hợp lệ → render trang task (tạm thời chỉ `<main>` có tiêu đề; Task 4 thay bằng `TaskBoard`).

- [ ] **Step 4: Build và kiểm tra chuyển hướng**

```bash
corepack pnpm build
PORT=3100 corepack pnpm start &
curl -s -o /dev/null -w "%{http_code} %{redirect_url}\n" http://localhost:3100/          # 307 .../login
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3100/login                    # 200
curl -s -o /dev/null -w "%{http_code}\n" -H "Cookie: session=demo" http://localhost:3100/   # 200
curl -s -o /dev/null -w "%{http_code} %{redirect_url}\n" -H "Cookie: session=wrong" http://localhost:3100/  # 307 .../login
curl -s http://localhost:3100/login | grep -o 'data-testid="[a-z-]*"'                   # login-username, login-password, login-button
```
Dừng server nền.

- [ ] **Step 5: Commit**

```bash
git add web/app web/components
git commit -m "feat(web): login page with session guard"
```

---

### Task 4: Trang quản lý task (TaskBoard)

**Files:**
- Modify: `web/app/page.tsx`
- Create: `web/components/task-board.tsx`

**Interfaces:**
- Consumes: API ở Task 2; `Button`, `Input`, `Card`, `Alert`.
- Produces: `TaskBoard` client component không cần props; khi mount gọi `GET /api/tasks`.

- [ ] **Step 1: Viết `web/components/task-board.tsx`**

`"use client"`. State: `tasks: Task[]`, `loading`, `newTitle`, `addError`, `editingId: string | null`, `editTitle`, `editError`, `loggingOut`.

Header: tiêu đề "My Tasks" + `<Button data-testid="logout-button" variant="outline" onClick={handleLogout}>Log Out</Button>`; `handleLogout` gọi `POST /api/logout` rồi `router.push("/login")` + `router.refresh()`.

Form thêm (dùng state `newTitle`; khi `newTitle.trim() === ""` thì `setAddError("Title is required")` và không gọi API; ngược lại `POST /api/tasks`, thành công thêm task vào cuối `tasks`, xóa `newTitle` + `addError`):
- `<Input data-testid="new-task-input" placeholder="What needs to be done?" value={newTitle} onChange={...} />`
- `<Button data-testid="add-task-button" type="submit">Add Task</Button>`
- khi `addError`: `<Alert data-testid="task-error" variant="destructive">{addError}</Alert>`

Danh sách `<ul>`: mỗi task `<li data-testid="task-item" data-task-id={task.id}>`.
- Không đang sửa task này: `<span data-testid="task-title">{task.title}</span>`, `<Button data-testid="edit-task-button" variant="ghost" size="sm">Edit</Button>`, `<Button data-testid="delete-task-button" variant="destructive" size="sm">Delete</Button>`.
- Đang sửa (`editingId === task.id`): `<Input data-testid="edit-task-input" value={editTitle} />`, `<Button data-testid="save-task-button" size="sm">Save</Button>`, `<Button data-testid="cancel-edit-button" variant="ghost" size="sm">Cancel</Button>`.

Hành vi sửa: Edit → đặt `editingId`, `editTitle = task.title`, `editError = null`. Save → nếu `editTitle.trim() === ""` → `setEditError("Title is required")`, vẫn ở chế độ sửa; ngược lại `PUT /api/tasks/${id}`, thành công cập nhật task trong `tasks`, thoát chế độ sửa. Cancel → thoát chế độ sửa, xóa `editError`. Hiển thị `editError` bằng `<Alert data-testid="task-error" variant="destructive">` ngay trong dòng đang sửa (cùng testid với lỗi thêm — tại một thời điểm chỉ có một trong hai hiển thị).

Xóa: `DELETE /api/tasks/${id}` → lọc task khỏi `tasks`.

Rỗng: khi `!loading && tasks.length === 0` → `<p data-testid="empty-state" className="text-muted-foreground">No tasks yet. Add your first task above.</p>`.

Tải ban đầu: `useEffect` gọi `fetch("/api/tasks")`; nếu `res.status === 401` → `router.push("/login")`; nếu ok → `setTasks(data)`; luôn `setLoading(false)`.

- [ ] **Step 2: `web/app/page.tsx` render `TaskBoard`**

Server component: đọc cookie, không hợp lệ → `redirect("/login")`; hợp lệ → `<main className="mx-auto max-w-2xl p-6"><TaskBoard /></main>`.

- [ ] **Step 3: Build và kiểm tra HTML có đủ testid**

```bash
corepack pnpm build
PORT=3100 corepack pnpm start &
curl -s -H "Cookie: session=demo" http://localhost:3100/ | grep -o 'data-testid="[a-z-]*"' | sort -u
```
Expected tối thiểu: `logout-button`, `new-task-input`, `add-task-button` (các testid khác xuất hiện sau khi trình duyệt chạy JS — Task 6–7 kiểm bằng Katalon). Dừng server nền.

- [ ] **Step 4: Commit**

```bash
git add web/app/page.tsx web/components/task-board.tsx
git commit -m "feat(web): task board with add, edit, delete and logout"
```

---

### Task 5: Khung project Katalon + Profiles + Keywords + Object Repository

**Files:**
- Create: `test-automation/TaskManager/` — sao chép từ mẫu `D:/Repositories/Opalalign - SOC2/Projects/TestAutomation/OA/`: `build.gradle`, `console.properties`, `.gitignore`, `settings/`, `Include/config/log.properties`
- Create: `test-automation/TaskManager/TaskManager.prj`
- Create: `test-automation/TaskManager/Profiles/default.glbl`
- Create: `test-automation/TaskManager/Keywords/TaskKeywords.groovy`
- Create: `test-automation/TaskManager/Object Repository/Page_Login/{input_Username,input_Password,button_Login,text_LoginError}.rs`
- Create: `test-automation/TaskManager/Object Repository/Page_Tasks/{input_NewTask,button_AddTask,text_TaskError,button_Logout,text_EmptyState}.rs`

**Interfaces:**
- Produces `GlobalVariable.baseUrl` (`'http://localhost:3000'`), `GlobalVariable.username` (`'demo'`), `GlobalVariable.password` (`'demo123'`).
- Produces keyword class `TaskKeywords` (gọi qua `CustomKeywords.'TaskKeywords.<method>'`):
  - `TestObject makeObject(String xpath)`
  - `TestObject taskItem(String title)` — xpath `//*[@data-testid='task-item'][.//*[@data-testid='task-title' and normalize-space()='<title>']]`
  - `TestObject taskControl(String title, String testId)` — xpath của `taskItem(title)` + `//*[@data-testid='<testId>']`
  - `String uniqueTitle(String prefix)` — `"<prefix> <System.currentTimeMillis()>"`
  - `void openLoginPage()` — `openBrowser('')`, mở `baseUrl + '/login'`, chờ `Page_Login/input_Username` hiển thị (timeout 10s)
  - `void login(String username, String password)` — điền form, bấm `Page_Login/button_Login`, chờ `Page_Tasks/button_Logout` hiển thị (10s)
  - `void addTask(String title)` — điền `Page_Tasks/input_NewTask`, bấm `Page_Tasks/button_AddTask`, chờ `taskItem(title)` hiển thị (10s)
  - `void deleteTask(String title)` — bấm `taskControl(title, 'delete-task-button')`, chờ `taskItem(title)` biến mất (10s)

- [ ] **Step 1: Chuẩn bị thư mục project**

Sao chép các file khung từ `OA/` nói trên sang `test-automation/TaskManager/` (không copy `Scripts`, `Test Cases`, `Object Repository`, `Profiles`, `OA.prj`, `.settings`). Tạo `TaskManager.prj` theo mẫu `OA.prj` với `<name>TaskManager</name>`, UUID mới cho `<UUID>`, `<projectFileLocation>C:\Users\quynv\Desktop\Automation-Testing\test-automation\TaskManager\TaskManager.prj</projectFileLocation>`, giữ nguyên phần `sourceContent` và các thẻ khác.

- [ ] **Step 2: `Profiles/default.glbl`**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<GlobalVariableEntities>
   <description></description>
   <name>default</name>
   <tag></tag>
   <defaultProfile>true</defaultProfile>
   <globalVariable>
      <defaultValue>'http://localhost:3000'</defaultValue>
      <description>Base URL of the web under test</description>
      <id>11111111-1111-4111-8111-111111111111</id>
      <masked>false</masked>
      <name>baseUrl</name>
   </globalVariable>
   <globalVariable>
      <defaultValue>'demo'</defaultValue>
      <description>Demo account username</description>
      <id>22222222-2222-4222-8222-222222222222</id>
      <masked>false</masked>
      <name>username</name>
   </globalVariable>
   <globalVariable>
      <defaultValue>'demo123'</defaultValue>
      <description>Demo account password</description>
      <id>33333333-3333-4333-8333-333333333333</id>
      <masked>false</masked>
      <name>password</name>
   </globalVariable>
</GlobalVariableEntities>
```

- [ ] **Step 3: Object Repository `.rs`**

Mỗi file theo mẫu sau (thay `NAME`, `TESTID`, GUID bằng UUID ngẫu nhiên khác nhau):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<WebElementEntity>
   <description></description>
   <name>NAME</name>
   <tag></tag>
   <elementGuidId>GUID</elementGuidId>
   <selectorCollection>
      <entry>
         <key>BASIC</key>
         <value>//*[@data-testid = 'TESTID']</value>
      </entry>
      <entry>
         <key>XPATH</key>
         <value>//*[@data-testid = 'TESTID']</value>
      </entry>
   </selectorCollection>
   <selectorMethod>XPATH</selectorMethod>
   <smartLocatorEnabled>false</smartLocatorEnabled>
   <useRalativeImagePath>false</useRalativeImagePath>
   <webElementProperties>
      <isSelected>true</isSelected>
      <matchCondition>equals</matchCondition>
      <name>data-testid</name>
      <type>Main</type>
      <value>TESTID</value>
      <webElementGuid>GUID</webElementGuid>
   </webElementProperties>
</WebElementEntity>
```
Bảng NAME → TESTID:
- `Page_Login`: `input_Username`→`login-username`; `input_Password`→`login-password`; `button_Login`→`login-button`; `text_LoginError`→`login-error`
- `Page_Tasks`: `input_NewTask`→`new-task-input`; `button_AddTask`→`add-task-button`; `text_TaskError`→`task-error`; `button_Logout`→`logout-button`; `text_EmptyState`→`empty-state`

- [ ] **Step 4: `Keywords/TaskKeywords.groovy`**

```groovy
import com.kms.katalon.core.testobject.ConditionType
import com.kms.katalon.core.testobject.TestObject
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import internal.GlobalVariable

class TaskKeywords {
	TestObject makeObject(String xpath) {
		TestObject to = new TestObject(xpath)
		to.addProperty('xpath', ConditionType.EQUALS, xpath)
		return to
	}
	TestObject taskItem(String title) {
		return makeObject("//*[@data-testid='task-item'][.//*[@data-testid='task-title' and normalize-space()='${title}']]")
	}
	TestObject taskControl(String title, String testId) {
		return makeObject("//*[@data-testid='task-item'][.//*[@data-testid='task-title' and normalize-space()='${title}']]//*[@data-testid='${testId}']")
	}
	String uniqueTitle(String prefix) {
		return "${prefix} ${System.currentTimeMillis()}"
	}
	void openLoginPage() {
		WebUI.openBrowser('')
		WebUI.navigateToUrl(GlobalVariable.baseUrl + '/login')
		WebUI.waitForElementVisible(findTestObject('Page_Login/input_Username'), 10)
	}
	void login(String username, String password) {
		WebUI.setText(findTestObject('Page_Login/input_Username'), username)
		WebUI.setText(findTestObject('Page_Login/input_Password'), password)
		WebUI.click(findTestObject('Page_Login/button_Login'))
		WebUI.waitForElementVisible(findTestObject('Page_Tasks/button_Logout'), 10)
	}
	void addTask(String title) {
		WebUI.setText(findTestObject('Page_Tasks/input_NewTask'), title)
		WebUI.click(findTestObject('Page_Tasks/button_AddTask'))
		WebUI.waitForElementVisible(taskItem(title), 10)
	}
	void deleteTask(String title) {
		WebUI.click(taskControl(title, 'delete-task-button'))
		WebUI.waitForElementNotPresent(taskItem(title), 10)
	}
}
```

- [ ] **Step 5: Commit**

```bash
git add test-automation
git commit -m "feat(katalon): TaskManager project skeleton, keywords and object repository"
```

---

### Task 6: Test case đăng nhập / truy cập + chạy thử bằng Katalon

**Files:**
- Create: `test-automation/TaskManager/Test Cases/Login - Wrong Password Shows Error.tc`
- Create: `test-automation/TaskManager/Test Cases/Login - Valid Credentials Opens Task Page.tc`
- Create: `test-automation/TaskManager/Test Cases/Access - Unauthenticated Redirects To Login.tc`
- Create: `test-automation/TaskManager/Scripts/<tên case>/Script<timestamp>.groovy` (mỗi case một thư mục cùng tên case, một file script)
- Create: `test-automation/TaskManager/Test Suites/TaskManager UI Tests.ts` (bước này chỉ gồm 3 case; Task 7 thêm 5 case còn lại)

**Interfaces:**
- Consumes: `TaskKeywords` ở Task 5; `TestObject` trong `Page_Login`, `Page_Tasks`.

- [ ] **Step 1: Tạo 3 file `.tc`**

Mẫu (mỗi case một `testCaseGuid` UUID riêng, `<name>` trùng tên file):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<TestCaseEntity>
   <description></description>
   <name>Login - Wrong Password Shows Error</name>
   <tag></tag>
   <comment></comment>
   <recordOption>OTHER</recordOption>
   <testCaseGuid>a0000001-0000-4000-8000-000000000001</testCaseGuid>
</TestCaseEntity>
```

- [ ] **Step 2: Viết 3 script**

Mỗi script mở đầu bằng đúng khối import của script mẫu trong `OA/Scripts/Template Check/` (Katalon 11.8 sinh), rồi đến phần thân:

`Login - Wrong Password Shows Error`:
```groovy
CustomKeywords.'TaskKeywords.openLoginPage'()
WebUI.setText(findTestObject('Page_Login/input_Username'), GlobalVariable.username)
WebUI.setText(findTestObject('Page_Login/input_Password'), 'wrong-password')
WebUI.click(findTestObject('Page_Login/button_Login'))
WebUI.waitForElementVisible(findTestObject('Page_Login/text_LoginError'), 10)
WebUI.verifyElementText(findTestObject('Page_Login/text_LoginError'), 'Invalid username or password')
WebUI.verifyElementPresent(findTestObject('Page_Login/input_Username'), 5)
WebUI.closeBrowser()
```

`Login - Valid Credentials Opens Task Page`:
```groovy
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
WebUI.verifyMatch(WebUI.getUrl(), GlobalVariable.baseUrl + '/', false)
WebUI.verifyElementVisible(findTestObject('Page_Tasks/button_Logout'))
WebUI.closeBrowser()
```

`Access - Unauthenticated Redirects To Login`:
```groovy
WebUI.openBrowser('')
WebUI.navigateToUrl(GlobalVariable.baseUrl + '/')
WebUI.waitForElementVisible(findTestObject('Page_Login/input_Username'), 10)
WebUI.verifyMatch(WebUI.getUrl(), GlobalVariable.baseUrl + '/login', false)
WebUI.closeBrowser()
```

- [ ] **Step 3: Tạo Test Suite**

`Test Suites/TaskManager UI Tests.ts`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<TestSuiteEntity>
   <description>UI regression tests for the Task Manager demo web</description>
   <name>TaskManager UI Tests</name>
   <tag></tag>
   <isRerun>false</isRerun>
   <mailRecipient></mailRecipient>
   <numberOfRetry>0</numberOfRetry>
   <retryStrategy>NONE</retryStrategy>
   <retryInterval>60</retryInterval>
   <configMap/>
   <guid>b0000000-0000-4000-8000-000000000001</guid>
   <testSuiteGuid>b0000001-0000-4000-8000-000000000001</testSuiteGuid>
   <testCaseLink>
      <guid>c0000001-0000-4000-8000-000000000001</guid>
      <isMainCriticalTestCase>false</isMainCriticalTestCase>
      <testCaseGuid>a0000001-0000-4000-8000-000000000001</testCaseGuid>
   </testCaseLink>
   <testCaseLink>
      <guid>c0000002-0000-4000-8000-000000000001</guid>
      <isMainCriticalTestCase>false</isMainCriticalTestCase>
      <testCaseGuid>a0000002-0000-4000-8000-000000000002</testCaseGuid>
   </testCaseLink>
   <testCaseLink>
      <guid>c0000003-0000-4000-8000-000000000001</guid>
      <isMainCriticalTestCase>false</isMainCriticalTestCase>
      <testCaseGuid>a0000003-0000-4000-8000-000000000003</testCaseGuid>
   </testCaseLink>
</TestSuiteEntity>
```
Nếu Katalon 11.8 không nhận cấu trúc `.ts` này (test suite không hiện trong GUI/CLI báo không tìm thấy) → kiểm tra bằng cách so với một test suite do Katalon Studio tạo, hoặc chạy từng case bằng `-testCasePath="Test Cases/<tên case>"` (cùng cờ khác) và ghi lại điều đó trong README.

- [ ] **Step 4: Build web, bật web và chạy Katalon bằng dòng lệnh**

```bash
cd "C:/Users/quynv/Desktop/Automation-Testing/web"
corepack pnpm build
PORT=3000 DATA_FILE="C:/Users/quynv/AppData/Local/Temp/tm-katalon/tasks.json" corepack pnpm start &
```
(chạy nền; chờ `curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/login` trả `200`).
```bash
"/c/Users/quynv/.katalon/packages/KS-11.8.0/katalon.exe" -noSplash -runMode=console \
  -projectPath="C:\Users\quynv\Desktop\Automation-Testing\test-automation\TaskManager\TaskManager.prj" \
  -testSuitePath="Test Suites/TaskManager UI Tests" -executionProfile="default" -browserType="Chrome"
```
Expected: cả 3 case PASS (báo cáo trong `test-automation/TaskManager/Reports/`).

Nếu Katalon CLI dừng vì đòi đăng nhập tài khoản Katalon/giấy phép (báo thiếu license/API key): ghi lại thông báo lỗi, tắt tiến trình, **dừng và báo người dùng** mở Katalon Studio đăng nhập một lần (hoặc cung cấp API key), rồi chạy lại; không tự ý sửa license.

- [ ] **Step 5: Commit**

```bash
git add test-automation
git commit -m "test(katalon): login and access test cases with test suite"
```

---

### Task 7: Test case CRUD task, đăng xuất + chạy toàn bộ suite

**Files:**
- Create: `test-automation/TaskManager/Test Cases/{Task - Add Task Appears In List,Task - Empty Title Shows Error,Task - Edit Task Updates Title,Task - Delete Task Removes It,Logout - Returns To Login And Blocks Access}.tc`
- Create: 5 thư mục script tương ứng trong `test-automation/TaskManager/Scripts/`
- Modify: `test-automation/TaskManager/Test Suites/TaskManager UI Tests.ts` (thêm 5 `testCaseLink`)

**Interfaces:**
- Consumes: `TaskKeywords` ở Task 5 (mọi method đã khai báo).

- [ ] **Step 1: Tạo 5 file `.tc` và 5 script**

Mỗi `.tc` theo mẫu Task 6, `testCaseGuid` lần lượt: `a0000004-…-0004`, `a0000005-…-0005`, `a0000006-…-0006`, `a0000007-…-0007`, `a0000008-…-0008` (cùng dạng GUID với Task 6).

`Task - Add Task Appears In List`:
```groovy
String title = CustomKeywords.'TaskKeywords.uniqueTitle'('Add')
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
CustomKeywords.'TaskKeywords.addTask'(title)
WebUI.verifyElementText(CustomKeywords.'TaskKeywords.taskControl'(title, 'task-title'), title)
WebUI.verifyElementNotPresent(findTestObject('Page_Tasks/text_EmptyState'), 5)
CustomKeywords.'TaskKeywords.deleteTask'(title)
WebUI.closeBrowser()
```

`Task - Empty Title Shows Error`:
```groovy
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
WebUI.click(findTestObject('Page_Tasks/button_AddTask'))
WebUI.waitForElementVisible(findTestObject('Page_Tasks/text_TaskError'), 10)
WebUI.verifyElementText(findTestObject('Page_Tasks/text_TaskError'), 'Title is required')
WebUI.closeBrowser()
```

`Task - Edit Task Updates Title`:
```groovy
String title = CustomKeywords.'TaskKeywords.uniqueTitle'('Edit')
String updated = title + ' updated'
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
CustomKeywords.'TaskKeywords.addTask'(title)
WebUI.click(CustomKeywords.'TaskKeywords.taskControl'(title, 'edit-task-button'))
WebUI.waitForElementVisible(CustomKeywords.'TaskKeywords.taskControl'(title, 'edit-task-input'), 10)
WebUI.setText(CustomKeywords.'TaskKeywords.taskControl'(title, 'edit-task-input'), updated)
WebUI.click(CustomKeywords.'TaskKeywords.taskControl'(title, 'save-task-button'))
WebUI.waitForElementVisible(CustomKeywords.'TaskKeywords.taskItem'(updated), 10)
WebUI.verifyElementNotPresent(CustomKeywords.'TaskKeywords.taskItem'(title), 5)
CustomKeywords.'TaskKeywords.deleteTask'(updated)
WebUI.closeBrowser()
```

`Task - Delete Task Removes It`:
```groovy
String title = CustomKeywords.'TaskKeywords.uniqueTitle'('Delete')
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
CustomKeywords.'TaskKeywords.addTask'(title)
CustomKeywords.'TaskKeywords.deleteTask'(title)
WebUI.verifyElementNotPresent(CustomKeywords.'TaskKeywords.taskItem'(title), 5)
WebUI.closeBrowser()
```

`Logout - Returns To Login And Blocks Access`:
```groovy
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
WebUI.click(findTestObject('Page_Tasks/button_Logout'))
WebUI.waitForElementVisible(findTestObject('Page_Login/input_Username'), 10)
WebUI.verifyMatch(WebUI.getUrl(), GlobalVariable.baseUrl + '/login', false)
WebUI.navigateToUrl(GlobalVariable.baseUrl + '/')
WebUI.waitForElementVisible(findTestObject('Page_Login/input_Username'), 10)
WebUI.verifyMatch(WebUI.getUrl(), GlobalVariable.baseUrl + '/login', false)
WebUI.closeBrowser()
```

Lưu ý: `edit-task-button`/`delete-task-button`/`save-task-button` là nút chứa chữ — xpath `taskControl` tìm theo `data-testid`, không theo chữ, nên nhãn nút có thể đổi mà không hỏng test.

- [ ] **Step 2: Thêm 5 case vào Test Suite**

Thêm 5 khối `<testCaseLink>` theo mẫu Task 6, `<testCaseGuid>` trùng GUID của 5 `.tc`, `<guid>` mới (`c0000004-…` đến `c0000008-…`).

- [ ] **Step 3: Chạy toàn bộ suite 2 lần**

Web đang chạy ở `http://localhost:3000` (như Task 6, cùng `DATA_FILE`), chạy lệnh Katalon ở Task 6 hai lần liên tiếp, cách nhau không cần dọn dữ liệu (test phải tự dọn).
Expected: cả 2 lần đều 8/8 PASS, không case nào fail/flaky. Kiểm báo cáo: `test-automation/TaskManager/Reports/` có 2 thư mục kết quả, mỗi thư mục ghi đủ 8 case pass. Dừng web nền sau khi xong.

- [ ] **Step 4: Commit**

```bash
git add test-automation
git commit -m "test(katalon): task CRUD and logout test cases"
```

---

### Task 8: README và kiểm tra cuối

**Files:**
- Create: `README.md` (gốc)

**Interfaces:**
- Không có code mới.

- [ ] **Step 1: Viết `README.md` (tiếng Việt)**

Nội dung bắt buộc:
- Mục đích: demo stack Opal Align (Next.js + Katalon Studio 11.8) làm nền cho tích hợp GitHub Actions chạy test khi push (bước sau).
- Cấu trúc thư mục (`web/`, `test-automation/TaskManager/`, `docs/superpowers/`).
- Yêu cầu: Node 24 + corepack; Katalon Studio 11.8; Chrome.
- Chạy web: `cd web`, `corepack pnpm install`, `corepack pnpm build`, `corepack pnpm start` (biến `PORT`, `DATA_FILE`; tài khoản `demo` / `demo123`).
- Chạy test: (1) bằng Katalon Studio — mở `test-automation/TaskManager/TaskManager.prj`, mở `Test Suites/TaskManager UI Tests`, bấm Run; (2) bằng dòng lệnh — lệnh `katalon.exe` đầy đủ ở Task 6, đổi `GlobalVariable.baseUrl` trong `Profiles/default.glbl` nếu web ở địa chỉ khác.
- Danh sách 8 test case và các `data-testid` đang dùng.

- [ ] **Step 2: Kiểm tra trạng thái git và lần chạy cuối**

```bash
cd "C:/Users/quynv/Desktop/Automation-Testing"
git status           # sạch (không có file rác như .next, Reports, data/tasks.json)
```
Kiểm tra không có địa chỉ `localhost` nào trong `test-automation/TaskManager/Scripts/` (chỉ được nằm trong `Profiles/default.glbl`):
```bash
grep -rn "localhost" test-automation/TaskManager/Scripts test-automation/TaskManager/Keywords || echo "OK"
```
Expected: `OK`.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: how to run the demo web and Katalon tests"
```
