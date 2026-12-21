# DailyHotNews

Create a Word digest containing the five hottest stories listed by Economic Daily News.

## Requirements

- Python 3.10 or newer
- `lxml`
- `python-docx`

Install the packages with:

```powershell
python -m pip install -r requirements.txt
```

## Generate a Word document

```powershell
python generate_hot_news_docx.py
```

By default, the document is written to `output/HotNews_YYYY-MM-DD.docx`.
To choose another destination:

```powershell
python generate_hot_news_docx.py --output "C:\path\to\Economic_Daily_News_Top_5.docx"
```

The program reads the Economic Daily News hottest list, keeps its first five entries, and writes each headline, publication time, a short list-page teaser, and a link to the original story. The document does not reproduce full articles.
