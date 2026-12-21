# DailyHotNews

這個專案會抓取經濟日報「最熱」排行前五則新聞，並把標題、發布時間、原文網址與可讀取的文章文字存成 TXT。程式**只負責抓新聞，不會呼叫 AI，也不會自行產生重點摘要**。

## 系統需求

- Python 3.10 或更新版本
- `lxml`

安裝套件：

```powershell
python -m pip install -r requirements.txt
```

## 執行抓取程式

```powershell
python generate_hot_news_txt.py
```

預設會建立 `output/HotNews_Raw_YYYY-MM-DD.txt`。也可以指定儲存位置：

```powershell
python generate_hot_news_txt.py --output "C:\path\to\HotNews_Raw.txt"
```

程式會依照經濟日報排行頁顯示順序抓取前五則，再逐篇讀取新聞頁。如果頁面沒有可讀的文章內文，會改用排行頁短導讀。執行程式**不需要設定 `OPENAI_API_KEY`**。

## 取得 AI 重點整理

抓取完成後，把產生的 `HotNews_Raw_日期.txt` 上傳到這個聊天室，並告訴我「請把五篇新聞整理成一段繁體中文重點，產生 TXT」。我會讀取檔案、整理重點，再把新的 TXT 回傳給你。

這段摘要由聊天室中的 AI 助手完成。你的本機程式不能直接呼叫目前這個聊天室，因此只執行程式時會得到原始新聞 TXT，不會自動得到 AI 摘要。

## 專案文件

- [繁體中文架構與抓取邏輯](ARCHITECTURE.zh-TW.md)
- [繁體中文 AI 重點整理範例](Economic_Daily_Top_5_AI_Key_Points_2026-12-21.txt)

