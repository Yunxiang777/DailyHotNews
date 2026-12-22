# DailyHotNews

這個專案會抓取經濟日報「最熱」排行前五則，交給 Gemini API 彙整，再由程式把摘要寄到你的 Gmail。一次執行即可完成抓取、摘要和寄信，不需要人工複製貼上，也不會產生 TXT。

## 系統需求

- Python 3.10 或更新版本
- `lxml`
- `python-dotenv`
- `google-genai`
- Gemini API 金鑰和 Gmail 應用程式密碼（只放在本機 `.env`，不提交到 Git）
- Gmail 應用程式密碼（只放在本機 `.env`，不提交到 Git）

安裝套件：

```powershell
python -m pip install -r requirements.txt
```

## 第一次設定寄信

程式會從 Gemini API 取得摘要，並用 Gmail SMTP SSL 寄信。Gemini 金鑰可在 [Google AI Studio](https://aistudio.google.com/api-keys) 建立。Google 目前提供部分模型的免費 API 額度，但有使用限制；免費層的提示和回覆可能會被 Google 用於改善產品。請勿把私人資料送進免費層。這個程式只會送出公開新聞文章內容。模型使用 `gemini-3.8-flash`。

Gmail 應用程式密碼需先啟用 Google 帳戶兩步驟驗證，而且不是一般 Gmail 登入密碼。請用記事本打開專案根目錄 `.env`，填入兩項金鑰：

```text
GEMINI_API_KEY=在這裡填入 Gemini API 金鑰
GMAIL_APP_PASSWORD=在這裡填入 Gmail 應用程式密碼
```

`.env` 已列在 `.gitignore`，所以 Git 不會追蹤或推送金鑰。不要把金鑰貼到聊天室或放進 Python 程式碼。若寄件帳號不同，可在 `.env` 另外設定：

```text
GMAIL_ADDRESS=寄件 Gmail
NEWS_EMAIL_TO=收件 Gmail
```

預設寄件和收件地址都是 `yunxiangwang777@gmail.com`。

填好並儲存 `.env` 後，在專案資料夾的 PowerShell 執行：

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 daily_hot_news_email.py
```

## 每次執行流程

```powershell
python daily_hot_news_email.py
```

1. 程式抓取排行前五則並讀取文章內容。
2. 程式把文章內容傳給 Gemini API，產生一段繁體中文重點摘要。
3. 程式透過 Gmail 寄出摘要郵件。

郵件只包含摘要和產生時間，不列出排行或資料來源。若主要 Gemini 模型暫時忙碌，程式會短暫重試，再改用 `gemini-3.5-flash-lite`。執行時不會建立 TXT 檔，也不需要 `OPENAI_API_KEY`。

## 專案文件

- [繁體中文架構與抓取／寄信流程](ARCHITECTURE.zh-TW.md)
- [繁體中文 AI 重點整理範例](Economic_Daily_Top_5_AI_Key_Points_2026-12-21.txt)

