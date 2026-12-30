# AI Real Estate Deal-Sourcing & Underwriting Bot

**Tools:** Grok Bot, Python, Google Sheets  
**Role of this repo:** Public, privacy-safe view of the research, screening, and underwriting workflow.

This project is an automated research pipeline for Florida wholesale-style deal screening. It collects public listing and county data, matches listings to property-appraiser records, estimates after-repair value (ARV) from comparable sales, and writes underwriting outputs into a 6-tab tracker.

The work documented here is **research, automation, screening, and underwriting**. It does **not** include closed deals, offers sent, or seller outreach.

## Markets

Weekly screening covered eight Florida markets:

| Market | County used for parcel / sales checks |
| --- | --- |
| Tampa | Hillsborough |
| St. Petersburg | Pinellas |
| New Port Richey | Pasco |
| Lakeland | Polk |
| Jacksonville | Duval |
| Orlando | Orange |
| Ocala | Marion |
| Cape Coral | Lee |

## Architecture

```
Zillow FSBO listings
        │
        ▼
Address normalize + county parcel match
        │
        ▼
County property-appraiser attributes
(year built, sqft, use code, sales history)
        │
        ▼
Comparable sales → ARV
        │
        ▼
Tiered repairs + MAO
MAO = 70% × ARV − repairs − $10,000 fee
        │
        ▼
Shortlist / Maybe / Drop  →  6-tab underwriting workbook
```

1. **Listing pull.** Weekly automated Zillow FSBO screening started from **200+** initial listings and typically reviewed **~160–180 listings per week**.
2. **County verification.** Listings were checked against Florida county property-appraiser records and comparable sales. Tampa/Hillsborough uses the Hillsborough County Property Appraiser bulk files; the other seven markets use the county loaders in `src/fsbo_fl/`.
3. **Underwriting.** ARV is estimated from qualified nearby sales. Repairs are tiered by age and condition proxies (about $25 / $40 / $60 per sq ft, with a long-held bump). Maximum allowable offer:

   `MAO = 70% × ARV − tiered repairs − $10,000 fee`

4. **Tracker.** Results feed a 6-tab workbook: Dashboard, Leads & Offers, Under Contract, Cash Buyers, Deal Analyzer, and Settings. `src/tracker/build_tracker.py` generates that workbook as a standalone Excel file. The live workflow used the same 6-tab model in Google Sheets.

## Verified outputs

These counts are the published research outputs for this project:

| Output | Count |
| --- | --- |
| Qualifying FSBO leads | 15 |
| Foreclosure / tax-deed leads | 67 |
| Tampa Bay cash buyers | 52 |
| ZIP-code market screen | 133 ZIPs |

Supporting methodology (research only; no one was contacted):

- [`docs/Tampa_Market_Research.md`](docs/Tampa_Market_Research.md) — Tampa Bay ZIP ranking, public lead sources, and Florida wholesaling / texting notes
- [`docs/Tampa_Buyer_Sources.md`](docs/Tampa_Buyer_Sources.md) — how cash buyers were identified from public records
- [`docs/schemas.txt`](docs/schemas.txt) — column schemas only; no live data rows

## Repository layout

```
01-real-estate-deal-sourcing-bot/
├── README.md
├── requirements.txt
├── docs/
├── sample_data/          # synthetic CSVs matching schemas.txt
└── src/
    ├── tracker/          # standalone 6-tab workbook builder
    ├── buyers_research/  # Hillsborough sales pull + buyer CSV writer
    ├── fsbo_fl/          # 7-county loaders, match, comps, screen
    ├── fsbo_screen/      # Tampa / Hillsborough FSBO screen
    └── weekly_example/   # weekly re-screen example
```

## What is not in this public repo

- County property-appraiser **bulk downloads** (large files that include owner names and mailing addresses)
- Live Zillow listing dumps, weekly screen CSVs, and the populated Google Sheet
- Any real homeowner names, street addresses, buyer emails/phones, or credentials

The county loaders (`src/fsbo_fl/load_*.py`, Orange GIS helpers, and the Hillsborough sales/parcel prep scripts) **expect those external county files** under a local `raw/` folder. They will not run from this repository alone.

`src/tracker/build_tracker.py` **does** run standalone and writes the 6-tab Excel workbook with clearly labeled example rows (555 phone numbers and fictional names).

Property-specific manual override notes from the private working copy were removed. Public screening uses the documented rules (price cap, parcel match, use-code excludes, comps, ARV, repairs, and MAO).

## Run the standalone tracker

```bash
cd 01-real-estate-deal-sourcing-bot
python3 -m pip install -r requirements.txt
python3 src/tracker/build_tracker.py
# optional:
python3 src/tracker/build_tracker.py --output /tmp/Wholesaling_Deal_Tracker.xlsx
```

Default output: `outputs/Wholesaling_Deal_Tracker.xlsx` (gitignored).

## Sample data

[`sample_data/`](sample_data/) contains small **synthetic/anonymized** CSVs with the exact headers from `docs/schemas.txt`. Use them to inspect the schema. Do not treat them as market results.
