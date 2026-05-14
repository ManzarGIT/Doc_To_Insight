import json
import pandas as pd
from typing import Any

CHART_COLORS = ["#00d4ff", "#00e5a0", "#f5c842", "#ff6b6b", "#a78bfa", "#0099cc"]


def auto_generate_dashboard(tables: list, kpis: list, insights: list) -> dict:
    """
    Master function — takes parsed tables and returns
    a complete dashboard config with chart suggestions.
    """
    charts = []

    for table in tables[:3]:  # max 3 charts from 3 tables
        chart = detect_best_chart(table)
        if chart:
            charts.append(chart)

    return {
        "charts":   charts,
        "kpis":     kpis,
        "insights": insights,
    }


def detect_best_chart(table: dict) -> dict | None:
    """
    Looks at a table and picks the best chart type.

    Rules (simple version):
    - 2 columns + one is numeric  → Bar chart
    - 1 column with % values      → Pie chart
    - Date/time column present    → Line chart
    - Many numeric columns        → Bar chart (multi-series)
    """
    try:
        data    = table.get("data", [])
        columns = table.get("columns", [])

        if not data or not columns or len(data) < 2:
            return None

        df = pd.DataFrame(data)

        # Clean column names
        df.columns = [str(c).strip() for c in df.columns]

        # Find numeric columns
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        # Try to coerce non-numeric columns too
        for col in df.columns:
            if col not in numeric_cols:
                converted = pd.to_numeric(df[col], errors="coerce")
                if converted.notna().sum() > len(df) * 0.5:
                    numeric_cols.append(col)
                    df[col] = converted

        if not numeric_cols:
            return None

        label_col   = [c for c in df.columns if c not in numeric_cols]
        label_col   = label_col[0] if label_col else df.columns[0]
        labels      = df[label_col].astype(str).tolist()[:15]

        # Detect chart type
        chart_type  = "bar"       # default
        col_lower   = [c.lower() for c in df.columns]

        date_keywords = ["date", "month", "year", "quarter", "period", "time", "week"]
        pct_keywords  = ["percent", "%", "share", "ratio", "proportion"]

        if any(k in c for c in col_lower for k in date_keywords):
            chart_type = "line"
        elif any(k in c for c in col_lower for k in pct_keywords):
            chart_type = "pie"
        elif len(numeric_cols) == 1 and len(labels) <= 8:
            chart_type = "bar"
        elif len(numeric_cols) >= 2:
            chart_type = "bar"

        # Build datasets
        datasets = []
        for i, col in enumerate(numeric_cols[:3]):   # max 3 series
            values = pd.to_numeric(df[col], errors="coerce").fillna(0).tolist()[:15]
            datasets.append({
                "label": str(col),
                "data":  values,
                "color": CHART_COLORS[i % len(CHART_COLORS)],
            })

        chart_title = table.get("sheet", "Data Overview").replace("_", " ").title()

        return {
            "type":     chart_type,
            "title":    chart_title,
            "subtitle": f"{len(labels)} records · Auto-detected {chart_type} chart",
            "labels":   labels,
            "datasets": datasets,
        }

    except Exception as e:
        print(f"Chart detection error: {e}")
        return None


def build_kpi_cards(tables: list) -> list:
    """
    Scans tables for obvious KPI-style data —
    single-value rows, totals, summary stats.
    """
    kpis = []

    for table in tables[:2]:
        data = table.get("data", [])
        if not data:
            continue

        df = pd.DataFrame(data)
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        for col in numeric_cols[:3]:
            total = df[col].sum()
            avg   = df[col].mean()

            if total > 0:
                kpis.append({
                    "label":     f"Total {col}",
                    "value":     format_number(total),
                    "change":    f"Avg: {format_number(avg)}",
                    "direction": "neutral",
                })

            if len(kpis) >= 5:
                break

        if len(kpis) >= 5:
            break

    return kpis


def format_number(n: float) -> str:
    """Formats large numbers nicely: 48200000 → 48.2M"""
    if abs(n) >= 1_000_000_000_000:
        return f"{n/1_000_000_000_000:.1f}T"
    elif abs(n) >= 1_000_000_000:
        return f"{n/1_000_000_000:.1f}B"
    elif abs(n) >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    elif abs(n) >= 1_000:
        return f"{n/1_000:.1f}K"
    else:
        return f"{n:.1f}"
        