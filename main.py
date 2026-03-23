"""
Disney+ 品牌輿情監控系統 - 主程式
整合所有模組：搜集 → 分析 → 儲存 → 通知

使用方式：
  python main.py           # 執行一次完整流程
  python main.py --demo    # 使用展示模式 (不需要網路連線)
"""

import json
import sys
import os
import argparse
from datetime import datetime
from pathlib import Path

# 確保可以 import 專案模組
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DATA_DIR, check_api_keys
from collectors.news_collector import collect_news
from collectors.ptt_collector import collect_ptt
from collectors.web_search_collector import collect_web_search
from collectors.tavily_collector import collect_tavily
from collectors.apify_collector import collect_apify
from analyzer.sentiment_analyzer import analyze_articles
from notifier.line_notifier import send_line_notify
from notifier.telegram_notifier import send_telegram_notify


def run_collection() -> list[dict]:
    """
    步驟 1：執行所有資料搜集器。
    
    Returns:
        所有搜集到的文章列表
    """
    print("\n" + "=" * 60)
    print("📥 步驟 1/4：資料搜集")
    print("=" * 60)

    all_articles = []

    # 1a. Google News RSS
    try:
        news_articles = collect_news(fetch_content=False)
        all_articles.extend(news_articles)
    except Exception as e:
        print(f"  ⚠️ Google News 搜集失敗: {e}")

    # 1b. PTT 爬蟲
    try:
        ptt_articles = collect_ptt(fetch_content=True)
        all_articles.extend(ptt_articles)
    except Exception as e:
        print(f"  ⚠️ PTT 搜集失敗: {e}")

    # 1c. 網路搜尋 (Tavily 優先，DuckDuckGo 備案)
    from config import TAVILY_API_KEY
    tavily_available = bool(TAVILY_API_KEY and TAVILY_API_KEY != "your_tavily_api_key_here")

    if tavily_available:
        try:
            tavily_results = collect_tavily()
            if tavily_results:
                all_articles.extend(tavily_results)
                print("  ✅ 使用 Tavily AI 搜尋成功")
            else:
                raise Exception("Tavily 回傳空結果")
        except Exception as e:
            print(f"  ⚠️ Tavily 搜尋失敗: {e}")
            print("  🔄 自動切換備案：DuckDuckGo 搜尋...")
            try:
                web_results = collect_web_search()
                all_articles.extend(web_results)
            except Exception as e2:
                print(f"  ⚠️ DuckDuckGo 備案也失敗: {e2}")
    else:
        print("  ℹ️ 未設定 Tavily API Key，使用 DuckDuckGo 搜尋")
        try:
            web_results = collect_web_search()
            all_articles.extend(web_results)
        except Exception as e:
            print(f"  ⚠️ DuckDuckGo 搜尋失敗: {e}")

    # 1d. Apify 雲端爬蟲
    try:
        apify_results = collect_apify()
        all_articles.extend(apify_results)
    except Exception as e:
        print(f"  ⚠️ Apify 搜集失敗: {e}")

    print(f"\n📊 搜集總計：{len(all_articles)} 篇文章/網頁")
    return all_articles


def run_analysis(articles: list[dict]) -> dict:
    """
    步驟 2：對搜集到的文章執行 AI 分析。
    
    Args:
        articles: 搜集到的文章列表
    
    Returns:
        AI 分析結果
    """
    print("\n" + "=" * 60)
    print("🤖 步驟 2/4：AI 分析")
    print("=" * 60)

    if not articles:
        print("  ⚠️ 沒有文章可供分析。")
        return {
            "analysis_date": datetime.now().strftime("%Y-%m-%d"),
            "total_articles": 0,
            "overall_summary": "今日未搜集到任何文章。",
            "sentiment_distribution": {"positive": 0, "negative": 0, "neutral": 0},
            "articles": [],
            "alerts": [],
            "key_events": [],
        }

    result = analyze_articles(articles)
    return result


def run_save(articles: list[dict], analysis: dict):
    """
    步驟 3：儲存原始資料與分析結果。
    
    Args:
        articles: 搜集到的原始文章
        analysis: AI 分析結果
    """
    print("\n" + "=" * 60)
    print("💾 步驟 3/4：儲存資料")
    print("=" * 60)

    today = datetime.now().strftime("%Y-%m-%d")

    # 儲存原始搜集資料
    raw_file = DATA_DIR / f"{today}_raw.json"
    latest_raw_file = DATA_DIR / "latest_raw.json"
    with open(raw_file, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    with open(latest_raw_file, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    print(f"  📄 原始資料已儲存: {raw_file} (並更新 latest_raw.json)")

    # 儲存分析結果
    analysis_file = DATA_DIR / f"{today}_analysis.json"
    latest_analysis_file = DATA_DIR / "latest_analysis.json"
    latest_analysis_js = DATA_DIR / "latest_analysis.js"
    with open(analysis_file, "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)
    with open(latest_analysis_file, "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)
    # 同時儲存一份 JS 檔案供本地 HTML 直接引入，避免 CORS 問題
    with open(latest_analysis_js, "w", encoding="utf-8") as f:
        js_content = "const dashboardData = " + json.dumps(analysis, ensure_ascii=False) + ";"
        f.write(js_content)
    print(f"  📄 分析結果已儲存: {analysis_file}\n  (並更新 latest_analysis.json 與 latest_analysis.js)")


def run_notify(analysis: dict):
    """
    步驟 4：推播通知。
    
    Args:
        analysis: AI 分析結果
    """
    print("\n" + "=" * 60)
    print("📣 步驟 4/4：推播通知")
    print("=" * 60)

    # Line 通知
    send_line_notify(analysis)

    # Telegram 通知
    send_telegram_notify(analysis)


def run_full_pipeline():
    """執行完整的分析流程：搜集 → 分析 → 儲存 → 通知。"""
    start_time = datetime.now()

    print("🚀" * 20)
    print("🏰 Disney+ 品牌輿情監控系統 - 開始執行")
    print(f"⏰ 執行時間: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("🚀" * 20)

    # 檢查 API Key 狀態
    check_api_keys()

    # 步驟 1：搜集
    articles = run_collection()

    # 步驟 2：分析
    analysis = run_analysis(articles)

    # 步驟 3：儲存
    run_save(articles, analysis)

    # 步驟 4：通知
    run_notify(analysis)

    # 完成
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print("\n" + "🎉" * 20)
    print("✅ 完整流程執行完畢！")
    print(f"⏱️  耗時: {duration:.1f} 秒")
    print(f"📊 分析結果: 正面 {analysis['sentiment_distribution']['positive']} / "
          f"負面 {analysis['sentiment_distribution']['negative']} / "
          f"中立 {analysis['sentiment_distribution']['neutral']}")
    print(f"📁 資料存放於: {DATA_DIR}")
    print(f"🌐 啟動儀表板: streamlit run dashboard/app.py")
    print("🎉" * 20)

    return analysis


def run_demo():
    """展示模式：使用假資料測試分析 → 儲存 → 通知流程。"""
    print("🎭 展示模式：使用模擬資料...")

    demo_articles = [
        {"title": "Disney+ 推出星際大戰全新外傳影集", "content": "迪士尼今日宣布，期待已久的新影集即將獨家上線 Disney+，粉絲非常期待！", "data_source": "google_news", "source": "科技新報"},
        {"title": "Disney+ 宣布調漲月費方案", "content": "Disney+ 將於下月起調整訂閱價格，基本方案從每月 270 元調漲至 320 元，引發用戶討論。", "data_source": "google_news", "source": "數位時代"},
        {"title": "[心得] Disney+ 最近的新劇很好看", "content": "推薦大家去看最新上架的漫威影集，畫面精美劇情精彩，值得訂閱！", "data_source": "ptt", "board": "EAseries", "push_count": 45, "boo_count": 3},
        {"title": "[問題] Disney+ 今天是不是當機了", "content": "剛剛要看影片一直 loading，是不是又出問題了？有人也這樣嗎？", "data_source": "ptt", "board": "EAseries", "push_count": 12, "boo_count": 0},
        {"title": "Disney+ 學生免費試用 3 個月活動開跑", "content": "Disney+ 推出學生優惠活動，憑學生證可免費試用 3 個月，快去註冊！", "data_source": "web_search"},
    ]

    analysis = run_analysis(demo_articles)
    run_save(demo_articles, analysis)
    run_notify(analysis)

    print("\n✅ 展示模式完成！可以啟動儀表板查看結果：")
    print("   streamlit run dashboard/app.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Disney+ 品牌輿情監控系統")
    parser.add_argument("--demo", action="store_true", help="使用展示模式 (模擬資料)")
    args = parser.parse_args()

    if args.demo:
        run_demo()
    else:
        run_full_pipeline()
