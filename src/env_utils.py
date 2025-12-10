import os

from dotenv import load_dotenv

load_dotenv(verbose=True)
#APi_KEY
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
#BASE_URL
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL")

DP_API_KEY = os.getenv("DP_API_KEY")
DP_BASE_URL = os.getenv("DP_BASE_URL")
