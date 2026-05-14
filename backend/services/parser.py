import fitz
import pandas as pd
import json
import docx
import numpy as np
import os


def parse_file(file_path: str, file_type: str) -> dict:
    parsers = {
        "pdf":  parse_pdf,
        "xlsx": parse_excel,
        "xls":  parse_excel,
        "csv":  parse_csv,
        "json": parse_json,
        "docx": parse_docx,
    }
    ext = file_type.lower().lstrip(".")
    fn  = parsers.get(ext)
    if not fn:
        return {"text": "", "tables": [], "metadata": {"error": f"Unsupported: {ext}"}}
    return fn(file_path)


# ─── EXCEL ────────────────────────────────────────────────────────────────────

def build_column_names(df_raw: pd.DataFrame) -> list:
    """
    Builds meaningful column names from multi-row headers.
    Government Excel files often have headers spread across 2-5 rows.
    We combine row 1 (main header) + row 5 (sub-header like Males/Females).
    """
    best_row = 0
    best_count = 0
    for i in range(min(8, len(df_raw))):
        count = df_raw.iloc[i].notna().sum()
        if count > best_count:
            best_count = count
            best_row = i

    # Try to find a secondary header row (e.g. Males/Females)
    sub_row = None
    for i in range(best_row + 1, min(best_row + 5, len(df_raw))):
        row_vals = [str(v).strip() for v in df_raw.iloc[i].values if pd.notna(v) and str(v).strip()]
        if len(row_vals) >= 2:
            sub_row = i
            break

    main_headers = list(df_raw.iloc[best_row].values)
    sub_headers  = list(df_raw.iloc[sub_row].values) if sub_row else [None] * len(main_headers)

    cols = []
    last_main = ""
    for i, (m, s) in enumerate(zip(main_headers, sub_headers)):
        m_str = str(m).strip() if pd.notna(m) and str(m).strip() not in ["nan", ""] else ""
        s_str = str(s).strip() if s is not None and pd.notna(s) and str(s).strip() not in ["nan", ""] else ""

        if m_str:
            last_main = m_str

        if m_str and s_str:
            cols.append(f"{m_str} ({s_str})")
        elif m_str:
            cols.append(m_str)
        elif s_str:
            cols.append(f"{last_main} ({s_str})")
        else:
            cols.append(f"Col_{i+1}")

    return cols, best_row, sub_row


def build_smart_summary(df: pd.DataFrame, sheet_name: str, filename: str) -> str:
    """
    Builds a clean human-readable summary of the data.
    This is what gets sent to Gemini — clean, not raw.
    """
    lines = []
    lines.append(f"DOCUMENT: {filename}")
    lines.append(f"SHEET: {sheet_name}")
    lines.append(f"TOTAL ROWS: {len(df):,}  |  TOTAL COLUMNS: {len(df.columns)}")
    lines.append("")

    # Force numeric conversion on all possible columns
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="ignore")

    num_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()

    # ── Level/hierarchy summary if present ─────────────────────────────────
    level_col = next((c for c in cat_cols if "level" in c.lower()), None)
    name_col  = next((c for c in cat_cols if "name" in c.lower() or "area" in c.lower()), None)

    if level_col and name_col:
        levels = df[level_col].dropna().unique()
        lines.append(f"DATA HIERARCHY LEVELS: {', '.join(str(l) for l in levels)}")
        lines.append("")

        # National summary row
        for lvl in ["INDIA", "TOTAL", "NATIONAL"]:
            india_rows = df[df[level_col].astype(str).str.upper() == lvl]
            if not india_rows.empty:
                lines.append(f"── NATIONAL SUMMARY ({lvl}) ──")
                row = india_rows.iloc[0]
                for col in num_cols[:12]:
                    val = row[col]
                    if pd.notna(val) and val > 0:
                        lines.append(f"  {col}: {int(val):,}")
                lines.append("")
                break

        # State-level summary
        state_rows = df[df[level_col].astype(str).str.upper().isin(["STATE", "PROVINCE"])]
        if not state_rows.empty and num_cols:
            main_num = num_cols[0]
            state_rows = state_rows.copy()
            state_rows[main_num] = pd.to_numeric(state_rows[main_num], errors="coerce")
            top_states = state_rows.nlargest(10, main_num)

            lines.append(f"── TOP 10 STATES/PROVINCES (by {main_num}) ──")
            for _, row in top_states.iterrows():
                name = str(row[name_col])
                val  = row[main_num]
                if pd.notna(val):
                    lines.append(f"  {name}: {int(val):,}")
            lines.append("")

    # ── Numeric column statistics ───────────────────────────────────────────
    if num_cols:
        lines.append("── KEY STATISTICS ──")
        for col in num_cols[:10]:
            series = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(series) > 0 and series.sum() > 0:
                lines.append(
                    f"  {col}: "
                    f"Total={int(series.sum()):,}, "
                    f"Mean={int(series.mean()):,}, "
                    f"Max={int(series.max()):,}, "
                    f"Min={int(series.min()):,}"
                )
        lines.append("")

    # ── Sample data rows ───────────────────────────────────────────────────
    lines.append("── SAMPLE DATA (first 5 rows) ──")
    for _, row in df.head(5).iterrows():
        row_str = " | ".join(
            f"{col}: {val}"
            for col, val in row.items()
            if pd.notna(val) and str(val).strip() not in ["", "nan"]
        )
        lines.append(f"  {row_str}")

    return "\n".join(lines)


def build_chart_tables(df: pd.DataFrame, sheet_name: str) -> list:
    """
    Extracts clean chart-ready data from the dataframe.
    Returns structured tables with proper numeric data.
    """
    tables = []

    # Force numeric
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="ignore")

    num_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()

    level_col = next((c for c in cat_cols if "level" in c.lower()), None)
    name_col  = next((c for c in cat_cols if "name" in c.lower() or "area" in c.lower()), None)

    if not num_cols:
        return tables

    # Table 1: Top-level hierarchy (INDIA/STATE) with main numeric col
    if level_col and name_col:
        for lvl in ["STATE", "PROVINCE", "REGION"]:
            grp = df[df[level_col].astype(str).str.upper() == lvl].copy()
            if len(grp) >= 3:
                main_col = num_cols[0]
                grp[main_col] = pd.to_numeric(grp[main_col], errors="coerce")
                top = grp.nlargest(8, main_col)
                tables.append({
                    "sheet":   f"{sheet_name} - By State",
                    "columns": [name_col] + num_cols[:3],
                    "rows":    len(top),
                    "data":    top[[name_col] + num_cols[:3]].to_dict(orient="records")
                })
                break

    # Table 2: Full dataset sample for pattern detection
    sample = df.head(100)
    tables.append({
        "sheet":   sheet_name,
        "columns": list(df.columns),
        "rows":    len(df),
        "data":    sample.to_dict(orient="records")
    })

    return tables


def parse_excel(file_path: str) -> dict:
    xl       = pd.ExcelFile(file_path)
    all_text = []
    tables   = []
    filename = os.path.basename(file_path)

    for sheet_name in xl.sheet_names:
        df_raw = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
        if df_raw.empty or len(df_raw) < 3:
            continue

        # Build proper column names
        cols, header_row, sub_row = build_column_names(df_raw)

        # Read data starting after all header rows
        data_start = (sub_row + 1) if sub_row else (header_row + 1)
        df = df_raw.iloc[data_start:].copy()
        df.columns = cols[:len(df.columns)]
        df = df.dropna(how="all").reset_index(drop=True)

        # Build smart text summary
        text    = build_smart_summary(df.copy(), sheet_name, filename)
        tbls    = build_chart_tables(df.copy(), sheet_name)

        all_text.append(text)
        tables.extend(tbls)

    return {
        "text":     "\n\n".join(all_text),
        "tables":   tables,
        "metadata": {"sheets": xl.sheet_names, "source": "excel"}
    }


# ─── PDF ──────────────────────────────────────────────────────────────────────

def parse_pdf(file_path: str) -> dict:
    doc       = fitz.open(file_path)
    full_text = []
    tables    = []

    for page_num, page in enumerate(doc):
        text = page.get_text()
        full_text.append(f"--- Page {page_num + 1} ---\n{text}")
        tab = page.find_tables()
        for t in tab.tables:
            df = pd.DataFrame(t.extract())
            tables.append({"page": page_num + 1, "data": df.to_dict(orient="records")})

    doc.close()
    return {
        "text":     "\n".join(full_text),
        "tables":   tables,
        "metadata": {"pages": len(doc), "source": "pdf"}
    }


# ─── CSV ──────────────────────────────────────────────────────────────────────

def parse_csv(file_path: str) -> dict:
    df = pd.read_csv(file_path)
    df = df.dropna(how="all").dropna(axis=1, how="all")
    filename = os.path.basename(file_path)
    text = build_smart_summary(df.copy(), "main", filename)
    tbls = build_chart_tables(df.copy(), "main")
    return {
        "text":     text,
        "tables":   tbls,
        "metadata": {"rows": len(df), "columns": list(df.columns), "source": "csv"}
    }


# ─── JSON ─────────────────────────────────────────────────────────────────────

def parse_json(file_path: str) -> dict:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    text   = json.dumps(data, indent=2)[:15000]
    tables = []
    if isinstance(data, list) and data and isinstance(data[0], dict):
        df = pd.DataFrame(data[:200])
        tables.append({
            "sheet":   "main",
            "columns": list(df.columns),
            "rows":    len(data),
            "data":    data[:200]
        })
    return {"text": text, "tables": tables, "metadata": {"source": "json"}}


# ─── DOCX ─────────────────────────────────────────────────────────────────────

def parse_docx(file_path: str) -> dict:
    doc        = docx.Document(file_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    full_text  = "\n".join(paragraphs)
    tables     = []
    for i, table in enumerate(doc.tables):
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        if rows:
            headers = rows[0]
            data    = [dict(zip(headers, r)) for r in rows[1:]]
            tables.append({"sheet": f"table_{i+1}", "columns": headers, "rows": len(data), "data": data})
    return {"text": full_text, "tables": tables, "metadata": {"source": "docx"}}