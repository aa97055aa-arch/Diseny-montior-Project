# Disney+ 品牌輿情監控與自動化通知系統 (Disney+ Monitor Project)

這是一份依據初步白板架構圖所制定的「專案規格與開發指南」，您可以將此作為此專案 (Workspace) 的開發藍圖與工作守則。

## 一、 專案目標 (Project Goal)
透過自動化程式去網路上搜集與「Disney+」相關的討論、新聞與公開訊息，並結合大型語言模型 (LLM) 分析其情緒（正/負面）與近期活動狀態。最後將分析結果顯示於網頁儀表板上，並每日自動透過通訊軟體 (Line/Telegram) 推播報告給使用者。

## 二、 系統架構與流程 (System Architecture & Workflow)

本專案主要切分為五個核心模組：

### 1. 資料搜集模組 (Data Collection / Search Tools)
*   **目標**：主動於網路上抓取最新的文字資訊。
*   **資料來源**：
    *   **社群平台** (例如：PTT, Dcard, Twitter, Facebook 公開社團等)
    *   **網路新聞** (例如：Google News RSS, 鉅亨網, Yahoo新聞等)
    *   **公開訊息** (例如：官方公告、財報發布、官方活動等)
*   **實作方向**：可串接第三方 Search API (例如 SERP API, Google Custom Search)，或是使用 Python 爬蟲套件 (BeautifulSoup, Scrapy, Selenium) 定期抓取。

### 2. AI 分析模組 (LLM Analysis)
*   **目標**：理解與處理龐大雜亂的文字資料。
*   **核心技術**：串接 LLM API (例如 OpenAI GPT-4, Google Gemini, Anthropic Claude)。
*   **分析任務**：
    *   **情緒分析 (Sentiment Analysis)**：判讀該則討論是**「正向 (正面)」**還是**「負向 (負面)」**。
    *   **事件萃取 (Event Extraction)**：判斷近期是否有特定**活動**或**波動**（例如：漲價、促銷活動、熱門新劇上線、當機事件等）。

### 3. 報告與網頁呈現 (Reporting & Dashboard)
*   **目標**：將 AI 歸納出的結論，以容易閱讀的方式呈現。
*   **網頁呈現**：建置一個 Dashboard。
    *   包含統計圖表（如：正負面聲量圓餅圖、每日聲量推移線圖）。
    *   以及 AI 整理的文字版重點摘要清單。

### 4. 自動化通知模組 (Notification)
*   **目標**：系統主動把結論或異常警報推播給用戶/團隊。
*   **通訊管道**：
    *   **Line** (透過 Line Messaging API 建置官方帳號 / Line Notify)。
    *   **Telegram** (透過 Telegram Bot API)。
*   **推播內容**：每日重點摘要、重大負面事件即時警報。

### 5. 定時排程系統 (Scheduling)
*   **目標**：讓步驟 1 到 4 成為無人值守的自動化循環。
*   **排程設定**：設定為**每日 (Daily)** 執行一次全套分析流程。
*   **實作方向**：可使用 Linux 的 `cron`、Python 的 `schedule` 套件、或是雲端原生的服務 (如 AWS EventBridge + Lambda, GitHub Actions 定期排程)。

---

## 三、 技術選型建議 (Tech Stack Recommendations)
身為初學者剛碰 AI 專案，以下是一組相對好上手的技術組合建議：

*   **後端與爬蟲 / 排程作業 (Backend & Scraping)**：`Python` (寫爬蟲、串 API、處理資料最強大且擁有最豐富的 AI 函式庫)。
*   **排程套件**：Python `APScheduler` 或作業系統層級排程。
*   **網頁前端框架 (Frontend Dashboard)**：
    *   選項 A (最簡單，極速開發)：`Streamlit` 或 `Gradio` (純用 Python 就能寫出漂亮的數據儀表板，不用碰 HTML/CSS)。
    *   選項 B (正規網頁)：`React` / `Next.js` 搭搭配 TailwindCSS。
*   **資料庫 (Database)**：前期可先存成 `.json` 或 `.csv`，正式版推薦使用 `PostgreSQL` 或 `MongoDB`。
*   **LLM 串接**：`LangChain` 或直接呼叫 `OpenAI API` / `Gemini API`。

---

## 四、 開發里程碑規劃 (Development Milestones)

建議可以把專案拆成以下階段來逐步完成，不要一開始就想全部做完：

*   **[第一階段 (Day 1-3)] 串接外部資訊與搜集**：
    *   寫一支簡單的 Python 腳本，成功抓取到 5 篇最近的 Disney+ 新聞標題與內文。
*   **[第二階段 (Day 4-6)] 串接 AI 分析**：
    *   將這 5 篇文章餵給 LLM API，並要求它回傳一個 JSON 格式的結果 (文章標題、正負面評價、是否為活動)。
*   **[第三階段 (Day 7-10)] 通訊軟體通知與排程**：
    *   申請 Line Notify 權限。
    *   寫一支推播腳本，把 AI 的結果傳到自己的 Line 裡面。
    *   設定排程，讓這支程式每天早上 8 點自動跑一次。
*   **[第四階段 (Day 11-14)] 網頁 Dashboard (選修升級)**：
    *   使用 Streamlit 把過去幾天的資料畫成折線圖與表格，部署在網路上。

這份文檔可以作為你往後開發的基準點！如果有特定一個模組你看完想先開始動手做（例如：先學怎麼串 Line 機器人），我們可以隨時開始！
