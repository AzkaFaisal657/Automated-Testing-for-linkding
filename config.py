import os

BASE_URL = os.getenv("BASE_URL", "http://localhost:8001")
LD_USERNAME = os.getenv("LD_USERNAME", "exit")
LD_PASSWORD = os.getenv("LD_PASSWORD", "123")  # use the password you created
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
TIMEOUT = 10