# Task Manager demo — Next.js + Katalon Studio

Bản demo thu nhỏ theo stack của Opal Align: một web quản lý công việc viết bằng
Next.js và một bộ UI test viết bằng Katalon Studio 11.8. Mục đích là làm nền cho
bước sau: thêm workflow GitHub Actions để mỗi lần push code, bộ test tự chạy.

## Cấu trúc

```
web/                          # Next.js 15 (App Router, TypeScript, Tailwind, shadcn-style UI)
test-automation/TaskManager/  # Project Katalon Studio 11.8 (mở TaskManager.prj)
docs/superpowers/             # Thiết kế và kế hoạch triển khai
```

## Yêu cầu

- Node 24 và corepack (pnpm gọi qua `corepack pnpm`).
- Katalon Studio 11.8 và Google Chrome.
- Tài khoản Katalon đã đăng nhập trong Katalon Studio (để chạy ở dòng lệnh cần
  Katalon Runtime Engine kèm giấy phép/`-apiKey`).

## Chạy web

```bash
cd web
corepack pnpm install
corepack pnpm build
corepack pnpm start
```

Web chạy ở `http://localhost:3000`. Biến môi trường:

- `PORT` — cổng (mặc định `3000`).
- `DATA_FILE` — đường dẫn file JSON lưu task (mặc định `web/data/tasks.json`).

Tài khoản: `demo` / `demo123`.

## Chạy bộ test Katalon

Bộ test giả định web đang chạy ở `GlobalVariable.baseUrl` (khai báo trong
`test-automation/TaskManager/Profiles/default.glbl`, mặc định
`http://localhost:3000`). Đổi giá trị đó nếu web chạy ở địa chỉ khác.

**Cách 1 — Katalon Studio (GUI):**

1. Mở `test-automation/TaskManager/TaskManager.prj` bằng Katalon Studio.
2. Mở Test Suite `TaskManager UI Tests` (thư mục `Test Suites`), bấm **Run**,
   chọn Chrome.

**Cách 2 — dòng lệnh (cần giấy phép Katalon Runtime Engine hoặc `-apiKey`):**

```powershell
& "C:\Users\quynv\.katalon\packages\KS-11.8.0\katalonc.exe" -noSplash -runMode=console `
  -projectPath="C:\Users\quynv\Desktop\Automation-Testing\test-automation\TaskManager\TaskManager.prj" `
  -testSuitePath="Test Suites/TaskManager UI Tests" -executionProfile="default" -browserType="Chrome" `
  -apiKey="<API key Katalon của bạn>"
```

Báo cáo kết quả nằm trong `test-automation/TaskManager/Reports/`.

## 8 test case trong Test Suite `TaskManager UI Tests`

1. Login - Wrong Password Shows Error
2. Login - Valid Credentials Opens Task Page
3. Access - Unauthenticated Redirects To Login
4. Task - Add Task Appears In List
5. Task - Empty Title Shows Error
6. Task - Edit Task Updates Title
7. Task - Delete Task Removes It
8. Logout - Returns To Login And Blocks Access

Mỗi case tự đăng nhập và tự dọn task do nó tạo (tiêu đề có tiền tố duy nhất),
nên chạy lại nhiều lần không bị đụng dữ liệu cũ.

## Hợp đồng `data-testid`

| Màn | `data-testid` |
|---|---|
| `/login` | `login-username`, `login-password`, `login-button`, `login-error` |
| `/` | `logout-button`, `new-task-input`, `add-task-button`, `task-error`, `empty-state` |
| mỗi dòng task | `task-item` (kèm `data-task-id`), `task-title`, `edit-task-button`, `delete-task-button` |
| dòng task khi sửa | `edit-task-input`, `save-task-button`, `cancel-edit-button` |

Test bám vào các `data-testid` này, không bám vào chữ hiển thị hay class CSS.
