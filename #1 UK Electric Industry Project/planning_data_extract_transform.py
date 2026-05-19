import requests
import pandas as pd

# -----------------------------
# Pull planning application data
# -----------------------------

url = "https://www.planning.data.gov.uk/entity.json"

params = {
    "dataset": "planning-application",
    "limit": 500
}

response = requests.get(url, params=params)

data = response.json()

entities = data["entities"]

# -----------------------------
# Create dataframe
# -----------------------------

df = pd.json_normalize(entities)

# -----------------------------
# Basic cleanup
# -----------------------------

df["description"] = (
    df["description"]
    .fillna("")
    .str.lower()
)

df["record_date"] = pd.to_datetime(
    df["entry-date"],
    errors="coerce"
)

df["decision_date"] = pd.to_datetime(
    df["decision-date"],
    errors="coerce"
)

# -----------------------------
# Rule-based enrichment
# -----------------------------

def contains_any(text, keywords):
    return any(keyword in text for keyword in keywords)

# House extension
house_extension_keywords = [
    "extension",
    "rear extension",
    "side extension",
    "single storey extension",
    "two storey extension"
]

# Loft conversion
loft_conversion_keywords = [
    "loft conversion",
    "roof conversion",
    "dormer"
]

# Cosmetic residential work
house_cosmetic_keywords = [
    "replacement windows",
    "new windows",
    "render",
    "cladding",
    "alterations",
    "renovation",
    "refurbishment"
]

# Driveway / dropped kerb
driveway_kerb_keywords = [
    "dropped kerb",
    "vehicular access",
    "driveway",
    "parking space",
    "new access"
]

# Solar / PV
solar_panel_keywords = [
    "pv",
    "solar",
    "photovoltaic"
]

# Tree removal
tree_removal_keywords = [
    "tree removal",
    "fell tree",
    "felling",
    "remove tree",
    "tree works"
]

# EV charging
ev_keywords = [
    "ev charger",
    "electric vehicle",
    "charging point",
    "car charger"
]

# Building conversion
building_conversion_keywords = [
    "conversion",
    "change of use",
    "convert",
    "subdivision"
]

# -----------------------------
# Apply enrichment rules
# -----------------------------

df["is_house_extension"] = df["description"].apply(
    lambda x: contains_any(x, house_extension_keywords)
)

df["is_loft_conversion"] = df["description"].apply(
    lambda x: contains_any(x, loft_conversion_keywords)
)

df["is_house_cosmetic"] = df["description"].apply(
    lambda x: contains_any(x, house_cosmetic_keywords)
)

df["is_driveway_kerb"] = df["description"].apply(
    lambda x: contains_any(x, driveway_kerb_keywords)
)

df["is_solar_panel"] = df["description"].apply(
    lambda x: contains_any(x, solar_panel_keywords)
)

df["is_tree_removal"] = df["description"].apply(
    lambda x: contains_any(x, tree_removal_keywords)
)

df["is_ev"] = df["description"].apply(
    lambda x: contains_any(x, ev_keywords)
)

df["is_building_conversion"] = df["description"].apply(
    lambda x: contains_any(x, building_conversion_keywords)
)

# -----------------------------
# Final selected columns
# -----------------------------

final_df = df[
    [
        "record_date",
        "decision_date",
        "description",
        "is_house_extension",
        "is_loft_conversion",
        "is_house_cosmetic",
        "is_driveway_kerb",
        "is_solar_panel",
        "is_tree_removal",
        "is_ev",
        "is_building_conversion"
    ]
]

# -----------------------------
# Preview
# -----------------------------

print(final_df.head(20))

# ---------------------------------------
# Save to CSV locally (testing for now)
# ---------------------------------------

final_df.to_csv("planning_applications_enriched.csv", index=False)