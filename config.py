"""
Disney+ 品牌輿情監控系統 - 全域設定檔
集中管理所有 API Key、搜尋關鍵字、排程時間等設定。
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 載入 .env 檔案中的環境變數
load_dotenv()

# ============================================
# 路徑設定
# ============================================
# 專案根目錄
PROJECT_ROOT = Path(__file__).parent
# 資料儲存目錄
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

# ============================================
# 搜尋關鍵字設定
# ============================================
SEARCH_KEYWORDS = [
    "Disney+",
    "Disney Plus",
    "迪士尼+",
    "迪士尼Plus",
]

# PTT 看板清單
PTT_BOARDS = [
    "EAseries",      # 歐美影集板
    "movie",          # 電影板
    "Lifeismoney",   # 省錢板 (常有方案討論)
]

# ============================================
# API Keys (從 .env 載入)
# ============================================
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
APFY_TOKEN = os.getenv("APIFY_TOKEN", "")
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
LINE_USER_ID = os.getenv("LINE_USER_ID", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# ============================================
# 排程設定
# ============================================
SCHEDULE_HOUR = int(os.getenv("SCHEDULE_HOUR", "8"))
SCHEDULE_MINUTE = int(os.getenv("SCHEDULE_MINUTE", "0"))

# ============================================
# 搜集設定
# ============================================
# 每次抓取的最大文章數
MAX_ARTICLES_PER_SOURCE = 10
# Google News RSS 語系
NEWS_LANGUAGE = "zh-TW"
NEWS_COUNTRY = "TW"


def check_api_keys():
    """檢查哪些 API Key 已設定，並印出狀態報告。"""
    keys = {
        "Gemini API Key": bool(GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here"),
        "Tavily API Key": bool(TAVILY_API_KEY and TAVILY_API_KEY != "your_tavily_api_key_here"),
        "Apify Token": bool(APFY_TOKEN and APFY_TOKEN != "your_apify_token_here"),
        "LINE Channel Token": bool(LINE_CHANNEL_ACCESS_TOKEN and LINE_CHANNEL_ACCESS_TOKEN != "your_line_channel_access_token_here"),
        "LINE User ID": bool(LINE_USER_ID and LINE_USER_ID != "your_line_user_id_here"),
        "Telegram Bot Token": bool(TELEGRAM_BOT_TOKEN and TELEGRAM_BOT_TOKEN != "your_telegram_bot_token_here"),
    }

    print("=" * 50)
    print("🔑 API Key 狀態檢查")
    print("=" * 50)
    for name, is_set in keys.items():
        status = "✅ 已設定" if is_set else "❌ 未設定 (該模組將被跳過)"
        print(f"  {name}: {status}")
    print("=" * 50)

    return keys


if __name__ == "__main__":
    check_api_keys()
