"""
Disney+ 品牌輿情監控系統 - AI 情緒分析模組
使用 Google Gemini API 對搜集到的文章進行情緒分析與事件萃取。
"""

import json
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import GEMINI_API_KEY


def _get_gemini_model():
    """初始化 Gemini 模型。"""
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-2.0-flash")
        return model
    except Exception as e:
        print(f"  ⚠️ Gemini API 初始化失敗: {e}")
        return None


ANALYSIS_PROMPT = """你是一位專業的品牌輿情分析師，專門分析 Disney+ (迪士尼+) 串流平台的相關資訊。

請分析以下文章，並以 **嚴格的 JSON 格式** 回傳分析結果。

## 分析文章列表：
{articles_text}

## 請回傳以下 JSON 格式（不要加任何 markdown 標記，直接回傳純 JSON）：
{{
    "analysis_date": "{date}",
    "total_articles": {count},
    "overall_summary": "用 2-3 句話概述今日 Disney+ 的整體輿情狀況",
    "sentiment_distribution": {{
        "positive": 正面文章數量,
        "negative": 負面文章數量,
        "neutral": 中立文章數量
    }},
    "articles": [
        {{
            "title": "文章標題",
            "sentiment": "positive/negative/neutral 三擇一",
            "sentiment_score": 0.0 到 1.0 的分數 (1.0=極正面, 0.5=中立, 0.0=極負面),
            "key_topics": ["主題1", "主題2"],
            "summary": "一句話摘要這篇文章在說什麼",
            "is_event": true 或 false (是否為重大事件/活動),
            "event_type": "promotion/new_content/price_change/outage/other/none"
        }}
    ],
    "alerts": [
        {{
            "level": "high/medium/low",
            "message": "需要特別注意的事項"
        }}
    ],
    "key_events": ["事件1描述", "事件2描述"]
}}
"""


def _build_articles_text(articles: list[dict]) -> str:
    """將文章列表整理成 LLM 容易閱讀的文字格式。"""
    text_parts = []
    for i, article in enumerate(articles, 1):
        source = article.get("data_source", "unknown")
        title = article.get("title", "無標題")
        content = article.get("content", "") or article.get("summary", "")
        
        # PTT 文章額外加入推噓文資訊
        extra_info = ""
        if source == "ptt":
            push = article.get("push_count", 0)
            boo = article.get("boo_count", 0)
            board = article.get("board", "")
            extra_info = f"[PTT {board}] 推:{push} 噓:{boo}"
        elif source == "google_news":
            extra_info = f"[新聞] 來源:{article.get('source', '')}"
        elif source == "web_search":
            extra_info = "[網路搜尋]"

        text_parts.append(
            f"--- 文章 {i} ---\n"
            f"標題: {title}\n"
            f"來源: {extra_info}\n"
            f"內容: {content[:300]}\n"
        )

    return "\n".join(text_parts)


def analyze_articles(articles: list[dict]) -> dict:
    """
    使用 Gemini API 對文章進行情緒分析。
    
    Args:
        articles: 文章列表（來自 collectors 模組的輸出）
    
    Returns:
        AI 分析結果的 dict，包含情緒分佈、事件萃取、警報等
    """
    # 檢查 API Key
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        print("  ⚠️ 未設定 Gemini API Key，使用模擬分析模式...")
        return _mock_analysis(articles)

    model = _get_gemini_model()
    if not model:
        print("  ⚠️ Gemini 模型初始化失敗，使用模擬分析模式...")
        return _mock_analysis(articles)

    print(f"🤖 開始 AI 分析 ({len(articles)} 篇文章)...")

    # 組合 prompt
    articles_text = _build_articles_text(articles)
    today = datetime.now().strftime("%Y-%m-%d")
    prompt = ANALYSIS_PROMPT.format(
        articles_text=articles_text,
        date=today,
        count=len(articles),
    )

    try:
        response = model.generate_content(prompt)
        
        # 嘗試解析 JSON 回應
        response_text = response.text.strip()
        
        # 移除可能的 markdown code block 標記
        if response_text.startswith("```"):
            lines = response_text.split("\n")
            response_text = "\n".join(lines[1:-1])
        
        result = json.loads(response_text)
        print("  ✅ AI 分析完成！")
        return result

    except json.JSONDecodeError as e:
        print(f"  ⚠️ AI 回應的 JSON 格式有誤: {e}")
        print(f"  📝 原始回應: {response.text[:200]}...")
        return _mock_analysis(articles)
    except Exception as e:
        print(f"  ⚠️ AI 分析時發生錯誤: {e}")
        return _mock_analysis(articles)


def _mock_analysis(articles: list[dict]) -> dict:
    """
    模擬分析模式 —— 當沒有 API Key 或 API 呼叫失敗時，
    用簡單的關鍵字規則產生分析結果（僅供展示用）。
    """
    import random

    print("  🔄 使用模擬分析模式（關鍵字規則）...")

    positive_words = ["好看", "推薦", "期待", "精彩", "免費", "優惠", "促銷", "新上線", "經典"]
    negative_words = ["爛", "失望", "漲價", "當機", "退訂", "難看", "lag", "問題", "bug"]

    analyzed_articles = []
    pos_count = 0
    neg_count = 0
    neu_count = 0
    events = []

    for article in articles:
        title = article.get("title", "")
        content = article.get("content", "") or article.get("summary", "")
        full_text = (title + " " + content).lower()

        # 簡易關鍵字情緒判斷
        pos_score = sum(1 for w in positive_words if w in full_text)
        neg_score = sum(1 for w in negative_words if w in full_text)

        if pos_score > neg_score:
            sentiment = "positive"
            score = min(0.5 + pos_score * 0.1, 1.0)
            pos_count += 1
        elif neg_score > pos_score:
            sentiment = "negative"
            score = max(0.5 - neg_score * 0.1, 0.0)
            neg_count += 1
        else:
            sentiment = "neutral"
            score = 0.5
            neu_count += 1

        # 簡易事件偵測
        event_keywords = {
            "promotion": ["優惠", "促銷", "折扣", "免費"],
            "new_content": ["新上線", "上架", "首播", "新劇"],
            "price_change": ["漲價", "調漲", "方案"],
            "outage": ["當機", "無法", "lag", "連不上"],
        }
        is_event = False
        event_type = "none"
        for etype, keywords in event_keywords.items():
            if any(kw in full_text for kw in keywords):
                is_event = True
                event_type = etype
                events.append(f"{etype}: {title}")
                break

        analyzed_articles.append({
            "title": title,
            "sentiment": sentiment,
            "sentiment_score": round(score, 2),
            "key_topics": ["Disney+"],
            "summary": content[:100] if content else title,
            "is_event": is_event,
            "event_type": event_type,
        })

    today = datetime.now().strftime("%Y-%m-%d")

    result = {
        "analysis_date": today,
        "total_articles": len(articles),
        "overall_summary": f"今日共分析 {len(articles)} 篇文章。正面 {pos_count} 篇、負面 {neg_count} 篇、中立 {neu_count} 篇。（此為模擬分析，請設定 Gemini API Key 以獲得更精確的結果）",
        "sentiment_distribution": {
            "positive": pos_count,
            "negative": neg_count,
            "neutral": neu_count,
        },
        "articles": analyzed_articles,
        "alerts": [],
        "key_events": events[:5],
        "is_mock": True,  # 標記這是模擬結果
    }

    # 如果負面文章超過一半，加入警報
    if neg_count > len(articles) / 2:
        result["alerts"].append({
            "level": "high",
            "message": f"⚠️ 今日負面聲量偏高（{neg_count}/{len(articles)}），建議關注！",
        })

    print(f"  ✅ 模擬分析完成：正面 {pos_count} / 負面 {neg_count} / 中立 {neu_count}")
    return result


# ============================================
# 可直接執行此檔案來測試
# ============================================
if __name__ == "__main__":
    # 用假資料測試
    test_articles = [
        {
            "title": "Disney+ 推出年度最強新劇《星際大戰》外傳",
            "content": "迪士尼今日宣布最新原創影集即將上線，粉絲們都非常期待這部精彩大作。",
            "data_source": "google_news",
            "source": "科技新報",
        },
        {
            "title": "Disney+ 再度漲價引發用戶不滿",
            "content": "Disney+ 宣布下個月起方案調漲，許多網友表示考慮退訂，認為內容不值這個價格。",
            "data_source": "ptt",
            "board": "EAseries",
            "push_count": 5,
            "boo_count": 30,
        },
        {
            "title": "串流平台市場競爭激烈",
            "content": "Netflix、Disney+、HBO Max 等串流平台持續推出新方案搶客戶。",
            "data_source": "web_search",
        },
    ]

    result = analyze_articles(test_articles)
    print("\n" + json.dumps(result, ensure_ascii=False, indent=2))
