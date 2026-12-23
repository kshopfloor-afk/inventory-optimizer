# 🏭 Plant Raw Material & SKU Inventory Optimization Engine

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://inventory-optimizer-rm.streamlit.app)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

A zero-storage, browser-based **Inventory Optimization & Working Capital Diagnostic Engine** built for small-to-mid-sized manufacturers, traders, and D2C/e-commerce operations.

🔗 **Live App:** [https://inventory-optimizer-rm.streamlit.app](https://inventory-optimizer-rm.streamlit.app)

---

## 🎯 Why This Exists
Small factories and traders frequently face two simultaneous cash-flow leaks:
1. **Locked Working Capital:** Over-ordering slow-moving C-class SKUs ties up cash in dead inventory.
2. **Preventable Stockouts:** Static Excel reorder formulas ignore supplier lead-time variability, causing sudden outages on critical A-class materials.

This engine replaces guesswork with **Dual-Stochastic Safety Stock modeling**, **ABC-tiered Cycle Service Levels**, and **EOQ constrained by Supplier MOQ and Pack Sizes**—without requiring expensive ERP licenses.

---

## ✨ Key Features
* **🔒 Session-only processing:** Files are processed in server memory during your session and are not saved by the app. Anonymise sensitive data first.
* **⚡ One-Click Sample Plant Mode:** Test the full optimization pipeline in seconds without preparing CSVs.
* **💼 Working Capital Executive Summary:** Quantifies exact capital locked in excess buffer stock alongside immediate PO spend required today.
* **🛠️ Smart ERP Column Auto-Mapper:** Automatically detects standard headers across **TallyPrime, Zoho Books, Busy, and SAP** exports while ignoring extraneous tax/GST columns.
* **📊 Dual-View Visual Analytics:** Normalized Stock Health Index (% of Reorder Point covered) and absolute physical unit comparisons.
* **📥 Formatted Excel Audit Export:** One-click downloadable `.xlsx` report with color-coded action triage statuses (`CRITICAL STOCKOUT THREAT`, `RELEASE PURCHASE ORDER`, `EXPEDITE IN-TRANSIT GRN`, `HEALTHY INVENTORY`).

---

## 📐 Core Inventory Math
* **Dual-Stochastic Safety Stock:**
  $$SS = Z \times \sqrt{(\mu_L \times \sigma_D^2) + (\mu_D^2 \times \sigma_L^2)}$$
* **Dynamic Reorder Point (ROP):**
  $$ROP = (\mu_D \times \mu_L) + SS$$
* **Constrained Economic Order Quantity (EOQ):**
  $$Q = \left\lceil \frac{\max\left(\text{MOQ},\ \sqrt{2DS/H}\right)}{\text{Pack Size}} \right\rceil \times \text{Pack Size}$$

---

## 🚀 Run Locally

```bash
git clone <your-repo-url>
cd inventory-optimization-engine
pip install -r requirements.txt
streamlit run app.py