import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import norm
import io
import urllib.parse
import plotly.express as px

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="OpsBench Stock Check",
    layout="wide",
    page_icon="🏭",
    initial_sidebar_state="expanded",
)

# --- CONFIG / LINKS ---
FEEDBACK_URL = "https://docs.google.com/forms/d/e/1FAIpQLSee7lV13AZ4594w2ZmzvB4mfUOMCOLPBbhQss-I37ng_gkksA/viewform?usp=sf_link"
VALID_PRO_KEYS = {"OPSBENCH-PRO-2026", "UDUPI-FOUNDER", "MSME-PILOT"}
FREE_SKU_LIMIT = 25

# --- DESIGN TOKENS & CRISP LIGHT THEME ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap');
    :root {
        --bg: #F4F6F9;
        --surface: #FFFFFF;
        --surface-2: #EEF2F6;
        --border: #D9E2EC;
        --text: #102A43;
        --muted: #486581;
        --primary: #0B69A3;
        --primary-hover: #085485;
        --danger: #C81E1E;
        --danger-bg: #FDE8E8;
        --warn: #B45309;
        --warn-bg: #FEF3C7;
        --ok: #047857;
        --ok-bg: #D1FAE5;
        --r-sm: 6px;
        --r-md: 10px;
    }

    html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; color: var(--text); }
    .stApp { background-color: var(--bg); }
    #MainMenu, footer { visibility: hidden; }
    .block-container { max-width: 1220px; padding-top: 2.5rem; }

    section[data-testid="stSidebar"] {
        background-color: var(--surface) !important;
        border-right: 1px solid var(--border);
    }

    /* Hero */
    .hero {
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 5px solid var(--primary);
        border-radius: var(--r-md);
        padding: 24px 28px;
        margin-bottom: 16px;
        box-shadow: 0 1px 3px rgba(16,42,67,0.06);
    }
    .brand {
        font-family: 'IBM Plex Mono', monospace;
        font-weight: 600;
        font-size: 12px;
        letter-spacing: 0.14em;
        color: var(--primary);
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    .hero h1 {
        font-size: clamp(24px, 3.4vw, 36px);
        line-height: 1.18;
        font-weight: 700;
        margin: 0 0 8px;
        color: var(--text);
    }
    .hero p { font-size: 15.5px; color: var(--muted); margin: 0 0 14px; max-width: 720px; }
    .steps { display: flex; gap: 10px; flex-wrap: wrap; }
    .steps span {
        background: var(--surface-2);
        border: 1px solid var(--border);
        border-radius: var(--r-sm);
        padding: 5px 12px;
        font-size: 13px;
        font-weight: 500;
        color: var(--text);
    }
    .steps b { font-family: 'IBM Plex Mono', monospace; color: var(--primary); margin-right: 5px; }

    /* Trust & Sanity Strips */
    .trust-strip {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 12px;
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-radius: var(--r-md);
        padding: 12px 18px;
        margin-bottom: 16px;
    }
    .trust-item { font-size: 12.5px; color: #065F46; line-height: 1.4; }
    .trust-item strong { display: block; font-size: 13px; color: #064E3B; }

    .sanity-strip {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--r-sm);
        padding: 10px 16px;
        font-size: 13px;
        color: var(--muted);
        margin-bottom: 16px;
    }
    .sanity-strip b { color: var(--text); }

    /* KPI Cards */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 14px;
        margin-bottom: 18px;
    }
    .kpi-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-top: 4px solid var(--primary);
        border-radius: var(--r-md);
        padding: 18px 20px;
        box-shadow: 0 1px 2px rgba(16,42,67,0.05);
    }
    .kpi-card.red { border-top-color: var(--danger); }
    .kpi-card.amber { border-top-color: var(--warn); }
    .kpi-card.green { border-top-color: var(--ok); }
    .kpi-title {
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--muted);
        margin-bottom: 6px;
    }
    .kpi-value {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 28px;
        font-weight: 700;
        color: var(--text);
        line-height: 1.15;
    }
    .kpi-badge {
        display: inline-block;
        margin-top: 8px;
        font-size: 12px;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 16px;
    }
    .badge-red { background: var(--danger-bg); color: var(--danger); }
    .badge-amber { background: var(--warn-bg); color: var(--warn); }
    .badge-green { background: var(--ok-bg); color: var(--ok); }

    /* Promo / Referral Banner */
    .pro-banner {
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: var(--r-md);
        padding: 14px 18px;
        margin: 12px 0;
        font-size: 13.5px;
        color: #1E3A8A;
    }
    .pro-banner b { color: #1E40AF; }

    /* Buttons */
    div.stButton > button, div.stDownloadButton > button {
        background-color: var(--primary) !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: var(--r-sm) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: var(--primary-hover) !important;
    }
    [data-testid="stLinkButton"] a {
        background-color: var(--surface) !important;
        color: var(--primary) !important;
        border: 1px solid var(--primary) !important;
        font-weight: 600 !important;
        border-radius: var(--r-sm) !important;
        text-decoration: none !important;
    }
    [data-testid="stLinkButton"] a:hover {
        background-color: var(--primary) !important;
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)

# --- COLUMN SYNONYMS ---
SYNONYMS = {
    'Item_Code': ['item_code', 'item', 'item_no', 'item_number', 'sku', 'part_no', 'part_number', 'material', 'material_no', 'material_code', 'part_code'],
    'Description': ['description', 'desc', 'item_description', 'material_description', 'name', 'item_name', 'product_name', 'particulars'],
    'Category': ['category', 'cat', 'item_category', 'type', 'group', 'material_group', 'sub_category'],
    'Stores_Physical_Stock': ['stores_physical_stock', 'physical_stock', 'stock', 'current_stock', 'qty_on_hand', 'on_hand', 'inventory', 'balance_qty', 'closing_stock', 'closing_qty', 'closing_balance'],
    'Unit_Cost': ['unit_cost', 'cost', 'unit_price', 'price', 'rate', 'cost_per_unit', 'standard_cost', 'purchase_price', 'mrp'],
    'Supplier_Name': ['supplier', 'supplier_name', 'vendor', 'vendor_name', 'party_name'],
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
                mapping[expected] = c
                used.add(c)
                break
    for expected in expected_cols:
        if expected in mapping:
            continue
        syns = SYNONYMS.get(expected, [expected.lower()])
        for c in cols:
            if c not in used and any(len(syn) >= 4 and syn in _clean(c) for syn in syns):
                mapping[expected] = c
                used.add(c)
                break
    return mapping

def render_mapping(df, required_cols, optional_cols, label, key_prefix):
    cols = list(df.columns)
    all_expected = required_cols + optional_cols
    detected = auto_detect_mapping(df, all_expected)
    PLACEHOLDER = "-- not in file (use default) --"
    mapping = {}

    st.markdown(f"**{label}** *({len(df)} rows, {len(cols)} columns)*")
    c1, c2 = st.columns(2)
    for idx, expected in enumerate(all_expected):
        target_col = c1 if idx % 2 == 0 else c2
        options = [PLACEHOLDER] + cols
        default_idx = options.index(detected[expected]) if expected in detected else 0
        tag = " *(required)*" if expected in required_cols else " *(optional)*"
        choice = target_col.selectbox(
            f"{expected}{tag}", options, index=default_idx, key=f"{key_prefix}_{expected}"
        )
        if choice != PLACEHOLDER:
            mapping[expected] = choice

    missing_req = [c for c in required_cols if c not in mapping]
    if missing_req:
        st.error(f"Please map required field(s) in {label}: {', '.join(missing_req)}")
        return None
    if len(mapping.values()) != len(set(mapping.values())):
        st.error(f"One column in {label} is mapped to two fields. Please pick unique columns.")
        return None
    return df.rename(columns={v: k for k, v in mapping.items()})

def load_sample_datasets():
    m = pd.DataFrame([
        # 1. Urgent Stockout Risk (physical stock <= safety buffer, no open PO)
        {"Item_Code": "SMC-001", "Description": "Tinplate Sheet 0.22mm", "Category": "Raw Material", "Supplier_Name": "Coastal Metals Ltd", "Stores_Physical_Stock": 5, "Unit_Cost": 1200.5, "Supplier_MOQ": 50, "Pack_Size": 5, "Default_Lead_Days": 21},
        # 2. Order This Week (above safety buffer, but below Reorder Level)
        {"Item_Code": "SMC-002", "Description": "Food-Grade Lacquer Drum", "Category": "Raw Material", "Supplier_Name": "Apex Coatings", "Stores_Physical_Stock": 18, "Unit_Cost": 950.0, "Supplier_MOQ": 20, "Pack_Size": 5, "Default_Lead_Days": 14},
        # 3. Expedite Open PO (low stock, but 5,000 units already in transit)
        {"Item_Code": "FST-101", "Description": "Aluminium Rivet 4mm", "Category": "Fasteners", "Supplier_Name": "Coastal Metals Ltd", "Stores_Physical_Stock": 50, "Unit_Cost": 1.5, "Supplier_MOQ": 5000, "Pack_Size": 1000, "Default_Lead_Days": 12},
        # 4. Healthy (enough stock to cover lead time + buffer, not overstocked)
        {"Item_Code": "BRG-201", "Description": "Ball Bearing 6204-2RS", "Category": "Spares", "Supplier_Name": "Sri Ganesh Hardware", "Stores_Physical_Stock": 28, "Unit_Cost": 145.0, "Supplier_MOQ": 10, "Pack_Size": 5, "Default_Lead_Days": 7},
        # 5. Healthy (with open PO keeping supply smooth)
        {"Item_Code": "PKG-301", "Description": "Corrugated Box 40x40x40", "Category": "Packaging", "Supplier_Name": "Karavali Packaging", "Stores_Physical_Stock": 650, "Unit_Cost": 32.0, "Supplier_MOQ": 500, "Pack_Size": 100, "Default_Lead_Days": 5},
        # 6. Overstocked / Cash Stuck (way more stock than 30+ days cover)
        {"Item_Code": "FST-102", "Description": "SS Hex Bolt M8 (Overstocked)", "Category": "Fasteners", "Supplier_Name": "Sri Ganesh Hardware", "Stores_Physical_Stock": 15000, "Unit_Cost": 2.5, "Supplier_MOQ": 5000, "Pack_Size": 1000, "Default_Lead_Days": 10},
        # 7. Dead / Non-Moving (zero usage in the entire period)
        {"Item_Code": "OBS-901", "Description": "Legacy Printed Carton (Old)", "Category": "Packaging", "Supplier_Name": "Karavali Packaging", "Stores_Physical_Stock": 3200, "Unit_Cost": 45.0, "Supplier_MOQ": 500, "Pack_Size": 100, "Default_Lead_Days": 7},
        # 8. Edge Case: Missing Unit Cost (proves Data Sanity Strip catches 0/blank cost)
        {"Item_Code": "MSC-404", "Description": "Masking Tape 2-inch (No Cost)", "Category": "Consumables", "Supplier_Name": "Sri Ganesh Hardware", "Stores_Physical_Stock": 40, "Unit_Cost": 0.0, "Supplier_MOQ": 20, "Pack_Size": 10, "Default_Lead_Days": 5},
    ])
    i = pd.DataFrame([
        {"Item_Code": "SMC-001", "Date": "2026-10-01", "Qty_Issued": 12},
        {"Item_Code": "SMC-001", "Date": "2026-10-15", "Qty_Issued": 14},
        {"Item_Code": "SMC-001", "Date": "2026-10-28", "Qty_Issued": 10},
        {"Item_Code": "SMC-002", "Date": "2026-10-05", "Qty_Issued": 10},
        {"Item_Code": "SMC-002", "Date": "2026-10-16", "Qty_Issued": 8},
        {"Item_Code": "SMC-002", "Date": "2026-10-24", "Qty_Issued": 9},
        {"Item_Code": "FST-101", "Date": "2026-10-06", "Qty_Issued": 500},
        {"Item_Code": "FST-101", "Date": "2026-10-18", "Qty_Issued": 450},
        {"Item_Code": "BRG-201", "Date": "2026-10-02", "Qty_Issued": 12},
        {"Item_Code": "BRG-201", "Date": "2026-10-20", "Qty_Issued": 10},
        {"Item_Code": "PKG-301", "Date": "2026-10-03", "Qty_Issued": 350},
        {"Item_Code": "PKG-301", "Date": "2026-10-22", "Qty_Issued": 400},
        {"Item_Code": "FST-102", "Date": "2026-10-04", "Qty_Issued": 500},
        {"Item_Code": "MSC-404", "Date": "2026-10-10", "Qty_Issued": 15},
    ])
    p = pd.DataFrame([
        {"Item_Code": "SMC-001", "PO_Date": "2026-09-01", "GRN_Date": "2026-09-24", "Open_Pending_Qty": 0},
        {"Item_Code": "SMC-001", "PO_Date": "2026-10-01", "GRN_Date": "2026-10-19", "Open_Pending_Qty": 0},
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

def _parse_dates(series):
    s = series.astype(str).str.strip()
    iso = s.str.match(r'^\d{4}-\d{1,2}-\d{1,2}')
    out = pd.Series(pd.NaT, index=series.index, dtype='datetime64[ns]')
    out[iso] = pd.to_datetime(s[iso], format='ISO8601', errors='coerce')
    out[~iso] = pd.to_datetime(s[~iso], format='mixed', dayfirst=True, errors='coerce')
    return out

def _round_up_pack(qty, moq, pack):
    if qty <= 0:
        return 0
    base = max(qty, moq)
    return int(np.ceil(base / pack) * pack)

# --- FAST VECTORIZED ENGINE ---
def calculate_inventory_metrics(df_master, df_issues, df_po, csl_map, h_cost_pct, po_cost):
    m = df_master.copy()
    if 'Description' not in m.columns:
        m['Description'] = m['Item_Code']
    if 'Category' not in m.columns:
        m['Category'] = 'General'
    if 'Supplier_Name' not in m.columns:
        m['Supplier_Name'] = 'Unassigned Supplier'
    if 'Unit_Cost' not in m.columns:
        m['Unit_Cost'] = 0.0
    if 'Supplier_MOQ' not in m.columns:
        m['Supplier_MOQ'] = 1.0
    if 'Pack_Size' not in m.columns:
        m['Pack_Size'] = 1.0
    if 'Default_Lead_Days' not in m.columns:
        m['Default_Lead_Days'] = 7.0

    m['Item_Code'] = m['Item_Code'].astype(str).str.strip()
    m['Description'] = m['Description'].fillna(m['Item_Code']).astype(str)
    m['Category'] = m['Category'].fillna('General').astype(str)
    m['Supplier_Name'] = m['Supplier_Name'].fillna('Unassigned Supplier').astype(str)
    m['Stores_Physical_Stock'] = pd.to_numeric(m['Stores_Physical_Stock'], errors='coerce').fillna(0).clip(lower=0)
    m['Unit_Cost'] = pd.to_numeric(m['Unit_Cost'], errors='coerce').fillna(0).clip(lower=0)
    m['Supplier_MOQ'] = pd.to_numeric(m['Supplier_MOQ'], errors='coerce').fillna(1).clip(lower=1)
    m['Pack_Size'] = pd.to_numeric(m['Pack_Size'], errors='coerce').fillna(1).replace(0, 1).clip(lower=1)
    m['Default_Lead_Days'] = pd.to_numeric(m['Default_Lead_Days'], errors='coerce').fillna(7).clip(lower=1)

    iss = df_issues.copy()
    iss['Item_Code'] = iss['Item_Code'].astype(str).str.strip()
    iss['Date'] = _parse_dates(iss['Date'])
    iss['Qty_Issued'] = pd.to_numeric(iss['Qty_Issued'], errors='coerce').fillna(0).clip(lower=0)
    iss = iss.dropna(subset=['Date'])

    if iss.empty:
        return pd.DataFrame(), {"days": 0, "min_date": None, "max_date": None}

    min_date, max_date = iss['Date'].min(), iss['Date'].max()
    total_days = max(1, (max_date - min_date).days + 1)

    daily = iss.groupby(['Item_Code', 'Date'], as_index=False)['Qty_Issued'].sum()
    pivot = daily.pivot(index='Item_Code', columns='Date', values='Qty_Issued').fillna(0)
    all_dates = pd.date_range(min_date, max_date)
    pivot = pivot.reindex(columns=all_dates, fill_value=0)

    demand_stats = pd.DataFrame({
        'Item_Code': pivot.index,
        'Total_Issued': pivot.sum(axis=1).values,
        'mu_D': pivot.mean(axis=1).values,
        'sigma_D': pivot.std(axis=1, ddof=1).fillna(0).values if total_days > 1 else 0.0,
    })

    if df_po is not None and not df_po.empty:
        po = df_po.copy()
        po['Item_Code'] = po['Item_Code'].astype(str).str.strip()
        po['PO_Date'] = _parse_dates(po['PO_Date']) if 'PO_Date' in po.columns else pd.NaT
        po['GRN_Date'] = _parse_dates(po['GRN_Date']) if 'GRN_Date' in po.columns else pd.NaT
        po['Open_Pending_Qty'] = pd.to_numeric(po['Open_Pending_Qty'], errors='coerce').fillna(0) if 'Open_Pending_Qty' in po.columns else 0

        comp = po[po['PO_Date'].notna() & po['GRN_Date'].notna()].copy()
        comp['LT'] = (comp['GRN_Date'] - comp['PO_Date']).dt.days.clip(lower=0)
        lt_agg = comp.groupby('Item_Code')['LT'].agg(['mean', 'std', 'count']).reset_index()
        lt_agg.columns = ['Item_Code', 'hist_mu_L', 'hist_sigma_L', 'po_count']
        lt_agg['hist_sigma_L'] = lt_agg['hist_sigma_L'].fillna(0)

        open_po = po.groupby('Item_Code', as_index=False)['Open_Pending_Qty'].sum()
    else:
        lt_agg = pd.DataFrame(columns=['Item_Code', 'hist_mu_L', 'hist_sigma_L', 'po_count'])
        open_po = pd.DataFrame(columns=['Item_Code', 'Open_Pending_Qty'])

    df = m.merge(demand_stats, on='Item_Code', how='left')
    df = df.merge(lt_agg, on='Item_Code', how='left')
    df = df.merge(open_po, on='Item_Code', how='left')

    df[['Total_Issued', 'mu_D', 'sigma_D', 'Open_Pending_Qty']] = df[['Total_Issued', 'mu_D', 'sigma_D', 'Open_Pending_Qty']].fillna(0)
    df['mu_L'] = df['hist_mu_L'].fillna(df['Default_Lead_Days'])
    df['sigma_L'] = np.where(df['po_count'].fillna(0) > 1, df['hist_sigma_L'].fillna(0), df['mu_L'] * 0.15)

    df['Annual_Demand'] = df['mu_D'] * 365.0
    df['Annual_Spend'] = df['Annual_Demand'] * df['Unit_Cost']
    df = df.sort_values('Annual_Spend', ascending=False).reset_index(drop=True)
    tot_spend = df['Annual_Spend'].sum()
    df['Cum_Pct'] = (df['Annual_Spend'].cumsum() / tot_spend) if tot_spend > 0 else 1.0
    df['Priority_Class'] = np.where(df['Cum_Pct'] <= 0.70, 'A', np.where(df['Cum_Pct'] <= 0.90, 'B', 'C'))

    df['Target_CSL'] = df['Priority_Class'].map(csl_map).fillna(0.95)
    df['Z_Score'] = df['Target_CSL'].apply(lambda x: norm.ppf(min(max(x, 0.50), 0.999)))

    df['Safety_Buffer'] = np.ceil(
        df['Z_Score'] * np.sqrt(df['mu_L'] * (df['sigma_D'] ** 2) + (df['mu_D'] ** 2) * (df['sigma_L'] ** 2))
    ).fillna(0).astype(int)
    df['Reorder_Level'] = np.ceil(df['mu_D'] * df['mu_L'] + df['Safety_Buffer']).astype(int)

    holding_rs = h_cost_pct * df['Unit_Cost']
    df['Raw_EOQ'] = np.where(
        (holding_rs > 0) & (df['Annual_Demand'] > 0),
        np.sqrt((2.0 * po_cost * df['Annual_Demand']) / holding_rs),
        df['Supplier_MOQ']
    )

    df['Effective_Stock'] = df['Stores_Physical_Stock'] + df['Open_Pending_Qty']
    df['Days_Of_Stock'] = np.where(df['mu_D'] > 0, df['Stores_Physical_Stock'] / df['mu_D'], 999.0)
    df['Stock_Value'] = df['Stores_Physical_Stock'] * df['Unit_Cost']

    target_max = df['Reorder_Level'] + np.ceil(df['mu_D'] * 30.0)
    df['Excess_Qty'] = np.maximum(0, df['Stores_Physical_Stock'] - target_max).astype(int)
    df['Locked_Cash'] = np.where(df['mu_D'] == 0, df['Stock_Value'], df['Excess_Qty'] * df['Unit_Cost'])

    def _classify(r):
        if r['mu_D'] == 0 and r['Stores_Physical_Stock'] > 0:
            return "Dead / Non-Moving"
        if r['Stores_Physical_Stock'] <= r['Safety_Buffer'] and r['mu_D'] > 0:
            return "Urgent Stockout Risk" if r['Open_Pending_Qty'] == 0 else "Expedite Open PO"
        if r['Effective_Stock'] <= r['Reorder_Level'] and r['mu_D'] > 0:
            return "Order This Week"
        if r['Excess_Qty'] > 0:
            return "Overstocked (Cash Stuck)"
        return "Healthy"

    df['Action_Status'] = df.apply(_classify, axis=1)

    df['Recommended_Order_Qty'] = [
        _round_up_pack(max(r['Reorder_Level'] - r['Effective_Stock'], r['Raw_EOQ']), r['Supplier_MOQ'], r['Pack_Size'])
        if r['Action_Status'] in ("Urgent Stockout Risk", "Order This Week") else 0
        for _, r in df.iterrows()
    ]
    df['Order_Cost_Est'] = df['Recommended_Order_Qty'] * df['Unit_Cost']

    meta = {
        "days": total_days,
        "min_date": min_date.strftime("%d %b %Y"),
        "max_date": max_date.strftime("%d %b %Y"),
        "missing_cost": int((df['Unit_Cost'] == 0).sum()),
        "single_po_items": int((df['po_count'].fillna(0) <= 1).sum()),
    }
    return df, meta

def build_excel_report(df, is_pro):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='xlsxwriter') as writer:
        export_df = df if is_pro else df.head(FREE_SKU_LIMIT)
        export_df.to_excel(writer, sheet_name='Full_Action_Plan', index=False)
        reorders = export_df[export_df['Recommended_Order_Qty'] > 0]
        if not reorders.empty:
            reorders[['Item_Code', 'Description', 'Supplier_Name', 'Action_Status', 'Stores_Physical_Stock', 'Days_Of_Stock', 'Recommended_Order_Qty', 'Order_Cost_Est']].to_excel(
                writer, sheet_name='PO_To_Release', index=False
            )
        dead = export_df[export_df['Action_Status'].isin(['Dead / Non-Moving', 'Overstocked (Cash Stuck)'])].sort_values('Locked_Cash', ascending=False)
        if not dead.empty:
            dead[['Item_Code', 'Description', 'Category', 'Stores_Physical_Stock', 'Excess_Qty', 'Locked_Cash', 'Days_Of_Stock']].to_excel(
                writer, sheet_name='Cash_Recovery_DeadStock', index=False
            )
    return buf.getvalue()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### Plan & Access")
    license_key = st.text_input("Pro License Key (optional)", type="password", placeholder="e.g. OPSBENCH-PRO-2026")
    is_pro = license_key.strip().upper() in VALID_PRO_KEYS

    if is_pro:
        st.success("PRO ACTIVE — Unlimited SKUs & Exports Unlocked")
    else:
        st.info(f"FREE TIER — Showing Top {FREE_SKU_LIMIT} SKUs. Try key `OPSBENCH-PRO-2026` to preview Pro.")

    st.divider()
    st.markdown("### Planning Assumptions")
    csl_a = st.slider("Service Level — Class A (%)", 85, 99, 97) / 100.0
    csl_b = st.slider("Service Level — Class B (%)", 80, 99, 93) / 100.0
    csl_c = st.slider("Service Level — Class C (%)", 70, 95, 88) / 100.0
    h_cost_pct = st.number_input("Annual Holding Cost (%)", min_value=5, max_value=50, value=20) / 100.0
    po_cost = st.number_input("Cost per PO (₹)", min_value=50, max_value=5000, value=500, step=50)

    st.divider()
    st.markdown("### Referral Bonus")
    st.caption("Share OpsBench with another factory owner. When they join Pro, **you both get 2 months free.**")
    st.link_button("Claim Referral / Request Pro", FEEDBACK_URL, use_container_width=True)

# --- HERO SECTION ---
st.markdown("""
<div class="hero">
    <div class="brand">OpsBench Stock Check • Free Diagnostic</div>
    <h1>Stop Stockouts & Free Up Cash Stuck in Your Godown</h1>
    <p>Upload your Tally, Zoho, or Excel stock exports. In under 60 seconds, see what to order this week, which vendor POs to chase, and where your working capital is locked.</p>
    <div class="steps">
        <span><b>1</b> Upload Stock & Usage</span>
        <span><b>2</b> Check Stockout & Dead Stock</span>
        <span><b>3</b> Copy WhatsApp PO Drafts</span>
    </div>
</div>

<div class="trust-strip">
    <div class="trust-item"><strong>100% Private (In-Memory)</strong>Files are processed in RAM and wiped immediately when you close the tab.</div>
    <div class="trust-item"><strong>Zero ERP Migration</strong>Keep using TallyPrime, Busy, Zoho, or Excel as you do today.</div>
    <div class="trust-item"><strong>Works With Messy Columns</strong>Optional fields auto-default — no tedious template cleanup required.</div>
</div>
""", unsafe_allow_html=True)

# --- DATA SOURCE SELECTION ---
col_mode, col_tpl = st.columns([3, 1])
with col_mode:
    mode = st.radio(
        "Choose data source:",
        ["Try Instant Sample Factory Data", "Upload My Excel / CSV Files"],
        horizontal=True,
    )
with col_tpl:
    st.download_button(
        "Download Sample Excel",
        data=build_blank_template_bytes(),
        file_name="OpsBench_Template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

df_master = df_issues = df_po = None

def _read_file(f):
    return pd.read_csv(f) if f.name.lower().endswith(".csv") else pd.read_excel(f)

if mode == "Try Instant Sample Factory Data":
    df_master, df_issues, df_po = load_sample_datasets()
else:
    upload_style = st.radio(
        "How is your data organized?",
        ["Single Excel Workbook (1 file with multiple sheets)", "Separate Files (2–3 CSV / Excel exports)"],
        horizontal=True,
    )

    if upload_style.startswith("Single Excel"):
        wb = st.file_uploader("Upload 1 Excel Workbook (.xlsx / .xls)", type=["xlsx", "xls"])
        if wb:
            xl = pd.ExcelFile(wb)
            sheets = xl.sheet_names
            if len(sheets) < 2:
                st.error("Your workbook needs at least 2 sheets: one for Item Stock and one for Usage/Consumption.")
                st.stop()

            st.caption(f"Detected {len(sheets)} sheet(s): {', '.join(sheets)}")
            s1, s2, s3 = st.columns(3)
            sh_m = s1.selectbox("Item Stock Sheet", sheets, index=0)
            sh_i = s2.selectbox("Consumption / Usage Sheet", sheets, index=1 if len(sheets) > 1 else 0)
            po_opts = ["-- None / Skip --"] + sheets
            sh_p = s3.selectbox("PO / GRN Sheet (Optional)", po_opts, index=3 if len(sheets) > 2 else 0)

            raw_m = xl.parse(sh_m)
            raw_i = xl.parse(sh_i)
            raw_p = xl.parse(sh_p) if sh_p != "-- None / Skip --" else None

            with st.expander("Verify Auto-Detected Columns (Optional fields auto-default)", expanded=False):
                df_master = render_mapping(
                    raw_m,
                    required_cols=['Item_Code', 'Stores_Physical_Stock'],
                    optional_cols=['Description', 'Category', 'Supplier_Name', 'Unit_Cost', 'Supplier_MOQ', 'Pack_Size', 'Default_Lead_Days'],
                    label=f"Sheet: {sh_m}",
                    key_prefix="wb_m",
                )
                df_issues = render_mapping(
                    raw_i,
                    required_cols=['Item_Code', 'Date', 'Qty_Issued'],
                    optional_cols=[],
                    label=f"Sheet: {sh_i}",
                    key_prefix="wb_i",
                )
                if raw_p is not None:
                    df_po = render_mapping(
                        raw_p,
                        required_cols=['Item_Code'],
                        optional_cols=['PO_Date', 'GRN_Date', 'Open_Pending_Qty'],
                        label=f"Sheet: {sh_p}",
                        key_prefix="wb_p",
                    )
        else:
            st.info("Upload your single multi-sheet Excel file (or use the **Download Sample Excel** button above as a starting point).")
            st.stop()
    else:
        u1, u2, u3 = st.columns(3)
        f_master = u1.file_uploader("1. Item Stock Sheet (Required)", type=["csv", "xlsx"])
        f_issues = u2.file_uploader("2. Consumption / Issue Sheet (Required)", type=["csv", "xlsx"])
        f_po = u3.file_uploader("3. PO / GRN Register (Optional)", type=["csv", "xlsx"])

        if f_master and f_issues:
            raw_m = _read_file(f_master)
            raw_i = _read_file(f_issues)
            raw_p = _read_file(f_po) if f_po else None

            with st.expander("Verify Auto-Detected Columns (Optional fields auto-default)", expanded=False):
                df_master = render_mapping(
                    raw_m,
                    required_cols=['Item_Code', 'Stores_Physical_Stock'],
                    optional_cols=['Description', 'Category', 'Supplier_Name', 'Unit_Cost', 'Supplier_MOQ', 'Pack_Size', 'Default_Lead_Days'],
                    label="Item Stock Sheet",
                    key_prefix="m",
                )
                df_issues = render_mapping(
                    raw_i,
                    required_cols=['Item_Code', 'Date', 'Qty_Issued'],
                    optional_cols=[],
                    label="Consumption / Issue Sheet",
                    key_prefix="i",
                )
                if raw_p is not None:
                    df_po = render_mapping(
                        raw_p,
                        required_cols=['Item_Code'],
                        optional_cols=['PO_Date', 'GRN_Date', 'Open_Pending_Qty'],
                        label="PO / GRN Register",
                        key_prefix="p",
                    )
        else:
            st.info("Upload **Item Stock** and **Consumption/Issue** sheets above—or switch to **Sample Factory Data** to explore right away.")
            st.stop()

if df_master is None or df_issues is None:
    st.stop()

# --- RUN CALCULATION ---
csl_map = {'A': csl_a, 'B': csl_b, 'C': csl_c}
res, meta = calculate_inventory_metrics(df_master, df_issues, df_po, csl_map, h_cost_pct, po_cost)

if res.empty:
    st.warning("No valid consumption dates found. Please check the Date column in your Usage file.")
    st.stop()

# --- DATA SANITY STRIP ---
st.markdown(f"""
<div class="sanity-strip">
    <b>Data Check:</b> Analyzed <b>{len(res):,} SKUs</b> across <b>{meta['days']} days</b> ({meta['min_date']} – {meta['max_date']})
    &nbsp;|&nbsp; Missing Unit Cost: <b>{meta['missing_cost']} items</b>
    &nbsp;|&nbsp; Items with ≤1 historical PO (using 15% buffer): <b>{meta['single_po_items']}</b>
</div>
""", unsafe_allow_html=True)

# --- KPI CARDS ---
urgent_cnt = int((res['Action_Status'] == 'Urgent Stockout Risk').sum())
order_cnt = int((res['Action_Status'] == 'Order This Week').sum())
expedite_cnt = int((res['Action_Status'] == 'Expedite Open PO').sum())
po_value_total = float(res['Order_Cost_Est'].sum())
locked_cash_total = float(res['Locked_Cash'].sum())
healthy_cnt = int((res['Action_Status'] == 'Healthy').sum())

action_total = urgent_cnt + order_cnt
action_label = "SKU" if action_total == 1 else "SKUs"
healthy_label = "SKU" if healthy_cnt == 1 else "SKUs"

st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-card red">
        <div class="kpi-title">Urgent / Action Needed</div>
        <div class="kpi-value">{action_total} {action_label}</div>
        <span class="kpi-badge badge-red">{urgent_cnt} stockout risk • {expedite_cnt} chase PO</span>
    </div>
    <div class="kpi-card amber">
        <div class="kpi-title">Cash Stuck in Godown</div>
        <div class="kpi-value">₹{locked_cash_total:,.0f}</div>
        <span class="kpi-badge badge-amber">Dead & overstocked items</span>
    </div>
    <div class="kpi-card green">
        <div class="kpi-title">Weekly PO Spend Needed</div>
        <div class="kpi-value">₹{po_value_total:,.0f}</div>
        <span class="kpi-badge badge-green">{healthy_cnt} {healthy_label} healthy</span>
    </div>
</div>
""", unsafe_allow_html=True)

hidden_skus = max(0, len(res) - FREE_SKU_LIMIT) if not is_pro else 0
display_df = res if is_pro else res.head(FREE_SKU_LIMIT)

if hidden_skus > 0:
    st.markdown(f"""
    <div class="pro-banner">
        <b>Free Tier Preview:</b> Showing top <b>{FREE_SKU_LIMIT} of {len(res)} SKUs</b> by annual spend.
        Enter license key <b>OPSBENCH-PRO-2026</b> in the sidebar to preview all Pro features (Unlimited SKUs, WhatsApp Vendor PO drafts, Dead-Stock Recovery & Full Excel export).
    </div>
    """, unsafe_allow_html=True)

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs([
    "1. Action Plan (Order Today)",
    "2. Cash Recovery (Dead Stock)",
    "3. WhatsApp Vendor Orders",
    "4. Visual Charts & Budget Cap",
])

with tab1:
    st.subheader("What to Order or Expedite")
    status_filter = st.multiselect(
        "Filter by status:",
        ["Urgent Stockout Risk", "Order This Week", "Expedite Open PO", "Dead / Non-Moving", "Overstocked (Cash Stuck)", "Healthy"],
        default=["Urgent Stockout Risk", "Order This Week", "Expedite Open PO"],
    )
    filtered = display_df[display_df['Action_Status'].isin(status_filter)] if status_filter else display_df
    cols_show = ['Item_Code', 'Description', 'Supplier_Name', 'Priority_Class', 'Action_Status', 'Stores_Physical_Stock', 'Open_Pending_Qty', 'Days_Of_Stock', 'Reorder_Level', 'Recommended_Order_Qty', 'Order_Cost_Est']
    st.dataframe(
        filtered[cols_show].style.format({
            'Days_Of_Stock': '{:.1f}',
            'Order_Cost_Est': '₹{:,.0f}',
            'Stores_Physical_Stock': '{:,.0f}',
            'Open_Pending_Qty': '{:,.0f}',
            'Recommended_Order_Qty': '{:,.0f}',
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download Action Plan (Excel)" if is_pro else f"Download Top {FREE_SKU_LIMIT} Preview (Excel)",
        data=build_excel_report(res, is_pro),
        file_name="OpsBench_Stock_Action_Plan.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

with tab2:
    st.subheader("Slow-Moving & Non-Moving (Locked Cash)")
    if not is_pro:
        st.warning("PRO feature: Enter `OPSBENCH-PRO-2026` in the sidebar to unlock the full Dead-Stock Cash Recovery report.")
    dead_df = display_df[display_df['Locked_Cash'] > 0].sort_values('Locked_Cash', ascending=False)
    if dead_df.empty:
        st.success("No major dead or overstocked items found in the current view.")
    else:
        st.dataframe(
            dead_df[['Item_Code', 'Description', 'Category', 'Action_Status', 'Stores_Physical_Stock', 'Excess_Qty', 'Days_Of_Stock', 'Locked_Cash']].style.format({
                'Days_Of_Stock': '{:.0f}',
                'Locked_Cash': '₹{:,.0f}',
            }),
            use_container_width=True,
            hide_index=True,
        )

with tab3:
    st.subheader("Ready-to-Send Vendor WhatsApp Drafts")
    if not is_pro:
        st.warning("PRO feature: Enter `OPSBENCH-PRO-2026` in the sidebar to copy vendor-wise WhatsApp reorder messages.")
    else:
        po_df = res[res['Recommended_Order_Qty'] > 0]
        if po_df.empty:
            st.success("No new POs needed this week.")
        else:
            for supplier, grp in po_df.groupby('Supplier_Name'):
                lines = [f"Hello {supplier}, please confirm price & earliest delivery for:"]
                for _, r in grp.iterrows():
                    lines.append(f"- {r['Item_Code']} ({r['Description']}): {int(r['Recommended_Order_Qty'])} units")
                lines.append("Thank you.")
                msg = "\n".join(lines)
                wa_url = f"https://wa.me/?text={urllib.parse.quote(msg)}"
                with st.expander(f"{supplier} — {len(grp)} item(s) | Est. ₹{grp['Order_Cost_Est'].sum():,.0f}"):
                    st.code(msg, language="text")
                    st.link_button(f"Open in WhatsApp ({supplier})", wa_url)

with tab4:
    st.subheader("Stock Health & Weekly Budget Cap Simulator")
    c_left, c_right = st.columns(2)

    with c_left:
        status_counts = res['Action_Status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'SKUs']
        fig_bar = px.bar(
            status_counts, x='SKUs', y='Status', orientation='h',
            color='Status',
            color_discrete_map={
                'Urgent Stockout Risk': '#C81E1E',
                'Expedite Open PO': '#DC2626',
                'Order This Week': '#0B69A3',
                'Overstocked (Cash Stuck)': '#B45309',
                'Dead / Non-Moving': '#92400E',
                'Healthy': '#047857',
            },
            title="SKU Health Breakdown",
        )
        fig_bar.update_layout(showlegend=False, plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF', height=340, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_bar, use_container_width=True)

    with c_right:
        top_cash = res[res['Locked_Cash'] > 0].sort_values('Locked_Cash', ascending=False).head(8)
        if not top_cash.empty:
            fig_cash = px.bar(
                top_cash, x='Locked_Cash', y='Item_Code', orientation='h',
                title="Top Items Locking Up Cash (₹)",
                color_discrete_sequence=['#B45309'],
            )
            fig_cash.update_layout(plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF', height=340, margin=dict(l=10, r=10, t=40, b=10), yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_cash, use_container_width=True)

    st.divider()
    st.markdown("#### Weekly Budget Cap Simulator")
    st.caption("Tight on cash this week? Enter your available purchase budget to see which urgent SKUs to order first.")
    po_candidates = res[res['Recommended_Order_Qty'] > 0].sort_values(['Priority_Class', 'Days_Of_Stock']).copy()
    if not po_candidates.empty:
        max_b = max(10000, int(po_candidates['Order_Cost_Est'].sum()))
        budget = st.slider("Available Weekly PO Budget (₹)", min_value=0, max_value=max_b, value=min(max_b, max_b // 2), step=5000)
        po_candidates['Cum_Spend'] = po_candidates['Order_Cost_Est'].cumsum()
        po_candidates['Fits_Budget'] = np.where(po_candidates['Cum_Spend'] <= budget, 'Order Now', 'Defer to Next Week')
        st.dataframe(
            po_candidates[['Fits_Budget', 'Priority_Class', 'Item_Code', 'Description', 'Days_Of_Stock', 'Recommended_Order_Qty', 'Order_Cost_Est', 'Cum_Spend']].style.format({
                'Days_Of_Stock': '{:.1f}',
                'Order_Cost_Est': '₹{:,.0f}',
                'Cum_Spend': '₹{:,.0f}',
            }),
            use_container_width=True,
            hide_index=True,
        )
