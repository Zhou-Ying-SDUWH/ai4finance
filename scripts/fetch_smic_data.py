#!/usr/bin/env python3
"""Fetch SMIC (中芯国际) stock data from Tushare API."""

import json
import urllib.request
import csv
from datetime import datetime, timedelta

TUSHARE_TOKEN = "7ed67cf72ec9cc01f8e3d82bbb7b3432156b69f5a1282e1bad19fc31"
TUSHARE_API = "https://api.tushare.pro"

# Date range: past 1 year
end_date = datetime.now().strftime("%Y%m%d")
start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")

def fetch_data(api_name, ts_code, fields):
    """Call Tushare HTTP API."""
    payload = {
        "api_name": api_name,
        "token": TUSHARE_TOKEN,
        "params": {
            "ts_code": ts_code,
            "start_date": start_date,
            "end_date": end_date,
        },
        "fields": fields,
    }
    req = urllib.request.Request(
        TUSHARE_API,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    return result

def save_csv(data, filepath, fields):
    """Save Tushare response to CSV."""
    items = data.get("data", {}).get("items", [])
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        for item in items:
            writer.writerow(item)
    return len(items)

def save_json(data, filepath, fields):
    """Save Tushare response to JSON."""
    items = data.get("data", {}).get("items", [])
    records = []
    for item in items:
        record = {}
        for i, field in enumerate(fields):
            record[field] = item[i]
        records.append(record)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    return len(records)

# === A股: 688981.SH (科创板) ===
print(f"Fetching A-share data (688981.SH) from {start_date} to {end_date}...")
a_fields = "ts_code,trade_date,open,high,low,close,vol,amount,pct_chg,change"
a_result = fetch_data("daily", "688981.SH", a_fields)

if a_result.get("code") != 0:
    print(f"A-share API error: {a_result.get('msg', 'unknown')}")
else:
    a_count = save_csv(a_result, "/Users/yingzhou/Desktop/ai_for_finance/data/smic_a_share.csv", a_fields.split(","))
    save_json(a_result, "/Users/yingzhou/Desktop/ai_for_finance/data/smic_a_share.json", a_fields.split(","))
    print(f"A-share: {a_count} records saved.")

# === 港股: 00981.HK ===
print(f"\nFetching H-share data (00981.HK) from {start_date} to {end_date}...")
h_fields = "ts_code,trade_date,open,high,low,close,vol,amount,pct_chg"
h_result = fetch_data("hk_daily", "00981.HK", h_fields)

if h_result.get("code") != 0:
    print(f"H-share API error: {h_result.get('msg', 'unknown')}")
    # Try alternative: maybe the code format is different
    print("Trying with 0981.HK...")
    h_result = fetch_data("hk_daily", "0981.HK", h_fields)
    if h_result.get("code") != 0:
        print(f"H-share API error (0981.HK): {h_result.get('msg', 'unknown')}")
    else:
        h_count = save_csv(h_result, "/Users/yingzhou/Desktop/ai_for_finance/data/smic_h_share.csv", h_fields.split(","))
        save_json(h_result, "/Users/yingzhou/Desktop/ai_for_finance/data/smic_h_share.json", h_fields.split(","))
        print(f"H-share: {h_count} records saved.")
else:
    h_count = save_csv(h_result, "/Users/yingzhou/Desktop/ai_for_finance/data/smic_h_share.csv", h_fields.split(","))
    save_json(h_result, "/Users/yingzhou/Desktop/ai_for_finance/data/smic_h_share.json", h_fields.split(","))
    print(f"H-share: {h_count} records saved.")

print("\nDone! Data saved to /Users/yingzhou/Desktop/ai_for_finance/data/")
