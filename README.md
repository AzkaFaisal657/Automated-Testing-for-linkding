# Web UI & Unit Test Automation Framework (linkding)

This repository contains the automated test suite for **[linkding](https://github.com/sissbruecker/linkding)**, a bookmark manager web application built with Django and Python.

The framework is developed with **pytest** and **Selenium WebDriver**, using the **Page Object Model (POM)** design pattern, reusable test fixtures, parameterized unit testing, and automated execution via **GitHub Actions CI**.

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Prerequisites](#2-prerequisites)
3. [Local Setup & Running linkding](#3-local-setup--running-linkding)
4. [Setting Up the Test Suite](#4-setting-up-the-test-suite)
5. [Running the Tests](#5-running-the-tests)
6. [Project Structure & Page Object Model](#6-project-structure--page-object-model)
7. [How to Add a New Page Object and Test](#7-how-to-add-a-new-page-object-and-test)
8. [Continuous Integration (GitHub Actions)](#8-continuous-integration-github-actions)
9. [Requirement Coverage](#9-requirement-coverage)

---

## 1. Project Overview
- **Application Under Test (AUT):** [linkding](https://github.com/sissbruecker/linkding)
- **Test Runner:** `pytest`
- **UI Automation:** `Selenium WebDriver` (Chrome headless and headed; Firefox supported by setting the `BROWSER` variable)
- **Test Suite:** 58 test cases (15 UI tests and 43 unit test cases)
- **CI / CD:** GitHub Actions workflow on pushes and pull requests to `main`, running unit tests and then UI tests on headless Chrome.

---

## 2. Prerequisites
Ensure the following tools are installed on your machine:
- **Python 3.11+** (Python 3.13 recommended)
- **uv** (`pip install uv`) - fast Python package manager
- **Node.js 18+** and **npm** (required to compile linkding static assets)
- **Google Chrome** (driver managed automatically by Selenium). Mozilla Firefox is optional.
- **Git**

---

## 3. Local Setup & Running linkding

Both repositories should reside in the same parent directory:
```
parent-folder/
├── linkding/
└── Testing-Project/
```

### 3.1. Build & Start linkding
Open a terminal in the `linkding` directory (PowerShell shown):

```powershell
cd linkding

# Install python dependencies (skip uwsgi, which only builds on Linux)
uv sync --no-install-package uwsgi

# Build frontend styles and bundles
npm install
npm run build

# Apply database migrations
mkdir data
uv run --no-sync manage.py migrate

# Create test superuser credentials (exit / 123)
$env:DJANGO_SUPERUSER_PASSWORD = "123"
uv run --no-sync manage.py createsuperuser --noinput --username exit --email exit@example.com

# Start the application on port 8001
uv run --no-sync manage.py runserver 8001
```
> Keep this terminal running in the background.

> **Windows note:** use `uv run --no-sync` for every command after the first `uv sync`. Without `--no-sync`, uv re-syncs the environment and fails trying to build `uwsgi`. On Linux and macOS (and in CI) plain `uv sync` and `uv run` work.

### 3.2. Resetting to a fresh database
To start from a clean state, stop the server, delete `data/db.sqlite3`, then repeat the migrate and createsuperuser commands above.

---

## 4. Setting Up the Test Suite

Open a second terminal window inside `Testing-Project`:

```powershell
cd Testing-Project

# Create and activate virtual environment
python -m venv .venv

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

# On macOS/Linux:
# source .venv/bin/activate

# Install test dependencies
pip install -r requirements.txt
```

---

## 5. Running the Tests

### Run all tests (UI and unit tests):
```powershell
pytest
```

### Run unit tests only:
```powershell
pytest -m unit
```

### Run UI tests only:
```powershell
pytest -m ui
```

### Choosing a browser and headless mode:
```powershell
$env:BROWSER = "chrome"    # default; "firefox" is also supported if Firefox is installed
$env:HEADLESS = "false"    # "true" runs without a visible window
pytest -m ui
```

### Configuration (environment variables):

| Variable | Default | Purpose |
|---|---|---|
| `BASE_URL` | `http://localhost:8001` | Address of the running linkding instance |
| `LD_USERNAME` | `exit` | Test user name |
| `LD_PASSWORD` | `123` | Test user password |
| `BROWSER` | `chrome` | Browser used for UI tests (`chrome` or `firefox`) |
| `HEADLESS` | `false` | Run the browser without a visible window |
| `TIMEOUT` | `10` | Explicit-wait timeout in seconds |

### Test data cleanup:
UI tests create bookmarks through the `create_bookmark` factory fixture, which deletes
everything it created on teardown, so tests do not leave data behind or depend on each other.

### Test reports & screenshots:
- An HTML test execution report is generated at `reports/report.html` (in CI: `reports/unit.html` and `reports/ui.html`).
- Any UI test failure captures a screenshot in the `screenshots/` directory.

---

## 6. Project Structure & Page Object Model

```
Testing-Project/
├── .github/workflows/
│   └── tests.yml             # GitHub Actions CI pipeline
├── pages/                    # Page Object Model classes
│   ├── base_page.py          # Common base page with explicit wait helpers
│   ├── login_page.py         # Login screen elements & interactions
│   ├── bookmark_form_page.py # Bookmark creation and edit form page object
│   └── bookmarks_page.py     # Bookmark listing, search, tag filter, logout actions
├── tests/
│   ├── ui/                   # Selenium browser test cases
│   │   ├── test_login.py
│   │   ├── test_bookmark_form.py
│   │   ├── test_bookmarks.py
│   │   └── test_search_and_filter.py
│   └── unit/                 # Unit tests for linkding core functions
│       ├── test_bookmark_utils.py
│       └── test_tag_parsing.py
├── config.py                 # Configuration (URLs, credentials, timeout, browser, headless flag)
├── conftest.py               # Fixtures (driver, login, create_bookmark factory, paired_bookmarks)
├── pytest.ini                # Pytest configuration and markers
└── requirements.txt          # Python dependencies
```

### Design Pattern (Page Object Model)
- **Page Objects (`pages/`):** Encapsulate DOM element locators and user interactions. Tests never contain raw CSS/XPath selectors or direct browser control commands.
- **Fixtures (`conftest.py`):** Handle initialization (browser driver setup, auto-login) and test isolation (the `create_bookmark` factory with automatic teardown, plus `created_bookmark` and `paired_bookmarks` built on top of it).
- **Test Modules (`tests/`):** Focus purely on user workflows and assertions against visible DOM outcomes.
- **Explicit waits:** All page interactions go through `BasePage` helpers built on `WebDriverWait`, so there are no fixed sleeps.

### Test Coverage
- **UI tests:** login (valid, invalid, empty, logout), bookmark form validation, add, edit and delete bookmarks, tag display, text search, empty search results, tag-cloud filtering, and `#tag` search syntax.
- **Unit tests:** `normalize_url`, `get_safe_return_url`, `parse_timestamp`, `unique`, `parse_tag_string` and `build_tag_string`, each with positive, negative and boundary cases.

---

## 7. How to Add a New Page Object and Test

1. **Create a page object** in `pages/`:
   ```python
   from selenium.webdriver.common.by import By
   from pages.base_page import BasePage

   class SettingsPage(BasePage):
       PATH = "/settings/general"
       SAVE_BTN = (By.CSS_SELECTOR, "input[type='submit']")

       def load(self):
           self.open(self.PATH)
           return self
   ```
2. **Add a test** in `tests/ui/`:
   ```python
   import pytest
   from pages.settings_page import SettingsPage

   @pytest.mark.ui
   def test_settings_page_loads(logged_in_driver):
       settings = SettingsPage(logged_in_driver).load()
       assert settings.find(settings.SAVE_BTN).is_displayed()
   ```
3. **Need test data?** Use the `create_bookmark` fixture; anything it creates is cleaned up automatically.

---

## 8. Continuous Integration (GitHub Actions)

The CI workflow is configured in `.github/workflows/tests.yml`. On every push or pull request to `main` (and on manual dispatch):
1. Checks out `Testing-Project` and clones `linkding` at pinned revision `27b7303`.
2. Sets up Python 3.13, Node 22, and `uv`.
3. Runs unit tests (`pytest -m unit`).
4. Compiles frontend assets, applies migrations and creates the test user `exit`.
5. Starts linkding in the background on port `8001`.
6. Runs UI tests (`pytest -m ui`) on headless Chrome.
7. Uploads HTML reports, screenshots and the server log as artifacts.

---

## 9. Requirement Coverage

| Requirement | Where it is satisfied |
|---|---|
| pytest as test framework | `pytest.ini`, `tests/` |
| Selenium WebDriver UI automation | `pages/`, `tests/ui/`, driver setup in `conftest.py` |
| Unit tests with positive, negative and boundary cases | `tests/unit/test_bookmark_utils.py`, `tests/unit/test_tag_parsing.py` |
| UI tests for login, search, form submission | `tests/ui/test_login.py`, `test_search_and_filter.py`, `test_bookmark_form.py`, `test_bookmarks.py` |
| Page Object Model | `pages/` |
| Reusable fixtures for setup and cleanup | `conftest.py` |
| Explicit waits and reusable locators | `pages/base_page.py` and the locator constants in each page object |
| GitHub Actions on pushes and pull requests | `.github/workflows/tests.yml` |
| Issues, branches and pull requests | GitHub Issues and Pull Requests tabs of this repository |