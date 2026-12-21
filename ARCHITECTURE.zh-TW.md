# 經濟日報熱門新聞擷取程式：架構與抓取邏輯

## 這個程式做什麼

這是一個以 **Python** 撰寫的命令列程式。它讀取經濟日報網站的「最熱」排行頁，依頁面上的順序取得前五則新聞資料，再產生一份 Word（`.docx`）導讀文件。

文件包含標題、網站顯示的發布時間、列表頁短導讀及連回經濟日報原文的超連結。程式不會進入各篇新聞頁擷取全文，也不會自行生成或改寫新聞摘要。

## 專案檔案

| 檔案 | 用途 |
| --- | --- |
| `generate_hot_news_docx.py` | 主程式：下載排行頁、解析新聞欄位、建立 Word 文件 |
| `requirements.txt` | 列出第三方 Python 套件 `lxml` 與 `python-docx` |
| `README.md` | 英文安裝與執行說明 |
| `ARCHITECTURE.zh-TW.md` | 本文件，以繁體中文說明程式架構及抓取邏輯 |

## 執行流程

```text
經濟日報「最熱」排行頁
          │ HTTP GET（urllib.request）
          ▼
       HTML 原始碼
          │ XPath 選出排行項目（lxml.html）
          ▼
  前五則 Story 資料
          │ python-docx 建立 .docx
          ▼
      Word 導讀文件
```

## 抓取邏輯

1. **固定排行入口**：程式使用 `HOT_NEWS_URL`，目前設定為 `https://money.udn.com/rank/pv/1001/5590`。這是經濟日報的排行頁，不是單篇新聞頁。
2. **發出 HTTP GET**：`fetch_html()` 透過 Python 標準函式庫 `urllib.request` 下載 HTML，設定 User-Agent、接受 HTML 的格式及繁體中文優先的語言標頭，逾時上限為 30 秒。這裡沒有使用瀏覽器自動化，也沒有登入網站。
3. **解析 HTML**：`get_top_stories()` 使用 `lxml.html.fromstring()` 建立可查詢的 HTML 樹，再以 XPath 定位 `listPage__hot` 區塊內的 `story-headline-wrapper` 清單項目，以及含 `story__headline` 標題的連結。
4. **依頁面順序取資料**：程式按照 XPath 回傳的 DOM 順序逐筆處理，最多保留五筆。它不自行計算熱度或重新排序，因此排行依據與先後順序由網站頁面提供。
5. **讀取每則欄位**：從標題連結的 `h3.story__headline` 讀取標題；從同一連結裡的 `p.story__text` 讀取列表短導讀；從該新聞 `li` 的文字中，以 `YYYY-MM-DD HH:MM` 格式的規則運算式尋找發布時間。若頁面沒有提供時間，就記為「時間未提供」。`urljoin()` 將相對連結轉成完整網址。
6. **去除重複並檢查筆數**：相同網址只收錄一次。若解析後不足五則，程式會回報排行頁版型可能改變，並以錯誤狀態結束，不會默默產出少於五則的文件。
7. **整理導讀長度**：導讀最多保留 48 個字元，超過時截短並加上省略號；如果頁面沒有導讀，則放入提示讀者開啟原文的替代文字。
8. **輸出 Word**：`build_document()` 使用 `python-docx` 設定頁面、中文字型、標題樣式、擷取時間、每則新聞欄位與超連結，最後存成 `.docx`。若未指定輸出路徑，預設寫入 `output/HotNews_YYYY-MM-DD.docx`。

## 使用的 Python 套件

- **`urllib.request`、`urllib.parse`**：Python 標準函式庫，負責 HTTP 請求和網址補全。
- **`re`**：Python 標準函式庫，用來整理空白與辨識發布時間格式。
- **`lxml`**：將 HTML 解析為樹狀結構，並以 XPath 找到標題、摘要及排行項目。
- **`python-docx`**：建立 Word 文件、套用樣式和加入超連結。

## 執行方式

先安裝依賴套件：

```powershell
python -m pip install -r requirements.txt
```

使用預設輸出路徑：

```powershell
python generate_hot_news_docx.py
```

指定輸出位置：

```powershell
python generate_hot_news_docx.py --output "C:\path\to\Economic_Daily_News_Top_5.docx"
```

## 目前的限制與維護方式

- 抓取依賴排行頁的 HTML class 名稱及頁面中呈現的資料。如果經濟日報改版，XPath 可能找不到資料；程式會在不足五則時明確報錯。屆時需檢查最新 HTML，更新 `get_top_stories()` 的 XPath。
- 目前沒有呼叫經濟日報 API，也沒有繞過登入或存取限制；抓取來源是公開排行頁的 HTML。
- 短導讀來自排行頁，不代表完整新聞內容。新聞全文仍在原文連結中。
- 程式每次執行時即時讀取排行頁，文件中的排行和內容會隨網站更新而改變。

