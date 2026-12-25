import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import norm
import io
import os
import math
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIG ---
st.set_page_config(page_title="OpsBench Stock Check", layout="wide", page_icon="🏭")

# --- DESIGN TOKENS & POLISHED DARK THEME ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap');
    :root {
        --bg: #0E1116;
        --surface: #161B22;
        --surface-2: #1F2630;
        --border: #2B3340;
        --text: #E6EAF0;
        --muted: #9AA6B5;
        --primary: #38BDF8;
        --primary-hover: #7DD3FC;
        --on-primary: #04121C;
        --danger: #F87171;
        --warn: #FBBF24;
        --ok: #34D399;
        --r-sm: 6px;
        --r-md: 10px;
        --s-1: 4px;
        --s-2: 8px;
        --s-3: 16px;
        --s-4: 24px;
    }

    html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }
    .stApp { background-color: var(--bg); color: var(--text); }
    #MainMenu, footer { visibility: hidden; }
    .block-container { max-width: 1200px; padding-top: var(--s-4); }

    /* Sidebar polish (pairs with .streamlit/config.toml) */
    section[data-testid="stSidebar"] {
        background-color: var(--surface) !important;
        border-right: 1px solid var(--border);
    }

    /* Hero */
    .hero {
        padding: var(--s-4) 0 var(--s-3);
        border-bottom: 1px solid var(--border);
        margin-bottom: var(--s-3);
    }
    .brand {
        font-family: 'IBM Plex Mono', monospace;
        font-weight: 600;
        font-size: 13px;
        letter-spacing: 0.18em;
        color: var(--primary);
        margin-bottom: var(--s-2);
    }
    .hero h1 {
        font-size: clamp(28px, 4.2vw, 42px);
        line-height: 1.12;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 0 0 var(--s-2);
        padding: 0;
        color: var(--text);
        max-width: 780px;
    }
    .hero p {
        font-size: 17px;
        color: var(--muted);
        margin: 0 0 var(--s-3);
        max-width: 640px;
    }
    .steps { display: flex; gap: var(--s-2); flex-wrap: wrap; }
    .steps span {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--r-sm);
        padding: 6px 12px;
        font-size: 13px;
        font-weight: 500;
        color: var(--text);
    }
    .steps b {
        font-family: 'IBM Plex Mono', monospace;
        color: var(--primary);
        margin-right: 6px;
    }

    /* Privacy & Trust Strip */
    .trust-strip {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 12px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 3px solid var(--ok);
        border-radius: var(--r-md);
        padding: 14px 18px;
        margin-bottom: var(--s-3);
    }
    .trust-item { font-size: 13px; color: var(--muted); line-height: 1.4; }
    .trust-item strong { color: var(--text); display: block; font-size: 13.5px; margin-bottom: 2px; }

    /* KPI cards */
    .kpi-container { display: flex; gap: var(--s-3); margin-bottom: var(--s-3); flex-wrap: wrap; }
    .kpi-card {
        flex: 1;
        min-width: 240px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-top: 4px solid var(--border);
        border-radius: var(--r-md);
        padding: 20px 24px;
    }
    .kpi-card:nth-child(1) { border-top-color: var(--danger); }
    .kpi-card:nth-child(2) { border-top-color: var(--warn); }
    .kpi-card:nth-child(3) { border-top-color: var(--ok); }
    .kpi-title {
        color: var(--muted);
        font-size: 12.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: var(--s-2);
    }
    .kpi-value {
        font-family: 'IBM Plex Mono', monospace;
        color: #fff;
        font-size: 32px;
        font-weight: 600;
        line-height: 1.15;
    }
    .kpi-badge {
        display: inline-block;
        margin-top: 10px;
        margin-right: 6px;
        font-size: 12px;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 20px;
    }
    .badge-red { background: rgba(248,113,113,.16); color: var(--danger); border: 1px solid rgba(248,113,113,.4); }
    .badge-amber { background: rgba(251,191,36,.16); color: var(--warn); border: 1px solid rgba(251,191,36,.4); }
    .badge-green { background: rgba(52,211,153,.16); color: var(--ok); border: 1px solid rgba(52,211,153,.4); }

    h2, h3 { letter-spacing: -0.01em; }
    .stDataFrame { border: 1px solid var(--border); border-radius: var(--r-md); overflow: hidden; }

    /* Buttons */
    div.stButton > button, div.stDownloadButton > button {
        background-color: var(--primary) !important;
        color: var(--on-primary) !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 10px 22px !important;
        border-radius: var(--r-sm) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: var(--primary-hover) !important;
    }
    div.stButton > button:focus-visible, div.stDownloadButton > button:focus-visible {
        outline: 3px solid #fff !important;
        outline-offset: 2px;
    }

    /* Link Button (Feedback) — Prominent Outline Fix */
    [data-testid="stLinkButton"] a {
        background-color: var(--surface-2) !important;
        color: var(--text) !important;
        border: 1px solid var(--primary) !important;
        font-weight: 600 !important;
        padding: 10px 22px !important;
        border-radius: var(--r-sm) !important;
        text-decoration: none !important;
        display: inline-flex !important;
        align-items: center !important;
    }
    [data-testid="stLinkButton"] a:hover {
        background-color: var(--primary) !important;
        color: var(--on-primary) !important;
    }

    /* Tabs — High Contrast Fix */
    [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid var(--border) !important;
        margin-bottom: 12px;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: var(--muted) !important;
        font-weight: 500 !important;
        font-size: 14.5px !important;
        padding: 10px 16px !important;
        border-bottom: 2px solid transparent !important;
        transition: all 0.15s ease;
    }
    button[data-baseweb="tab"]:hover {
        color: var(--text) !important;
        background-color: var(--surface) !important;
        border-radius: var(--r-sm) var(--r-sm) 0 0;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--primary) !important;
        font-weight: 600 !important;
        border-bottom: 2px solid var(--primary) !important;
    }
    [data-baseweb="tab-highlight"] {
        background-color: var(--primary) !important;
    }
    [data-baseweb="tab-border"] {
        background-color: var(--border) !important;
    }

    /* File Uploader Dropzones */
    [data-testid="stFileUploader"] {
        background-color: var(--surface) !important;
        border: 1px dashed #475569 !important;
        border-radius: var(--r-md);
        padding: 12px;
    }
    [data-testid="stFileUploader"] section {
        background-color: var(--surface-2) !important;
        border-radius: var(--r-sm);
    }
    [data-testid="stFileUploader"] label { color: var(--text) !important; font-weight: 600; }
    [data-testid="stFileUploader"] small { color: var(--muted) !important; }
    [data-testid="stFileUploader"] section button {
        background-color: var(--primary) !important;
        color: var(--on-primary) !important;
        border: none !important;
        font-weight: 600 !important;
    }
    [data-testid="stFileUploader"] section button:hover {
        background-color: var(--primary-hover) !important;
    }

    /* Expanders */
    [data-testid="stExpander"] details summary {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border-radius: var(--r-sm);
    }
    [data-testid="stExpander"] details summary:hover {
        background-color: var(--surface-2) !important;
    }
</style>
""", unsafe_allow_html=True)

FEEDBACK_URL = "https://docs.google.com/forms/d/e/1FAIpQLSee7lV13AZ4594w2ZmzvB4mfUOMCOLPBbhQss-I37ng_gkksA/viewform?usp=sf_link"

# --- COLUMN SYNONYMS & AUTO-DETECTION ---
SYNONYMS = {
    'Item_Code': ['item_code', 'item', 'item_no', 'item_number', 'sku', 'part_no', 'part_number', 'material', 'material_no', 'material_code', 'part_code'],
    'Description': ['description', 'desc', 'item_description', 'material_description', 'name', 'item_name', 'product_name'],
    'Category': ['category', 'cat', 'item_category', 'type', 'group', 'material_group', 'sub_category'],
    'Stores_Physical_Stock': ['stores_physical_stock', 'physical_stock', 'stock', 'current_stock', 'qty_on_hand', 'on_hand', 'inventory', 'balance_qty', 'closing_stock', 'closing_qty', 'closing_balance'],
    'Unit_Cost': ['unit_cost', 'cost', 'unit_price', 'price', 'rate', 'cost_per_unit', 'standard_cost', 'purchase_price', 'mrp'],
    'Supplier_MOQ': ['supplier_moq', 'moq', 'min_order_qty', 'minimum_order_qty', 'order_qty_min'],
    'Pack_Size': ['pack_size', 'pack', 'lot_size', 'order_multiple', 'batch_size', 'packing_qty'],
    'Default_Lead_Days': ['default_lead_days', 'lead_days', 'lead_time', 'default_lead_time', 'lt_days', 'delivery_lead_time'],
    'Date': ['date', 'issue_date', 'transaction_date', 'txn_date', 'posted_date', 'doc_date', 'voucher_date'],
    'Qty_Issued': ['qty_issued', 'issued_qty', 'quantity', 'qty', 'consumption', 'usage', 'issued_quantity'],
    'PO_Date': ['po_date', 'order_date', 'purchasing_date', 'creation_date', 'po_creation_date'],
    'GRN_Date': ['grn_date', 'receipt_date', 'received_date', 'delivery_date', 'gr_date', 'gate_entry_date'],
    'Open_Pending_Qty': ['open_pending_qty', 'pending_qty', 'open_qty', 'qty_on_order', 'in_transit_qty', 'open_po_qty', 'balance_po_qty']
}

TAX_WORDS = ('gst', 'cgst', 'sgst', 'igst', 'tax', 'vat', 'hsn')

def _clean(c):
    return str(c).strip().lower().replace(" ", "_").replace("-", "_")

def auto_detect_mapping(df, expected_cols):
    mapping, used = {}, set()
    cols = [c for c in df.columns if not any(w in _clean(c) for w in TAX_WORDS)]
    for expected in expected_cols:
        syns = SYNONYMS.get(expected, [expected.lower()])
        for c in cols:
            if c not in used and _clean(c) in syns:
                mapping[expected] = c; used.add(c); break
    for expected in expected_cols:
        if expected in mapping:
            continue
        syns = SYNONYMS.get(expected, [expected.lower()])
        for c in cols:
            if c not in used and any(len(syn) >= 4 and syn in _clean(c) for syn in syns):
                mapping[expected] = c; used.add(c); break
    return mapping

def render_compact_column_mapping(df, expected_cols, file_name, key_prefix):
    cols = list(df.columns)
    detected = auto_detect_mapping(df, expected_cols)
    user_mapping = {}
    PLACEHOLDER = "-- select column --"

    st.markdown(f"**{file_name}** *({len(cols)} cols in file)*")
    for expected in expected_cols:
        options = [PLACEHOLDER] + cols
        default_idx = options.index(detected[expected]) if expected in detected else 0
        user_mapping[expected] = st.selectbox(
            f"{expected}", options, index=default_idx, key=f"{key_prefix}_{expected}"
        )
    missing = [k for k, v in user_mapping.items() if v == PLACEHOLDER]
    chosen = [v for v in user_mapping.values() if v != PLACEHOLDER]
    if missing:
        st.error(f"Please map these fields in {file_name}: {', '.join(missing)}")
        st.stop()
    if len(chosen) != len(set(chosen)):
        st.error(f"Each field in {file_name} needs its own column. One column is used twice.")
        st.stop()
    return df.rename(columns={v: k for k, v in user_mapping.items()})

def load_sample_datasets():
    if (os.path.exists("template_item_master_stock.csv") and
        os.path.exists("template_store_issues_mtn.csv") and
        os.path.exists("template_po_grn_register.csv")):
        return (
            pd.read_csv("template_item_master_stock.csv"),
            pd.read_csv("template_store_issues_mtn.csv"),
            pd.read_csv("template_po_grn_register.csv")
        )

    m = pd.DataFrame([
        {"Item_Code": "SMC-001", "Description": "Critical Stockout Item", "Category": "Raw Material", "Stores_Physical_Stock": 5, "Unit_Cost": 1200.5, "Supplier_MOQ": 5, "Pack_Size": 1, "Default_Lead_Days": 21},
        {"Item_Code": "SMC-002", "Description": "PO Release Needed Item", "Category": "Raw Material", "Stores_Physical_Stock": 20, "Unit_Cost": 950.0, "Supplier_MOQ": 50, "Pack_Size": 5, "Default_Lead_Days": 14},
        {"Item_Code": "BRG-201", "Description": "Ball Bearing - 6204-2RS", "Category": "Spares", "Stores_Physical_Stock": 200, "Unit_Cost": 45.0, "Supplier_MOQ": 50, "Pack_Size": 10, "Default_Lead_Days": 7},
        {"Item_Code": "PKG-301", "Description": "Corrugated Box - 40x40x40cm", "Category": "Packaging", "Stores_Physical_Stock": 2500, "Unit_Cost": 1.2, "Supplier_MOQ": 1000, "Pack_Size": 100, "Default_Lead_Days": 5},
        {"Item_Code": "FST-102", "Description": "Healthy Stock Item", "Category": "Fasteners", "Stores_Physical_Stock": 15000, "Unit_Cost": 0.25, "Supplier_MOQ": 5000, "Pack_Size": 1000, "Default_Lead_Days": 10},
        {"Item_Code": "FST-101", "Description": "Expedite In-Transit Item", "Category": "Fasteners", "Stores_Physical_Stock": 50, "Unit_Cost": 0.15, "Supplier_MOQ": 10000, "Pack_Size": 1000, "Default_Lead_Days": 12},
    ])
    i = pd.DataFrame([
        {"Item_Code": "SMC-001", "Date": "2026-10-01", "Qty_Issued": 2},
        {"Item_Code": "SMC-001", "Date": "2026-10-10", "Qty_Issued": 2},
        {"Item_Code": "SMC-002", "Date": "2026-10-05", "Qty_Issued": 2},
        {"Item_Code": "BRG-201", "Date": "2026-10-02", "Qty_Issued": 12},
        {"Item_Code": "PKG-301", "Date": "2026-10-03", "Qty_Issued": 350},
        {"Item_Code": "FST-102", "Date": "2026-10-04", "Qty_Issued": 500},
        {"Item_Code": "FST-101", "Date": "2026-10-06", "Qty_Issued": 500},
    ])
    p = pd.DataFrame([
        {"Item_Code": "SMC-001", "PO_Date": "2026-09-01", "GRN_Date": "2026-09-20", "Open_Pending_Qty": 0},
        {"Item_Code": "PKG-301", "PO_Date": "2026-10-15", "GRN_Date": None, "Open_Pending_Qty": 500},
        {"Item_Code": "FST-101", "PO_Date": "2026-10-12", "GRN_Date": None, "Open_Pending_Qty": 5000},
    ])
    return m, i, p

def build_blank_template_bytes():
    m, i, p = load_sample_datasets()
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='xlsxwriter') as writer:
        m.to_excel(writer, sheet_name='1_Item_Master', index=False)
        i.to_excel(writer, sheet_name='2_Usage_List', index=False)
        p.to_excel(writer, sheet_name='3_PO_GRN_Optional', index=False)
    return buf.getvalue()

# --- CORE CALCULATION ENGINE ---
def _parse_dates(series):
    s = series.astype(str).str.strip()
    iso = s.str.match(r'^\d{4}-\d{1,2}-\d{1,2}')
    out = pd.Series(pd.NaT, index=series.index, dtype='datetime64[ns]')
    out[iso] = pd.to_datetime(s[iso], format='ISO8601', errors='coerce')
    out[~iso] = pd.to_datetime(s[~iso], format='mixed', dayfirst=True, errors='coerce')
    return out

def calculate_inventory_metrics(df_master, df_issues, df_po, csl_param, h_cost_pct, po_cost):
    df_master = df_master.copy()
    df_master['Stores_Physical_Stock'] = pd.to_numeric(df_master['Stores_Physical_Stock'], errors='coerce').fillna(0)
    df_master['Unit_Cost'] = pd.to_numeric(df_master['Unit_Cost'], errors='coerce').fillna(0)
    df_master['Supplier_MOQ'] = pd.to_numeric(df_master['Supplier_MOQ'], errors='coerce').fillna(1).clip(lower=1)
    df_master['Pack_Size'] = pd.to_numeric(df_master['Pack_Size'], errors='coerce').fillna(1).replace(0, 1)
    df_master['Default_Lead_Days'] = pd.to_numeric(df_master['Default_Lead_Days'], errors='coerce').fillna(7).clip(lower=0)

    df_issues = df_issues.copy()
    df_issues['Date'] = _parse_dates(df_issues['Date'])
    df_issues['Qty_Issued'] = pd.to_numeric(df_issues['Qty_Issued'], errors='coerce').fillna(0)
    df_issues = df_issues.dropna(subset=['Date'])
    daily_demand = df_issues.groupby(['Item_Code', 'Date'])['Qty_Issued'].sum().reset_index()
    min_date, max_date = daily_demand['Date'].min(), daily_demand['Date'].max()
    all_dates = pd.date_range(min_date, max_date)

    demand_stats = []
    for item in df_master['Item_Code'].unique():
        item_demand = daily_demand[daily_demand['Item_Code'] == item].set_index('Date')['Qty_Issued']
        item_demand = item_demand.reindex(all_dates, fill_value=0)
        demand_stats.append({'Item_Code': item, 'mu_D': item_demand.mean(), 'sigma_D': item_demand.std()})
    df_demand_stats = pd.DataFrame(demand_stats)

    has_po = df_po is not None and not df_po.empty
    if has_po:
        df_po = df_po.copy()
        df_po['PO_Date'] = _parse_dates(df_po['PO_Date'])
        df_po['GRN_Date'] = _parse_dates(df_po['GRN_Date'])
        df_po['Open_Pending_Qty'] = pd.to_numeric(df_po['Open_Pending_Qty'], errors='coerce').fillna(0)
        df_comp = df_po[df_po['GRN_Date'].notna() & df_po['PO_Date'].notna()].copy()
        df_comp['LT'] = (df_comp['GRN_Date'] - df_comp['PO_Date']).dt.days.clip(lower=0)
    else:
        df_comp = pd.DataFrame(columns=['Item_Code', 'LT'])

    lt_stats = []
    for item in df_master['Item_Code'].unique():
        item_lt = df_comp[df_comp['Item_Code'] == item]['LT']
        if not item_lt.empty:
            lt_stats.append({'Item_Code': item, 'mu_L': item_lt.mean(), 'sigma_L': item_lt.std() if len(item_lt) > 1 else 0.0})
        else:
            def_lt = df_master[df_master['Item_Code'] == item]['Default_Lead_Days'].values[0]
            lt_stats.append({'Item_Code': item, 'mu_L': float(def_lt), 'sigma_L': 0.0})
    df_lt_stats = pd.DataFrame(lt_stats)

    final_df = df_master.merge(df_demand_stats, on='Item_Code', how='left').merge(df_lt_stats, on='Item_Code', how='left')
    final_df[['mu_D', 'sigma_D']] = final_df[['mu_D', 'sigma_D']].fillna(0)

    final_df['Annual_Demand'] = final_df['mu_D'] * 365
    final_df['ACV'] = final_df['Annual_Demand'] * final_df['Unit_Cost']
    final_df = final_df.sort_values('ACV', ascending=False).reset_index(drop=True)
    total_acv = final_df['ACV'].sum()
    final_df['Cum_ACV_Pct'] = (final_df['ACV'].cumsum() / total_acv) if total_acv > 0 else 0
    final_df['ABC_Class'] = final_df['Cum_ACV_Pct'].apply(lambda p: 'A' if p <= 0.7 else ('B' if p <= 0.9 else 'C'))

    def get_target_csl_decimal(row):
        cls = row['ABC_Class']
        return csl_param.get(cls, 0.95) if isinstance(csl_param, dict) else float(csl_param)

    final_df['Target_CSL_Decimal'] = final_df.apply(get_target_csl_decimal, axis=1)
    final_df['Target_CSL'] = round(final_df['Target_CSL_Decimal'] * 100.0, 1)
    final_df['Z_Score'] = final_df['Target_CSL_Decimal'].apply(lambda x: round(norm.ppf(x), 2))

    # Dual-stochastic safety stock
    final_df['Safety_Stock'] = np.ceil(
        final_df['Z_Score'] * np.sqrt(
            final_df['mu_L'] * (final_df['sigma_D'] ** 2) + (final_df['mu_D'] ** 2) * (final_df['sigma_L'] ** 2)
        )
    ).fillna(0).astype(int)

    final_df['ROP'] = np.ceil(final_df['mu_D'] * final_df['mu_L'] + final_df['Safety_Stock']).astype(int)

    final_df['Raw_EOQ'] = np.where(
        (h_cost_pct * final_df['Unit_Cost']) > 0,
        np.sqrt((2 * po_cost * final_df['Annual_Demand']) / (h_cost_pct * final_df['Unit_Cost'])),
        final_df['Supplier_MOQ']
    )
    final_df['Optimal_Order_Qty'] = final_df.apply(
        lambda r: int(math.ceil(max(r['Supplier_MOQ'], r['Raw_EOQ']) / r['Pack_Size']) * r['Pack_Size']),
        axis=1
    )

    if has_po:
        open_po = df_po.groupby('Item_Code')['Open_Pending_Qty'].sum().reset_index()
        final_df = final_df.merge(open_po, on='Item_Code', how='left')
        final_df['Open_Pending_Qty'] = final_df['Open_Pending_Qty'].fillna(0).astype(int)
    else:
        final_df['Open_Pending_Qty'] = 0

    def get_status(row):
        phys, ss, rop = row['Stores_Physical_Stock'], row['Safety_Stock'], row['ROP']
        net = phys + row['Open_Pending_Qty']
        if phys < ss: return "CRITICAL STOCKOUT THREAT"
        if net <= rop: return "RELEASE PURCHASE ORDER"
        if phys <= rop and net > rop: return "EXPEDITE IN-TRANSIT GRN"
        return "HEALTHY INVENTORY"

    final_df['Action_Status'] = final_df.apply(get_status, axis=1)

    final_df['Excess_Qty'] = (final_df['Stores_Physical_Stock'] - (final_df['Safety_Stock'] + final_df['Optimal_Order_Qty'])).clip(lower=0).astype(int)
    final_df['Excess_Capital_Locked'] = final_df['Excess_Qty'] * final_df['Unit_Cost']
    final_df['Order_Spend_Required'] = np.where(
        final_df['Action_Status'].isin(['CRITICAL STOCKOUT THREAT', 'RELEASE PURCHASE ORDER']),
        final_df['Optimal_Order_Qty'] * final_df['Unit_Cost'],
        0.0
    )
    final_df['Stock_Health_Ratio'] = np.where(
        final_df['ROP'] > 0,
        np.round((final_df['Stores_Physical_Stock'] / final_df['ROP']) * 100, 1),
        100.0
    )
    return final_df

# --- HEADER & TRUST STRIP ---
st.markdown("""
<div class="hero">
  <div class="brand">OPSBENCH / STOCK CHECK</div>
  <h1>Know what to order, and where your cash is stuck.</h1>
  <p>Upload your stock and usage lists (PO list is optional). Get a clear order-now list in about a minute.</p>
  <div class="steps">
    <span><b>1</b>Upload your lists</span>
    <span><b>2</b>Review the action list</span>
    <span><b>3</b>Download Excel report</span>
  </div>
</div>

<div class="trust-strip">
  <div class="trust-item">
    <strong>🔒 In-memory only (not saved)</strong>
    Files stay inside this session's temporary memory and clear when you close the tab.
  </div>
  <div class="trust-item">
    <strong>👤 No login, no vendor names needed</strong>
    We never ask for supplier or customer names — item codes alone work fine.
  </div>
  <div class="trust-item">
    <strong>🧪 Try safely first</strong>
    Test with built-in sample data or anonymise item codes before uploading real sheets.
  </div>
</div>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
st.sidebar.header("⚙️ Stock Settings")
enable_abc_csl = st.sidebar.toggle("Set different protection for Class A / B / C", value=False)

if enable_abc_csl:
    csl_a_val = st.sidebar.slider("Class A (High Value) Protection %", 85.0, 99.9, 98.0, 0.5)
    csl_b_val = st.sidebar.slider("Class B (Medium) Protection %", 80.0, 99.0, 95.0, 0.5)
    csl_c_val = st.sidebar.slider("Class C (Low Value) Protection %", 70.0, 98.0, 90.0, 0.5)
    csl_param = {'A': csl_a_val / 100.0, 'B': csl_b_val / 100.0, 'C': csl_c_val / 100.0}
else:
    csl_value = st.sidebar.slider(
        "Stockout Protection Level %", 85.0, 99.9, 95.0, 0.1,
        help="95% means you carry enough buffer to avoid stockouts in ~95 out of 100 order cycles."
    )
    csl_param = {'A': csl_value / 100.0, 'B': csl_value / 100.0, 'C': csl_value / 100.0}

holding_cost_pct = st.sidebar.number_input(
    "Holding Cost % (Annual)", 5.0, 50.0, 20.0,
    help="Estimated yearly cost to keep stock in your godown (interest + storage + spoilage). Typical: 15–25%."
) / 100.0
po_admin_cost = st.sidebar.number_input(
    "Fixed PO Admin Cost (₹ / $)", 1.0, 5000.0, 50.0,
    help="Approximate admin cost to place and receive one purchase order."
)

# --- ONBOARDING & INSTANT DEMO ---
with st.expander("📖 Data Guide & Blank Excel Template", expanded=False):
    g1, g2, g3 = st.columns(3)
    g1.markdown("**1. Item Master (Required)**\nSKU/Code, Description, Physical Stock, Unit Cost, MOQ, Pack Size, Lead Days.")
    g2.markdown("**2. Usage List (Required)**\nItem Code, Date of Issue/Sale, Qty Issued.")
    g3.markdown("**3. PO / GRN List (Optional)**\nItem Code, PO Date, GRN Date, Pending Qty. Leave blank to use Lead Days.")
    st.download_button(
        "📄 Download Ready-to-Use 3-Sheet Excel Template",
        data=build_blank_template_bytes(),
        file_name="OpsBench_Stock_Check_Template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if "use_demo_data" not in st.session_state:
    st.session_state["use_demo_data"] = False

demo_col1, demo_col2 = st.columns([2, 3])
with demo_col1:
    if st.button("⚡ Load Sample Plant Data (Instant Demo)"):
        st.session_state["use_demo_data"] = True
with demo_col2:
    if st.session_state["use_demo_data"]:
        st.success("Sample dataset loaded! Click **Run Stock Check** below or upload your own files.")

# --- FILE UPLOADS ---
tab1, tab2 = st.tabs(["📂 Multi-File Upload", "📘 Single Workbook Upload"])
df_master, df_issues, df_po = None, None, None

with tab1:
    c1, c2, c3 = st.columns(3)
    f_m = c1.file_uploader("1. Item Master (Required)", type=['csv', 'xlsx'])
    f_i = c2.file_uploader("2. Usage / Issues List (Required)", type=['csv', 'xlsx'])
    f_p = c3.file_uploader("3. PO / GRN List (Optional)", type=['csv', 'xlsx'])
    if f_m and f_i:
        st.session_state["use_demo_data"] = False
        df_master = pd.read_csv(f_m) if f_m.name.endswith('.csv') else pd.read_excel(f_m)
        df_issues = pd.read_csv(f_i) if f_i.name.endswith('.csv') else pd.read_excel(f_i)
        if f_p:
            df_po = pd.read_csv(f_p) if f_p.name.endswith('.csv') else pd.read_excel(f_p)

with tab2:
    f_all = st.file_uploader("Upload 2 or 3-Sheet Excel Workbook", type=['xlsx'])
    if f_all:
        st.session_state["use_demo_data"] = False
        xls = pd.ExcelFile(f_all)
        if len(xls.sheet_names) >= 2:
            df_master = pd.read_excel(xls, sheet_name=0)
            df_issues = pd.read_excel(xls, sheet_name=1)
        if len(xls.sheet_names) >= 3:
            df_po = pd.read_excel(xls, sheet_name=2)

if st.session_state["use_demo_data"] and df_master is None:
    df_master, df_issues, df_po = load_sample_datasets()

# --- EXECUTION ---
if df_master is not None and df_issues is not None:
    with st.expander("🛠️ Column Mapping Assistant (Optional — Auto-detected columns)", expanded=False):
        st.caption("Extra accounting, GST, or ERP columns in your file are automatically ignored. Adjust dropdowns only if a column was misdetected.")
        m1, m2, m3 = st.columns(3)
        with m1:
            df_master = render_compact_column_mapping(
                df_master,
                ['Item_Code', 'Description', 'Category', 'Stores_Physical_Stock', 'Unit_Cost', 'Supplier_MOQ', 'Pack_Size', 'Default_Lead_Days'],
                "Item Master", "im"
            )
        with m2:
            df_issues = render_compact_column_mapping(
                df_issues,
                ['Item_Code', 'Date', 'Qty_Issued'],
                "Usage List", "iss"
            )
        with m3:
            if df_po is not None and not df_po.empty:
                df_po = render_compact_column_mapping(
                    df_po,
                    ['Item_Code', 'PO_Date', 'GRN_Date', 'Open_Pending_Qty'],
                    "PO Register", "po"
                )
            else:
                st.markdown("**PO Register** *(skipped — using Lead Days)*")

    if st.button("🚀 Run Stock Check", type="primary"):
        with st.spinner("Calculating buffers, reorder points, and cash locked in stock..."):
            try:
                results = calculate_inventory_metrics(df_master, df_issues, df_po, csl_param, holding_cost_pct, po_admin_cost)

                st.markdown("---")
                st.markdown("### 💼 Working Capital & Risk Summary")

                crit_count = len(results[results['Action_Status'] == 'CRITICAL STOCKOUT THREAT'])
                order_count = len(results[results['Action_Status'] == 'RELEASE PURCHASE ORDER'])
                total_action_needed = crit_count + order_count
                total_po_spend = results['Order_Spend_Required'].sum()
                total_locked_capital = results['Excess_Capital_Locked'].sum()

                st.markdown(f"""
                <div class="kpi-container">
                    <div class="kpi-card">
                        <div class="kpi-title">⚠️ Action Required SKUs</div>
                        <div class="kpi-value">{total_action_needed} <span style="font-size:16px; font-weight:500; color:#94A3B8;">Items</span></div>
                        <span class="kpi-badge badge-red">{crit_count} Stockout Threats</span>
                        <span class="kpi-badge badge-amber">{order_count} Reorder Triggers</span>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-title">💳 Immediate Order Spend</div>
                        <div class="kpi-value">₹{total_po_spend:,.2f}</div>
                        <span class="kpi-badge badge-amber">PO Capital Required Today</span>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-title">🔓 Cash Locked in Excess Stock</div>
                        <div class="kpi-value">₹{total_locked_capital:,.2f}</div>
                        <span class="kpi-badge badge-green">Recoverable Free Cash</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Quick Excel Export right under KPIs
                buf = io.BytesIO()
                with pd.ExcelWriter(buf, engine='xlsxwriter') as writer:
                    results.to_excel(writer, sheet_name='Inventory_Optimization', index=False)
                    wb, ws = writer.book, writer.sheets['Inventory_Optimization']
                    h_fmt = wb.add_format({'bold': True, 'bg_color': '#0F172A', 'font_color': '#FFFFFF', 'border': 1})
                    for col_idx, val in enumerate(results.columns):
                        ws.write(0, col_idx, val, h_fmt)
                        ws.set_column(col_idx, col_idx, max(len(str(val)) + 4, 12))

                st.download_button(
                    "📥 Download Formatted Audit Report (Excel)",
                    data=buf.getvalue(),
                    file_name=f"Inventory_Optimization_Report_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

                # Action Triage Table (hide_index=True gives Item_Code & Description breathing room)
                st.markdown("### 🎯 Action List (Item by Item)")

                def highlight_status(val):
                    colors = {
                        'CRITICAL STOCKOUT THREAT': 'background-color: #7F1D1D; color: #FCA5A5; font-weight: bold;',
                        'RELEASE PURCHASE ORDER': 'background-color: #78350F; color: #FDE68A; font-weight: bold;',
                        'EXPEDITE IN-TRANSIT GRN': 'background-color: #1E3A8A; color: #BFDBFE; font-weight: bold;',
                        'HEALTHY INVENTORY': 'background-color: #064E3B; color: #6EE7B7; font-weight: bold;',
                    }
                    return colors.get(val, '')

                display_df = results[[
                    'Item_Code', 'Description', 'ABC_Class', 'Stores_Physical_Stock',
                    'Open_Pending_Qty', 'Safety_Stock', 'ROP',
                    'Optimal_Order_Qty', 'Action_Status'
                ]].copy().rename(columns={
                    'Safety_Stock': 'Buffer Stock',
                    'ROP': 'Reorder Point',
                    'Optimal_Order_Qty': 'Suggested Order Qty'
                })

                st.dataframe(
                    display_df.style.map(highlight_status, subset=['Action_Status']),
                    width="stretch",
                    hide_index=True
                )

                # Dual Charts — Actionable & Readable
                st.markdown("---")
                with st.expander("📊 Visual Analytics: Stock Health & Cash Impact", expanded=True):
                    c_tab1, c_tab2 = st.tabs(["⚡ Stock Health (Sorted by Urgency)", "💰 Cash Impact by SKU (₹)"])

                    with c_tab1:
                        chart_df = results.copy()
                        chart_df['Label'] = chart_df['Item_Code'].astype(str) + " — " + chart_df['Description'].astype(str).str.slice(0, 22)
                        chart_df['Health_Capped'] = chart_df['Stock_Health_Ratio'].clip(upper=300)
                        chart_df['Text_Label'] = chart_df['Stock_Health_Ratio'].apply(lambda x: f"{x:,.0f}%")
                        chart_df = chart_df.sort_values('Stock_Health_Ratio', ascending=True)

                        fig_ratio = px.bar(
                            chart_df,
                            y='Label',
                            x='Health_Capped',
                            orientation='h',
                            color='Action_Status',
                            text='Text_Label',
                            color_discrete_map={
                                'CRITICAL STOCKOUT THREAT': '#EF4444',
                                'RELEASE PURCHASE ORDER': '#F59E0B',
                                'EXPEDITE IN-TRANSIT GRN': '#38BDF8',
                                'HEALTHY INVENTORY': '#10B981'
                            },
                            labels={'Health_Capped': 'Stock / Reorder Point (%)', 'Label': ''}
                        )
                        fig_ratio.update_traces(
                            textposition='outside',
                            cliponaxis=False,
                            textfont=dict(color='#E6EAF0', size=12)
                        )
                        fig_ratio.add_vline(
                            x=100, line_dash="dash", line_color="#F8FAFC", line_width=1.5,
                            annotation_text="100% ROP",
                            annotation_position="top",
                            annotation_font_color="#F8FAFC"
                        )
                        fig_ratio.update_layout(
                            paper_bgcolor='#161B22',
                            plot_bgcolor='#161B22',
                            title=dict(text="Stock Health vs. Reorder Point (Actual % labeled, bar capped at 300%)", font=dict(color='#E6EAF0', size=15)),
                            font=dict(color='#E6EAF0'),
                            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0, font=dict(color='#E6EAF0'), title=None),
                            xaxis=dict(range=[0, 360], color='#9AA6B5', gridcolor='#2B3340', zeroline=False),
                            yaxis=dict(color='#E6EAF0', categoryorder='array', categoryarray=chart_df['Label'].tolist()),
                            margin=dict(l=10, r=40, t=70, b=40),
                            height=max(360, len(chart_df) * 48)
                        )
                        st.plotly_chart(fig_ratio, width="stretch")

                    with c_tab2:
                        wc_df = results[['Item_Code', 'Order_Spend_Required', 'Excess_Capital_Locked']].copy()
                        wc_df = wc_df[(wc_df['Order_Spend_Required'] > 0) | (wc_df['Excess_Capital_Locked'] > 0)]

                        if wc_df.empty:
                            st.info("No urgent order spend or excess stock capital detected for the current settings.")
                        else:
                            fig_wc = go.Figure()
                            fig_wc.add_trace(go.Bar(
                                x=wc_df['Item_Code'], y=wc_df['Order_Spend_Required'],
                                name='Urgent Order Spend (₹)', marker_color='#F59E0B',
                                text=wc_df['Order_Spend_Required'].apply(lambda v: f"₹{v:,.0f}" if v > 0 else ""),
                                textposition='outside'
                            ))
                            fig_wc.add_trace(go.Bar(
                                x=wc_df['Item_Code'], y=wc_df['Excess_Capital_Locked'],
                                name='Cash Locked in Excess (₹)', marker_color='#34D399',
                                text=wc_df['Excess_Capital_Locked'].apply(lambda v: f"₹{v:,.0f}" if v > 0 else ""),
                                textposition='outside'
                            ))
                            fig_wc.update_layout(
                                barmode='group',
                                paper_bgcolor='#161B22',
                                plot_bgcolor='#161B22',
                                title=dict(text="Where Your Cash Is Needed vs. Locked (by SKU)", font=dict(color='#E6EAF0', size=15)),
                                font=dict(color='#E6EAF0'),
                                legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0, font=dict(color='#E6EAF0')),
                                xaxis=dict(color='#E6EAF0'),
                                yaxis=dict(color='#9AA6B5', gridcolor='#2B3340', title="Amount (₹)"),
                                margin=dict(l=10, r=20, t=70, b=40),
                                height=420
                            )
                            st.plotly_chart(fig_wc, width="stretch")

                st.divider()
                st.link_button("📝 Share Feedback & Feature Request", FEEDBACK_URL)
                st.caption("Early version. Please use the feedback button above to report wrong results or suggest changes.")
            except Exception as e:
                st.error(f"Error running stock check: {e}. Check your column mappings in the expander above.")
