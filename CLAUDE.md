# CLAUDE.md — PytestPython

Playwright + pytest framework that tests UI (Sauce Demo, practice-automation.com) and API (Rahul Shetty Academy
e-commerce).
Study project; the long-term goal is a reusable framework, including a report setup others can adopt without writing
report code.

- Full architecture, fixtures and examples: `README.md`. Read it before large changes.
- Coding standards: the `best-practices` skill (`.claude/skills/best-practice/SKILL.md`). Follow it for every test, page
  object, API class, POJO, fixture or locator.
- Reviews: `/test-review` (all tests and framework code) or `/test-review <file>`. Every pull request also gets it
  automatically on its changed files (`.github/workflows/ai-review.yml`).

## Rules for Claude (most important)

- **Never change code or files without my consent.** Show the proposed change (diff or full snippet) and explain why;
  edit only after I explicitly say yes.
- **Ask before running tests.** `[email] enabled = true` in `config/config.ini`, so every pytest run emails the report
  to the addresses in `EMAILTO`.
- Never read, print, log or commit `.env` values. Never move secrets into `config.ini` or code.
- Don't add or upgrade dependencies without asking.
- After a change, tell me the exact command to verify it (one file or one test, not the whole suite).
- When we make a decision, propose a line for the Decisions log below.

## Environment

- Python 3.10+ (code uses `match` and `str | None`), PyCharm project, `.venv` in the project root.
- No `requirements.txt` yet. Install:
  `python -m pip install pytest pytest-playwright python-dotenv pytest-html pytest-metadata reporting-labs` then
  `python -m playwright install`.
- Run every command from the `PytestPython` folder so `pytest.ini` and `conftest.py` are picked up.
- Retries: failed tests are retried after the whole run (`[execution] retries` in `config.ini`); `--retries N` for one
  run, `--retries 0` to turn off. Tests marked `no_retry` (the convention tests) are never retried.

## Commands

- All tests: `python -m pytest`
- By layer: `python -m pytest -m ui` / `-m api`
- One file: `python -m pytest tests/ui/test_login_page.py`
- One test: `python -m pytest tests/ui/test_login_page.py::TestLoginPage::test_valid_user_login`
- Other browser: `--web-browser firefox` (`chromium` default, `firefox`, `webkit`)
- Email the report for one run: `--send-email`
- No report email for one run: `--no-email` (wins over `--send-email` and `config.ini`); use it for runs that don't
  need the report emailed, e.g. a single test while developing
- Convention tests (no browser, no API): `python -m pytest tests/conventions --no-email`

## Layout

- `pages/` page objects (inherit `BasePage`); `pages/core/` element wrappers `BaseElement`, `Input`, `Button`, `Label`,
  `Dialog`, `Checkbox`, `Radio`, `Dropdown`
- `api/` API classes (inherit `ApiBase`); `pojo/` dataclasses for request bodies; `data/` JSON payloads and shared test
  data
- `fixtures/` pytest plugins registered in `conftest.py` via `pytest_plugins` (tests never import fixture modules)
- `config/config.ini` non-secret settings; `config/config.py` exposes UPPERCASE constants; `.env` secrets only
- `tests/ui/`, `tests/api/`, `tests/base_test.py` (`BaseTest` + `log_information` and `assert_*` helpers)
- `tests/conventions/` convention tests (`test_convention.py`) and `file_reader.py`, which finds and parses the UI and
  API test files with `ast`
- `utils/Assertions/assertion.py` PASS/FAIL logging
- `utils/test_type.py` `get_test_type(item)`: "Convention", "API" or "UI" (marker first, then folder), used by the
  report and logging fixtures
- `.github/workflows/ai-review.yml` AI review of every pull request (see Gotchas); `.github/CODEOWNERS` code owner;
  `.github/pull_request_template.md` the pull request description sections GitHub pre-fills
- Generated, never edit: `reports/<timestamp>/`, `reporting-labs/`, `reporting-labs.history.json`

## Conventions (summary; the skill has the full detail)

- Files `test_<page_name>.py`, classes `Test<PageName>(BaseTest)`, methods `test_<behaviour>`, local variables prefixed
  `_`.
- Locators only in page-object constructors, wrapped in a core element, named with a type prefix: `input_`, `btn_`,
  `lbl_`, `lnk_`, `alert_`.
- Navigation methods return the next page object (e.g. `LoginPage.login()` returns `ProductPage`).
- No locators or hard-coded values in tests. Per-file values are UPPERCASE class constants; shared settings in
  `config.ini`; structured data in `data/`.
- Assert only through `tests/base_test.py` helpers (`assert_equal`, `assert_text`, `assert_displayed`, `assert_count`,
  `assert_url`, `assert_http_ok`, `assert_checked`, `assert_unchecked`, `assert_selected`, `assert_hidden`), never
  bare `assert` in tests.
- No `time.sleep()` or `wait_for_timeout()`; rely on auto-waiting and `expect`.
- Every test has: `@pytest.mark.description("Verify ...")`, `ui` or `api`, one severity marker (`blocker`/`critical`/
  `major`/`minor`/`trivial`), and the reporting-labs docstring `"""@priority P1 @owner Shantanu @feature <area>"""`
  with a priority from P1 to P5. Convention tests (`tests/conventions/`) follow the same format, with the
  `convention` marker instead of `ui`/`api`, and `no_retry` on the class (a retry can't change a static check);
  the convention rules check `tests/ui/` and `tests/api/` only.
- New markers must be registered in `pytest.ini` (`--strict-markers` is on).
- `config.ini` values are written without quotes.

## Git workflow

- Every change goes through a `<type>/<name>` branch (`feature`, `refactor`, `fix`, `docs`, `chore`) and a pull request
  into `main`; one topic per branch.
- Pull request descriptions: **Summary**, **Why**, **Changes**, **How to verify** (only what was actually run) and
  **Notes**, pre-filled from `.github/pull_request_template.md`.
- Pull requests are squash-merged (the only merge option on GitHub), and GitHub deletes the remote branch. Then
  locally `git switch main`, `git pull`, `git branch -D <type>/<name>`: `-D`, because the squash commit is new, so Git
  can't see the branch as merged. Before `-D`, `git diff main <type>/<name>` prints nothing when nothing would be lost.

## Gotchas

- One browser per test file (`init_context`, module scope); all tests in the file share one tab, reset after each test
  by `init_page`. A test that passes alone but fails in the file run usually leaks state the reset doesn't cover.
- Because the tab is shared, dialog handlers must be one-time: `Dialog.accept_next()` / `dismiss_next()` use
  `page.once`, never `page.on`.
- Test-id attribute is `data-test` (set in `browser_fixture.py`), so use `get_by_test_id(...)` for Sauce Demo.
- Browsers run headed with `slow_mo=300` (`[browser]` in `config.ini`).
- API: `auth` is session-scoped (one login per run). Products from `create_product` are deleted after the test; mark
  `skip_teardown` when the test deletes them itself. A failed cleanup delete never fails the test: it logs
  `Cleanup: could not delete product …` or `Cleanup: delete failed for product …` as a warning, and that product
  may be left on the live API.
- The report email's outcome is printed as the console's last line, `report email: sent to …` / `not sent (…)`; a
  failed send never fails the run.
- Hooks in `pytest_unconfigure` (the report email) can't log: pytest's log handlers are already closed there, so
  `logger` calls print nothing and miss the `.log` file. Print status lines with `config.get_terminal_writer().line()`.
- A failed test is reported as RERUN and retried only after all tests have run, with fresh fixtures (new browser, new
  API login). Code that depends on test order or shared state must survive a test running again at the end.
- The retry plugin (`fixtures/retry_fixture.py`) calls pytest's private `_initrequest()`: after a pytest upgrade,
  check that a failing test is still retried.
- Every pull request that changes code (`tests/`, `pages/`, `api/`, `pojo/`, `fixtures/`, `utils/`, `data/`, `config/`,
  `conftest.py`, `pytest.ini`) gets an AI review: `/test-review` on the changed files, posted by `github-actions[bot]`
  as inline comments plus one summary with the verdict. It is advisory: the tests and the code owner's review decide.
  Drafts are skipped, and a new push cancels the running review.
- The AI review never runs pytest (its tools are read-only plus PR comments), so it never sends the report email.
- It needs the `CLAUDE_CODE_OAUTH_TOKEN` repository secret (Settings → Secrets and variables → Actions, created with
  `claude setup-token`); without it the job fails with "Environment variable validation failed". Each run uses the
  Claude subscription. Pull requests from forks get no secrets, so they get no review.
- The review reads CLAUDE.md and the skills from the PR's branch: a changed rule applies in CI only once pushed.
- A `.py` file in `tests/ui/` or `tests/api/` not named `test_*.py` is never run by pytest; the convention tests
  report it.
- Convention tests are marked `no_retry`, so the retry plugin never reruns them: a retry can't change a static
  check's result, and reruns made PyCharm's test runner miscount the results.
- Python imports a module once per console session: restart the Python Console after editing a module you test
  there, or the old version keeps running.

## Decisions log

Add one line per decision so future sessions keep it.

- 2026-10-24: Created this CLAUDE.md.
- 2026-10-27: PracticePage (WEBFORMURL) tests are split per widget (test_radio_page.py / TestRadioPage,
  test_checkbox_page.py / TestCheckboxPage, ...), an agreed exception to test_<page_name>.py.
- 2026-10-28: Failed tests are retried after the whole run, in original order (`fixtures/retry_fixture.py`), not
  immediately as pytest-rerunfailures does.
- 2026-11-02: PracticePage widget tests share the practice_page fixture in fixtures/page_fixture.py instead of per-file
  url overrides.
- 2026-12-06: Every pull request gets an AI review (`.github/workflows/ai-review.yml`, the same design as
  RestApiFramework): `/test-review` on the changed files, posted as inline comments. It is advisory. `test-review` now
  covers the whole framework (tests, page objects, API classes, fixtures, utilities), gives no score, and ends with a
  verdict defined by rule. Tried on a demo PR with 8 planted issues: all 8 found in 46 seconds.
- 2026-12-06: Pull requests are squash-merged (the only merge option on GitHub; the remote branch is deleted
  automatically), so `main` has one commit per pull request; local branches are deleted with `git branch -D`. Pull
  request descriptions use Summary, Why, Changes, How to verify and Notes, pre-filled from
  `.github/pull_request_template.md`.
- 2026-12-06: `--no-email` turns the report email off for one run, overriding `--send-email` and `config.ini`. The
  email status is printed with the terminal writer, because logging is closed in `pytest_unconfigure`.
- 2026-12-08: The test-file conventions are checked by convention tests (`tests/conventions/test_convention.py`,
  Python's `ast`, no new dependency): file and class names, markers, the reporting docstring (P1-P5), no bare
  `assert`, no hard waits, no locators in tests, `_`-prefixed locals. Violations are reported all at once through
  `assert_no_violations`. Convention tests carry the `convention` marker and are exempt from the UI/API test rules.
  Every rule was proven with a probe file; the first run found 4 real issues in existing tests.
- 2026-12-28: Fixtures `yield` only when they clean up afterwards (otherwise they `return`), and register created
  resources for cleanup before `yield`. Teardown never asserts: it tries every cleanup and logs a warning per
  failure. `assert_http_ok` lives in `Assertion` (`utils/Assertions/assertion.py`), so fixtures never import from
  `tests/`; tests still reach it through `BaseTest`, which inherits it.
