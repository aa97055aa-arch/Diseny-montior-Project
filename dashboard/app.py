"""
Disney+ 品牌輿情監控系統 - Streamlit 儀表板
使用 Streamlit + Plotly 呈現分析結果。

啟動方式：
  streamlit run dashboard/app.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# 將專案根目錄加入 Python 路徑
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATA_DIR

# ============================================
# 頁面設定
# ============================================
st.set_page_config(
    page_title="Disney+ 輿情監控儀表板",
    page_icon="🏰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================
# 自訂 CSS 樣式
# ============================================
st.markdown("""
<style>
    /* 主標題區域 */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    .main-header h1 {
        color: #e0e0e0;
        font-size: 2.2rem;
        margin-bottom: 0.5rem;
    }
    .main-header p {
        color: #a0a0c0;
        font-size: 1rem;
    }

    /* 指標卡片 */
    .metric-card {
        background: linear-gradient(135deg, #1e1e30, #2a2a4a);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .metric-card h3 {
        color: #a0a0c0;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
    }
    .metric-card .value {
        font-size: 2.5rem;
        font-weight: bold;
    }
    .positive { color: #4ade80; }
    .negative { color: #f87171; }
    .neutral { color: #60a5fa; }
    .total { color: #c084fc; }

    /* 警報區域 */
    .alert-high {
        background: rgba(239, 68, 68, 0.15);
        border-left: 4px solid #ef4444;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.5rem;
    }
    .alert-medium {
        background: rgba(234, 179, 8, 0.15);
        border-left: 4px solid #eab308;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.5rem;
    }

    /* 隱藏 Streamlit 預設裝飾 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ============================================
# 資料載入
# ============================================
@st.cache_data(ttl=300)
def load_analysis_data() -> list[dict]:
    """載入所有歷史分析結果。"""
    data_files = []
    
    if not DATA_DIR.exists():
        return []
    
    for file in sorted(DATA_DIR.glob("*_analysis.json"), reverse=True):
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["_filename"] = file.name
                data_files.append(data)
        except Exception:
            continue
    
    return data_files


def load_latest_analysis() -> dict | None:
    """載入最新一筆的分析結果。"""
    all_data = load_analysis_data()
    return all_data[0] if all_data else None


def generate_demo_data() -> dict:
    """產生展示用的假資料。"""
    today = datetime.now().strftime("%Y-%m-%d")
    return {
        "analysis_date": today,
        "total_articles": 15,
        "overall_summary": "今日 Disney+ 輿情整體偏正面。多數討論圍繞在新上線的《星際大戰》外傳影集，粉絲反應熱烈。同時有少量關於訂閱方案價格的負面討論。",
        "sentiment_distribution": {"positive": 8, "negative": 4, "neutral": 3},
        "articles": [
            {"title": "Disney+ 星際大戰外傳大受好評", "sentiment": "positive", "sentiment_score": 0.9, "key_topics": ["星際大戰", "新劇"], "summary": "粉絲對新影集評價極高", "is_event": True, "event_type": "new_content"},
            {"title": "Disney+ 訂閱方案再調整", "sentiment": "negative", "sentiment_score": 0.3, "key_topics": ["價格", "方案"], "summary": "部分用戶對價格調整不滿", "is_event": True, "event_type": "price_change"},
            {"title": "串流平台市場分析", "sentiment": "neutral", "sentiment_score": 0.5, "key_topics": ["市場", "競爭"], "summary": "分析師評估串流市場競爭態勢", "is_event": False, "event_type": "none"},
            {"title": "Disney+ 推出學生優惠方案", "sentiment": "positive", "sentiment_score": 0.85, "key_topics": ["優惠", "學生"], "summary": "新方案吸引年輕族群", "is_event": True, "event_type": "promotion"},
            {"title": "Disney+ 年度觀看排行榜出爐", "sentiment": "positive", "sentiment_score": 0.75, "key_topics": ["排行", "熱門"], "summary": "漫威系列佔據榜首", "is_event": False, "event_type": "none"},
        ],
        "alerts": [
            {"level": "medium", "message": "方案價格調整引起部分用戶不滿，建議持續關注退訂率"},
        ],
        "key_events": [
            "《星際大戰》外傳影集首播獲得高度評價",
            "Disney+ 宣布學生優惠方案",
            "訂閱方案調整引發討論",
        ],
        "is_demo": True,
    }


# ============================================
# 主頁面渲染
# ============================================
def render_header():
    """渲染主標題區域。"""
    st.markdown("""
    <div class="main-header">
        <h1>🏰 Disney+ 品牌輿情監控儀表板</h1>
        <p>即時追蹤 Disney+ 在網路上的品牌聲量與情緒變化</p>
    </div>
    """, unsafe_allow_html=True)


def render_metrics(analysis: dict):
    """渲染聲量指標卡片。"""
    sentiment = analysis.get("sentiment_distribution", {})
    total = analysis.get("total_articles", 0)
    pos = sentiment.get("positive", 0)
    neg = sentiment.get("negative", 0)
    neu = sentiment.get("neutral", 0)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>📊 總文章數</h3>
            <div class="value total">{total}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>👍 正面聲量</h3>
            <div class="value positive">{pos}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>👎 負面聲量</h3>
            <div class="value negative">{neg}</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>➖ 中立聲量</h3>
            <div class="value neutral">{neu}</div>
        </div>
        """, unsafe_allow_html=True)


def render_charts(analysis: dict):
    """渲染圖表區域。"""
    sentiment = analysis.get("sentiment_distribution", {})

    col_left, col_right = st.columns(2)

    # 左半邊：圓餅圖
    with col_left:
        st.subheader("🥧 正負面聲量分佈")
        fig_pie = px.pie(
            names=["正面 👍", "負面 👎", "中立 ➖"],
            values=[
                sentiment.get("positive", 0),
                sentiment.get("negative", 0),
                sentiment.get("neutral", 0),
            ],
            color_discrete_sequence=["#4ade80", "#f87171", "#60a5fa"],
            hole=0.4,
        )
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            showlegend=True,
            legend=dict(orientation="h", y=-0.1),
            height=350,
        )
        fig_pie.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont_size=14,
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # 右半邊：歷史趨勢折線圖
    with col_right:
        st.subheader("📈 聲量歷史趨勢")
        all_data = load_analysis_data()
        
        if len(all_data) >= 2:
            dates = []
            pos_vals = []
            neg_vals = []
            neu_vals = []
            for d in reversed(all_data[:14]):  # 最近14天
                dates.append(d.get("analysis_date", ""))
                s = d.get("sentiment_distribution", {})
                pos_vals.append(s.get("positive", 0))
                neg_vals.append(s.get("negative", 0))
                neu_vals.append(s.get("neutral", 0))

            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(x=dates, y=pos_vals, name="正面", line=dict(color="#4ade80", width=3), mode="lines+markers"))
            fig_line.add_trace(go.Scatter(x=dates, y=neg_vals, name="負面", line=dict(color="#f87171", width=3), mode="lines+markers"))
            fig_line.add_trace(go.Scatter(x=dates, y=neu_vals, name="中立", line=dict(color="#60a5fa", width=3, dash="dot"), mode="lines+markers"))
            fig_line.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e0e0e0"),
                xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                legend=dict(orientation="h", y=-0.2),
                height=350,
            )
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("📊 目前資料不足以繪製趨勢圖（至少需要 2 天的資料）。持續收集後就會出現趨勢啦！")

            # 顯示單日柱狀圖作為替代
            fig_bar = go.Figure(data=[
                go.Bar(
                    x=["正面 👍", "負面 👎", "中立 ➖"],
                    y=[
                        sentiment.get("positive", 0),
                        sentiment.get("negative", 0),
                        sentiment.get("neutral", 0),
                    ],
                    marker_color=["#4ade80", "#f87171", "#60a5fa"],
                    text=[
                        sentiment.get("positive", 0),
                        sentiment.get("negative", 0),
                        sentiment.get("neutral", 0),
                    ],
                    textposition="auto",
                )
            ])
            fig_bar.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e0e0e0"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                height=300,
            )
            st.plotly_chart(fig_bar, use_container_width=True)


def render_summary(analysis: dict):
    """渲染 AI 摘要區域。"""
    st.subheader("🤖 AI 重點摘要")
    
    summary = analysis.get("overall_summary", "暫無摘要")
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e1e30, #2a2a4a); padding: 1.5rem; border-radius: 12px; border-left: 4px solid #c084fc;">
        <p style="color: #e0e0e0; font-size: 1.05rem; line-height: 1.8;">{summary}</p>
    </div>
    """, unsafe_allow_html=True)

    # 警報
    alerts = analysis.get("alerts", [])
    if alerts:
        st.markdown("---")
        st.subheader("⚠️ 警報通知")
        for alert in alerts:
            level = alert.get("level", "low")
            css_class = f"alert-{level}"
            icon = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
            st.markdown(f"""
            <div class="{css_class}">
                {icon} {alert.get('message', '')}
            </div>
            """, unsafe_allow_html=True)

    # 重要事件
    events = analysis.get("key_events", [])
    if events:
        st.markdown("---")
        st.subheader("🔔 近期重要事件")
        for event in events:
            st.markdown(f"- {event}")


def render_articles_table(analysis: dict):
    """渲染文章分析清單。"""
    st.subheader("📋 文章分析明細")

    articles = analysis.get("articles", [])
    if not articles:
        st.info("目前沒有文章分析資料。")
        return

    for article in articles:
        sentiment = article.get("sentiment", "neutral")
        score = article.get("sentiment_score", 0.5)
        
        if sentiment == "positive":
            emoji = "🟢"
            color = "#4ade80"
        elif sentiment == "negative":
            emoji = "🔴"
            color = "#f87171"
        else:
            emoji = "🔵"
            color = "#60a5fa"

        event_badge = ""
        if article.get("is_event"):
            event_type = article.get("event_type", "other")
            event_labels = {
                "promotion": "🏷️ 促銷",
                "new_content": "🎬 新內容",
                "price_change": "💰 價格變動",
                "outage": "⚡ 系統異常",
                "other": "📌 其他事件",
            }
            event_badge = f" | {event_labels.get(event_type, '📌 事件')}"

        with st.expander(f"{emoji} {article.get('title', '無標題')} (分數: {score:.1f}){event_badge}"):
            st.markdown(f"**情緒判斷**: <span style='color:{color}'>{sentiment.upper()}</span> ({score:.2f})", unsafe_allow_html=True)
            st.markdown(f"**摘要**: {article.get('summary', '無摘要')}")
            topics = article.get("key_topics", [])
            if topics:
                st.markdown(f"**主題標籤**: {', '.join(f'`{t}`' for t in topics)}")


# ============================================
# 側邊欄
# ============================================
def render_sidebar():
    """渲染側邊欄。"""
    with st.sidebar:
        st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Disney%2B_logo.svg/1200px-Disney%2B_logo.svg.png", width=200)
        st.markdown("---")
        st.markdown("### ⚙️ 設定")
        
        # 資料模式選擇
        data_mode = st.radio(
            "資料來源",
            ["自動 (讀取最新分析)", "展示模式 (假資料)"],
            index=0,
        )
        
        st.markdown("---")
        st.markdown("### 📁 資料狀態")
        
        all_data = load_analysis_data()
        st.metric("歷史分析天數", f"{len(all_data)} 天")
        
        if all_data:
            latest_date = all_data[0].get("analysis_date", "N/A")
            st.metric("最新分析日期", latest_date)

        st.markdown("---")
        st.markdown(
            "<div style='text-align:center; color:#888; font-size:0.8rem;'>"
            "🤖 Disney+ 輿情監控系統 v1.0<br>"
            "Powered by Gemini AI + Streamlit"
            "</div>",
            unsafe_allow_html=True,
        )

        return data_mode


# ============================================
# 主程式
# ============================================
def main():
    data_mode = render_sidebar()
    render_header()

    # 載入資料
    if "展示" in data_mode:
        analysis = generate_demo_data()
        st.warning("🎭 目前為展示模式（假資料）。執行 `python main.py` 搜集真實資料後，切換至「自動」模式。")
    else:
        analysis = load_latest_analysis()
        if not analysis:
            st.warning("📭 目前沒有分析資料。請先執行 `python main.py` 來搜集並分析資料，或切換至「展示模式」預覽介面。")
            analysis = generate_demo_data()

    # 渲染各區塊
    render_metrics(analysis)
    st.markdown("---")
    render_charts(analysis)
    st.markdown("---")
    render_summary(analysis)
    st.markdown("---")
    render_articles_table(analysis)

    # 如果是 demo 資料，標記一下
    if analysis.get("is_demo") or analysis.get("is_mock"):
        st.markdown("---")
        st.caption("⚠️ 此頁面顯示的是模擬/展示資料。設定好 API Key 並執行 `python main.py` 即可看到真實分析結果。")


if __name__ == "__main__":
    main()
