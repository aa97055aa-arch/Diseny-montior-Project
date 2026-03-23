"""
Disney+ 品牌輿情監控系統 - 網路搜尋搜集器
使用 DuckDuckGo 搜尋來補充額外資料來源。
（不需要 API Key，免費使用）
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import sys
import os
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SEARCH_KEYWORDS, MAX_ARTICLES_PER_SOURCE


def _search_duckduckgo(keyword: str, max_results: int = 5) -> list[dict]:
    """
    透過 DuckDuckGo HTML 搜尋結果頁面抓取搜尋結果。
    
    Args:
        keyword: 搜尋關鍵字
        max_results: 最大結果數
    
    Returns:
        搜尋結果列表
    """
    results = []

    try:
        url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(keyword)}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = "utf-8"

        soup = BeautifulSoup(response.text, "lxml")
        result_links = soup.find_all("a", class_="result__a")

        for link in result_links[:max_results]:
            title = link.get_text(strip=True)
            href = link.get("href", "")

            # DuckDuckGo 的連結可能是轉址格式，需要解析
            if "uddg=" in href:
                href = urllib.parse.unquote(href.split("uddg=")[-1].split("&")[0])

            # 取得摘要
            snippet = ""
            parent = link.find_parent("div", class_="result")
            if parent:
                snippet_tag = parent.find("a", class_="result__snippet")
                if snippet_tag:
                    snippet = snippet_tag.get_text(strip=True)

            if title and href:
                results.append({
                    "title": title,
                    "link": href,
                    "summary": snippet,
                })

    except Exception as e:
        print(f"  ⚠️ DuckDuckGo 搜尋 '{keyword}' 時出錯: {e}")

    return results


def collect_web_search() -> list[dict]:
    """
    從 DuckDuckGo 搜尋引擎搜集 Disney+ 相關網頁。
    
    Returns:
        搜尋結果列表，每筆包含：
        - title: 頁面標題
        - link: 網頁連結
        - summary: 摘要文字
        - collected_at: 搜集時間
        - data_source: 資料來源標記
    """
    all_results = []
    seen_links = set()

    print("🌐 開始搜集網路搜尋結果...")

    for keyword in SEARCH_KEYWORDS:
        # 加上時間限制詞來確保是近期資料
        search_query = f"{keyword} 最新消息 新聞"
        print(f"  🔍 搜尋: {search_query}")

        results = _search_duckduckgo(search_query, max_results=MAX_ARTICLES_PER_SOURCE)

        for result in results:
            if result["link"] in seen_links:
                continue
            seen_links.add(result["link"])

            result["collected_at"] = datetime.now().isoformat()
            result["data_source"] = "web_search"
            all_results.append(result)

        time.sleep(2)  # 禮貌性延遲

    print(f"  ✅ 共搜集到 {len(all_results)} 筆網路搜尋結果")
    return all_results


# ============================================
# 可直接執行此檔案來測試
# ============================================
if __name__ == "__main__":
    import json

    results = collect_web_search()

    print("\n" + "=" * 60)
    print(f"📊 網路搜尋結果：共 {len(results)} 筆")
    print("=" * 60)

    for i, result in enumerate(results, 1):
        print(f"\n--- 第 {i} 筆 ---")
        print(f"  📌 標題: {result['title']}")
        print(f"  🔗 連結: {result['link']}")
        print(f"  📝 摘要: {result['summary'][:100]}...")

    # 儲存結果
    output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(output_path, exist_ok=True)
    
    output_file = os.path.join(output_path, f"{datetime.now().strftime('%Y-%m-%d')}_web_test.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n💾 已儲存至: {output_file}")
