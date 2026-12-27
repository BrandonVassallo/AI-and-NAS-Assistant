"""Find the highest values in a column of a web table. Run: python tables.py
Needs: python -m pip install pandas lxml
"""
import io

import pandas as pd


def flat_name(column):
    """Join stacked headings into one name, dropping blanks and repeats."""
    parts = column if isinstance(column, tuple) else (column,)
    words = [str(p) for p in parts if not str(p).startswith("Unnamed")]
    return " ".join(dict.fromkeys(words))


def read_tables(html):
    try:
        tables = pd.read_html(io.StringIO(html), flavor="lxml")
    except ValueError:  # no tables on the page
        return []
    for table in tables:
        table.columns = [flat_name(c) for c in table.columns]
    return tables


def to_number(series):
    """Turn text such as $1,000 or ($500) into numbers."""
    text = series.astype(str).str.replace(r"[$,%\s]", "", regex=True)
    text = text.str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    return pd.to_numeric(text, errors="coerce")


def top_rows(table, column, count=5, ascending=False):
    values = to_number(table.iloc[:, column])
    order = values.dropna().sort_values(ascending=ascending).head(count).index
    return table.loc[order].iloc[:, list(dict.fromkeys([0, column]))]


def main():
    from web import download  # imported here to avoid a circular import

    tables = read_tables(download(input("Web address: ").strip()))
    wanted = input("Column name (e.g. workout bonus): ").strip().lower()
    matches = [(n, i) for n, table in enumerate(tables)
               for i, name in enumerate(table.columns) if wanted in name.lower()]
    if not matches:
        print("No column by that name. Columns:", list(tables[0].columns) if tables else "no tables")
        return
    print(f"Found it in {len(matches)} column(s). On pages by season, 1 is often the first season.")
    choice = int(input("Which one? [1]: ") or 1)
    number, column = matches[choice - 1]
    print(top_rows(tables[number], column).to_string(index=False))


if __name__ == "__main__":
    main()
