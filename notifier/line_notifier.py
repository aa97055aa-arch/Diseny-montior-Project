"""
Disney+ 品牌輿情監控系統 - Line Notify 推播模組
透過 Line Notify API 將每日分析摘要推播到使用者的 Line。

申請教學：
1. 前往 https://notify-bot.line.me/
2. 登入你的 Line 帳號
3. 點擊「發行權杖」(Generate Token)
4. 選擇要接收通知的聊天室 (建議先選「透過 1 對 1 聊天接收」)
5. 複製 Token 貼到 .env 檔案的 LINE_NOTIFY_TOKEN
"""

import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import LINE_NOTIFY_TOKEN


LINE_NOTIFY_API = "https://notify-api.line.me/api/notify"


def _format_daily_report(analysis: dict) -> str:
    """
    將分析結果格式化為 Line 推播訊息。
    
    Args:
        analysis: AI 分析結果 dict
    
    Returns:
        格式化的訊息字串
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

    return msg


def send_line_notify(analysis: dict) -> bool:
    """
    透過 Line Notify 發送每日分析報告。
    
    Args:
        analysis: AI 分析結果 dict
    
    Returns:
        True = 發送成功, False = 發送失敗
    """
    if not LINE_NOTIFY_TOKEN or LINE_NOTIFY_TOKEN == "your_line_notify_token_here":
        print("  ⚠️ 未設定 Line Notify Token，跳過 Line 推播。")
        return False

    message = _format_daily_report(analysis)

    try:
        headers = {
            "Authorization": f"Bearer {LINE_NOTIFY_TOKEN}",
        }
        data = {
            "message": message,
        }
        response = requests.post(LINE_NOTIFY_API, headers=headers, data=data, timeout=10)

        if response.status_code == 200:
            print("  ✅ Line Notify 推播成功！")
            return True
        else:
            print(f"  ❌ Line Notify 推播失敗 (HTTP {response.status_code}): {response.text}")
            return False

    except Exception as e:
        print(f"  ❌ Line Notify 推播時發生錯誤: {e}")
        return False


def send_alert(message: str) -> bool:
    """
    發送緊急警報到 Line。
    
    Args:
        message: 警報訊息
    
    Returns:
        True = 發送成功
    """
    if not LINE_NOTIFY_TOKEN or LINE_NOTIFY_TOKEN == "your_line_notify_token_here":
        return False

    try:
        headers = {"Authorization": f"Bearer {LINE_NOTIFY_TOKEN}"}
        data = {"message": f"\n🚨 緊急警報\n{message}"}
        response = requests.post(LINE_NOTIFY_API, headers=headers, data=data, timeout=10)
        return response.status_code == 200
    except Exception:
        return False


def send_test() -> bool:
    """發送測試訊息到 Line，確認 Token 是否正確設定。"""
    if not LINE_NOTIFY_TOKEN or LINE_NOTIFY_TOKEN == "your_line_notify_token_here":
        print("  ❌ 請先在 .env 設定 LINE_NOTIFY_TOKEN")
        return False

    try:
        headers = {"Authorization": f"Bearer {LINE_NOTIFY_TOKEN}"}
        data = {"message": "\n🧪 Disney+ 輿情監控系統測試訊息\n✅ Line Notify 連線成功！"}
        response = requests.post(LINE_NOTIFY_API, headers=headers, data=data, timeout=10)
        if response.status_code == 200:
            print("  ✅ 測試訊息發送成功！請檢查你的 Line。")
            return True
        else:
            print(f"  ❌ 發送失敗: {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ 發送失敗: {e}")
        return False


if __name__ == "__main__":
    send_test()
