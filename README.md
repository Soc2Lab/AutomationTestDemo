# Task Manager demo — Next.js + Katalon Studio

A small demo modelled on the Opal Align stack: a task-management web app built with
Next.js and a UI test suite written in Katalon Studio 11.8. It is the foundation for the
next step: a GitHub Actions pipeline that runs the UI tests whenever code is pushed.

## Structure

```
web/                              # Next.js 15 (App Router, TypeScript, Tailwind, shadcn-style UI)
test-automation/TaskManager/      # Katalon Studio 11.8 project (open TaskManager.prj)
docs/superpowers/                 # Design and implementation plan
docs/huong-dan-cho-nguoi-moi.pdf  # Onboarding guide (Vietnamese)
```

## Requirements

- Node 24 and corepack (pnpm is invoked through `corepack pnpm`).
- Katalon Studio 11.8 and Google Chrome.
- A Katalon account signed in to Katalon Studio (command-line runs need Katalon Runtime
  Engine with a license / `-apiKey`).

## Run the web app

```bash
cd web
corepack pnpm install
corepack pnpm build
corepack pnpm start
```

The web app runs at `http://localhost:3000`. Environment variables:

- `PORT` — port (default `3000`).
- `DATA_FILE` — path to the JSON file that stores tasks (default `web/data/tasks.json`).

Demo account: `demo` / `demo123`.

## Run the Katalon test suite

The tests assume the web app is already running at `GlobalVariable.baseUrl` (defined in
`test-automation/TaskManager/Profiles/default.glbl`, default `http://localhost:3000`).
Change that value if the web app runs elsewhere.

**Option 1 — Katalon Studio (GUI):**

1. Open `test-automation/TaskManager/TaskManager.prj` in Katalon Studio.
2. Open the Test Suite `TaskManager UI Tests` (folder `Test Suites`), click **Run** and
   choose Chrome.

**Option 2 — command line (requires a Katalon Runtime Engine license or `-apiKey`):**

```powershell
& "C:\Users\quynv\.katalon\packages\KS-11.8.0\katalonc.exe" -noSplash -runMode=console `
  -projectPath="C:\Users\quynv\Desktop\Automation-Testing\test-automation\TaskManager\TaskManager.prj" `
  -testSuitePath="Test Suites/TaskManager UI Tests" -executionProfile="default" -browserType="Chrome" `
  -apiKey="<your Katalon API key>"
```

Reports are written to `test-automation/TaskManager/Reports/`.

## CI — GitHub Actions

The workflow `.github/workflows/ui-tests.yml` runs on every push to `main`, on pull
requests, and manually (`workflow_dispatch`):

1. Installs Node 24 + pnpm, builds the Next.js web app and starts it at
   `http://localhost:3000` (data goes to a temporary file on the CI runner — the web app
   is not deployed to any server).
2. Runs the Katalon suite with the `katalonstudio/katalon` Docker image (bundled `katalonc`
   and Chrome), using `Chrome (headless)`, reaching the locally built web app via
   `--network host`.
3. Writes a summary to the run's **Summary** page: a **Test coverage** chart (`🟩🟩🟩🟥 87.5%`),
   a PASS/FAIL table for every test, failure reasons and failure screenshot names. Nothing
   is commented or annotated on the pull request — the PR only shows the red/green status
   of the required `ui-tests` check.
4. Generates a visual HTML report `Test-Report.html` (stat cards, coverage donut chart,
   test table, screenshots embedded as base64) and uploads the whole Katalon report folder
   (CSV, HTML, `execution0.log`, screenshots) as the `katalon-reports` artifact.
   `katalonc` exits non-zero when any test fails → the job turns red; all tests pass → green.
   The run title is fixed (`UI Tests (Katalon) — PR #<number>` or
   `UI Tests (Katalon) — <branch>`) instead of the commit/PR title.

One-time setup:

- Create an API key in your Katalon account (Katalon TestOps/Studio → Account → API Keys).
- In the GitHub repo: **Settings → Secrets and variables → Actions → New repository secret**,
  name `KATALON_API_KEY`, value is the API key.
- The Katalon account behind the API key must have an active Katalon Runtime Engine license
  (the 29-day Trial Enterprise includes it; after expiry, renew or purchase).

To run the suite against another environment (e.g. a deployed URL), add a Profile in
Katalon (`Profiles → New Profile` with the new `baseUrl`) and switch `-executionProfile`
in the workflow — no test script changes needed.

## The 8 test cases in the `TaskManager UI Tests` suite

1. Login - Wrong Password Shows Error
2. Login - Valid Credentials Opens Task Page
3. Access - Unauthenticated Redirects To Login
4. Task - Add Task Appears In List
5. Task - Empty Title Shows Error
6. Task - Edit Task Updates Title
7. Task - Delete Task Removes It
8. Logout - Returns To Login And Blocks Access

Each case signs in on its own and cleans up the task it created (titles carry a unique
prefix), so repeated runs never collide with old data.

## `data-testid` contract

| Screen | `data-testid` |
|---|---|
| `/login` | `login-username`, `login-password`, `login-button`, `login-error` |
| `/` | `logout-button`, `new-task-input`, `add-task-button`, `task-error`, `empty-state` |
| each task row | `task-item` (with `data-task-id`), `task-title`, `edit-task-button`, `delete-task-button` |
| task row while editing | `edit-task-input`, `save-task-button`, `cancel-edit-button` |

Tests target these `data-testid` attributes, not visible text or CSS classes.
