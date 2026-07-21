import numpy as np
import pandas as pd
import hashlib
from datetime import datetime, timedelta
from src.config import SOURCE_CATEGORIES, CITIES


def _city_seed(city_name):
    return int(hashlib.md5(city_name.encode()).hexdigest()[:8], 16)


def generate_enforcement_sites(city_name, num_sites=30):
    city = CITIES[city_name]
    np.random.seed(_city_seed(city_name))
    sites = []
    site_types = ["Industry", "Construction", "Waste Burning", "Diesel Generator", "Commercial Complex"]

    for i in range(num_sites):
        site_type = np.random.choice(site_types)
        lat = city["lat"] + np.random.uniform(-0.12, 0.12)
        lon = city["lon"] + np.random.uniform(-0.12, 0.12)

        site_types_emission = {
            "Industry": np.random.uniform(50, 200),
            "Construction": np.random.uniform(30, 150),
            "Waste Burning": np.random.uniform(80, 250),
            "Diesel Generator": np.random.uniform(40, 120),
            "Commercial Complex": np.random.uniform(20, 80),
        }
        estimated_emission = site_types_emission[site_type] * np.random.uniform(0.7, 1.3)

        violation_prob = np.random.uniform(0, 1)
        has_violation = violation_prob > 0.4

        sites.append({
            "Site_ID": f"{city_name[:3].upper()}-ENF-{i+1:03d}",
            "City": city_name,
            "Type": site_type,
            "Latitude": round(lat, 4),
            "Longitude": round(lon, 4),
            "Estimated_Emission_Tons": round(estimated_emission, 1),
            "Has_Violation": has_violation,
            "Violation_Severity": round(np.random.uniform(0, 1), 2) if has_violation else 0,
            "Last_Inspection_Days": int(np.random.randint(0, 365)),
            "Complaints_Received": int(np.random.poisson(2)),
            "Proximity_To_Residential_km": round(np.random.uniform(0.1, 3.0), 2),
        })

    return pd.DataFrame(sites)





def prioritize_enforcement(df_sites):
    df = df_sites.copy()
    df["Priority_Score"] = (
        df["Violation_Severity"] * 0.30 +
        df["Estimated_Emission_Tons"] / df["Estimated_Emission_Tons"].max() * 0.25 +
        (1 - df["Last_Inspection_Days"] / df["Last_Inspection_Days"].max()) * 0.20 +
        df["Complaints_Received"] / df["Complaints_Received"].max() * 0.15 +
        (1 - df["Proximity_To_Residential_km"] / df["Proximity_To_Residential_km"].max()) * 0.10
    )

    df["Priority_Level"] = pd.qcut(df["Priority_Score"], q=4,
                                   labels=["Low", "Medium", "High", "Critical"])

    df["Action_Recommendation"] = df.apply(lambda row: _recommend_action(row), axis=1)
    return df.sort_values("Priority_Score", ascending=False)


def _recommend_action(row):
    if row["Priority_Level"] == "Critical":
        if row["Type"] == "Industry":
            return "Immediate shutdown notice + show-cause notice. Deploy inspection team within 24 hrs."
        elif row["Type"] == "Construction":
            return "Stop-work order. Impose environmental compensation. Verify dust control measures."
        elif row["Type"] == "Waste Burning":
            return "File FIR. Deploy fire brigade to extinguish. Issue penalty under DPCC regulations."
        else:
            return "Issue urgent notice. Conduct surprise inspection within 48 hours."
    elif row["Priority_Level"] == "High":
        return f"Schedule inspection within 7 days. Issue compliance notice to {row['Type'].lower()} operator."
    elif row["Priority_Level"] == "Medium":
        return f"Send advisory to {row['Type'].lower()}. Schedule routine inspection within 30 days."
    else:
        return "No immediate action. Monitor and include in quarterly review."


def generate_action_report(df_prioritized, city_name):
    critical = df_prioritized[df_prioritized["Priority_Level"] == "Critical"]
    high = df_prioritized[df_prioritized["Priority_Level"] == "High"]

    report = {
        "city": city_name,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_sites": len(df_prioritized),
        "critical_sites": len(critical),
        "high_priority_sites": len(high),
        "top_actions": [],
    }

    for _, site in pd.concat([critical, high]).head(10).iterrows():
        report["top_actions"].append({
            "site_id": site["Site_ID"],
            "type": site["Type"],
            "priority": site["Priority_Level"],
            "estimated_emission": site["Estimated_Emission_Tons"],
            "last_inspection_days_ago": site["Last_Inspection_Days"],
            "action": site["Action_Recommendation"],
            "coordinates": (site["Latitude"], site["Longitude"]),
        })

    return report
