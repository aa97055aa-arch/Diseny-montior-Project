"""
Disney+ 品牌輿情監控系統 - PTT 爬蟲搜集器
爬取 PTT 看板中與 Disney+ 相關的文章。
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SEARCH_KEYWORDS, PTT_BOARDS, MAX_ARTICLES_PER_SOURCE


PTT_BASE_URL = "https://www.ptt.cc"


def _get_session() -> requests.Session:
    """建立帶有年齡驗證 Cookie 的 Session（用於通過 PTT 的 over18 確認頁面）。"""
    session = requests.Session()
    session.cookies.set("over18", "1")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    return session


def _get_article_content(session: requests.Session, url: str) -> dict:
    """
    抓取單篇 PTT 文章的內文與推噓文。
    
    Args:
        session: requests Session
        url: 文章完整網址
    
    Returns:
        dict 包含 content (內文), push_count (推文數), boo_count (噓文數)
    """
    try:
        response = session.get(url, timeout=10)
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "lxml")

        # 抓取內文
        main_content = soup.find("div", id="main-content")
        if not main_content:
            return {"content": "", "push_count": 0, "boo_count": 0}

        # 移除推文區塊後取得純文字
        for tag in main_content.find_all("div", class_="push"):
            tag.decompose()
        for tag in main_content.find_all("span", class_="article-meta-value"):
            tag.decompose()
        for tag in main_content.find_all("div", class_="article-metaline"):
            tag.decompose()
        for tag in main_content.find_all("div", class_="article-metaline-right"):
            tag.decompose()

        content = main_content.get_text(strip=True)[:500]

        # 計算推噓文
        pushes = soup.find_all("div", class_="push")
        push_count = 0
        boo_count = 0
        for push in pushes:
            push_tag = push.find("span", class_="push-tag")
            if push_tag:
                tag_text = push_tag.get_text(strip=True)
                if tag_text == "推":
                    push_count += 1
                elif tag_text == "噓":
                    boo_count += 1

        return {
            "content": content,
            "push_count": push_count,
            "boo_count": boo_count,
        }
    except Exception:
        return {"content": "", "push_count": 0, "boo_count": 0}


def _search_board(session: requests.Session, board: str, pages: int = 3) -> list[dict]:
    """
    在指定 PTT 看板中搜尋包含 Disney+ 關鍵字的文章。
    
    Args:
        session: requests Session
        board: 看板名稱
        pages: 要爬幾頁
    
    Returns:
        符合關鍵字的文章列表
    """
    articles = []
    url = f"{PTT_BASE_URL}/bbs/{board}/index.html"

    for page in range(pages):
        try:
            response = session.get(url, timeout=10)
            response.encoding = "utf-8"
            soup = BeautifulSoup(response.text, "lxml")

            # 找到所有文章標題
            entries = soup.find_all("div", class_="r-ent")
            for entry in entries:
                title_tag = entry.find("div", class_="title")
                if not title_tag or not title_tag.find("a"):
                    continue

                title = title_tag.find("a").get_text(strip=True)
                link = PTT_BASE_URL + title_tag.find("a")["href"]

                # 檢查標題是否包含關鍵字
                title_lower = title.lower()
                is_match = any(
                    kw.lower() in title_lower for kw in SEARCH_KEYWORDS
                )
                if not is_match:
                    continue

                # 取得日期
                date_tag = entry.find("div", class_="date")
                date_str = date_tag.get_text(strip=True) if date_tag else ""

                # 取得推文數指標
                nrec_tag = entry.find("div", class_="nrec")
                nrec = nrec_tag.get_text(strip=True) if nrec_tag else "0"

                articles.append({
                    "title": title,
                    "link": link,
                    "date": date_str,
                    "popularity": nrec,
                    "board": board,
                })

            # 找到上一頁的連結
            paging = soup.find("div", class_="btn-group-paging")
            if paging:
                prev_link = paging.find_all("a")
                # 「上頁」通常是第二個按鈕
                for a_tag in prev_link:
                    if "上頁" in a_tag.get_text():
                        url = PTT_BASE_URL + a_tag["href"]
                        break
                else:
                    break
            else:
                break

            time.sleep(0.5)  # 禮貌性延遲

        except Exception as e:
            print(f"  ⚠️ 爬取 {board} 第 {page + 1} 頁時出錯: {e}")
            break

    return articles


def collect_ptt(fetch_content: bool = True) -> list[dict]:
    """
    從 PTT 各看板搜集 Disney+ 相關文章。
    
    Args:
        fetch_content: 是否抓取文章內文（較慢但分析更精確）
    
    Returns:
        文章列表，每筆包含：
        - title: 文章標題
        - link: 文章連結
        - content: 內文摘要
        - board: 所屬看板
        - push_count: 推文數
        - boo_count: 噓文數
        - popularity: 人氣指標
        - collected_at: 搜集時間
        - data_source: 資料來源標記
    """
    session = _get_session()
    all_articles = []

    print("📋 開始搜集 PTT 文章...")

    for board in PTT_BOARDS:
        print(f"  🔍 爬取看板: {board}")
        raw_articles = _search_board(session, board, pages=3)

        for raw in raw_articles[:MAX_ARTICLES_PER_SOURCE]:
            article = {
                "title": raw["title"],
                "link": raw["link"],
                "board": raw["board"],
                "popularity": raw["popularity"],
                "collected_at": datetime.now().isoformat(),
                "data_source": "ptt",
            }

            # 抓取內文
            if fetch_content:
                detail = _get_article_content(session, raw["link"])
                article["content"] = detail["content"]
                article["push_count"] = detail["push_count"]
                article["boo_count"] = detail["boo_count"]
                time.sleep(0.5)
            else:
                article["content"] = ""
                article["push_count"] = 0
                article["boo_count"] = 0

            all_articles.append(article)

    print(f"  ✅ 共搜集到 {len(all_articles)} 篇 PTT 文章")
    return all_articles


# ============================================
# 可直接執行此檔案來測試
# ============================================
if __name__ == "__main__":
    import json

    articles = collect_ptt(fetch_content=True)

    print("\n" + "=" * 60)
    print(f"📊 PTT 搜集結果：共 {len(articles)} 篇")
    print("=" * 60)

    for i, article in enumerate(articles, 1):
        print(f"\n--- 第 {i} 篇 ---")
        print(f"  📌 標題: {article['title']}")
        print(f"  📋 看板: {article['board']}")
        print(f"  👍 推: {article.get('push_count', 0)} / 👎 噓: {article.get('boo_count', 0)}")
        print(f"  📝 內文: {article['content'][:100]}...")

    # 儲存結果
    output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(output_path, exist_ok=True)
    
    output_file = os.path.join(output_path, f"{datetime.now().strftime('%Y-%m-%d')}_ptt_test.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    print(f"\n💾 已儲存至: {output_file}")
