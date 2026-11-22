# Web UI & Unit Test Automation Framework (linkding)

This repository contains the automated test suite for **[linkding](https://github.com/sissbruecker/linkding)**, a bookmark manager web application built with Django and Python.

The framework is developed with **pytest** and **Selenium WebDriver**, utilizing the **Page Object Model (POM)** design pattern, reusable test fixtures, parameterized unit testing, and automated execution via **GitHub Actions CI**.

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Prerequisites](#prerequisites)
3. [Local Setup & Running linkding](#local-setup--running-linkding)
4. [Setting Up the Test Suite](#setting-up-the-test-suite)
5. [Running the Tests](#running-the-tests)
6. [Project Structure & Page Object Model](#project-structure--page-object-model)
7. [Adding New Page Objects & Tests](#adding-new-page-objects--tests)
8. [Continuous Integration (GitHub Actions)](#continuous-integration-github-actions)

---

## 1. Project Overview
- **Application Under Test (AUT):** [linkding](https://github.com/sissbruecker/linkding)
- **Test Runner:** `pytest`
- **UI Automation:** `Selenium WebDriver` (Chrome Headless & Headed)
- **CI / CD:** GitHub Actions workflow executing on push and pull requests to `main`.

---

## 2. Prerequisites
Ensure the following tools are installed on your machine:
- **Python 3.11+** (Python 3.13 / 3.14 recommended)
- **uv** (`pip install uv`) - Fast Python package manager
- **Node.js 18+** & **npm** (Required to compile linkding static assets)
- **Google Chrome** & ChromeDriver (automatically managed by Selenium)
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
Open a terminal in the `linkding` directory:

```bash
cd linkding

# Synchronize python dependencies (excluding Linux uwsgi on Windows)
uv sync --no-install-package uwsgi

# Build frontend styles and bundles
npm install
npm run build

# Apply database migrations
mkdir data
uv run manage.py migrate

# Create test superuser credentials (exit / 123)
$env:DJANGO_SUPERUSER_PASSWORD = "123"
uv run manage.py createsuperuser --noinput --username exit --email exit@example.com

# Start the application on port 8001
uv run manage.py runserver 8001
```
> Keep this terminal running in the background.

---

## 4. Setting Up the Test Suite

Open a second terminal window inside `Testing-Project`:

```bash
cd Testing-Project

# Create and activate virtual environment
python -m venv .venv

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

# On macOS/Linux:
source .venv/bin/activate

# Install test dependencies
pip install -r requirements.txt
```

---

## 5. Running the Tests

### Run all tests (UI and Unit tests):
```bash
pytest
```

### Run Unit Tests only:
```bash
pytest -m unit
```

### Run UI Tests only:
```bash
pytest -m ui
```

### Running with headed browser (visible browser):
```bash
$env:HEADLESS = "false"
pytest -m ui
```

### Test Reports & Screenshots:
- An HTML test execution report is automatically generated at:
  `reports/report.html`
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
│   └── bookmarks_page.py     # Bookmark listing, search, tag filter actions
├── tests/
│   ├── ui/                   # Selenium browser test cases
│   │   ├── test_login.py
│   │   ├── test_bookmark_form.py
│   │   ├── test_bookmarks.py
│   │   └── test_search_and_filter.py
│   └── unit/                 # Unit tests for linkding core functions
│       └── test_bookmark_utils.py
├── config.py                 # Configuration settings (URLs, timeouts, headless flag)
├── conftest.py               # Shared pytest fixtures (driver, login, test_bookmark)
├── pytest.ini                # Pytest configuration and markers
└── requirements.txt          # Python dependencies
```

### Design Pattern (Page Object Model)
- **Page Objects (`pages/`):** Encapsulate DOM element locators and user interactions. Tests never contain raw CSS/XPath selectors or browser control commands.
- **Fixtures (`conftest.py`):** Handle initialization (e.g., Chrome driver setup, auto-login) and test isolation (e.g., `test_bookmark` with automatic teardown).
- **Test Modules (`tests/`):** Focus purely on user workflows and assertions against visible DOM outcomes.

---

## 7. How to Add a New Page Object and Test

1. **Create Page Object** in `pages/`:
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
2. **Add Test** in `tests/ui/`:
   ```python
   import pytest
   from pages.settings_page import SettingsPage

   @pytest.mark.ui
   def test_settings_page_loads(logged_in_driver):
       settings = SettingsPage(logged_in_driver).load()
       assert settings.find(settings.SAVE_BTN).is_displayed()
   ```

---

## 8. Continuous Integration (GitHub Actions)

The CI workflow is configured in `.github/workflows/tests.yml`. On every push or pull request to `main`:
1. Checks out `Testing-Project` and clones `linkding` at pinned revision `27b7303`.
2. Sets up Python 3.13, Node 22, and `uv`.
3. Compiles frontend assets and applies database migrations.
4. Creates default test user `exit`.
5. Starts the linkding service in background on port `8001`.
6. Executes `pytest` across all test suites.
7. Uploads test HTML reports and screenshots as downloadable GitHub artifacts.
