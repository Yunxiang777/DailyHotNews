# 經濟日報熱門新聞擷取、Gemini 摘要與寄信流程

## 整體流程

```text
daily_hot_news_email.py
  1. 抓經濟日報熱門前五則與文章內容
  2. 呼叫 Gemini API 產生繁體中文摘要
  3. 透過 Gmail SMTP SSL 寄送摘要
```

## 自動摘要方式

程式將五篇抓取到的文章內容送到 Gemini API，請模型用繁體中文整理成一段摘要。主要模型為 `gemini-3.8-flash`。若暫時不可用，程式會短暫重試，再切換到 `gemini-3.5-flash-lite`。摘要回到程式後，程式直接寄出郵件，不需人工複製貼上。程式不會呼叫本聊天室，也不需要 `OPENAI_API_KEY`。

## 抓取方式

1. 排行網址是 `https://money.udn.com/rank/pv/1001/5590`。
2. `fetch_html()` 使用 Python 標準函式庫 `urllib.request` 發出 HTTP GET，30 秒逾時，並設定繁體中文語言標頭。
3. `get_top_stories()` 使用 `lxml.html` 解析 HTML，再以 XPath 找出排行清單的標題連結，依頁面順序擷取五則。
4. 對每個文章網址執行 `get_article_text()`，擷取可讀段落。若公開頁面沒有足夠內文，則使用排行頁短導讀。
5. 程式把五篇標題與文章內容送給 Gemini API。每篇送出的內文最多 7,000 字元。
6. Gemini 依提示產生繁體中文單段摘要，保留重要數字與歸屬說法，不添加文章外事實，也不提供投資建議。

## 郵件方式

- 使用 Python 標準函式庫 `smtplib` 與 Gmail SMTP SSL（`smtp.gmail.com:465`）。
- 寄件帳號讀取 `GMAIL_ADDRESS`，預設為 `yunxiangwang777@gmail.com`。
- 收件帳號讀取 `NEWS_EMAIL_TO`，預設也是 `yunxiangwang777@gmail.com`。
- Gmail 應用程式密碼從 `GMAIL_APP_PASSWORD` 讀取。程式不會把密碼輸出、寫入檔案或提交到 Git。
- `python-dotenv` 會從專案根目錄載入 `.env`；`.env` 已加入 `.gitignore`，密碼不會被 Git 追蹤。
- Gemini API 金鑰從 `GEMINI_API_KEY` 讀取。
- 郵件只含摘要與產生時間，不含排行清單或資料來源文字。
- Gemini 免費層有模型和使用量限制；依 Google 目前的說明，免費層提示與回覆可能用於改善 Google 產品。

## 執行方式

先把兩個金鑰填入專案根目錄的 `.env`：

```text
GEMINI_API_KEY=你的 Gemini API 金鑰
GMAIL_APP_PASSWORD=你的 Google 應用程式密碼
```

儲存後，在 PowerShell 執行：

```powershell
py -3.13 daily_hot_news_email.py
```

程式會自動抓新聞、呼叫 Gemini 產生摘要，再寄出郵件。執行前要先安裝 requirements.txt 列出的套件。

## 限制

- Gemini 免費額度、模型可用性及限額可能變動；免費層內容使用方式請以 Google 當前條款為準。
- Google 應用程式密碼需要帳戶啟用兩步驟驗證，並可能因帳戶政策或進階保護而無法使用。
- 網站改版可能更動 HTML class 名稱；若 XPath 找不到五則，程式會報錯，需要依最新頁面調整。

