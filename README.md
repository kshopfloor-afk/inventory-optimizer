# Plant Raw Material & SKU Stock Check

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://opsbench-stock.streamlit.app)

A simple stock check for small factories, traders and online sellers. Upload your stock, usage and purchase-order lists and it tells you, item by item:

- what is about to run out,
- what to order and how much,
- how much cash is sitting in stock you don't need right now.

**Live app:** https://opsbench-stock.streamlit.app

## Who it is for

Small plants and traders who run stock on Excel or a basic accounting package, where one or two people handle the data and everyone else works on the floor. No ERP is needed.

## What you get

- **Order now / running out / enough stock / excess** for every item, colour-coded.
- **Suggested order quantity**, rounded to the supplier's minimum order and pack size.
- **Cash tied up in excess stock**, and the spend needed today for urgent orders.
- **An Excel report** you can print or share with purchase and stores.
- **Sample data** so you can try it in one click before using your own files.

## What you upload

Three simple files (CSV or Excel). Templates are included in this repository:

1. **Item list:** code, description, category, stock in hand, unit cost, minimum order, pack size, lead days.
2. **Usage list:** item code, date, quantity issued.
3. **Purchase orders:** item code, PO date, delivery date, quantity still pending.

Column names do not have to match exactly. The app suggests a match for each column and you can correct it. Tax columns such as GST are ignored.

## How it decides

For each item the app looks at how much you normally use and how reliably your suppliers deliver, keeps a buffer in proportion to that, and flags the item when stock plus pending orders falls below the level that needs action. Items you rely on most can be given a higher service level.

## Good to know

- It works best with at least a few months of usage history per item.
- It assumes demand is reasonably steady. Items with very uneven or one-off demand need a human judgement.
- Results are a decision aid, not a guarantee. Check them against what you know about your business.

## Privacy

Files are processed in the app server's memory during your session and the app does not save them. Because the app runs on a hosted server, remove or rename item codes and vendor names you don't want to share before uploading, or try the sample data first.

## Run it yourself

```
pip install -r requirements.txt
streamlit run app.py
```

## Feedback

Found a wrong result or want a feature? Use the feedback button inside the app.
