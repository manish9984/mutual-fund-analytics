import glob
import os
import pandas as pd

# डेटा का रास्ता तय करें
RAW_DATA_DIR = os.path.join("Data", "raw")

# अगर 'Data' फोल्डर छोटे अक्षरों में 'data' है तो उसे संभालें
if not os.path.exists(RAW_DATA_DIR):
    RAW_DATA_DIR = os.path.join("data", "raw")

# 1. raw फोल्डर की सभी CSV फाइलों को ढूंढें
csv_files = glob.glob(os.path.join(RAW_DATA_DIR, "*.csv"))

print(f"==================================================")
print(f"--- Found {len(csv_files)} CSV files in raw folder ---")
print(f"==================================================\n")

# 2. हर फ़ाइल को लोड करके उसका Shape, Dtypes और Head देखना
for file in csv_files:
    file_name = os.path.basename(file)
    print(f"--------------------------------------------------")
    print(f"📄 Analyzing File: {file_name}")
    print(f"--------------------------------------------------")

    try:
        df = pd.read_csv(file)

        # 1. Shape (कितने रोज़ और कॉलम्स हैं)
        print(f"1. Shape: {df.shape} (Rows, Columns)")

        # 2. Dtypes (डेटा टाइप्स)
        print(f"\n2. Data Types:")
        print(df.dtypes)

        # 3. Head (शुरुआती 3 लाइन्स)
        print(f"\n3. First 3 Rows:")
        print(df.head(3))

        # मिसिंग वैल्यूज (Anomalies) चेक करना
        missing_values = df.isnull().sum()
        total_missing = missing_values.sum()
        if total_missing > 0:
            print(f"\n⚠️ ANOMALY WARNING: मिसिंग वैल्यूज मिली हैं!")
            print(missing_values[missing_values > 0])
        else:
            print(f"\n✓ Data Quality Check: No missing values found.")

    except Exception as e:
        print(f"✗ Error reading {file_name}: {e}")
    print("\n" + "=" * 50 + "\n")

# 3. फंड मास्टर और वैलिडेशन (Data Quality Summary)
master_path = os.path.join(RAW_DATA_DIR, "fund_master.csv")
history_path = os.path.join(RAW_DATA_DIR, "nav_history.csv")

# अगर आपके पास ये फाइल्स मौजूद हैं तो ये ब्लॉक चलेगा
if os.path.exists(master_path):
    print("📋 [EXPLORING FUND MASTER]")
    master_df = pd.read_csv(master_path)

    # यूनीक चीजें देखना (अगर कॉलम मौजूद हैं)
    for col in ["fund_house", "category", "sub_category", "risk_grade"]:
        if col in master_df.columns:
            print(f"• Unique {col}: {master_df[col].nunique()}")
            if master_df[col].nunique() < 10:  # अगर कम कैटेगरीज हैं तो नाम प्रिंट करें
                print(f"  Values: {master_df[col].unique()}")

    # वैलिडेशन: क्या मास्टर के सारे कोड्स इतिहास में हैं?
    if os.path.exists(history_path) and "amfi_code" in master_df.columns:
        history_df = pd.read_csv(history_path)
        if "amfi_code" in history_df.columns:
            master_codes = set(master_df["amfi_code"])
            history_codes = set(history_df["amfi_code"])

            missing_in_history = master_codes - history_codes
            print(f"\n🔍 [DATA QUALITY SUMMARY]")
            if len(missing_in_history) == 0:
                print(
                    "✓ Perfect Validation: Every AMFI code in fund_master exists in nav_history."
                )
            else:
                print(
                    f"⚠️ MISMATCH: {len(missing_in_history)} codes from master are missing in nav_history!"
                )