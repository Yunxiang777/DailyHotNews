# DailyHotNews

這個專案會抓取經濟日報「最熱」排行前五則，讓聊天室中的 AI 助手彙整摘要，再由程式把摘要寄到你的 Gmail。程式不會呼叫 AI API，也不會產生 TXT。

## 系統需求

- Python 3.10 或更新版本
- `lxml`
- Gmail 應用程式密碼（只放在本機 `.env`，不提交到 Git）

安裝套件：

```powershell
python -m pip install -r requirements.txt
```

## 第一次設定寄信

程式使用 Gmail SMTP SSL。Google 應用程式密碼需先啟用 Google 帳戶兩步驟驗證；應用程式密碼不是一般 Gmail 登入密碼。專案根目錄已準備好 `.env`，請用記事本或其他文字編輯器打開，在等號後填入你建立的應用程式密碼：

```text
GMAIL_APP_PASSWORD=在這裡填入你的應用程式密碼
```

`.env` 已列在 `.gitignore`，所以 Git 不會追蹤或推送這個檔案。不要把密碼貼到聊天室或放進 Python 程式碼。若寄件帳號不同，可在 `.env` 另外設定：

```text
GMAIL_ADDRESS=寄件 Gmail
NEWS_EMAIL_TO=收件 Gmail
```

預設寄件和收件地址都是 `yunxiangwang777@gmail.com`。

填好並儲存 `.env` 後，在專案資料夾的 PowerShell 執行：

```powershell
python -m pip install -r requirements.txt
python daily_hot_news_email.py
```

## 每次執行流程

```powershell
python daily_hot_news_email.py
```

1. 程式抓取排行前五則並顯示各篇內容。
2. 把顯示的新聞內容交給聊天室中的 AI 助手，請它整理成繁體中文摘要。
3. 將 AI 摘要貼回程式視窗，按 **Ctrl+Z** 再按 **Enter**。
4. 程式透過 Gmail 寄出摘要郵件。

寄出的郵件會列出摘要和本次前五則標題。程式不能直接呼叫目前這個聊天室，所以第 2 步需要在聊天室完成；SMTP 只負責寄信。執行時不會建立 TXT 檔，也不需要 `OPENAI_API_KEY`。

## 專案文件

- [繁體中文架構與抓取／寄信流程](ARCHITECTURE.zh-TW.md)
- [繁體中文 AI 重點整理範例](Economic_Daily_Top_5_AI_Key_Points_2026-12-21.txt)

