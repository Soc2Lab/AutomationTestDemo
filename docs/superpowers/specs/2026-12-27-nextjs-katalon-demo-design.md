# Thiết kế: Web demo Next.js + bộ UI test Katalon Studio (mô phỏng stack Opal Align)

Ngày: 2026-12-27

## Mục tiêu và lý do

`Requiment.md` mô tả một công ty đã có Katalon Studio ("Catalon Studio" là gõ nhầm) và một
bộ test UI cơ bản do tester nội bộ viết; điều họ muốn là đưa bộ test đó lên GitHub để mỗi
lần push code, test tự chạy và báo có hỏng gì không.

Stack thật của công ty (tham chiếu `D:\Repositories\Opalalign - SOC2\Projects`) đã được
xem xét:

- `FrontEnd`: Next.js 15.5, React 19, TypeScript, Tailwind CSS 3, shadcn/ui (Radix), pnpm,
  build Docker và deploy bằng GitHub Actions.
- `TestAutomation`: project Katalon Studio 11.8 (`OA/OA.prj`) — test viết bằng Groovy dùng
  `WebUI.*`, phần tử trong `Object Repository` (`.rs`), test case `.tc`, biến môi trường
  trong `Profiles/default.glbl`. Repo này chưa có workflow GitHub Actions nào.

Dự án này dựng một bản demo thu nhỏ theo đúng stack đó — web Next.js + bộ UI test Katalon
chạy tay được — làm nền cho bước sau (thêm workflow GitHub Actions chạy test khi push).

## Goals

- Web demo chạy local: đăng nhập, xem danh sách task, thêm/sửa/xóa task, đăng xuất.
- Project Katalon Studio 11.8 mở được trong Katalon Studio, có Test Suite chạy toàn bộ test
  bằng GUI hoặc dòng lệnh; tất cả pass ổn định.
- Sẵn sàng cho CI: script test không hardcode địa chỉ web — lấy từ biến `baseUrl` trong
  profile Katalon; test chạy được với web đang chạy sẵn (local hay môi trường khác).

## Non-goals (bước này)

- Không làm workflow GitHub Actions, Docker, database thật, đăng nhập thật (OAuth/MSAL).
- Không test API, không test hiệu năng, không visual regression.
- Không bảo mật thật cho web demo (tài khoản demo công khai là chủ đích).

## Anti-goals

- Test không được phụ thuộc vào chữ hiển thị hay class CSS dễ đổi — dùng `data-testid`.
- Không hardcode `localhost` trong script test.
- Không lưu mật khẩu thật nào trong repo.

## Ràng buộc môi trường

- Windows 11; Node 24.18, npm 11.19; pnpm đã có trong `%LOCALAPPDATA%\pnpm` (cần gọi đúng
  đường dẫn hoặc bật qua corepack); Chrome đã cài.
- Katalon Studio 11.8 đã cài tại `~/.katalon/packages/KS-11.8.0` (`katalon.exe`/`katalonc.exe`),
  có thư mục `~/.katalon/license`. Việc chạy CLI có cần đăng nhập/giấy phép Katalon hay
  không sẽ được kiểm chứng khi làm.
- Thư mục `Automation-Testing` không phải git repo.

## Các hướng đã cân nhắc

1. **Next.js + Katalon Studio (đã chọn)** — giống hệt stack thật. Được: sát công việc thật,
   câu chuyện CV/phỏng vấn khớp ("web Next.js + Katalon như OA, thêm CI khi push"). Mất:
   project Katalon dựng file khó hơn code thường; lên CI thật cần giấy phép/account Katalon
   (để bước sau).
2. Next.js + Selenium Python/pytest — nhẹ cho CI nhưng lệch repo `TestAutomation` thật.
3. Next.js + Selenium JavaScript/TypeScript — cùng ngôn ngữ với web nhưng vẫn lệch Katalon.

Chọn hướng 1 vì mục tiêu là làm đúng tech stack của công ty; Katalon chạy trên Selenium
WebDriver bên dưới nên vẫn đúng tinh thần yêu cầu.

## Thiết kế

### Cấu trúc thư mục

```
Automation-Testing/
  Requiment.md
  README.md                     # cách chạy web và chạy test
  docs/superpowers/specs/2026-12-27-nextjs-katalon-demo-design.md
  web/                          # Next.js app (package name: task-manager)
  test-automation/
    TaskManager/                # Katalon project (mở TaskManager.prj bằng Katalon Studio)
      TaskManager.prj
      build.gradle
      console.properties
      .gitignore
      Object Repository/Page_Login/*.rs
      Object Repository/Page_Tasks/*.rs
      Keywords/TaskKeywords.groovy
      Scripts/<tên test case>/Script*.groovy
      Test Cases/*.tc
      Test Suites/*.ts
      Profiles/default.glbl
      settings/...
```

Các file khung của project Katalon (`.prj`, `build.gradle`, `console.properties`,
`settings/`, `.gitignore`) làm theo đúng mẫu của `OA/` trong repo tham chiếu, đổi tên
project thành `TaskManager`.

### Web demo (`web/`)

- Next.js 15.5 (App Router), React 19, TypeScript, Tailwind 3; các component giao diện
  (Button, Input, Card, Alert) viết tay theo phong cách shadcn/ui (Radix có thể dùng cho
  label/slot nếu cần); quản lý gói bằng pnpm. Lệnh: `pnpm dev`, `pnpm build`, `pnpm start`.
- Trang `/login`: ô Username, ô Password, nút Log In.
  - Đúng `demo` / `demo123` → đặt cookie phiên `session=demo` (httpOnly), chuyển về `/`.
  - Sai → ở lại trang, hiện thông báo lỗi.
- Trang `/`: chỉ vào được khi có cookie phiên, không có thì chuyển về `/login`.
  - Hiển thị: nhãn đăng nhập, nút Log Out; form thêm task; danh sách task; trạng thái rỗng
    khi chưa có task.
  - Mỗi task: tiêu đề, nút Edit (biến dòng thành ô nhập với nút Save / Cancel), nút Delete.
  - Thêm hoặc sửa với tiêu đề rỗng/chỉ khoảng trắng → báo lỗi, không lưu.
  - Log Out xóa cookie, về `/login`.
- `data-testid` cố định (hợp đồng giữa web và test):

  | Vị trí | `data-testid` |
  |---|---|
  | /login: ô username, ô password, nút đăng nhập, thông báo lỗi | `login-username`, `login-password`, `login-button`, `login-error` |
  | /: nút đăng xuất | `logout-button` |
  | /: ô nhập task mới, nút thêm, lỗi | `new-task-input`, `add-task-button`, `task-error` |
  | /: mỗi dòng task | `task-item` (kèm `data-task-id`) |
  | trong dòng task: tiêu đề, nút sửa, nút xóa | `task-title`, `edit-task-button`, `delete-task-button` |
  | trong dòng task khi đang sửa: ô nhập, nút lưu, nút hủy | `edit-task-input`, `save-task-button`, `cancel-edit-button` |
  | /: thông báo danh sách rỗng | `empty-state` |

- API routes (Node runtime): `POST /api/login`, `POST /api/logout`, `GET /api/tasks`,
  `POST /api/tasks`, `PUT /api/tasks/[id]`, `DELETE /api/tasks/[id]`. Các API task kiểm tra
  cookie phiên, thiếu thì trả 401.
- Lưu trữ: file JSON do đường dẫn env `DATA_FILE` quyết định, mặc định
  `web/data/tasks.json`; tự tạo file/thư mục nếu chưa có. Mỗi task: `{ id, title, createdAt }`.
  Ghi tuần tự đơn giản (một tiến trình duy nhất khi demo và khi test).
- Cổng: 3000 mặc định, đổi được qua `PORT`.
- Giao diện tiếng Anh, gọn, dùng Tailwind.

### Bộ test Katalon (`test-automation/TaskManager`)

- `Profiles/default.glbl` khai báo biến toàn cục: `baseUrl = 'http://localhost:3000'`,
  `username = 'demo'`, `password = 'demo123'` (tài khoản demo công khai). Script chỉ dùng
  `GlobalVariable.baseUrl`, không hardcode địa chỉ.
- Object Repository:
  - `Page_Login`: `input_Username`, `input_Password`, `button_Login`, `text_LoginError`.
  - `Page_Tasks`: `input_NewTask`, `button_AddTask`, `text_TaskError`, `button_Logout`,
    `text_EmptyState`.
  - Phần tử phụ thuộc dữ liệu (dòng task theo tiêu đề, nút trong dòng đó) tạo động trong
    keyword dùng xpath kết hợp `data-testid` và tiêu đề, ví dụ
    `//*[@data-testid='task-item'][.//*[@data-testid='task-title' and normalize-space()='<tiêu đề>']]`.
  - Selector ưu tiên xpath theo `data-testid` (ổn định với Radix/shadcn, khác với các `.rs`
    dựa vào class trong `OA/`).
- `Keywords/TaskKeywords.groovy`: các hàm dùng lại — `login(user, pass)`,
  `logout()`, `addTask(title)`, `taskItem(title)`, `taskButton(title, testId)`,
  `uniqueTitle(prefix)`, `goToHome()`, `cleanupTask(title)`.
- Test Cases độc lập (mỗi case tự đăng nhập và tự dọn dữ liệu nó tạo, dùng tiêu đề có tiền tố
  duy nhất để tránh đụng dữ liệu cũ):
  1. `Login - Wrong Password Shows Error`
  2. `Login - Valid Credentials Opens Task Page`
  3. `Access - Unauthenticated Redirects To Login`
  4. `Task - Add Task Appears In List`
  5. `Task - Empty Title Shows Error`
  6. `Task - Edit Task Updates Title`
  7. `Task - Delete Task Removes It`
  8. `Logout - Returns To Login And Blocks Access`
- Test Suite `TaskManager UI Tests` gom cả 8 case.
- Bộ test giả định web đã chạy ở `baseUrl` (giống cách `OA` nhắm vào môi trường đã deploy);
  không tự khởi động web. Cách chạy ghi trong `README.md`: mở web rồi chạy Test Suite bằng
  Katalon Studio hoặc dòng lệnh `katalon.exe -runMode=console ...`.

### Kiểm chứng

- `pnpm build` không lỗi; kiểm tay các luồng trên web (đăng nhập sai/đúng, thêm/sửa/xóa,
  bỏ trống tiêu đề, đăng xuất).
- Chạy Test Suite bằng dòng lệnh Katalon nếu máy cho phép (license/account đã có); nếu CLI
  vướng giấy phép, ghi rõ cho bạn cách mở Katalon Studio bấm chạy để xác nhận. Mục tiêu: 8/8
  pass, chạy lại lần hai vẫn pass (không flaky).
- README ghi đủ lệnh cài và chạy.

### Việc để người làm quyết

- Nội dung XML chi tiết của `.rs`, `.tc`, `.ts`, `.glbl`; tên file GUID của script; giao diện
  cụ thể; cách tổ chức helper trong keyword.
