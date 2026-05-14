import google.generativeai as genai
import json
import re
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")


def ask_gemini(prompt: str) -> str:
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini error: {e}")
        return ""


def extract_json(raw: str):
    """
    Robustly pulls JSON out of Gemini's response.
    Handles markdown fences, extra text before/after JSON.
    """
    cleaned = raw.strip()
    cleaned = re.sub(r"```(?:json)?", "", cleaned)
    cleaned = re.sub(r"```",          "", cleaned)
    cleaned = cleaned.strip()

    # Find the outermost JSON array
    array_match = re.search(r"\[[\s\S]*\]", cleaned)
    if array_match:
        return array_match.group(0)

    # Find JSON object if no array
    object_match = re.search(r"\{[\s\S]*\}", cleaned)
    if object_match:
        return object_match.group(0)

    return cleaned


def summarize_document(extracted_text: str, filename: str) -> str:
    prompt = f"""You are a government data analyst.

Here is extracted data from a file called '{filename}':

{extracted_text[:10000]}

Write a clear summary (150-250 words) covering:
1. What this dataset is about
2. The most important numbers you can see
3. Key patterns or findings
4. What level of data is available (national, state, district etc.)

Write in plain English. Be specific with numbers."""

    result = ask_gemini(prompt)
    return result.strip() if result else "Summary could not be generated."


def generate_insights(extracted_text: str, tables: list) -> list:
    prompt = f"""You are a government data analyst.

Here is data from an uploaded document:

{extracted_text[:8000]}

Generate exactly 4 insights as a JSON array.
Use REAL numbers from the data above.

IMPORTANT: Return ONLY the JSON array below. No explanation. No markdown fences. Start with [ and end with ].

[
  {{
    "title": "Insight title here",
    "body": "2 sentences with specific numbers from the data.",
    "type": "positive"
  }},
  {{
    "title": "Second insight title",
    "body": "2 sentences with specific numbers from the data.",
    "type": "warning"
  }},
  {{
    "title": "Third insight title",
    "body": "2 sentences with specific numbers from the data.",
    "type": "neutral"
  }},
  {{
    "title": "Fourth insight title",
    "body": "2 sentences with specific numbers from the data.",
    "type": "negative"
  }}
]"""

    raw = ask_gemini(prompt)
    print(f"\n[Gemini insights raw]:\n{raw[:600]}\n")

    try:
        cleaned = extract_json(raw)
        result  = json.loads(cleaned)
        if isinstance(result, list) and len(result) > 0:
            return result
    except Exception as e:
        print(f"Insights parse error: {e}")

    # Smart fallback — extract key numbers from text
    return build_fallback_insights(extracted_text, tables)


def build_fallback_insights(text: str, tables: list) -> list:
    """Build basic insights directly from parsed data without AI."""
    insights = []

    # Extract numbers from text using regex
    numbers = re.findall(r"([\w\s\(\)]+):\s*([\d,]+)", text)

    if numbers:
        insights.append({
            "title": "Data successfully extracted",
            "body":  f"Found {len(numbers)} data points in the document. The parser successfully read all rows and columns.",
            "type":  "positive"
        })

    if tables:
        t = tables[0]
        insights.append({
            "title": "Large dataset detected",
            "body":  f"The file contains {t.get('rows', 0):,} records across {len(t.get('columns', []))} columns. Use AI Chat to ask specific questions.",
            "type":  "neutral"
        })

    insights.append({
        "title": "AI Chat available",
        "body":  "Go to the AI Chat tab and ask questions like 'What are the top 5 states?' or 'Summarize the key findings'.",
        "type":  "neutral"
    })

    insights.append({
        "title": "Multiple levels of data",
        "body":  "The dataset appears to contain hierarchical data (national, state, district levels). Filter by level for targeted analysis.",
        "type":  "warning"
    })

    return insights


def generate_kpis(extracted_text: str, tables: list) -> list:
    prompt = f"""You are a data analyst.

Here is data from a government document:

{extracted_text[:6000]}

Extract exactly 5 key numbers or metrics.

IMPORTANT: Return ONLY a JSON array. No explanation. No markdown. Start with [ and end with ].

[
  {{
    "label": "Metric name",
    "value": "The number",
    "change": "One line of context",
    "direction": "up"
  }},
  {{
    "label": "Metric name",
    "value": "The number",
    "change": "One line of context",
    "direction": "neutral"
  }},
  {{
    "label": "Metric name",
    "value": "The number",
    "change": "One line of context",
    "direction": "up"
  }},
  {{
    "label": "Metric name",
    "value": "The number",
    "change": "One line of context",
    "direction": "down"
  }},
  {{
    "label": "Metric name",
    "value": "The number",
    "change": "One line of context",
    "direction": "neutral"
  }}
]"""

    raw = ask_gemini(prompt)
    print(f"\n[Gemini KPIs raw]:\n{raw[:400]}\n")

    try:
        cleaned = extract_json(raw)
        result  = json.loads(cleaned)
        if isinstance(result, list) and len(result) > 0:
            return result
    except Exception as e:
        print(f"KPIs parse error: {e}")

    # Fallback: extract numbers directly from text
    return build_fallback_kpis(extracted_text, tables)


def build_fallback_kpis(text: str, tables: list) -> list:
    kpis = []
    numbers = re.findall(r"([A-Za-z][\w\s\(\)]{3,40}):\s*([\d,]+)", text)
    seen = set()
    for label, val in numbers[:10]:
        label = label.strip()
        if label not in seen and len(kpis) < 5:
            seen.add(label)
            try:
                num = int(val.replace(",", ""))
                if num > 0:
                    kpis.append({
                        "label":     label[:30],
                        "value":     f"{num:,}",
                        "change":    "extracted from document",
                        "direction": "neutral"
                    })
            except:
                pass

    if not kpis and tables:
        t = tables[0]
        kpis.append({
            "label":     "Total Records",
            "value":     f"{t.get('rows', 0):,}",
            "change":    f"in {t.get('sheet', 'dataset')}",
            "direction": "neutral"
        })
        kpis.append({
            "label":     "Total Columns",
            "value":     str(len(t.get("columns", []))),
            "change":    "data fields found",
            "direction": "neutral"
        })

    return kpis[:5]


def generate_chart_configs(extracted_text: str, tables: list) -> list:
    """
    Generate chart configs — first try AI, then fall back to
    auto-detecting charts directly from the parsed table data.
    """
    if not tables:
        return []

    # Try AI first
    table = tables[0]
    preview = f"Sheet: {table.get('sheet')}\nColumns: {table.get('columns', [])}\n"
    for row in table.get("data", [])[:8]:
        preview += str(row) + "\n"

    prompt = f"""You are a data visualization expert.

Here is a sample of the data:
{preview[:3000]}

Create 2 chart configurations using REAL values from the data.

IMPORTANT: Return ONLY a JSON array. No explanation. No markdown. Start with [ and end with ].

[
  {{
    "type": "bar",
    "title": "Chart title",
    "subtitle": "What this shows",
    "labels": ["A", "B", "C", "D", "E"],
    "datasets": [{{ "label": "Series", "data": [10, 20, 30, 40, 50] }}]
  }},
  {{
    "type": "pie",
    "title": "Second chart title",
    "subtitle": "What this shows",
    "labels": ["X", "Y", "Z"],
    "datasets": [{{ "label": "Share", "data": [30, 50, 20] }}]
  }}
]

Rules:
- labels and data arrays MUST have identical length
- Use only real numbers from the data
- Maximum 8 labels per chart"""

    raw = ask_gemini(prompt)
    print(f"\n[Gemini charts raw]:\n{raw[:400]}\n")

    try:
        cleaned = extract_json(raw)
        result  = json.loads(cleaned)
        if isinstance(result, list) and len(result) > 0:
            # Validate lengths match
            valid = []
            for chart in result:
                labels = chart.get("labels", [])
                for ds in chart.get("datasets", []):
                    if len(ds.get("data", [])) == len(labels):
                        valid.append(chart)
                        break
            if valid:
                return valid
    except Exception as e:
        print(f"Charts parse error: {e}")

    # Fallback: build charts directly from data
    return build_fallback_charts(tables, extracted_text)


def build_fallback_charts(tables: list, text: str) -> list:
    """
    Build charts directly from parsed table data.
    No AI needed — pure data analysis.
    """
    charts = []

    import pandas as pd

    for table in tables[:2]:
        data    = table.get("data", [])
        columns = table.get("columns", [])
        if not data or not columns:
            continue

        df = pd.DataFrame(data)

        # Force numeric conversion
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="ignore")

        num_cols = df.select_dtypes(include="number").columns.tolist()
        cat_cols = df.select_dtypes(exclude="number").columns.tolist()

        if not num_cols or not cat_cols:
            continue

        label_col = cat_cols[0]
        value_col = num_cols[0]

        # Clean labels (remove NaN, limit length)
        df = df.dropna(subset=[label_col, value_col])
        df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
        df = df.dropna(subset=[value_col])

        # Get top 8 rows by value
        top = df.nlargest(8, value_col)

        labels = [str(v)[:20] for v in top[label_col].tolist()]
        values = [round(float(v), 1) for v in top[value_col].tolist()]

        if len(labels) >= 2:
            charts.append({
                "type":     "bar",
                "title":    f"Top {len(labels)} by {value_col}",
                "subtitle": f"From sheet: {table.get('sheet', 'data')}",
                "labels":   labels,
                "datasets": [{"label": value_col, "data": values}]
            })

        # Pie chart from second numeric column if available
        if len(num_cols) >= 2:
            v2 = num_cols[1]
            df[v2] = pd.to_numeric(df[v2], errors="coerce")
            top2 = df.dropna(subset=[v2]).nlargest(6, v2)
            labels2 = [str(v)[:20] for v in top2[label_col].tolist()]
            values2 = [round(float(v), 1) for v in top2[v2].tolist()]
            if len(labels2) >= 2:
                charts.append({
                    "type":     "pie",
                    "title":    f"Distribution by {v2}",
                    "subtitle": f"Top {len(labels2)} entries",
                    "labels":   labels2,
                    "datasets": [{"label": v2, "data": values2}]
                })

        if len(charts) >= 3:
            break

    return charts


def chat_with_document(question: str, document_context: str, history: list) -> str:
    history_text = ""
    for msg in history[-10:]:
        role = "User" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n\n"

    prompt = f"""You are an expert government data analyst.

Document content:
---
{document_context[:15000]}
---

{f'Previous conversation:{chr(10)}{history_text}' if history_text else ''}
User question: {question}

Answer using ONLY information from the document.
Be specific with numbers. If something is not in the document, say so."""

    result = ask_gemini(prompt)
    return result.strip() if result else "Sorry, I could not generate an answer. Please try again."