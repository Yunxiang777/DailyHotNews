# 經濟日報熱門新聞擷取、聊天室摘要與寄信流程

## 整體流程

```text
daily_hot_news_email.py
  1. 抓經濟日報熱門前五則與文章內容
  2. 在終端機顯示抓取結果
       ↓ 使用者把內容交給聊天室
聊天室中的 AI 助手整理摘要
       ↓ 使用者把摘要貼回終端機
daily_hot_news_email.py
  3. 透過 Gmail SMTP SSL 寄信
```

## 為什麼要分成兩段

本機程式不能直接呼叫這段聊天室裡的模型，也不會使用 `OPENAI_API_KEY`。因此程式先抓新聞並顯示內容；使用者在聊天室請 AI 彙整，再貼回程式。程式收到摘要後，會自動把它和五則新聞標題寄到預設收件匣。整個流程不建立 TXT 檔。

## 抓取方式

1. 排行網址是 `https://money.udn.com/rank/pv/1001/5590`。
2. `fetch_html()` 使用 Python 標準函式庫 `urllib.request` 發出 HTTP GET，30 秒逾時，並設定繁體中文語言標頭。
3. `get_top_stories()` 使用 `lxml.html` 解析 HTML，再以 XPath 找出排行清單的標題連結，依頁面順序擷取五則。
4. 對每個文章網址執行 `get_article_text()`，擷取可讀段落。若公開頁面沒有足夠內文，則使用排行頁短導讀。
5. 程式在終端機顯示標題、發布時間及每篇文章開頭內容，供交給聊天室摘要。

## 郵件方式

- 使用 Python 標準函式庫 `smtplib` 與 Gmail SMTP SSL（`smtp.gmail.com:465`）。
- 寄件帳號讀取 `GMAIL_ADDRESS`，預設為 `yunxiangwang777@gmail.com`。
- 收件帳號讀取 `NEWS_EMAIL_TO`，預設也是 `yunxiangwang777@gmail.com`。
- Gmail 應用程式密碼從 `GMAIL_APP_PASSWORD` 讀取。程式不會把密碼輸出、寫入檔案或提交到 Git。
- `python-dotenv` 會從專案根目錄載入 `.env`；`.env` 已加入 `.gitignore`，密碼不會被 Git 追蹤。
- 郵件內文包含聊天室摘要、擷取時間與本次前五則標題。

## 執行方式

先把應用程式密碼填入專案根目錄的 `.env`：

```text
GMAIL_APP_PASSWORD=你的 Google 應用程式密碼
```

儲存後，在 PowerShell 執行：

```powershell
python daily_hot_news_email.py
```

程式顯示新聞內容後，把內容交給聊天室中的 AI 助手取得繁體中文摘要，再貼回程式視窗；按 Ctrl+Z，再按 Enter，程式會寄出郵件。

## 限制

- Google 應用程式密碼需要帳戶啟用兩步驟驗證。Google 說明指出應用程式密碼不建議作為一般首選，並可能因帳戶政策或進階保護而無法使用。
- 網站改版可能更動 HTML class 名稱；若 XPath 找不到五則，程式會報錯，需要依最新頁面調整。
- 郵件摘要由聊天室中的 AI 助手產生，不是程式本身呼叫模型生成。

