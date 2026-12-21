# DailyHotNews

這個專案提供 Python 程式，讀取經濟日報「最熱」排行，並將前五則新聞的標題、發布時間、列表短導讀和原文連結整理成 Word 文件。

## 系統需求

- Python 3.10 或更新版本
- `lxml`
- `python-docx`

安裝所需套件：

```powershell
python -m pip install -r requirements.txt
```

## 產生 Word 文件

使用預設輸出路徑：

```powershell
python generate_hot_news_docx.py
```

預設會將文件存到 `output/HotNews_YYYY-MM-DD.docx`。

若要指定其他輸出位置：

```powershell
python generate_hot_news_docx.py --output "C:\path\to\Economic_Daily_News_Top_5.docx"
```

程式會讀取經濟日報「最熱」清單，依頁面順序擷取前五則新聞，並在 Word 文件中列出標題、發布時間、列表頁短導讀及原文連結。文件不會重製新聞全文。

## 專案文件

- [繁體中文架構與抓取邏輯說明](ARCHITECTURE.zh-TW.md)
- [前五則新聞重點整理範例](Economic_Daily_Top_5_AI_Key_Points_2026-12-21.txt)

