# Tampa Bay Buyer Sources & Methods

Research compiled Dec 9, 2026 (ET). Research only; no one was contacted.

## 1. Networking and online sources
- Tampa Bay Real Estate Investors Association (TBREIA): <https://tbreia.com> and Tampa REIA: <https://tampareia.com>, plus county-level investor associations and meetup groups.
- Public Facebook groups focused on Tampa Bay cash investors, wholesaling, and real estate investing.
- BiggerPockets Tampa–St. Petersburg–Clearwater forum: <https://www.biggerpockets.com/forums?location=tampa-st-petersburg-clearwater-metro-florida>.

## 2. Institutional / iBuyer reality check

  - **Opendoor / Offerpad:** buy in Tampa Bay but only through seller-facing or agent-referral flows; **not an assignment/wholesale channel.** (Opendoor entities show up as repeat buyers in the Hillsborough public-record sample.)
  - **Invitation Homes:** public acquisitions inbox is only for portfolio owners (50+ homes) or builders — not single deals.
  - **AMH:** has a broker portal (login required); **Progress, Tricon, FirstKey:** no public wholesale submission page found.
  - **Better "institutional-style" fits that DO take wholesale deals:** Covent Homes, Flowstate, Anchor Property Group, Hercules Estates, Deal Vault (see CSV).

-----

## 3. How to find recent cash buyers from public records (step-by-step)

**Key idea:** A cash buyer = recorded deed to an entity/person **with no mortgage recorded against that property at/after closing.** Property Appraiser sales files tell you *who bought, when, for how much* (fast, bulk). The Clerk's Official Records tell you *whether a mortgage followed* (slower, one at a time). Do PA first, then verify the best candidates at the Clerk. Then look up each LLC on Sunbiz (<https://search.sunbiz.org/Inquiry/CorporationSearch/ByName>) for the manager/registered agent and mailing address.

### Method A — Hillsborough: bulk "all sales" download (free, no login) ✅ I ran this

1.  Go to <https://downloads.hcpafl.org/> and download allsales_<date\>.zip (~70 MB; updated roughly quarterly — mine was 9/18/2026). It's an ASP.NET page, so the link triggers a postback; the script buyers_research/pull_hillsborough_buyers.py does this automatically.
2.  Unzip → allsales.dbf (680 MB; **too big for Excel** — use the script, Access, or a database tool). Layout: _Documentation on the same page / allsales.doc in the zip. Fields include S_DATE, S_AMT, GRANTOR (seller), GRANTEE (buyer), S_TYPE (WD = warranty deed), QU (Q = qualified arm's-length sale), VI (I = improved), DOC_NUM (Clerk instrument #), FOLIO.
3.  Filter: S_TYPE in (WD, FD), QU = Q, VI = I, price roughly $60k–$600k, S_DATE in last 6–9 months, GRANTEE contains LLC/INC/INVESTMENTS/HOLDINGS/BUYERS etc., then **exclude builders** (Lennar, Pulte, DR Horton…).
4.  Group by GRANTEE, count purchases. 3+ purchases in 6 months = active investor. Flag names with "Home Buyers," "Equity," "Property Solutions," etc.
5.  Verify cash/financed: take a DOC_NUM, search it in the Clerk (Method B) and look for a mortgage by the same buyer recorded the same day/week.
6.  Sunbiz → manager names + addresses; Google the name for phone/IG/website. Alternative (no code): HCPA Sales Search (<https://gis.hcpafl.org/PropertySearch/>) — filter by sale type/date; exports up to 1,000 records.

### Method B — Hillsborough Clerk Official Records (free, no login to search)

1.  <https://publicaccess.hillsclerk.com/ORIPublicAccess/customSearch.html> (accept the disclaimer).
2.  Choose **Name** (or "Instrument #" to pull a specific DOC_NUM). To find recent *deeds* by date: use Document Type = **DEED** and a recording-date range (keep ranges short, a few days — the system caps result size).
3.  Open a result → grantor / grantee / legal description / consideration. Images are free to view from 1964.
4.  For "cash" check: run a second search by **grantee name**, doc type **MORTGAGE (MTG)** with the same date range. No mortgage = cash (or private/hard-money loan recorded later — check again after 30–60 days).

### Method C — Pinellas

1.  **Bulk (free):** <https://www.pcpao.gov/tools-data/data-downloads/raw-database-files> — table RP_SALES_HISTORY (CSV): includes **GRANTEE, GRANTEE mailing address/city/state/zip**, GRANTOR, SALES_DATE, PRICE, qualified flag, parcel ID (STRAP). The buyer mailing address is a lead source for contact info (often registered-agent or investor's office). Excel limits apply — use CSV in Python/Power Query.
2.  **Clerk:** <https://officialrecords.mypinellasclerk.gov/search> — accept disclaimer → Doc Type = **Deed** → date range → search. Repeat with **Mortgage** to check for financing. Images 1957–present. (My automated check got a 403 — it may need a normal browser.)
3.  Advanced Search / Comparable Sales Search on pcpao.gov for quick filtered views.

### Method D — Pasco, Polk, Manatee (same approach)

  - **Pasco:** PA downloads <https://downloads.pascopa.com/> (weekly sales.zip; fields: parcel ID, sale date, price, vacant/improved, qualified code, book/page, deed type). Clerk: <https://www.pascoclerk.com/333/Pasco-County-Official-Records-Search> (images from 1990).
  - **Polk:** PA FTP <https://www.polkflpa.gov/FTPPage/ftpdefault.aspx> → AppraisalData → ftp_sales.zip (updated daily; layout: <https://polkflpa.gov/PCPA_FTP_DATA_HELP/FTP_SALESFileLayout.html>). Clerk: <https://www.polkclerkfl.gov/187/Public-Records-Searches/1000>.
  - **Manatee:** PA "CAMA Reports & Data" <https://www.manateepao.gov/cama-reports/> — "Current and Last Year's Sales" Excel files. Clerk: <https://records.manateeclerk.com/OfficialRecords/Search> (index 1978–present).
  - **Statewide fallback:** Florida DOR tax-roll files (NAL = owner/mailing address, SDF = sales): <https://floridarevenue.com/property/pages/dataportal.aspx> — files are by county (Hillsborough = code 39, Pinellas = 62; look up the other counties' codes in the DOR NAL/SDF Users Guide). NAL gives owner mailing addresses to join to buyer parcels.

### Tips

  - "Cash" can't be proven from PA data alone; confirm no mortgage at the Clerk.
  - Sale data lags recording by weeks (HCPA says it can take several weeks); my sample runs through Sep 2, 2026.
  - Many repeat LLC buyers are tax-cert/land-trust or institutional entities — screen out names you recognize and sanity check addresses/prices.
  - Mailing the buyer's registered address is a contact method of last resort; check TCPA/DNC rules before calling/texting any number you find. Nothing should be sent without your approval.

-----

## 4. Aggregate sample result: Hillsborough repeat entity buyers (Mar 1–Sep 2, 2026)

Pulled from the HCPA all-sales file (free). There were 1,028 qualified improved-property entity purchases between $60K and $600K after excluding builders, including 260 purchases by 45 entities with at least 3 buys.

Cash versus financed purchases were not verified, and Sunbiz principals were not looked up. Next steps: run the same filter for Pinellas RP_SALES_HISTORY, look up the top LLCs on Sunbiz, and check mortgages for the top buyers.
