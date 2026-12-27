import io, re
import numpy as np, pandas as pd, plotly.express as px, streamlit as st
from scipy.stats import norm

st.set_page_config(page_title="OpsBench Stock Check", layout="wide", page_icon="🏭")
FEEDBACK_URL = "https://docs.google.com/forms/d/e/1FAIpQLSee7lV13AZ4594w2ZmzvB4mfUOMCOLPBbhQss-I37ng_gkksA/viewform?usp=sf_link"  # replace with your NEW form

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?faimport io, re
import numpy as np, pandas as pd, plotly.express as px, streamlit as st
from scipy.stats import norm

st.set_page_config(page_title="OpsBench Stock Check", layout="wide", page_icon="🏭")
FEEDBACK_URL = "https://docs.google.com/forms/d/e/1FAIpQLSee7lV13AZ4594w2ZmzvB4mfUOMCOLPBbhQss-I37ng_gkksA/viewform?usp=sf_link"  # replace with your NEW form

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap');
:root{--bg:#F4F6F9;--sf:#fff;--bd:#D9E2EC;--tx:#102A43;--mu:#486581;--pr:#0B69A3;--ph:#085485;--rd:#C81E1E;--am:#B45309;--gn:#047857}
html,body,[class*="css"]{font-family:'IBM Plex Sans',sans-serif;color:var(--tx)}
.stApp{background:var(--bg)} #MainMenu,footer{visibility:hidden} .block-container{max-width:1220px;padding-top:2rem}
.hero{background:var(--sf);border:1px solid var(--bd);border-left:5px solid var(--pr);border-radius:10px;padding:22px 26px;margin-bottom:14px}
.brand{font-family:'IBM Plex Mono',monospace;font-weight:600;font-size:12px;letter-spacing:.14em;color:var(--pr);text-transform:uppercase;margin-bottom:6px}
.hero h1{font-size:clamp(24px,3.4vw,36px);line-height:1.18;font-weight:700;margin:0 0 8px;padding:0}
.hero p{font-size:15.5px;color:var(--mu);margin:0 0 12px;max-width:720px}
.steps span{display:inline-block;background:#EEF2F6;border:1px solid var(--bd);border-radius:6px;padding:5px 12px;margin:0 8px 6px 0;font-size:13px;font-weight:500}
.steps b{font-family:'IBM Plex Mono',monospace;color:var(--pr);margin-right:5px}
.strip{background:var(--sf);border:1px solid var(--bd);border-radius:6px;padding:10px 16px;font-size:13px;color:var(--mu);margin:8px 0 14px}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-bottom:16px}
.kpi{background:var(--sf);border:1px solid var(--bd);border-top:4px solid var(--pr);border-radius:10px;padding:16px 20px}
.kpi.red{border-top-color:var(--rd)}.kpi.amber{border-top-color:var(--am)}.kpi.green{border-top-color:var(--gn)}
.kt{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--mu);margin-bottom:6px}
.kv{font-family:'IBM Plex Mono',monospace;font-size:28px;font-weight:700;line-height:1.15}
.kb{font-size:12px;color:var(--mu);margin-top:6px}
div.stButton>button,div.stDownloadButton>button{background:var(--pr)!important;color:#fff!important;border:none!important;font-weight:600!important;border-radius:6px!important}
div.stButton>button:hover,div.stDownloadButton>button:hover{background:var(--ph)!important}
</style>""", unsafe_allow_html=True)

SYN = {
 'Item_Code': ['item_code','item','item_no','item_number','sku','lineitem_sku','part_no','part_number','material','material_no','material_code','part_code','product_code'],
 'Description': ['description','desc','item_description','material_description','name','item_name','product_name','particulars','title'],
 'Category': ['category','cat','item_category','type','group','material_group','sub_category'],
 'Stores_Physical_Stock': ['stores_physical_stock','physical_stock','stock','current_stock','qty_on_hand','on_hand','inventory','balance_qty','closing_stock','closing_qty','closing_balance','available','quantity_on_hand'],
 'Unit_Cost': ['unit_cost','cost','unit_price','price','rate','cost_per_unit','standard_cost','purchase_price','cost_price'],
 'Supplier_Name': ['supplier','supplier_name','vendor','vendor_name','party_name'],
 'Supplier_MOQ': ['supplier_moq','moq','min_order_qty','minimum_order_qty'],
 'Pack_Size': ['pack_size','pack','lot_size','order_multiple','batch_size','packing_qty'],
 'Default_Lead_Days': ['default_lead_days','lead_days','lead_time','default_lead_time','lt_days','delivery_lead_time'],
 'Date': ['date','issue_date','transaction_date','txn_date','posted_date','doc_date','voucher_date','order_date','created_at','purchase_date'],
 'Qty_Issued': ['qty_issued','issued_qty','quantity','qty','consumption','usage','issued_quantity','lineitem_quantity','quantity_purchased','units_sold'],
 'PO_Date': ['po_date','order_date','purchasing_date','creation_date','po_creation_date'],
 'GRN_Date': ['grn_date','receipt_date','received_date','received_on','received','receipt','delivered_on','delivery_date','gr_date','gate_entry_date'],
 'Qty_In': ['qty_in','in_qty','inward','inward_qty','received','receipts','purchase_qty','purchased','stock_in','in','purchase'],
 'Qty_Out': ['qty_out','out_qty','outward','outward_qty','issued','sales','sale_qty','sold','stock_out','out','dispatch','sale'],
 'Qty': ['qty','quantity','units'],
 'Type': ['type','voucher','txn_type','transaction_type','voucher_type','particulars','narration','entry_type','in_out','remarks'],
 'Balance': ['balance','closing','closing_balance','closing_qty','balance_qty','running_balance','stock'],
 'Open_Pending_Qty': ['open_pending_qty','pending','balance_qty_po','pending_qty','open_qty','qty_on_order','in_transit_qty','open_po_qty','balance_po_qty'],
}
TAX = ('gst','cgst','sgst','igst','tax','vat','hsn')
def _c(x): return re.sub(r"[\s\-]+", "_", str(x).strip().lower())

def auto_detect(df, expected, ex=None):
    cols = [c for c in df.columns if not any(w in _c(c) for w in TAX)]
    out, used = {}, set()
    for exact in (True, False):
        for e in expected:
            if e in out: continue
            for c in cols:
                if c in used: continue
                k = _c(c); sy = (ex or {}).get(e, SYN[e])
                if (exact and k in sy) or (not exact and any(len(s) >= 4 and s in k for s in sy)):
                    out[e] = c; used.add(c); break
    return out

def map_columns(df, req, opt, label, key, ex=None):
    det = auto_detect(df, req + opt, ex); PH = "-- not in file --"; chosen = {}
    st.markdown(f"**{label}** ({len(df):,} rows)")
    c1, c2 = st.columns(2)
    for i, e in enumerate(req + opt):
        opts = [PH] + list(df.columns)
        ch = (c1 if i % 2 == 0 else c2).selectbox(f"{e} ({'required' if e in req else 'optional'})", opts,
                index=opts.index(det[e]) if e in det else 0, key=f"{key}_{e}")
        if ch != PH: chosen[e] = ch
    miss = [r for r in req if r not in chosen]
    if miss: return None, f"{label}: please choose a column for {', '.join(miss)}."
    if len(set(chosen.values())) != len(chosen): return None, f"{label}: one column is used for two fields."
    return df.rename(columns={v: k for k, v in chosen.items()})[list(chosen)], None

def to_num(s, name, notes):
    t = s.astype(str).str.replace(",", "", regex=False)
    v = pd.to_numeric(t.str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")
    bad = int((v.isna() & s.notna() & (t.str.strip() != "")).sum())
    if bad: notes.append(f"{bad} unreadable value(s) in {name} were treated as 0.")
    return v

def fix_header(df):
    if sum(str(c).startswith("Unnamed") for c in df.columns) < max(1, len(df.columns) // 2): return df
    for i in range(min(15, len(df))):
        row = df.iloc[i]
        if row.notna().sum() >= max(2, len(df.columns) // 2):
            out = df.iloc[i + 1:].copy(); out.columns = [str(x).strip() for x in row]; return out.dropna(how="all").reset_index(drop=True)
    return df

def code(s): return s.astype(str).str.strip().str.upper().str.replace(r"\.0$", "", regex=True)

def parse_dates(s, fmt, notes, name):
    s = s.astype(str).str.strip()
    s = s.mask(s.str.contains(":"), s.str.replace(r"\s?(Z|[+-]\d{2}:?\d{2})$", "", regex=True))
    iso = s.str.match(r"^\d{4}-\d{1,2}-\d{1,2}")
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    if iso.any(): out[iso] = pd.to_datetime(s[iso], format="ISO8601", errors="coerce")
    r = s[~iso]
    if len(r):
        dayfirst = fmt != "Month first (12/31/2026)"
        if fmt == "Auto":
            p = r.str.extract(r"^(\d{1,2})[/\-.](\d{1,2})[/\-.]\d{2,4}")
            a, b = pd.to_numeric(p[0], errors="coerce"), pd.to_numeric(p[1], errors="coerce")
            dayfirst = not ((b > 12).any() and not (a > 12).any())
            if not ((a > 12).any() or (b > 12).any()) and a.notna().any():
                notes.append(f"{name}: dates like 03/04/2026 are ambiguous. Assumed day first. Change it in the sidebar if wrong.")
        out[~iso] = pd.to_datetime(r, format="mixed", dayfirst=dayfirst, errors="coerce")
    return out.dt.normalize()

@st.cache_data(show_spinner=False)
def run_engine(m, iss, po, csl, h_pct, po_cost, lt_var, fmt, dl=14):
    notes = []
    m = m.copy(); m["Item_Code"] = code(m["Item_Code"]); m = m[~m["Item_Code"].isin(["", "NAN"])]
    tot = m["Item_Code"].str.contains("TOTAL"); 
    if tot.any(): notes.append(f"{int(tot.sum())} 'Total' row(s) in the stock list were ignored."); m = m[~tot]
    for c, d in [("Description", None), ("Category", "General"), ("Supplier_Name", "Unassigned"), ("Unit_Cost", 0), ("Supplier_MOQ", 1), ("Pack_Size", 1), ("Default_Lead_Days", dl)]:
        if c not in m: m[c] = m["Item_Code"] if d is None else d
    for c in ["Stores_Physical_Stock", "Unit_Cost", "Supplier_MOQ", "Pack_Size", "Default_Lead_Days"]: m[c] = to_num(m[c], c, notes)
    neg = int((m["Stores_Physical_Stock"] < 0).sum())
    if neg: notes.append(f"{neg} item(s) have negative stock. Treated as 0. Fix these in your books.")
    m["Stores_Physical_Stock"] = m["Stores_Physical_Stock"].fillna(0).clip(lower=0)
    m["Unit_Cost"] = m["Unit_Cost"].fillna(0).clip(lower=0)
    m["Supplier_MOQ"] = m["Supplier_MOQ"].fillna(1).clip(lower=1)
    m["Pack_Size"] = m["Pack_Size"].fillna(1).clip(lower=1)
    m["Default_Lead_Days"] = m["Default_Lead_Days"].fillna(dl).clip(lower=1)
    dup = int(m.duplicated("Item_Code").sum())
    if dup:
        notes.append(f"{dup} duplicate item code row(s) were combined (stock added up).")
        m = m.groupby("Item_Code", as_index=False).agg(Description=("Description", "first"), Category=("Category", "first"), Supplier_Name=("Supplier_Name", "first"),
            Stores_Physical_Stock=("Stores_Physical_Stock", "sum"), Unit_Cost=("Unit_Cost", "mean"), Supplier_MOQ=("Supplier_MOQ", "max"),
            Pack_Size=("Pack_Size", "max"), Default_Lead_Days=("Default_Lead_Days", "max"))
    i = iss.copy(); i["Item_Code"] = code(i["Item_Code"]); i = i[~i["Item_Code"].isin(["", "NAN"]) & ~i["Item_Code"].str.contains("TOTAL")]; i["Date"] = parse_dates(i["Date"], fmt, notes, "Usage file")
    i["Qty"] = to_num(i["Qty_Issued"], "Qty_Issued", notes).fillna(0).clip(lower=0)
    nb = int(i["Date"].isna().sum())
    if nb: notes.append(f"{nb} usage row(s) had unreadable dates and were skipped.")
    i = i.dropna(subset=["Date"])
    if i.empty: return None, {"notes": notes}
    gmin, gmax = i["Date"].min(), i["Date"].max(); gdays = (gmax - gmin).days + 1
    dly = i.groupby(["Item_Code", "Date"], as_index=False)["Qty"].sum(); dly["sq"] = dly["Qty"] ** 2
    g = dly.groupby("Item_Code").agg(S1=("Qty", "sum"), S2=("sq", "sum"), first=("Date", "min"), nd=("Date", "nunique")).reset_index()
    g["n"] = np.where(g["nd"] >= 3, (gmax - g["first"]).dt.days + 1, gdays)
    g["mu_D"] = g["S1"] / g["n"]; g["sigma_D"] = np.sqrt(np.maximum(0, (g["S2"] - g["n"] * g["mu_D"] ** 2) / np.maximum(g["n"] - 1, 1)))
    lt = pd.DataFrame({"Item_Code": pd.Series(dtype=str), "hm": pd.Series(dtype=float), "hs": pd.Series(dtype=float), "cnt": pd.Series(dtype=float)}); oq = pd.DataFrame({"Item_Code": pd.Series(dtype=str), "Open_Pending_Qty": pd.Series(dtype=float)})
    if po is not None and len(po):
        p = po.copy(); p["Item_Code"] = code(p["Item_Code"])
        p["PO_Date"] = parse_dates(p["PO_Date"], fmt, notes, "PO file") if "PO_Date" in p else pd.NaT
        p["GRN_Date"] = parse_dates(p["GRN_Date"], fmt, notes, "PO file") if "GRN_Date" in p else pd.NaT
        p["Open"] = to_num(p["Open_Pending_Qty"], "Open_Pending_Qty", notes).fillna(0).clip(lower=0) if "Open_Pending_Qty" in p else 0
        if p["GRN_Date"].notna().sum() == 0 or p["PO_Date"].notna().sum() == 0: notes.append("The purchase order file has no usable order and delivery dates, so default lead days were used.")
        old = (p["Open"] > 0) & ((gmax - p["PO_Date"]).dt.days > 90)
        if old.sum(): notes.append(f"{int(old.sum())} open PO line(s) older than 90 days were ignored as probably never closed.")
        p.loc[old, "Open"] = 0
        c = p[p["PO_Date"].notna() & p["GRN_Date"].notna()].copy(); c["LT"] = (c["GRN_Date"] - c["PO_Date"]).dt.days
        badlt = int((c["LT"] < 0).sum())
        if badlt: notes.append(f"{badlt} PO line(s) had delivery before order date and were ignored.")
        lt = c[c["LT"] >= 0].groupby("Item_Code")["LT"].agg(hm="mean", hs="std", cnt="count").reset_index()
        oq = p.groupby("Item_Code", as_index=False)["Open"].sum().rename(columns={"Open": "Open_Pending_Qty"})
    extra = sorted(set(g["Item_Code"]) - set(m["Item_Code"]))
    if extra: notes.append(f"{len(extra)} item code(s) in the usage file are not in your stock list and were left out (e.g. {', '.join(extra[:3])}).")
    df = m.merge(g[["Item_Code", "mu_D", "sigma_D"]], on="Item_Code", how="left").merge(lt, on="Item_Code", how="left").merge(oq, on="Item_Code", how="left")
    df["In_Usage"] = df["mu_D"].notna(); df[["mu_D", "sigma_D", "Open_Pending_Qty"]] = df[["mu_D", "sigma_D", "Open_Pending_Qty"]].fillna(0)
    df["mu_L"] = df["hm"].fillna(df["Default_Lead_Days"]); df["sigma_L"] = np.where(df["cnt"].fillna(0) > 1, df["hs"].fillna(0), df["mu_L"] * lt_var)
    df["Annual_Spend"] = df["mu_D"] * 365 * df["Unit_Cost"]
    basis = df["Annual_Spend"] if df["Annual_Spend"].sum() > 0 else df["mu_D"]
    df = df.assign(_b=basis).sort_values("_b", ascending=False); tot = df["_b"].sum()
    before = (df["_b"].cumsum() - df["_b"]) / tot if tot > 0 else pd.Series(1.0, index=df.index)
    df["Priority_Class"] = np.where(before < 0.7, "A", np.where(before < 0.9, "B", "C"))
    df["Z"] = df["Priority_Class"].map(csl).apply(lambda x: norm.ppf(min(max(x, .5), .999)))
    df["Safety_Buffer"] = np.ceil(df["Z"] * np.sqrt(df["mu_L"] * df["sigma_D"] ** 2 + df["mu_D"] ** 2 * df["sigma_L"] ** 2)).fillna(0).astype(int)
    df["Reorder_Level"] = np.ceil(df["mu_D"] * df["mu_L"] + df["Safety_Buffer"]).astype(int)
    hold = h_pct * df["Unit_Cost"]
    df["Raw_EOQ"] = np.where((hold > 0) & (df["mu_D"] > 0), np.sqrt(2 * po_cost * df["mu_D"] * 365 / hold.replace(0, np.nan)), df["Supplier_MOQ"])
    df["Raw_EOQ"] = df["Raw_EOQ"].fillna(df["Supplier_MOQ"])
    df["Effective_Stock"] = df["Stores_Physical_Stock"] + df["Open_Pending_Qty"]
    df["Days_Of_Stock"] = np.where(df["mu_D"] > 0, df["Stores_Physical_Stock"] / df["mu_D"].replace(0, np.nan), 999.0)
    df["Stock_Value"] = df["Stores_Physical_Stock"] * df["Unit_Cost"]
    df["Excess_Qty"] = np.maximum(0, df["Stores_Physical_Stock"] - (df["Reorder_Level"] + np.ceil(df["mu_D"] * 30))).astype(int)

    def status(r):
        if r.mu_D == 0:
            if r.Stores_Physical_Stock <= 0: return "Healthy"
            return "Dead / Non-Moving" if gdays >= 90 else "No usage found (check file)"
        if r.Stores_Physical_Stock <= r.Safety_Buffer or r.Days_Of_Stock < r.mu_L:
            return "Urgent Stockout Risk" if r.Open_Pending_Qty == 0 else "Expedite Open PO"
        if r.Effective_Stock <= r.Reorder_Level: return "Order This Week"
        return "Overstocked (Cash Stuck)" if r.Excess_Qty > 0 else "Healthy"
    df["Action_Status"] = df.apply(status, axis=1)
    df["Locked_Cash"] = np.where(df["Action_Status"] == "Dead / Non-Moving", df["Stock_Value"],
                        np.where(df["Action_Status"] == "Overstocked (Cash Stuck)", df["Excess_Qty"] * df["Unit_Cost"], 0.0))
    need = df["Action_Status"].isin(["Urgent Stockout Risk", "Order This Week"])
    q = np.maximum(df["Reorder_Level"] - df["Effective_Stock"], df["Raw_EOQ"])
    q = np.maximum(q, df["Supplier_MOQ"])
    df["Recommended_Order_Qty"] = np.where(need, (np.ceil(q / df["Pack_Size"]) * df["Pack_Size"]), 0).astype(int)
    df["Order_Cost_Est"] = df["Recommended_Order_Qty"] * df["Unit_Cost"]
    if gdays < 60: notes.insert(0, f"Only {gdays} days of usage history. Treat the numbers as rough. 3+ months works much better.")
    ni = int((~df["In_Usage"]).sum())
    if ni: notes.append(f"{ni} item(s) in your stock list have no rows in the usage file. Check the item codes match.")
    mc = int((df["Unit_Cost"] == 0).sum())
    if mc: notes.append(f"{mc} item(s) have no unit cost, so money figures exclude them.")
    return df.drop(columns=["_b", "Z"]), {"days": gdays, "a": gmin.strftime("%d %b %Y"), "b": gmax.strftime("%d %b %Y"), "notes": notes}

IN_RE = r"inward|purchase|receiv|receipt|opening|grn|\bbuy|bought|added|^in$|^i$|credit"
OUT_RE = r"outward|sale|sold|issue|dispatch|consum|used|selling|^out$|^o$|debit"
REG_EX = {"Item_Code": SYN["Item_Code"] + ["item_name", "product", "product_name", "particulars", "name", "goods", "item_description"]}
L1, L2, L3 = "Separate In and Out columns", "One quantity column plus a type column (In/Out, Sale/Purchase)", "One quantity column (minus means out)"

def build_from_register(r, layout, fmt, stock_mode, notes):
    r = r.copy(); r["Item_Code"] = code(r["Item_Code"])
    r = r[~r["Item_Code"].isin(["", "NAN"]) & ~r["Item_Code"].str.contains("TOTAL")]
    z = pd.Series(0.0, index=r.index)
    if layout == L1:
        qi = to_num(r["Qty_In"], "Qty In", notes).fillna(0).clip(lower=0) if "Qty_In" in r else z
        qo = to_num(r["Qty_Out"], "Qty Out", notes).fillna(0).clip(lower=0)
    elif layout == L2:
        q = to_num(r["Qty"], "Quantity", notes).fillna(0).abs(); t = r["Type"].astype(str).str.lower().str.strip()
        ii, oo = t.str.contains(IN_RE, regex=True), t.str.contains(OUT_RE, regex=True)
        unk = int((~ii & ~oo & (q > 0)).sum())
        if unk: notes.append(f"{unk} register row(s) could not be marked as in or out and were skipped.")
        qi, qo = q.where(ii & ~oo, 0), q.where(oo & ~ii, 0)
    else:
        q = to_num(r["Qty"], "Quantity", notes).fillna(0); qi, qo = q.clip(lower=0), (-q).clip(lower=0)
    r["In"], r["Out"] = qi, qo
    di = r.loc[r["Out"] > 0, ["Item_Code", "Date"]].assign(Qty_Issued=r.loc[r["Out"] > 0, "Out"])
    g = r.groupby("Item_Code")
    if stock_mode == "sum":
        stock = g["In"].sum() - g["Out"].sum()
    else:
        r["B"] = to_num(r["Balance"], "Balance", []); r["D"] = parse_dates(r["Date"], fmt, [], "Register")
        stock = r.sort_values("D", kind="stable").groupby("Item_Code")["B"].last()
    dm = pd.DataFrame({"Item_Code": stock.index, "Stores_Physical_Stock": stock.values})
    for c in ["Description", "Supplier_Name"]:
        if c in r: dm[c] = dm["Item_Code"].map(g[c].first())
    if "Unit_Cost" in r: dm["Unit_Cost"] = dm["Item_Code"].map(to_num(r["Unit_Cost"], "Rate", notes).groupby(r["Item_Code"]).last())
    if stock_mode == "sum": notes.append("Stock was worked out as in minus out from your register. This is only right if the register includes your opening stock. Compare a few items with a physical count.")
    return dm, di

def sample():
    rng = np.random.default_rng(7)
    rows = [("SMC-001","Tinplate Sheet 0.22mm","Raw Material","Coastal Metals",5,1200.5,50,5,21),("SMC-002","Food-Grade Lacquer Drum","Raw Material","Apex Coatings",18,950,20,5,14),
            ("FST-101","Aluminium Rivet 4mm","Fasteners","Coastal Metals",50,1.5,5000,1000,12),("BRG-201","Ball Bearing 6204-2RS","Spares","Sri Ganesh Hardware",28,145,10,5,7),
            ("PKG-301","Corrugated Box 40x40x40","Packaging","Karavali Packaging",650,32,500,100,5),("FST-102","SS Hex Bolt M8","Fasteners","Sri Ganesh Hardware",15000,2.5,5000,1000,10),
            ("OBS-901","Legacy Printed Carton","Packaging","Karavali Packaging",3200,45,500,100,7),("MSC-404","Masking Tape 2-inch","Consumables","Sri Ganesh Hardware",40,0,20,10,5)]
    m = pd.DataFrame(rows, columns=["Item_Code","Description","Category","Supplier_Name","Stores_Physical_Stock","Unit_Cost","Supplier_MOQ","Pack_Size","Default_Lead_Days"])
    plan = {"SMC-001":(7,12),"SMC-002":(8,9),"FST-101":(2,80),"BRG-201":(9,11),"PKG-301":(2,55),"FST-102":(3,75),"MSC-404":(10,15)}
    iss = [(k, d.strftime("%Y-%m-%d"), max(1, int(q * rng.uniform(.8, 1.2)))) for k, (ev, q) in plan.items() for d in pd.date_range("2026-09-01", "2026-12-15", freq=f"{ev}D")]
    p = pd.DataFrame([("SMC-001","2026-09-01","2026-09-24",0),("SMC-001","2026-10-05","2026-10-26",0),("PKG-301","2026-12-05",None,500),("FST-101","2026-12-01",None,5000)], columns=["Item_Code","PO_Date","GRN_Date","Open_Pending_Qty"])
    return m, pd.DataFrame(iss, columns=["Item_Code","Date","Qty_Issued"]), p

def excel(df):
    b = io.BytesIO(); n = lambda d: d.rename(columns=NICE)
    with pd.ExcelWriter(b, engine="xlsxwriter") as w:
        n(df.drop(columns=["Action_Status"])).to_excel(w, sheet_name="Full_Action_Plan", index=False)
        n(df[df["Recommended_Order_Qty"] > 0][["Item_Code", "Description", "Supplier_Name", "Status", "Stores_Physical_Stock", "Days_Of_Stock", "Recommended_Order_Qty", "Order_Cost_Est"]]).to_excel(w, sheet_name="Orders_To_Place", index=False)
        n(df[df["Locked_Cash"] > 0].sort_values("Locked_Cash", ascending=False)[["Item_Code", "Description", "Status", "Stores_Physical_Stock", "Excess_Qty", "Locked_Cash"]]).to_excel(w, sheet_name="Cash_Tied_Up", index=False)
    return b.getvalue()

# ---------------- UI ----------------
with st.sidebar:
    st.markdown("### Settings")
    cur = st.text_input("Currency symbol", "₹")
    fmt = st.radio("Date format in my files", ["Auto", "Day first (31/12/2026)", "Month first (12/31/2026)"])
    st.caption("Auto checks your dates. Choose a format only if results look wrong.")
    lvl = st.select_slider("How careful with stock?", ["Lean (save cash)", "Balanced", "Safe (avoid stockouts)"], value="Balanced",
        help="Safe keeps more spare stock so you rarely run out, but uses more cash. Lean keeps less stock and accepts a little more risk.")
    ca, cb, cc = {"Lean (save cash)": (.93, .88, .80), "Balanced": (.97, .93, .88), "Safe (avoid stockouts)": (.99, .97, .93)}[lvl]
    with st.expander("Advanced (most users can leave these)"):
        hp = st.number_input("Yearly cost of holding stock (%)", 5, 50, 20, help="Interest, space, damage and theft, as a % of stock value per year.") / 100
        pc = st.number_input("Cost of placing one order", 50, 5000, 500, 50, help="Time, calls and transport for one purchase order.")
        dl = st.number_input("Usual supplier delivery time (days)", 1, 120, 14, help="Used when your files do not show delivery times.")
        lv = st.slider("Usual supplier delay when we have little history (%)", 10, 60, 25, help="How late suppliers usually are, as a % of the promised lead time.") / 100
    st.link_button("Send feedback", FEEDBACK_URL, width="stretch")

st.markdown("""<div class="hero"><div class="brand">OpsBench Stock Check</div><h1>See what to order, and where your cash is stuck.</h1>
<p>Upload your stock list and your usage (issues or sales) list. The app shows what to order this week and which stock is tied up.</p>
<div class="steps"><span><b>1</b>Upload stock + usage</span><span><b>2</b>Check the action list</span><span><b>3</b>Download the report</span></div></div>""", unsafe_allow_html=True)
st.caption("Files are processed in the app server's memory during your session and are not saved by this app. For sensitive data, rename item codes and suppliers first.")

mode = st.radio("Data source", ["Try sample factory data", "Upload my Excel / CSV files"], horizontal=True)
rm = ri = rp = None
rd = lambda f: fix_header(pd.read_csv(f) if f.name.lower().endswith(".csv") else pd.read_excel(f))
if mode.startswith("Try"):
    dm, di, dp = sample()
else:
    with st.expander("How do I get these files?"):
        st.markdown("- **Stock list:** item code and stock in hand (optional: name, cost, supplier, minimum order, pack size, lead days).\n- **Usage list:** one row per issue or sale: item code, date, quantity. From Tally or Zoho this is the item-wise issue/stock register; from Shopify or Amazon it is the orders export.\n- **Purchase orders (optional):** item code, PO date, delivery date, quantity still pending.\n- **One register:** a single file with date, item and quantity in or out (a daybook or stock ledger). The app can work out today's stock from it.\n- Save old `.xls` files as `.xlsx` first.")
    style = st.radio("Layout", ["One register (date, item, in/out)", "Separate files", "One Excel workbook with several sheets"], horizontal=True)
    reg = style.startswith("One register")
    if reg:
        fr = st.file_uploader("Your register (CSV or Excel)", type=["csv", "xlsx"])
        if not fr: st.info("Upload one register with a date, an item and the quantity in or out. For Excel, the first sheet is used."); st.stop()
        raw = rd(fr)
        layout = st.radio("How are quantities shown?", [L1, L2, L3])
        S1, S2, S3 = "Add up the register (opening + in - out)", "Use the last Balance column", "I will upload today's stock list"
        src_ = st.radio("Where should today's stock come from?", [S1, S2, S3])
        req = ["Item_Code", "Date"] + {L1: ["Qty_Out"] + (["Qty_In"] if src_ == S1 else []), L2: ["Qty", "Type"], L3: ["Qty"]}[layout] + (["Balance"] if src_ == S2 else [])
        opt = [x for x in ["Qty_In", "Description", "Unit_Cost", "Supplier_Name"] if x not in req]
        with st.expander("Check columns (open this if something looks wrong)", expanded=any(x not in auto_detect(raw, req, REG_EX) for x in req)):
            rr, er = map_columns(raw, req, opt, "Register", "r", REG_EX)
        if er: st.error(er); st.stop()
        regnotes = []
        dm, di = build_from_register(rr, layout, fmt, "sum" if src_ == S1 else "bal", regnotes); dp = None
        if src_ == S3:
            fs = st.file_uploader("Today's stock list", type=["csv", "xlsx"])
            if not fs: st.info("Upload today's stock list: item code and stock in hand."); st.stop()
            with st.expander("Check stock list columns", expanded=False):
                dm, es = map_columns(rd(fs), ['Item_Code', 'Stores_Physical_Stock'], ['Description', 'Unit_Cost', 'Supplier_Name', 'Supplier_MOQ', 'Pack_Size', 'Default_Lead_Days'], "Stock list", "rs")
            if es: st.error(es); st.stop()
        for n in regnotes: st.warning(n)
    elif style.startswith("Separate"):
        u1, u2, u3 = st.columns(3)
        f1 = u1.file_uploader("1. Stock list (required)", type=["csv", "xlsx"]); f2 = u2.file_uploader("2. Usage list (required)", type=["csv", "xlsx"]); f3 = u3.file_uploader("3. Purchase orders (optional)", type=["csv", "xlsx"])
        if not (f1 and f2): st.info("Upload the stock list and the usage list, or try the sample data."); st.stop()
        rm, ri, rp = rd(f1), rd(f2), (rd(f3) if f3 else None)
    else:
        wb = st.file_uploader("Excel workbook", type=["xlsx"])
        if not wb: st.info("Upload a workbook, or try the sample data."); st.stop()
        xl = pd.ExcelFile(wb); sh = xl.sheet_names
        s1, s2, s3 = st.columns(3); a = s1.selectbox("Stock sheet", sh); b = s2.selectbox("Usage sheet", sh, index=min(1, len(sh) - 1)); c = s3.selectbox("PO sheet (optional)", ["-- none --"] + sh)
        rm, ri, rp = fix_header(xl.parse(a)), fix_header(xl.parse(b)), (fix_header(xl.parse(c)) if c != "-- none --" else None)
    if not reg:
        R = [['Item_Code', 'Stores_Physical_Stock'], ['Item_Code', 'Date', 'Qty_Issued']]
        open_it = any(x not in auto_detect(d, r) for d, r in [(rm, R[0]), (ri, R[1])] for x in r)
        with st.expander("Check columns (open this if something looks wrong)", expanded=open_it):
            dm, e1 = map_columns(rm, R[0], ['Description', 'Category', 'Supplier_Name', 'Unit_Cost', 'Supplier_MOQ', 'Pack_Size', 'Default_Lead_Days'], "Stock list", "m")
            di, e2 = map_columns(ri, R[1], [], "Usage list", "i")
            dp, e3 = (map_columns(rp, ['Item_Code'], ['PO_Date', 'GRN_Date', 'Open_Pending_Qty'], "Purchase orders", "p") if rp is not None else (None, None))
        errs = [e for e in (e1, e2, e3) if e]
        if errs:
            for e in errs: st.error(e)
            st.stop()

res, meta = run_engine(dm, di, dp, {"A": ca, "B": cb, "C": cc}, hp, pc, lv, fmt, dl)
if res is None:
    for n in meta["notes"]: st.warning(n)
    st.error("No usable dates found in the usage list. Check the Date column and the date format in the sidebar."); st.stop()
st.markdown(f"<div class='strip'><b>Data check:</b> {len(res):,} items, {meta['days']} days of usage ({meta['a']} to {meta['b']}).</div>", unsafe_allow_html=True)
for n in meta["notes"]:
    if not (mode.startswith("Try") and ("no rows in the usage" in n or "no unit cost" in n)): st.warning(n)

LABEL = {"Urgent Stockout Risk": "Running out", "Expedite Open PO": "Chase supplier", "Order This Week": "Order this week", "Overstocked (Cash Stuck)": "Too much stock",
         "Dead / Non-Moving": "Not moving", "No usage found (check file)": "No usage found", "Healthy": "OK"}
NICE = {'Item_Code': 'Item', 'Description': 'Name', 'Supplier_Name': 'Supplier', 'Priority_Class': 'Class', 'Stores_Physical_Stock': 'In stock', 'Open_Pending_Qty': 'On order',
        'Days_Of_Stock': 'Days left', 'Reorder_Level': 'Reorder at', 'Recommended_Order_Qty': 'Order qty', 'Order_Cost_Est': 'Order cost', 'Locked_Cash': 'Cash tied up', 'Excess_Qty': 'Extra qty'}
res["Status"] = res["Action_Status"].map(LABEL).fillna(res["Action_Status"])
F = lambda v: f"{cur}{v:,.0f}"
urg = int((res.Action_Status == "Urgent Stockout Risk").sum()); exp_ = int((res.Action_Status == "Expedite Open PO").sum()); wk = int((res.Action_Status == "Order This Week").sum())
st.markdown(f"""<div class="kpi-grid"><div class="kpi red"><div class="kt">Needs action</div><div class="kv">{urg + wk + exp_} items</div><div class="kb">{urg} may run out, {wk} to order this week, {exp_} to chase</div></div>
<div class="kpi amber"><div class="kt">Cash tied up</div><div class="kv">{F(res.Locked_Cash.sum())}</div><div class="kb">Dead and excess stock</div></div>
<div class="kpi green"><div class="kt">Suggested orders</div><div class="kv">{F(res.Order_Cost_Est.sum())}</div><div class="kb">For the items that need ordering</div></div></div>""", unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["1. What to order", "2. Cash tied up", "3. Supplier messages", "4. Charts and budget"])
with t1:
    sf = st.multiselect("Show", sorted(res.Status.unique()), default=[x for x in ["Running out", "Order this week", "Chase supplier"] if x in set(res.Status)])
    v = res[res.Status.isin(sf)] if sf else res
    cols = ['Item_Code', 'Description', 'Supplier_Name', 'Status', 'Stores_Physical_Stock', 'Open_Pending_Qty', 'Days_Of_Stock', 'Reorder_Level', 'Recommended_Order_Qty', 'Order_Cost_Est']
    st.dataframe(v[cols].rename(columns=NICE).style.format({'Days left': '{:.0f}', 'Order cost': lambda x: F(x), 'In stock': '{:,.0f}', 'On order': '{:,.0f}', 'Order qty': '{:,.0f}'}), width="stretch", hide_index=True)
    st.download_button("Download full report (Excel)", excel(res), "OpsBench_Stock_Report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
with t2:
    d = res[res.Locked_Cash > 0].sort_values("Locked_Cash", ascending=False)
    if d.empty: st.success("No dead or excess stock found.")
    else: st.dataframe(d[['Item_Code', 'Description', 'Category', 'Status', 'Stores_Physical_Stock', 'Excess_Qty', 'Locked_Cash']].rename(columns=NICE).style.format({'Cash tied up': lambda x: F(x), 'In stock': '{:,.0f}'}), width="stretch", hide_index=True)
    st.caption("Dead stock is only flagged when your usage file covers 90 days or more.")
with t3:
    o = res[res.Recommended_Order_Qty > 0]
    if o.empty: st.success("No orders needed right now.")
    for sup, g in o.groupby("Supplier_Name"):
        msg = f"Hello {sup}, please confirm price and earliest delivery for:\n" + "\n".join(f"- {r.Item_Code} ({r.Description}): {int(r.Recommended_Order_Qty)}" for r in g.itertuples()) + "\nThank you."
        with st.expander(f"{sup}: {len(g)} item(s), about {F(g.Order_Cost_Est.sum())}"): st.code(msg, language="text")
with t4:
    c1, c2 = st.columns(2)
    sc = res.Status.value_counts().reset_index(); sc.columns = ["Status", "Items"]
    c1.plotly_chart(px.bar(sc, x="Items", y="Status", orientation="h", title="Items by status", color_discrete_sequence=["#0B69A3"]).update_layout(height=320, plot_bgcolor="#fff", paper_bgcolor="#fff"), width="stretch")
    tc = res[res.Locked_Cash > 0].sort_values("Locked_Cash", ascending=False).head(8)
    if not tc.empty: c2.plotly_chart(px.bar(tc, x="Locked_Cash", y="Item_Code", orientation="h", title="Items tying up the most cash", color_discrete_sequence=["#B45309"]).update_layout(height=320, plot_bgcolor="#fff", paper_bgcolor="#fff", yaxis={"categoryorder": "total ascending"}), width="stretch")
    pcand = res[res.Recommended_Order_Qty > 0].sort_values(["Priority_Class", "Days_Of_Stock"]).copy()
    if not pcand.empty:
        st.markdown("#### Short of cash this week?")
        mx = max(10000, int(pcand.Order_Cost_Est.sum())); bud = st.slider("Budget for orders this week", 0, mx, mx // 2, 1000)
        pcand["Running_Total"] = pcand.Order_Cost_Est.cumsum(); pcand["Decision"] = np.where(pcand.Running_Total <= bud, "Order now", "Wait until next week")
        st.dataframe(pcand[['Decision', 'Item_Code', 'Description', 'Days_Of_Stock', 'Recommended_Order_Qty', 'Order_Cost_Est', 'Running_Total']].rename(columns=NICE).style.format({'Days left': '{:.0f}', 'Order cost': lambda x: F(x), 'Running_Total': lambda x: F(x)}), width="stretch", hide_index=True)
mily=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap');
:root{--bg:#F4F6F9;--sf:#fff;--bd:#D9E2EC;--tx:#102A43;--mu:#486581;--pr:#0B69A3;--ph:#085485;--rd:#C81E1E;--am:#B45309;--gn:#047857}
html,body,[class*="css"]{font-family:'IBM Plex Sans',sans-serif;color:var(--tx)}
.stApp{background:var(--bg)} #MainMenu,footer{visibility:hidden} .block-container{max-width:1220px;padding-top:2rem}
.hero{background:var(--sf);border:1px solid var(--bd);border-left:5px solid var(--pr);border-radius:10px;padding:22px 26px;margin-bottom:14px}
.brand{font-family:'IBM Plex Mono',monospace;font-weight:600;font-size:12px;letter-spacing:.14em;color:var(--pr);text-transform:uppercase;margin-bottom:6px}
.hero h1{font-size:clamp(24px,3.4vw,36px);line-height:1.18;font-weight:700;margin:0 0 8px;padding:0}
.hero p{font-size:15.5px;color:var(--mu);margin:0 0 12px;max-width:720px}
.steps span{display:inline-block;background:#EEF2F6;border:1px solid var(--bd);border-radius:6px;padding:5px 12px;margin:0 8px 6px 0;font-size:13px;font-weight:500}
.steps b{font-family:'IBM Plex Mono',monospace;color:var(--pr);margin-right:5px}
.strip{background:var(--sf);border:1px solid var(--bd);border-radius:6px;padding:10px 16px;font-size:13px;color:var(--mu);margin:8px 0 14px}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-bottom:16px}
.kpi{background:var(--sf);border:1px solid var(--bd);border-top:4px solid var(--pr);border-radius:10px;padding:16px 20px}
.kpi.red{border-top-color:var(--rd)}.kpi.amber{border-top-color:var(--am)}.kpi.green{border-top-color:var(--gn)}
.kt{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--mu);margin-bottom:6px}
.kv{font-family:'IBM Plex Mono',monospace;font-size:28px;font-weight:700;line-height:1.15}
.kb{font-size:12px;color:var(--mu);margin-top:6px}
div.stButton>button,div.stDownloadButton>button{background:var(--pr)!important;color:#fff!important;border:none!important;font-weight:600!important;border-radius:6px!important}
div.stButton>button:hover,div.stDownloadButton>button:hover{background:var(--ph)!important}
</style>""", unsafe_allow_html=True)

SYN = {
 'Item_Code': ['item_code','item','item_no','item_number','sku','lineitem_sku','part_no','part_number','material','material_no','material_code','part_code','product_code'],
 'Description': ['description','desc','item_description','material_description','name','item_name','product_name','particulars','title'],
 'Category': ['category','cat','item_category','type','group','material_group','sub_category'],
 'Stores_Physical_Stock': ['stores_physical_stock','physical_stock','stock','current_stock','qty_on_hand','on_hand','inventory','balance_qty','closing_stock','closing_qty','closing_balance','available','quantity_on_hand'],
 'Unit_Cost': ['unit_cost','cost','unit_price','price','rate','cost_per_unit','standard_cost','purchase_price','cost_price'],
 'Supplier_Name': ['supplier','supplier_name','vendor','vendor_name','party_name'],
 'Supplier_MOQ': ['supplier_moq','moq','min_order_qty','minimum_order_qty'],
 'Pack_Size': ['pack_size','pack','lot_size','order_multiple','batch_size','packing_qty'],
 'Default_Lead_Days': ['default_lead_days','lead_days','lead_time','default_lead_time','lt_days','delivery_lead_time'],
 'Date': ['date','issue_date','transaction_date','txn_date','posted_date','doc_date','voucher_date','order_date','created_at','purchase_date'],
 'Qty_Issued': ['qty_issued','issued_qty','quantity','qty','consumption','usage','issued_quantity','lineitem_quantity','quantity_purchased','units_sold'],
 'PO_Date': ['po_date','order_date','purchasing_date','creation_date','po_creation_date'],
 'GRN_Date': ['grn_date','receipt_date','received_date','received_on','received','receipt','delivered_on','delivery_date','gr_date','gate_entry_date'],
 'Open_Pending_Qty': ['open_pending_qty','pending','balance_qty_po','pending_qty','open_qty','qty_on_order','in_transit_qty','open_po_qty','balance_po_qty'],
}
TAX = ('gst','cgst','sgst','igst','tax','vat','hsn')
def _c(x): return re.sub(r"[\s\-]+", "_", str(x).strip().lower())

def auto_detect(df, expected):
    cols = [c for c in df.columns if not any(w in _c(c) for w in TAX)]
    out, used = {}, set()
    for exact in (True, False):
        for e in expected:
            if e in out: continue
            for c in cols:
                if c in used: continue
                k = _c(c)
                if (exact and k in SYN[e]) or (not exact and any(len(s) >= 4 and s in k for s in SYN[e])):
                    out[e] = c; used.add(c); break
    return out

def map_columns(df, req, opt, label, key):
    det = auto_detect(df, req + opt); PH = "-- not in file --"; chosen = {}
    st.markdown(f"**{label}** ({len(df):,} rows)")
    c1, c2 = st.columns(2)
    for i, e in enumerate(req + opt):
        opts = [PH] + list(df.columns)
        ch = (c1 if i % 2 == 0 else c2).selectbox(f"{e} ({'required' if e in req else 'optional'})", opts,
                index=opts.index(det[e]) if e in det else 0, key=f"{key}_{e}")
        if ch != PH: chosen[e] = ch
    miss = [r for r in req if r not in chosen]
    if miss: return None, f"{label}: please choose a column for {', '.join(miss)}."
    if len(set(chosen.values())) != len(chosen): return None, f"{label}: one column is used for two fields."
    return df.rename(columns={v: k for k, v in chosen.items()})[list(chosen)], None

def to_num(s, name, notes):
    t = s.astype(str).str.replace(",", "", regex=False)
    v = pd.to_numeric(t.str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")
    bad = int((v.isna() & s.notna() & (t.str.strip() != "")).sum())
    if bad: notes.append(f"{bad} unreadable value(s) in {name} were treated as 0.")
    return v

def fix_header(df):
    if sum(str(c).startswith("Unnamed") for c in df.columns) < max(1, len(df.columns) // 2): return df
    for i in range(min(15, len(df))):
        row = df.iloc[i]
        if row.notna().sum() >= max(2, len(df.columns) // 2):
            out = df.iloc[i + 1:].copy(); out.columns = [str(x).strip() for x in row]; return out.dropna(how="all").reset_index(drop=True)
    return df

def code(s): return s.astype(str).str.strip().str.upper().str.replace(r"\.0$", "", regex=True)

def parse_dates(s, fmt, notes, name):
    s = s.astype(str).str.strip()
    s = s.mask(s.str.contains(":"), s.str.replace(r"\s?(Z|[+-]\d{2}:?\d{2})$", "", regex=True))
    iso = s.str.match(r"^\d{4}-\d{1,2}-\d{1,2}")
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    if iso.any(): out[iso] = pd.to_datetime(s[iso], format="ISO8601", errors="coerce")
    r = s[~iso]
    if len(r):
        dayfirst = fmt != "Month first (12/31/2026)"
        if fmt == "Auto":
            p = r.str.extract(r"^(\d{1,2})[/\-.](\d{1,2})[/\-.]\d{2,4}")
            a, b = pd.to_numeric(p[0], errors="coerce"), pd.to_numeric(p[1], errors="coerce")
            dayfirst = not ((b > 12).any() and not (a > 12).any())
            if not ((a > 12).any() or (b > 12).any()) and a.notna().any():
                notes.append(f"{name}: dates like 03/04/2026 are ambiguous. Assumed day first. Change it in the sidebar if wrong.")
        out[~iso] = pd.to_datetime(r, format="mixed", dayfirst=dayfirst, errors="coerce")
    return out.dt.normalize()

@st.cache_data(show_spinner=False)
def run_engine(m, iss, po, csl, h_pct, po_cost, lt_var, fmt):
    notes = []
    m = m.copy(); m["Item_Code"] = code(m["Item_Code"]); m = m[~m["Item_Code"].isin(["", "NAN"])]
    tot = m["Item_Code"].str.contains("TOTAL"); 
    if tot.any(): notes.append(f"{int(tot.sum())} 'Total' row(s) in the stock list were ignored."); m = m[~tot]
    for c, d in [("Description", None), ("Category", "General"), ("Supplier_Name", "Unassigned"), ("Unit_Cost", 0), ("Supplier_MOQ", 1), ("Pack_Size", 1), ("Default_Lead_Days", 14)]:
        if c not in m: m[c] = m["Item_Code"] if d is None else d
    for c in ["Stores_Physical_Stock", "Unit_Cost", "Supplier_MOQ", "Pack_Size", "Default_Lead_Days"]: m[c] = to_num(m[c], c, notes)
    neg = int((m["Stores_Physical_Stock"] < 0).sum())
    if neg: notes.append(f"{neg} item(s) have negative stock. Treated as 0. Fix these in your books.")
    m["Stores_Physical_Stock"] = m["Stores_Physical_Stock"].fillna(0).clip(lower=0)
    m["Unit_Cost"] = m["Unit_Cost"].fillna(0).clip(lower=0)
    m["Supplier_MOQ"] = m["Supplier_MOQ"].fillna(1).clip(lower=1)
    m["Pack_Size"] = m["Pack_Size"].fillna(1).clip(lower=1)
    m["Default_Lead_Days"] = m["Default_Lead_Days"].fillna(14).clip(lower=1)
    dup = int(m.duplicated("Item_Code").sum())
    if dup:
        notes.append(f"{dup} duplicate item code row(s) were combined (stock added up).")
        m = m.groupby("Item_Code", as_index=False).agg(Description=("Description", "first"), Category=("Category", "first"), Supplier_Name=("Supplier_Name", "first"),
            Stores_Physical_Stock=("Stores_Physical_Stock", "sum"), Unit_Cost=("Unit_Cost", "mean"), Supplier_MOQ=("Supplier_MOQ", "max"),
            Pack_Size=("Pack_Size", "max"), Default_Lead_Days=("Default_Lead_Days", "max"))
    i = iss.copy(); i["Item_Code"] = code(i["Item_Code"]); i = i[~i["Item_Code"].isin(["", "NAN"]) & ~i["Item_Code"].str.contains("TOTAL")]; i["Date"] = parse_dates(i["Date"], fmt, notes, "Usage file")
    i["Qty"] = to_num(i["Qty_Issued"], "Qty_Issued", notes).fillna(0).clip(lower=0)
    nb = int(i["Date"].isna().sum())
    if nb: notes.append(f"{nb} usage row(s) had unreadable dates and were skipped.")
    i = i.dropna(subset=["Date"])
    if i.empty: return None, {"notes": notes}
    gmin, gmax = i["Date"].min(), i["Date"].max(); gdays = (gmax - gmin).days + 1
    dly = i.groupby(["Item_Code", "Date"], as_index=False)["Qty"].sum(); dly["sq"] = dly["Qty"] ** 2
    g = dly.groupby("Item_Code").agg(S1=("Qty", "sum"), S2=("sq", "sum"), first=("Date", "min"), nd=("Date", "nunique")).reset_index()
    g["n"] = np.where(g["nd"] >= 3, (gmax - g["first"]).dt.days + 1, gdays)
    g["mu_D"] = g["S1"] / g["n"]; g["sigma_D"] = np.sqrt(np.maximum(0, (g["S2"] - g["n"] * g["mu_D"] ** 2) / np.maximum(g["n"] - 1, 1)))
    lt = pd.DataFrame({"Item_Code": pd.Series(dtype=str), "hm": pd.Series(dtype=float), "hs": pd.Series(dtype=float), "cnt": pd.Series(dtype=float)}); oq = pd.DataFrame({"Item_Code": pd.Series(dtype=str), "Open_Pending_Qty": pd.Series(dtype=float)})
    if po is not None and len(po):
        p = po.copy(); p["Item_Code"] = code(p["Item_Code"])
        p["PO_Date"] = parse_dates(p["PO_Date"], fmt, notes, "PO file") if "PO_Date" in p else pd.NaT
        p["GRN_Date"] = parse_dates(p["GRN_Date"], fmt, notes, "PO file") if "GRN_Date" in p else pd.NaT
        p["Open"] = to_num(p["Open_Pending_Qty"], "Open_Pending_Qty", notes).fillna(0).clip(lower=0) if "Open_Pending_Qty" in p else 0
        if p["GRN_Date"].notna().sum() == 0 or p["PO_Date"].notna().sum() == 0: notes.append("The purchase order file has no usable order and delivery dates, so default lead days were used.")
        old = (p["Open"] > 0) & ((gmax - p["PO_Date"]).dt.days > 90)
        if old.sum(): notes.append(f"{int(old.sum())} open PO line(s) older than 90 days were ignored as probably never closed.")
        p.loc[old, "Open"] = 0
        c = p[p["PO_Date"].notna() & p["GRN_Date"].notna()].copy(); c["LT"] = (c["GRN_Date"] - c["PO_Date"]).dt.days
        badlt = int((c["LT"] < 0).sum())
        if badlt: notes.append(f"{badlt} PO line(s) had delivery before order date and were ignored.")
        lt = c[c["LT"] >= 0].groupby("Item_Code")["LT"].agg(hm="mean", hs="std", cnt="count").reset_index()
        oq = p.groupby("Item_Code", as_index=False)["Open"].sum().rename(columns={"Open": "Open_Pending_Qty"})
    extra = sorted(set(g["Item_Code"]) - set(m["Item_Code"]))
    if extra: notes.append(f"{len(extra)} item code(s) in the usage file are not in your stock list and were left out (e.g. {', '.join(extra[:3])}).")
    df = m.merge(g[["Item_Code", "mu_D", "sigma_D"]], on="Item_Code", how="left").merge(lt, on="Item_Code", how="left").merge(oq, on="Item_Code", how="left")
    df["In_Usage"] = df["mu_D"].notna(); df[["mu_D", "sigma_D", "Open_Pending_Qty"]] = df[["mu_D", "sigma_D", "Open_Pending_Qty"]].fillna(0)
    df["mu_L"] = df["hm"].fillna(df["Default_Lead_Days"]); df["sigma_L"] = np.where(df["cnt"].fillna(0) > 1, df["hs"].fillna(0), df["mu_L"] * lt_var)
    df["Annual_Spend"] = df["mu_D"] * 365 * df["Unit_Cost"]
    basis = df["Annual_Spend"] if df["Annual_Spend"].sum() > 0 else df["mu_D"]
    df = df.assign(_b=basis).sort_values("_b", ascending=False); tot = df["_b"].sum()
    before = (df["_b"].cumsum() - df["_b"]) / tot if tot > 0 else pd.Series(1.0, index=df.index)
    df["Priority_Class"] = np.where(before < 0.7, "A", np.where(before < 0.9, "B", "C"))
    df["Z"] = df["Priority_Class"].map(csl).apply(lambda x: norm.ppf(min(max(x, .5), .999)))
    df["Safety_Buffer"] = np.ceil(df["Z"] * np.sqrt(df["mu_L"] * df["sigma_D"] ** 2 + df["mu_D"] ** 2 * df["sigma_L"] ** 2)).fillna(0).astype(int)
    df["Reorder_Level"] = np.ceil(df["mu_D"] * df["mu_L"] + df["Safety_Buffer"]).astype(int)
    hold = h_pct * df["Unit_Cost"]
    df["Raw_EOQ"] = np.where((hold > 0) & (df["mu_D"] > 0), np.sqrt(2 * po_cost * df["mu_D"] * 365 / hold.replace(0, np.nan)), df["Supplier_MOQ"])
    df["Raw_EOQ"] = df["Raw_EOQ"].fillna(df["Supplier_MOQ"])
    df["Effective_Stock"] = df["Stores_Physical_Stock"] + df["Open_Pending_Qty"]
    df["Days_Of_Stock"] = np.where(df["mu_D"] > 0, df["Stores_Physical_Stock"] / df["mu_D"].replace(0, np.nan), 999.0)
    df["Stock_Value"] = df["Stores_Physical_Stock"] * df["Unit_Cost"]
    df["Excess_Qty"] = np.maximum(0, df["Stores_Physical_Stock"] - (df["Reorder_Level"] + np.ceil(df["mu_D"] * 30))).astype(int)

    def status(r):
        if r.mu_D == 0:
            if r.Stores_Physical_Stock <= 0: return "Healthy"
            return "Dead / Non-Moving" if gdays >= 90 else "No usage found (check file)"
        if r.Stores_Physical_Stock <= r.Safety_Buffer or r.Days_Of_Stock < r.mu_L:
            return "Urgent Stockout Risk" if r.Open_Pending_Qty == 0 else "Expedite Open PO"
        if r.Effective_Stock <= r.Reorder_Level: return "Order This Week"
        return "Overstocked (Cash Stuck)" if r.Excess_Qty > 0 else "Healthy"
    df["Action_Status"] = df.apply(status, axis=1)
    df["Locked_Cash"] = np.where(df["Action_Status"] == "Dead / Non-Moving", df["Stock_Value"],
                        np.where(df["Action_Status"] == "Overstocked (Cash Stuck)", df["Excess_Qty"] * df["Unit_Cost"], 0.0))
    need = df["Action_Status"].isin(["Urgent Stockout Risk", "Order This Week"])
    q = np.maximum(df["Reorder_Level"] - df["Effective_Stock"], df["Raw_EOQ"])
    q = np.maximum(q, df["Supplier_MOQ"])
    df["Recommended_Order_Qty"] = np.where(need, (np.ceil(q / df["Pack_Size"]) * df["Pack_Size"]), 0).astype(int)
    df["Order_Cost_Est"] = df["Recommended_Order_Qty"] * df["Unit_Cost"]
    if gdays < 60: notes.insert(0, f"Only {gdays} days of usage history. Treat the numbers as rough. 3+ months works much better.")
    ni = int((~df["In_Usage"]).sum())
    if ni: notes.append(f"{ni} item(s) in your stock list have no rows in the usage file. Check the item codes match.")
    mc = int((df["Unit_Cost"] == 0).sum())
    if mc: notes.append(f"{mc} item(s) have no unit cost, so money figures exclude them.")
    return df.drop(columns=["_b", "Z"]), {"days": gdays, "a": gmin.strftime("%d %b %Y"), "b": gmax.strftime("%d %b %Y"), "notes": notes}

def sample():
    rng = np.random.default_rng(7)
    rows = [("SMC-001","Tinplate Sheet 0.22mm","Raw Material","Coastal Metals",5,1200.5,50,5,21),("SMC-002","Food-Grade Lacquer Drum","Raw Material","Apex Coatings",18,950,20,5,14),
            ("FST-101","Aluminium Rivet 4mm","Fasteners","Coastal Metals",50,1.5,5000,1000,12),("BRG-201","Ball Bearing 6204-2RS","Spares","Sri Ganesh Hardware",28,145,10,5,7),
            ("PKG-301","Corrugated Box 40x40x40","Packaging","Karavali Packaging",650,32,500,100,5),("FST-102","SS Hex Bolt M8","Fasteners","Sri Ganesh Hardware",15000,2.5,5000,1000,10),
            ("OBS-901","Legacy Printed Carton","Packaging","Karavali Packaging",3200,45,500,100,7),("MSC-404","Masking Tape 2-inch","Consumables","Sri Ganesh Hardware",40,0,20,10,5)]
    m = pd.DataFrame(rows, columns=["Item_Code","Description","Category","Supplier_Name","Stores_Physical_Stock","Unit_Cost","Supplier_MOQ","Pack_Size","Default_Lead_Days"])
    plan = {"SMC-001":(7,12),"SMC-002":(8,9),"FST-101":(2,80),"BRG-201":(9,11),"PKG-301":(2,55),"FST-102":(3,75),"MSC-404":(10,15)}
    iss = [(k, d.strftime("%Y-%m-%d"), max(1, int(q * rng.uniform(.8, 1.2)))) for k, (ev, q) in plan.items() for d in pd.date_range("2026-09-01", "2026-12-15", freq=f"{ev}D")]
    p = pd.DataFrame([("SMC-001","2026-09-01","2026-09-24",0),("SMC-001","2026-10-05","2026-10-26",0),("PKG-301","2026-12-05",None,500),("FST-101","2026-12-01",None,5000)], columns=["Item_Code","PO_Date","GRN_Date","Open_Pending_Qty"])
    return m, pd.DataFrame(iss, columns=["Item_Code","Date","Qty_Issued"]), p

def excel(df):
    b = io.BytesIO(); n = lambda d: d.rename(columns=NICE)
    with pd.ExcelWriter(b, engine="xlsxwriter") as w:
        n(df.drop(columns=["Action_Status"])).to_excel(w, sheet_name="Full_Action_Plan", index=False)
        n(df[df["Recommended_Order_Qty"] > 0][["Item_Code", "Description", "Supplier_Name", "Status", "Stores_Physical_Stock", "Days_Of_Stock", "Recommended_Order_Qty", "Order_Cost_Est"]]).to_excel(w, sheet_name="Orders_To_Place", index=False)
        n(df[df["Locked_Cash"] > 0].sort_values("Locked_Cash", ascending=False)[["Item_Code", "Description", "Status", "Stores_Physical_Stock", "Excess_Qty", "Locked_Cash"]]).to_excel(w, sheet_name="Cash_Tied_Up", index=False)
    return b.getvalue()

# ---------------- UI ----------------
with st.sidebar:
    st.markdown("### Settings")
    cur = st.text_input("Currency symbol", "₹")
    fmt = st.radio("Date format in my files", ["Auto", "Day first (31/12/2026)", "Month first (12/31/2026)"])
    st.caption("Auto checks your dates. Choose a format only if results look wrong.")
    lvl = st.select_slider("How careful with stock?", ["Lean (save cash)", "Balanced", "Safe (avoid stockouts)"], value="Balanced",
        help="Safe keeps more spare stock so you rarely run out, but uses more cash. Lean keeps less stock and accepts a little more risk.")
    ca, cb, cc = {"Lean (save cash)": (.93, .88, .80), "Balanced": (.97, .93, .88), "Safe (avoid stockouts)": (.99, .97, .93)}[lvl]
    with st.expander("Advanced (most users can leave these)"):
        hp = st.number_input("Yearly cost of holding stock (%)", 5, 50, 20, help="Interest, space, damage and theft, as a % of stock value per year.") / 100
        pc = st.number_input("Cost of placing one order", 50, 5000, 500, 50, help="Time, calls and transport for one purchase order.")
        lv = st.slider("Usual supplier delay when we have little history (%)", 10, 60, 25, help="How late suppliers usually are, as a % of the promised lead time.") / 100
    st.link_button("Send feedback", FEEDBACK_URL, width="stretch")

st.markdown("""<div class="hero"><div class="brand">OpsBench Stock Check</div><h1>See what to order, and where your cash is stuck.</h1>
<p>Upload your stock list and your usage (issues or sales) list. The app shows what to order this week and which stock is tied up.</p>
<div class="steps"><span><b>1</b>Upload stock + usage</span><span><b>2</b>Check the action list</span><span><b>3</b>Download the report</span></div></div>""", unsafe_allow_html=True)
st.caption("Files are processed in the app server's memory during your session and are not saved by this app. For sensitive data, rename item codes and suppliers first.")

mode = st.radio("Data source", ["Try sample factory data", "Upload my Excel / CSV files"], horizontal=True)
rm = ri = rp = None
rd = lambda f: fix_header(pd.read_csv(f) if f.name.lower().endswith(".csv") else pd.read_excel(f))
if mode.startswith("Try"):
    dm, di, dp = sample()
else:
    with st.expander("How do I get these files?"):
        st.markdown("- **Stock list:** item code and stock in hand (optional: name, cost, supplier, minimum order, pack size, lead days).\n- **Usage list:** one row per issue or sale: item code, date, quantity. From Tally or Zoho this is the item-wise issue/stock register; from Shopify or Amazon it is the orders export.\n- **Purchase orders (optional):** item code, PO date, delivery date, quantity still pending.\n- Save old `.xls` files as `.xlsx` first.")
    style = st.radio("Layout", ["Separate files", "One Excel workbook with several sheets"], horizontal=True)
    if style.startswith("Separate"):
        u1, u2, u3 = st.columns(3)
        f1 = u1.file_uploader("1. Stock list (required)", type=["csv", "xlsx"]); f2 = u2.file_uploader("2. Usage list (required)", type=["csv", "xlsx"]); f3 = u3.file_uploader("3. Purchase orders (optional)", type=["csv", "xlsx"])
        if not (f1 and f2): st.info("Upload the stock list and the usage list, or try the sample data."); st.stop()
        rm, ri, rp = rd(f1), rd(f2), (rd(f3) if f3 else None)
    else:
        wb = st.file_uploader("Excel workbook", type=["xlsx"])
        if not wb: st.info("Upload a workbook, or try the sample data."); st.stop()
        xl = pd.ExcelFile(wb); sh = xl.sheet_names
        s1, s2, s3 = st.columns(3); a = s1.selectbox("Stock sheet", sh); b = s2.selectbox("Usage sheet", sh, index=min(1, len(sh) - 1)); c = s3.selectbox("PO sheet (optional)", ["-- none --"] + sh)
        rm, ri, rp = fix_header(xl.parse(a)), fix_header(xl.parse(b)), (fix_header(xl.parse(c)) if c != "-- none --" else None)
    R = [['Item_Code', 'Stores_Physical_Stock'], ['Item_Code', 'Date', 'Qty_Issued']]
    open_it = any(x not in auto_detect(d, r) for d, r in [(rm, R[0]), (ri, R[1])] for x in r)
    with st.expander("Check columns (open this if something looks wrong)", expanded=open_it):
        dm, e1 = map_columns(rm, R[0], ['Description', 'Category', 'Supplier_Name', 'Unit_Cost', 'Supplier_MOQ', 'Pack_Size', 'Default_Lead_Days'], "Stock list", "m")
        di, e2 = map_columns(ri, R[1], [], "Usage list", "i")
        dp, e3 = (map_columns(rp, ['Item_Code'], ['PO_Date', 'GRN_Date', 'Open_Pending_Qty'], "Purchase orders", "p") if rp is not None else (None, None))
    errs = [e for e in (e1, e2, e3) if e]
    if errs:
        for e in errs: st.error(e)
        st.stop()

res, meta = run_engine(dm, di, dp, {"A": ca, "B": cb, "C": cc}, hp, pc, lv, fmt)
if res is None:
    for n in meta["notes"]: st.warning(n)
    st.error("No usable dates found in the usage list. Check the Date column and the date format in the sidebar."); st.stop()
st.markdown(f"<div class='strip'><b>Data check:</b> {len(res):,} items, {meta['days']} days of usage ({meta['a']} to {meta['b']}).</div>", unsafe_allow_html=True)
for n in meta["notes"]:
    if not (mode.startswith("Try") and ("no rows in the usage" in n or "no unit cost" in n)): st.warning(n)

LABEL = {"Urgent Stockout Risk": "Running out", "Expedite Open PO": "Chase supplier", "Order This Week": "Order this week", "Overstocked (Cash Stuck)": "Too much stock",
         "Dead / Non-Moving": "Not moving", "No usage found (check file)": "No usage found", "Healthy": "OK"}
NICE = {'Item_Code': 'Item', 'Description': 'Name', 'Supplier_Name': 'Supplier', 'Priority_Class': 'Class', 'Stores_Physical_Stock': 'In stock', 'Open_Pending_Qty': 'On order',
        'Days_Of_Stock': 'Days left', 'Reorder_Level': 'Reorder at', 'Recommended_Order_Qty': 'Order qty', 'Order_Cost_Est': 'Order cost', 'Locked_Cash': 'Cash tied up', 'Excess_Qty': 'Extra qty'}
res["Status"] = res["Action_Status"].map(LABEL).fillna(res["Action_Status"])
F = lambda v: f"{cur}{v:,.0f}"
urg = int((res.Action_Status == "Urgent Stockout Risk").sum()); exp_ = int((res.Action_Status == "Expedite Open PO").sum()); wk = int((res.Action_Status == "Order This Week").sum())
st.markdown(f"""<div class="kpi-grid"><div class="kpi red"><div class="kt">Needs action</div><div class="kv">{urg + wk + exp_} items</div><div class="kb">{urg} may run out, {wk} to order this week, {exp_} to chase</div></div>
<div class="kpi amber"><div class="kt">Cash tied up</div><div class="kv">{F(res.Locked_Cash.sum())}</div><div class="kb">Dead and excess stock</div></div>
<div class="kpi green"><div class="kt">Suggested orders</div><div class="kv">{F(res.Order_Cost_Est.sum())}</div><div class="kb">For the items that need ordering</div></div></div>""", unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["1. What to order", "2. Cash tied up", "3. Supplier messages", "4. Charts and budget"])
with t1:
    sf = st.multiselect("Show", sorted(res.Status.unique()), default=[x for x in ["Running out", "Order this week", "Chase supplier"] if x in set(res.Status)])
    v = res[res.Status.isin(sf)] if sf else res
    cols = ['Item_Code', 'Description', 'Supplier_Name', 'Status', 'Stores_Physical_Stock', 'Open_Pending_Qty', 'Days_Of_Stock', 'Reorder_Level', 'Recommended_Order_Qty', 'Order_Cost_Est']
    st.dataframe(v[cols].rename(columns=NICE).style.format({'Days left': '{:.0f}', 'Order cost': lambda x: F(x), 'In stock': '{:,.0f}', 'On order': '{:,.0f}', 'Order qty': '{:,.0f}'}), width="stretch", hide_index=True)
    st.download_button("Download full report (Excel)", excel(res), "OpsBench_Stock_Report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
with t2:
    d = res[res.Locked_Cash > 0].sort_values("Locked_Cash", ascending=False)
    if d.empty: st.success("No dead or excess stock found.")
    else: st.dataframe(d[['Item_Code', 'Description', 'Category', 'Status', 'Stores_Physical_Stock', 'Excess_Qty', 'Locked_Cash']].rename(columns=NICE).style.format({'Cash tied up': lambda x: F(x), 'In stock': '{:,.0f}'}), width="stretch", hide_index=True)
    st.caption("Dead stock is only flagged when your usage file covers 90 days or more.")
with t3:
    o = res[res.Recommended_Order_Qty > 0]
    if o.empty: st.success("No orders needed right now.")
    for sup, g in o.groupby("Supplier_Name"):
        msg = f"Hello {sup}, please confirm price and earliest delivery for:\n" + "\n".join(f"- {r.Item_Code} ({r.Description}): {int(r.Recommended_Order_Qty)}" for r in g.itertuples()) + "\nThank you."
        with st.expander(f"{sup}: {len(g)} item(s), about {F(g.Order_Cost_Est.sum())}"): st.code(msg, language="text")
with t4:
    c1, c2 = st.columns(2)
    sc = res.Status.value_counts().reset_index(); sc.columns = ["Status", "Items"]
    c1.plotly_chart(px.bar(sc, x="Items", y="Status", orientation="h", title="Items by status", color_discrete_sequence=["#0B69A3"]).update_layout(height=320, plot_bgcolor="#fff", paper_bgcolor="#fff"), width="stretch")
    tc = res[res.Locked_Cash > 0].sort_values("Locked_Cash", ascending=False).head(8)
    if not tc.empty: c2.plotly_chart(px.bar(tc, x="Locked_Cash", y="Item_Code", orientation="h", title="Items tying up the most cash", color_discrete_sequence=["#B45309"]).update_layout(height=320, plot_bgcolor="#fff", paper_bgcolor="#fff", yaxis={"categoryorder": "total ascending"}), width="stretch")
    pcand = res[res.Recommended_Order_Qty > 0].sort_values(["Priority_Class", "Days_Of_Stock"]).copy()
    if not pcand.empty:
        st.markdown("#### Short of cash this week?")
        mx = max(10000, int(pcand.Order_Cost_Est.sum())); bud = st.slider("Budget for orders this week", 0, mx, mx // 2, 1000)
        pcand["Running_Total"] = pcand.Order_Cost_Est.cumsum(); pcand["Decision"] = np.where(pcand.Running_Total <= bud, "Order now", "Wait until next week")
        st.dataframe(pcand[['Decision', 'Item_Code', 'Description', 'Days_Of_Stock', 'Recommended_Order_Qty', 'Order_Cost_Est', 'Running_Total']].rename(columns=NICE).style.format({'Days left': '{:.0f}', 'Order cost': lambda x: F(x), 'Running_Total': lambda x: F(x)}), width="stretch", hide_index=True)
