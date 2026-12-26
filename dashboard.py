"""Build an offline, filterable HTML dashboard and Excel analysis from a CSV."""
from pathlib import Path
from openpyxl.styles import Font, PatternFill
import argparse
import json
import pandas as pd
import math

ROOT = Path(__file__).resolve().parent

def load_transactions(path):
    df = pd.read_csv(path)
    required = {'date', 'type', 'category', 'amount'}
    if not required.issubset(df.columns):
        raise ValueError('CSV requires date, type, category and amount columns')
    df = df[list(sorted(required))].copy()
    df['date'] = pd.to_datetime(df['date'], errors='raise')
    df['amount'] = pd.to_numeric(df['amount'], errors='raise')
    df['category'] = df['category'].astype('string').str.strip()
    df['type'] = df['type'].astype('string').str.lower().str.strip()
    if df.isna().any().any() or (~df['type'].isin(['income', 'expense'])).any() or (df['amount'] <= 0).any() or (df['amount'] == float('inf')).any() or (df['category'] == '').any():
        raise ValueError('Use valid dates, income/expense types, nonempty categories and positive finite amounts')
    if df.empty or not df['amount'].map(lambda x: math.isfinite(x) and x <= 1e10 and abs(x * 100 - round(x * 100)) < 1e-4).all():
        raise ValueError('Use at least one transaction and finite amounts with up to two decimals (maximum 10 billion USD)')
    df['amount'] = df['amount'].round(2)
    df['month'] = df['date'].dt.strftime('%Y-%m')
    return df.sort_values('date')

def summaries(df):
    monthly = df.pivot_table(index='month', columns='type', values='amount', aggfunc='sum', fill_value=0).reindex(columns=['income','expense'], fill_value=0)
    monthly['net'] = monthly['income'] - monthly['expense']
    monthly['savings_rate'] = monthly['net'].div(monthly['income'].replace(0, float('nan')))
    categories = df[df['type']=='expense'].groupby('category')['amount'].sum().sort_values(ascending=False)
    return monthly, categories

def build(source, target):
    df = load_transactions(source)
    monthly, categories = summaries(df)
    target.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(target/'budget-analysis.xlsx', engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Transactions', index=False)
        monthly.to_excel(writer, sheet_name='Monthly')
        categories.to_excel(writer, sheet_name='Spending categories')
        for ws in writer.book.worksheets:
            # Ensure text from external CSVs cannot become executable spreadsheet formulas.
            for row in ws.iter_rows():
                for cell in row:
                    if cell.data_type == 'f':
                        cell.data_type = 's'
            ws.freeze_panes = 'A2'
            ws.auto_filter.ref = ws.dimensions
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(36, max(15, max(len(str(c.value or '')) for c in col)+2))
            for cell in ws[1]:
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill('solid', fgColor='143246')
        for row in writer.book['Monthly'].iter_rows(min_row=2,min_col=5,max_col=5):
            row[0].number_format = '0.0%'
    records = df.assign(date=df.date.dt.strftime('%Y-%m-%d')).to_dict(orient='records')
    payload = json.dumps(records, ensure_ascii=True).replace('<','\\u003c')
    template = (ROOT/'template.html').read_text()
    is_sample = Path(source).resolve() == (ROOT/'data'/'sample.csv').resolve()
    source_meta = {'sample': is_sample, 'label': 'Dataset: synthetic sample CSV' if is_sample else 'Dataset: generated local CSV'}
    (target/'index.html').write_text(template.replace('__SOURCE__', json.dumps(source_meta)).replace('__DATA__', payload), encoding='utf-8')
    return monthly

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT/'data'/'sample.csv')
    parser.add_argument('--output', type=Path, default=ROOT/'output')
    args = parser.parse_args()
    print(build(args.input, args.output).to_string())
