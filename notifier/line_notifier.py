"""
Disney+ 品牌輿情監控系統 - LINE 官方帳號推播模組
透過 LINE Messaging API 將每日分析摘要推播到使用者的 LINE。

申請教學：
1. 前往 LINE Developers Console (https://developers.line.biz/)
2. 建立 Provider 與 Messaging API Channel
3. 在 Channel 設定中取得 "Channel access token" (LINE_CHANNEL_ACCESS_TOKEN)
4. 在 Basic settings 的最底下找到 "Your user ID" (LINE_USER_ID)
5. 複製這兩個數值貼到 .env 檔案中
"""

import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import LINE_CHANNEL_ACCESS_TOKEN, LINE_USER_ID


LINE_MESSAGING_API = "https://api.line.me/v2/bot/message/push"


def _format_daily_report(analysis: dict) -> str:
    """
    將分析結果格式化為 Line 推播訊息。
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

    msg = f"""
📊 Disney+ 每日輿情報告
📅 日期：{date}
━━━━━━━━━━━━━━━━━━

📈 聲量統計（共 {total} 篇）
  👍 正面：{pos} 篇
  👎 負面：{neg} 篇
  ➖ 中立：{neu} 篇

📝 AI 摘要：
{summary}
"""

    if events:
        msg += "\n🔔 重要事件：\n"
        for event in events[:5]:
            msg += f"  • {event}\n"

    if alerts:
        msg += "\n⚠️ 警報：\n"
        for alert in alerts:
            level = alert.get("level", "low")
            icon = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
            msg += f"  {icon} {alert.get('message', '')}\n"

    msg += "\n━━━━━━━━━━━━━━━━━━"
    msg += "\n🤖 Disney+ 輿情監控系統"

    return msg.strip()


def send_line_notify(analysis: dict) -> bool:
    """發送每日報告"""
    if not LINE_CHANNEL_ACCESS_TOKEN or LINE_CHANNEL_ACCESS_TOKEN == "your_line_channel_access_token_here":
        print("  ⚠️ 未設定 LINE Channel Token，跳過 LINE 推播。")
        return False
    if not LINE_USER_ID or LINE_USER_ID == "your_line_user_id_here":
        print("  ⚠️ 未設定 LINE User ID，跳過 LINE 推播。")
        return False

    message = _format_daily_report(analysis)

    try:
        headers = {
            "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }
        data = {
            "to": LINE_USER_ID,
            "messages": [{"type": "text", "text": message}]
        }
        response = requests.post(LINE_MESSAGING_API, headers=headers, json=data, timeout=10)

        if response.status_code == 200:
            print("  ✅ LINE 推播成功！")
            return True
        else:
            print(f"  ❌ LINE 推播失敗 (HTTP {response.status_code}): {response.text}")
            return False

    except Exception as e:
        print(f"  ❌ LINE 推播時發生錯誤: {e}")
        return False


def send_alert(message: str) -> bool:
    """發送緊急警報"""
    if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_USER_ID:
        return False
    if LINE_CHANNEL_ACCESS_TOKEN == "your_line_channel_access_token_here":
        return False

    try:
        headers = {
            "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }
        data = {
            "to": LINE_USER_ID,
            "messages": [{"type": "text", "text": f"🚨 緊急警報\n{message}"}]
        }
        response = requests.post(LINE_MESSAGING_API, headers=headers, json=data, timeout=10)
        return response.status_code == 200
    except Exception:
        return False


def send_test() -> bool:
    """發送測試訊息"""
    if not LINE_CHANNEL_ACCESS_TOKEN or LINE_CHANNEL_ACCESS_TOKEN == "your_line_channel_access_token_here":
        print("  ❌ 請先在 .env 設定 LINE_CHANNEL_ACCESS_TOKEN")
        return False
    if not LINE_USER_ID or LINE_USER_ID == "your_line_user_id_here":
        print("  ❌ 請先在 .env 設定 LINE_USER_ID")
        return False

    try:
        headers = {
            "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }
        data = {
            "to": LINE_USER_ID,
            "messages": [{"type": "text", "text": "🧪 Disney+ 輿情監控系統測試訊息\n✅ LINE 官方帳號連線成功！"}]
        }
        response = requests.post(LINE_MESSAGING_API, headers=headers, json=data, timeout=10)
        if response.status_code == 200:
            print("  ✅ 測試訊息發送成功！請檢查你的 LINE。")
            return True
        else:
            print(f"  ❌ 發送失敗 (HTTP {response.status_code}): {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ 發送失敗: {e}")
        return False


if __name__ == "__main__":
    send_test()
