"""
Disney+ 品牌輿情監控系統 - Tavily AI 搜尋搜集器
透過 Tavily AI Search API 搜集 Disney+ 相關資訊。

Tavily 是專為 AI / LLM 設計的搜尋引擎 API，
能回傳結構化的搜尋結果，非常適合用來做輿情資料搜集。

申請 API Key：https://tavily.com/
（免費方案每月 1,000 次搜尋）
"""

import requests
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SEARCH_KEYWORDS, MAX_ARTICLES_PER_SOURCE, TAVILY_API_KEY


TAVILY_SEARCH_URL = "https://api.tavily.com/search"


def _tavily_search(query: str, max_results: int = 5) -> tuple[list[dict], str]:
    """
    呼叫 Tavily Search API 進行搜尋。

    Args:
        query: 搜尋關鍵字
        max_results: 最大結果數

    Returns:
        搜尋結果列表
    """
    try:
        payload = {
            "api_key": TAVILY_API_KEY,
            "query": query,
            "search_depth": "advanced",       # basic 或 advanced (更深入)
            "include_answer": True,            # 讓 Tavily AI 產生摘要答案
            "include_raw_content": False,      # 不需要完整原始 HTML
            "max_results": max_results,
            "topic": "news",                   # 偏向搜尋新聞類結果
        }

        response = requests.post(TAVILY_SEARCH_URL, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()

        results = []

        # 取得 AI 生成的摘要答案
        ai_answer = data.get("answer", "")

        # 取得搜尋結果
        for item in data.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "link": item.get("url", ""),
                "summary": item.get("content", ""),
                "relevance_score": item.get("score", 0),
            })

        return results, ai_answer

    except requests.exceptions.HTTPError as e:
        print(f"  ⚠️ Tavily API 回應錯誤: {e}")
        return [], ""
    except Exception as e:
        print(f"  ⚠️ Tavily 搜尋 '{query}' 時出錯: {e}")
        return [], ""


def collect_tavily() -> list[dict]:
    """
    透過 Tavily AI Search API 搜集 Disney+ 相關資訊。

    Returns:
        搜尋結果列表，每筆包含：
        - title: 頁面標題
        - link: 網頁連結
        - summary: 內容摘要
        - relevance_score: Tavily 相關性分數
        - ai_answer: Tavily AI 產生的綜合摘要
        - collected_at: 搜集時間
        - data_source: 資料來源標記
    """
    # 檢查 API Key
    if not TAVILY_API_KEY or TAVILY_API_KEY == "your_tavily_api_key_here":
        print("  ⚠️ 未設定 Tavily API Key，跳過 Tavily 搜尋。")
        return []

    all_results = []
    seen_links = set()

    print("🔎 開始搜集 Tavily AI 搜尋結果...")

    for keyword in SEARCH_KEYWORDS:
        search_query = f"{keyword} 最新消息 新聞 評價"
        print(f"  🔍 Tavily 搜尋: {search_query}")

        results, ai_answer = _tavily_search(
            search_query, max_results=MAX_ARTICLES_PER_SOURCE
        )

        for result in results:
            if result["link"] in seen_links:
                continue
            seen_links.add(result["link"])

            result["ai_answer"] = ai_answer
            result["collected_at"] = datetime.now().isoformat()
            result["data_source"] = "tavily"
            all_results.append(result)

    print(f"  ✅ 共搜集到 {len(all_results)} 筆 Tavily 搜尋結果")
    return all_results


# ============================================
# 可直接執行此檔案來測試
# ============================================
if __name__ == "__main__":
    import json

    results = collect_tavily()

    if not results:
        print("\n❌ 未取得任何結果。請確認 .env 中的 TAVILY_API_KEY 已正確設定。")
        print("   申請網址: https://tavily.com/")
    else:
        print("\n" + "=" * 60)
        print(f"📊 Tavily 搜尋結果：共 {len(results)} 筆")
        print("=" * 60)

        # 印出 AI 綜合摘要
        if results[0].get("ai_answer"):
            print(f"\n🤖 Tavily AI 摘要:\n{results[0]['ai_answer']}")

        for i, result in enumerate(results, 1):
            print(f"\n--- 第 {i} 筆 (相關度: {result.get('relevance_score', 0):.2f}) ---")
            print(f"  📌 標題: {result['title']}")
            print(f"  🔗 連結: {result['link']}")
            print(f"  📝 摘要: {result['summary'][:100]}...")

        # 儲存結果
        output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        os.makedirs(output_path, exist_ok=True)

        output_file = os.path.join(
            output_path, f"{datetime.now().strftime('%Y-%m-%d')}_tavily_test.json"
        )
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已儲存至: {output_file}")
