import requests
import pandas as pd
import time
import re

TARGET_RECORDS = 2000
LIMIT = 100

def clean_text(text):
    if not text:
        return ""

    text = str(text)

    text = re.sub(r'\s+', ' ', text)
    text = text.replace('\n', ' ')
    text = text.replace('\r', ' ')
    text = text.strip()

    return text[:1000]


records = []
skip = 0

print("Downloading medicine data from OpenFDA...")

while len(records) < TARGET_RECORDS:

    url = f"https://api.fda.gov/drug/label.json?limit={LIMIT}&skip={skip}"

    try:
        response = requests.get(url, timeout=30)

        if response.status_code != 200:
            print(f"Stopped at skip={skip}")
            break

        data = response.json()

        if "results" not in data:
            break

        for item in data["results"]:

            openfda = item.get("openfda", {})

            medicine_name = ", ".join(
                openfda.get("brand_name", [])
            )

            generic_name = ", ".join(
                openfda.get("generic_name", [])
            )

            dosage = clean_text(
                " ".join(item.get("dosage_and_administration", []))
            )

            usage = clean_text(
                " ".join(item.get("indications_and_usage", []))
            )

            side_effects = clean_text(
                " ".join(item.get("adverse_reactions", []))
            )

            precautions = clean_text(
                " ".join(item.get("warnings", []))
            )

            when_to_take = dosage

            if medicine_name == "" and generic_name == "":
                continue

            records.append({
                "Medicine Name": medicine_name,
                "Generic Name": generic_name,
                "Dosage": dosage,
                "Usage/Purpose": usage,
                "Side Effects": side_effects,
                "Precautions": precautions,
                "When to Take the Medicine": when_to_take
            })

            if len(records) >= TARGET_RECORDS:
                break

        skip += LIMIT

        print(f"Collected: {len(records)}")

        time.sleep(0.3)

    except Exception as e:
        print("Error:", e)
        break

print("\nCreating DataFrame...")

df = pd.DataFrame(records)

# Remove empty medicine names
df = df[
    (df["Medicine Name"] != "") |
    (df["Generic Name"] != "")
]

# Remove duplicates
df = df.drop_duplicates(
    subset=["Medicine Name", "Generic Name"]
)

# Fill missing values
df = df.fillna("")

# Optional: keep only rows with at least some useful information
df = df[
    (df["Usage/Purpose"] != "") |
    (df["Dosage"] != "")
]

# Limit to 2000 rows
df = df.head(TARGET_RECORDS)

output_file = "real_medicine_dataset_2000.csv"

df.to_csv(output_file, index=False, encoding="utf-8-sig")

print("\nDone!")
print("Rows:", len(df))
print("File:", output_file)

print("\nSample:")
print(df.head())