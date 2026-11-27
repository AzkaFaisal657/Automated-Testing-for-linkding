import os

BASE_URL = os.getenv("BASE_URL", "http://localhost:8001")
LD_USERNAME = os.getenv("LD_USERNAME", "exit")
LD_PASSWORD = os.getenv("LD_PASSWORD", "123")
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
TIMEOUT = int(os.getenv("TIMEOUT", "10"))
BROWSER = os.getenv("BROWSER", "chrome").lower()
DEFAULT_TEST_URL = "https://example.com"
