# 經濟日報熱門新聞擷取程式：架構與抓取邏輯

## 程式用途

`generate_hot_news_txt.py` 是 Python 命令列程式。它從經濟日報公開「最熱」排行頁取得前五則，打開每則新聞頁嘗試擷取文章文字，並存成原始 TXT。程式只負責抓取與輸出，**不呼叫 AI、不需要 API 金鑰，也不會自行整理重點**。抓取結果可再交給聊天中的 AI 助手彙整。

## 執行流程

```text
經濟日報熱門排行頁
    → HTTP GET 下載 HTML
    → lxml + XPath 找出前五則
    → 逐篇讀取文章頁文字
    → 寫入 output/HotNews_Raw_日期.txt
```

## 抓取邏輯

1. 排行網址由 `HOT_NEWS_URL` 指定：`https://money.udn.com/rank/pv/1001/5590`。
2. `fetch_html()` 使用 Python 標準函式庫 `urllib.request` 送出 HTTP GET，30 秒逾時，並設定瀏覽器識別及繁體中文語言標頭。
3. `get_top_stories()` 用 `lxml.html` 解析排行頁，透過 XPath 找出熱門清單中的標題連結，照網頁顯示順序取前五則。網址會補成完整網址，重複網址只收一次。
4. 每則新聞記錄標題、連結、發布時間及列表短導讀。
5. `get_article_text()` 逐篇下載文章頁，收集文章段落並清理多餘空白。若公開頁面沒有可讀的足夠內文，則改用排行頁短導讀。
6. `write_text()` 將五則新聞的標題、發布時間、網址及抓取文字寫入 UTF-8 TXT。預設路徑是 `output/HotNews_Raw_YYYY-MM-DD.txt`。
7. 程式不會把內容傳送給 AI 服務。需要重點整理時，將輸出的 TXT 提供給聊天中的 AI 助手即可，不需 `OPENAI_API_KEY`。

## 安裝與執行

需要 Python 3.10 或更新版本，以及 `lxml`：

```powershell
python -m pip install -r requirements.txt
python generate_hot_news_txt.py
```

指定輸出位置：

```powershell
python generate_hot_news_txt.py --output "C:\path\to\HotNews_Raw.txt"
```

## 限制

- 網站改版可能更動 HTML class 名稱；若 XPath 找不到五則，程式會報錯，需要依最新頁面調整 XPath。
- 若文章全文不在公開 HTML 中，輸出會包含排行頁短導讀作為替代。
- 排名會隨網站變動；每次執行得到的前五則可能不同。

