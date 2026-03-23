"""
Disney+ 品牌輿情監控系統 - Apify 爬蟲搜集器
透過 Apify 平台的 Actors（雲端爬蟲）搜集 Disney+ 相關資訊。

Apify 提供上千種現成的爬蟲 Actor，例如：
  - Google Search Scraper: 搜尋引擎結果爬取
  - Twitter/X Scraper: 社群媒體爬取
  - Web Scraper: 通用網頁爬蟲

申請 API Token：https://apify.com/ → Settings → Integrations
"""

import requests
from datetime import datetime
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SEARCH_KEYWORDS, MAX_ARTICLES_PER_SOURCE, APFY_TOKEN


APIFY_API_BASE = "https://api.apify.com/v2"


def _run_actor(actor_id: str, run_input: dict, timeout_secs: int = 120) -> list[dict]:
    """
    呼叫 Apify Actor 並等待結果。

    Args:
        actor_id: Actor 的 ID (例如 "apify/google-search-scraper")
        run_input: Actor 的輸入參數
        timeout_secs: 最長等待秒數

    Returns:
        Actor 執行結果的資料列表
    """
    try:
        # 啟動 Actor
        url = f"{APIFY_API_BASE}/acts/{actor_id}/runs"
        headers = {"Authorization": f"Bearer {APFY_TOKEN}"}
        params = {"timeout": timeout_secs, "waitForFinish": timeout_secs}

        response = requests.post(
            url, json=run_input, headers=headers, params=params, timeout=timeout_secs + 30
        )
        response.raise_for_status()
        run_data = response.json().get("data", {})

        # 取得執行結果
        dataset_id = run_data.get("defaultDatasetId")
        if not dataset_id:
            print(f"  ⚠️ Actor {actor_id} 未回傳 dataset")
            return []

        # 取得 dataset 中的資料
        dataset_url = f"{APIFY_API_BASE}/datasets/{dataset_id}/items"
        dataset_response = requests.get(
            dataset_url, headers=headers, timeout=30
        )
        dataset_response.raise_for_status()

        return dataset_response.json()

    except requests.exceptions.HTTPError as e:
        print(f"  ⚠️ Apify Actor {actor_id} HTTP 錯誤: {e}")
        return []
    except Exception as e:
        print(f"  ⚠️ Apify Actor {actor_id} 執行失敗: {e}")
        return []


def collect_apify_google_search() -> list[dict]:
    """
    使用 Apify 的 Google Search Scraper 搜集 Disney+ 相關結果。

    Returns:
        搜尋結果列表
    """
    all_results = []
    seen_links = set()

    print("🕷️ 開始 Apify Google Search 搜集...")

    for keyword in SEARCH_KEYWORDS[:2]:  # 限制關鍵字數量避免超出額度
        search_query = f"{keyword} 最新消息 新聞 評價"
        print(f"  🔍 Apify 搜尋: {search_query}")

        run_input = {
            "queries": search_query,
            "maxPagesPerQuery": 1,
            "resultsPerPage": MAX_ARTICLES_PER_SOURCE,
            "languageCode": "zh-TW",
            "countryCode": "tw",
        }

        results = _run_actor("apify/google-search-scraper", run_input, timeout_secs=60)

        for item in results:
            # Google Search Scraper 的回傳格式
            organic = item.get("organicResults", [])
            for result in organic:
                link = result.get("url", "")
                if link in seen_links:
                    continue
                seen_links.add(link)

                all_results.append({
                    "title": result.get("title", ""),
                    "link": link,
                    "summary": result.get("description", ""),
                    "position": result.get("position", 0),
                    "collected_at": datetime.now().isoformat(),
                    "data_source": "apify_google",
                })

        time.sleep(1)

    print(f"  ✅ Apify Google Search 共搜集到 {len(all_results)} 筆")
    return all_results


def collect_apify_web_scraper(urls: list[str] = None) -> list[dict]:
    """
    使用 Apify 的 Web Scraper 爬取指定網頁內容。

    Args:
        urls: 要爬取的網頁清單（若為 None，則爬取 Disney+ 官方頁面）

    Returns:
        爬取結果列表
    """
    if urls is None:
        urls = [
            "https://www.disneyplus.com/zh-hant",
            "https://tw.news.yahoo.com/tag/disney+",
        ]

    print(f"🕷️ 開始 Apify Web Scraper 爬取 ({len(urls)} 個頁面)...")

    run_input = {
        "startUrls": [{"url": u} for u in urls],
        "maxCrawlPages": len(urls),
        "crawlerType": "cheerio",  # 輕量爬蟲，較快
    }

    results = _run_actor("apify/website-content-crawler", run_input, timeout_secs=90)

    parsed = []
    for item in results:
        parsed.append({
            "title": item.get("title", ""),
            "link": item.get("url", ""),
            "summary": (item.get("text", "") or "")[:500],
            "collected_at": datetime.now().isoformat(),
            "data_source": "apify_web",
        })

    print(f"  ✅ Apify Web Scraper 共爬取 {len(parsed)} 個頁面")
    return parsed


def collect_apify() -> list[dict]:
    """
    Apify 搜集主函式：整合所有 Apify Actor 的結果。

    Returns:
        所有 Apify 搜集結果
    """
    if not APFY_TOKEN or APFY_TOKEN == "your_apify_token_here":
        print("  ⚠️ 未設定 Apify Token，跳過 Apify 搜集。")
        return []

    all_results = []

    # 使用 Google Search Actor
    try:
        google_results = collect_apify_google_search()
        all_results.extend(google_results)
    except Exception as e:
        print(f"  ⚠️ Apify Google Search 失敗: {e}")

    # 可選：使用 Web Scraper Actor
    # try:
    #     web_results = collect_apify_web_scraper()
    #     all_results.extend(web_results)
    # except Exception as e:
    #     print(f"  ⚠️ Apify Web Scraper 失敗: {e}")

    print(f"  ✅ Apify 總計搜集 {len(all_results)} 筆資料")
    return all_results


# ============================================
# 可直接執行此檔案來測試
# ============================================
if __name__ == "__main__":
    import json

    results = collect_apify()

    if not results:
        print("\n❌ 未取得任何結果。請確認 .env 中的 APIFY_TOKEN 已正確設定。")
    else:
        print("\n" + "=" * 60)
        print(f"📊 Apify 搜集結果：共 {len(results)} 筆")
        print("=" * 60)

        for i, result in enumerate(results, 1):
            print(f"\n--- 第 {i} 筆 ---")
            print(f"  📌 標題: {result['title']}")
            print(f"  🔗 連結: {result['link']}")
            print(f"  📝 摘要: {result['summary'][:100]}...")

        # 儲存結果
        output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        os.makedirs(output_path, exist_ok=True)

        output_file = os.path.join(
            output_path, f"{datetime.now().strftime('%Y-%m-%d')}_apify_test.json"
        )
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已儲存至: {output_file}")
