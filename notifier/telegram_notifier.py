"""
Disney+ 品牌輿情監控系統 - Telegram Bot 推播模組
透過 Telegram Bot API 將每日分析摘要推播給使用者。

申請教學：
1. 在 Telegram 搜尋 @BotFather
2. 發送 /newbot，依照指示建立新的 Bot
3. 複製 Bot Token 貼到 .env 的 TELEGRAM_BOT_TOKEN
4. 取得 Chat ID:
   - 先跟你的 Bot 說一句話
   - 訪問 https://api.telegram.org/bot<TOKEN>/getUpdates
   - 找到 "chat":{"id": 123456789} 中的數字
   - 貼到 .env 的 TELEGRAM_CHAT_ID
"""

import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def _format_daily_report(analysis: dict) -> str:
    """
    將分析結果格式化為 Telegram 推播訊息（支援 HTML 格式）。
    
    Args:
        analysis: AI 分析結果 dict
    
    Returns:
        HTML 格式的訊息字串
    """
    date = analysis.get("analysis_date", "N/A")
    total = analysis.get("total_articles", 0)
    summary = analysis.get("overall_summary", "無摘要")
    sentiment = analysis.get("sentiment_distribution", {})
    pos = sentiment.get("positive", 0)
    neg = sentiment.get("negative", 0)
    neu = sentiment.get("neutral", 0)
    events = analysis.get("key_events", [])
    alerts = analysis.get("alerts", [])

    msg = f"""📊 <b>Disney+ 每日輿情報告</b>
📅 日期：{date}
━━━━━━━━━━━━━━━━━━

📈 <b>聲量統計</b>（共 {total} 篇）
  👍 正面：{pos} 篇
  👎 負面：{neg} 篇
  ➖ 中立：{neu} 篇

📝 <b>AI 摘要：</b>
{summary}"""

    if events:
        msg += "\n\n🔔 <b>重要事件：</b>\n"
        for event in events[:5]:
            msg += f"  • {event}\n"

    if alerts:
        msg += "\n⚠️ <b>警報：</b>\n"
        for alert in alerts:
            level = alert.get("level", "low")
            icon = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
            msg += f"  {icon} {alert.get('message', '')}\n"

    msg += "\n━━━━━━━━━━━━━━━━━━"
    msg += "\n🤖 <i>Disney+ 輿情監控系統</i>"

    return msg


def send_telegram_notify(analysis: dict) -> bool:
    """
    透過 Telegram Bot 發送每日分析報告。
    
    Args:
        analysis: AI 分析結果 dict
    
    Returns:
        True = 發送成功, False = 發送失敗
    """
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "your_telegram_bot_token_here":
        print("  ⚠️ 未設定 Telegram Bot Token，跳過 Telegram 推播。")
        return False

    if not TELEGRAM_CHAT_ID or TELEGRAM_CHAT_ID == "your_telegram_chat_id_here":
        print("  ⚠️ 未設定 Telegram Chat ID，跳過 Telegram 推播。")
        return False

    message = _format_daily_report(analysis)

    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML",
        }
        response = requests.post(url, data=data, timeout=10)

        if response.status_code == 200:
            print("  ✅ Telegram 推播成功！")
            return True
        else:
            print(f"  ❌ Telegram 推播失敗 (HTTP {response.status_code}): {response.text}")
            return False

    except Exception as e:
        print(f"  ❌ Telegram 推播時發生錯誤: {e}")
        return False


def send_alert(message: str) -> bool:
    """發送緊急警報到 Telegram。"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False

    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": f"🚨 <b>緊急警報</b>\n{message}",
            "parse_mode": "HTML",
        }
        response = requests.post(url, data=data, timeout=10)
        return response.status_code == 200
    except Exception:
        return False


def send_test() -> bool:
    """發送測試訊息到 Telegram。"""
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "your_telegram_bot_token_here":
        print("  ❌ 請先在 .env 設定 TELEGRAM_BOT_TOKEN")
        return False
    if not TELEGRAM_CHAT_ID or TELEGRAM_CHAT_ID == "your_telegram_chat_id_here":
        print("  ❌ 請先在 .env 設定 TELEGRAM_CHAT_ID")
        return False

    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": "🧪 Disney+ 輿情監控系統測試訊息\n✅ Telegram Bot 連線成功！",
            "parse_mode": "HTML",
        }
        response = requests.post(url, data=data, timeout=10)
        if response.status_code == 200:
            print("  ✅ 測試訊息發送成功！請檢查你的 Telegram。")
            return True
        else:
            print(f"  ❌ 發送失敗: {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ 發送失敗: {e}")
        return False


if __name__ == "__main__":
    send_test()
