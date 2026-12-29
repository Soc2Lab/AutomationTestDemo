# Task Manager demo — Next.js + Katalon Studio

Bản demo thu nhỏ theo stack của Opal Align: một web quản lý công việc viết bằng
Next.js và một bộ UI test viết bằng Katalon Studio 11.8. Mục đích là làm nền cho
bước sau: thêm workflow GitHub Actions để mỗi lần push code, bộ test tự chạy.

## Cấu trúc

```
web/                          # Next.js 15 (App Router, TypeScript, Tailwind, shadcn-style UI)
test-automation/TaskManager/  # Project Katalon Studio 11.8 (mở TaskManager.prj)
docs/superpowers/             # Thiết kế và kế hoạch triển khai
docs/huong-dan-cho-nguoi-moi.pdf  # Hướng dẫn cấu trúc dự án + cách viết test cho người mới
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

## CI — GitHub Actions

Workflow `.github/workflows/ui-tests.yml` chạy mỗi khi push lên `main`, khi mở Pull Request
hoặc bấm tay (workflow_dispatch):

1. Cài Node 24 + pnpm, build web Next.js và khởi động web ở `http://localhost:3000`
   (dữ liệu ghi ra file tạm của máy chạy CI — không deploy web lên server nào).
2. Chạy bộ test Katalon bằng Docker image `katalonstudio/katalon` (có sẵn `katalonc` và Chrome),
   trình duyệt `Chrome (headless)`, trỏ vào web vừa dựng qua `--network host`.
3. Tóm tắt vào trang **Summary** của run (Actions run detail): mục **Test coverage** dạng
   biểu đồ ô (`🟩🟩🟩🟥 87.5%`), bảng PASS/FAIL từng test, lý do lỗi, tên ảnh chụp khi fail.
   Kết quả KHÔNG bình luận/annotate lên Pull Request — PR chỉ có trạng thái xanh/đỏ của
   check `ui-tests`.
4. Sinh thêm báo cáo HTML trực quan `Test-Report.html` (thẻ số liệu, biểu đồ vòng coverage,
   bảng test, ảnh chụp màn hình nhúng sẵn base64) và upload toàn bộ thư mục báo cáo Katalon
   (CSV, HTML, `execution0.log`, ảnh chụp) làm artifact `katalon-reports` để tải về.
   Katalon trả exit code khác 0 khi có test fail → job tự đỏ; tất cả pass → job xanh.
   Tên lần chạy (run name) cố định `UI Tests (Katalon) — PR #<số>` hoặc
   `UI Tests (Katalon) — <nhánh>`, không lấy theo tiêu đề commit/PR.

Cần chuẩn bị một lần:

- Tạo API key trong tài khoản Katalon (Katalon TestOps/Studio → Account → API Keys).
- Trên GitHub repo: **Settings → Secrets and variables → Actions → New repository secret**,
  tên `KATALON_API_KEY`, giá trị là API key vừa tạo.
- Tài khoản Katalon dùng API key phải còn giấy phép Katalon Runtime Engine (bản Trial
  Enterprise 29 ngày có bao gồm; hết hạn thì cần gia hạn/mua).

Chạy bộ test với môi trường khác (khi web đã deploy ở URL khác): thêm một Profile trong
Katalon (`Profiles → New Profile`, khai báo `baseUrl` mới) rồi đổi `-executionProfile` trong
workflow, không cần sửa script test.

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
