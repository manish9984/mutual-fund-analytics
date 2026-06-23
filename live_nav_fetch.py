import os
import pandas as pd
import requests

# 1. डेटा सेव करने के लिए रास्ता (Path) तय करें
RAW_DATA_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# 2. जिन म्यूचुअल फंड्स का डेटा निकालना है उनके कोड्स की लिस्ट
schemes = {
    "125497": "hdfc_top_100_direct",
    "119551": "sbi_bluechip",
    "120503": "icici_bluechip",
    "118632": "nippon_large_cap",
    "119092": "axis_bluechip",
    "120841": "kotak_bluechip",
}


def fetch_and_save_nav(scheme_code, fund_name):
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    print(f"Fetching data for {fund_name} (Code: {scheme_code})...")

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()

            # JSON से सिर्फ 'nav' का इतिहास (history) बाहर निकालें
            nav_history = data.get("data", [])

            if nav_history:
                # इसे Pandas DataFrame में बदलें
                df = pd.DataFrame(nav_history)
                # फंड का नाम और कोड भी कॉलम्स में जोड़ दें ताकि पहचान रहे
                df["scheme_code"] = scheme_code
                df["scheme_name"] = data.get("meta", {}).get(
                    "scheme_name", fund_name
                )

                # CSV फ़ाइल के रूप में data/raw में सेव करें
                file_path = os.path.join(RAW_DATA_DIR, f"{fund_name}_raw.csv")
                df.to_csv(file_path, index=False)
                print(
                    f"✓ Saved successfully to {file_path}. Shape: {df.shape}"
                )
            else:
                print(f"✗ No data found for {fund_name}")
        else:
            print(f"✗ Failed to fetch {fund_name}. Status: {response.status_code}")
    except Exception as e:
        print(f"✗ Error occurred for {fund_name}: {e}")


# सभी फंड्स के लिए लूप चलाकर डेटा डाउनलोड करें
for code, name in schemes.items():
    fetch_and_save_nav(code, name)