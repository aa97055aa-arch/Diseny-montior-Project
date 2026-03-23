"""
Disney+ 品牌輿情監控系統 - Google News RSS 新聞搜集器
透過 Google News 的 RSS Feed 抓取最新的 Disney+ 相關新聞。
"""

import feedparser
import requests
from datetime import datetime
from bs4 import BeautifulSoup
import time
import sys
import os

# 將專案根目錄加入 Python 路徑
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SEARCH_KEYWORDS, MAX_ARTICLES_PER_SOURCE, NEWS_LANGUAGE, NEWS_COUNTRY


def _build_rss_url(keyword: str) -> str:
    """
    組合 Google News RSS 的查詢網址。
    
    Args:
        keyword: 搜尋關鍵字 (例如 "Disney+")
    
    Returns:
        Google News RSS Feed URL
    """
    # Google News RSS 格式
    # hl=語言, gl=國家, ceid=國家:語言
    base_url = "https://news.google.com/rss/search"
    params = f"?q={keyword}&hl={NEWS_LANGUAGE}&gl={NEWS_COUNTRY}&ceid={NEWS_COUNTRY}:{NEWS_LANGUAGE}"
    return base_url + params


def _parse_article_content(url: str) -> str:
    """
    嘗試抓取新聞文章的內文摘要。
    
    Args:
        url: 文章網址
    
    Returns:
        文章內文的前 500 字，若抓取失敗則回傳空字串
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = response.apparent_encoding
        
        soup = BeautifulSoup(response.text, "lxml")
        
        # 移除 script 和 style 標籤
        for tag in soup(["script", "style", "nav", "header", "footer"]):
            tag.decompose()
        
        # 取得所有段落文字
        paragraphs = soup.find_all("p")
        content = " ".join(p.get_text(strip=True) for p in paragraphs)
        
        # 只取前 500 字
        return content[:500] if content else ""
    except Exception:
        return ""


def collect_news(fetch_content: bool = False) -> list[dict]:
    """
    從 Google News RSS 搜集 Disney+ 相關新聞。
    
    Args:
        fetch_content: 是否嘗試抓取每篇文章的內文（較慢）
    
    Returns:
        新聞列表，每筆包含：
        - title: 新聞標題
        - link: 新聞連結
        - published: 發布時間
        - source: 新聞來源
        - summary: 摘要/內文
        - collected_at: 搜集時間
        - data_source: 資料來源標記
    """
    all_articles = []
    seen_titles = set()  # 用來去重複

    print("📰 開始搜集 Google News RSS...")

    for keyword in SEARCH_KEYWORDS:
        rss_url = _build_rss_url(keyword)
        print(f"  🔍 搜尋關鍵字: {keyword}")

        try:
            feed = feedparser.parse(rss_url)

            for entry in feed.entries[:MAX_ARTICLES_PER_SOURCE]:
                # 跳過重複標題
                if entry.title in seen_titles:
                    continue
                seen_titles.add(entry.title)

                # 解析發布時間
                published = ""
                if hasattr(entry, "published"):
                    published = entry.published
                elif hasattr(entry, "updated"):
                    published = entry.updated

                # 從 RSS 取得摘要
                summary = ""
                if hasattr(entry, "summary"):
                    # 清除 HTML 標籤
                    soup = BeautifulSoup(entry.summary, "lxml")
                    summary = soup.get_text(strip=True)

                # 嘗試抓取完整內文
                content = ""
                if fetch_content:
                    content = _parse_article_content(entry.link)
                    time.sleep(1)  # 禮貌性延遲，避免被封鎖

                article = {
                    "title": entry.title,
                    "link": entry.link,
                    "published": published,
                    "source": entry.get("source", {}).get("title", "Google News"),
                    "summary": content if content else summary,
                    "collected_at": datetime.now().isoformat(),
                    "data_source": "google_news",
                }
                all_articles.append(article)

        except Exception as e:
            print(f"  ⚠️ 搜集 '{keyword}' 時發生錯誤: {e}")

    print(f"  ✅ 共搜集到 {len(all_articles)} 篇 Google News 新聞")
    return all_articles


# ============================================
# 可直接執行此檔案來測試
# ============================================
if __name__ == "__main__":
    import json

    articles = collect_news(fetch_content=False)

    print("\n" + "=" * 60)
    print(f"📊 搜集結果：共 {len(articles)} 篇")
    print("=" * 60)

    for i, article in enumerate(articles, 1):
        print(f"\n--- 第 {i} 篇 ---")
        print(f"  📌 標題: {article['title']}")
        print(f"  🔗 來源: {article['source']}")
        print(f"  📅 時間: {article['published']}")
        print(f"  📝 摘要: {article['summary'][:100]}...")

    # 儲存結果
    output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(output_path, exist_ok=True)
    
    output_file = os.path.join(output_path, f"{datetime.now().strftime('%Y-%m-%d')}_news_test.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    print(f"\n💾 已儲存至: {output_file}")
