# Tampa Bay Wholesaling Research (Hillsborough, Pinellas, Pasco, Polk, Manatee)

Prepared for Ariella Yavno | Pulled Dec 9, 2026 (ET) | Research only. No one was contacted. Not legal advice.

## How to read the numbers

  - **Where the zip data comes from.** Median sale price, days to contract, months of supply, closings, % sold above list and % price cuts are **Redfin figures for September 2026**, read through floridahousingdata.com (it labels its source as Redfin; Zillow ZHVI and Realtor.com asking prices also appear on those pages). Redfin's own zip pages blocked my fetch, so I did not pull them directly. Example page: <https://floridahousingdata.com/explorer/33604/>. Redfin Data Center (downloadable): <https://www.redfin.com/blog/data.center/>
  - **Median year built, vacancy rate, renter share** come from the Census ACS 2020-2024 5-year estimates, via the Census Reporter API, e.g. <https://api.censusreporter.org/1.0/data/show/latest?table_ids=B25035,B25002,B25003&geo_ids=86000US33604>. ACS vacancy **includes seasonal homes**, so it overstates distress in snowbird areas (Hudson, Holiday, Bradenton).
  - **Single-month data is noisy.** A zip with 30 to 60 closings can swing 20%+ YoY. Treat big YoY jumps (e.g., 33617 +33.6%) as noise.
  - **Sources disagree on days on market.** One aggregator showed 33619 at 35, 59, 63 and 85 days depending on the window and definition (<https://lotvox.com/tampa/zip/33619>, <https://offerbacked.com/market/33619>, <https://floridahousingdata.com/explorer/33619/>). I used one consistent source (Redfin via floridahousingdata) for ranking, and I did not use Lotvox's own "investor score".
  - **Investor/cash share by zip is NOT publicly available** from anything I could access. What exists is metro-level (Realtor.com) and county-recorder deed counts for a handful of top zips (Realinvestflow). Where it's missing, the CSV says so.
  - **The ranking score is my own composite**, not a published index. Points for: price band ($200K to $350K best), older housing stock, fast days to contract, lower months of supply, closing volume, share of listings with price cuts (motivated-seller proxy), ACS vacancy, and a +10 bonus if recorder data shows heavy investor activity. Treat it as a screening tool.

-----

## 1. Hot zip ranking (top 15)

Full columns, reasons and per-zip source links are in Tampa_Hot_Zips.csv. Prices are Sep 2026 median sale price. DOM = median days to go under contract.

| **#** | **Zip** | **Area (county)** | **Median sale** | **DOM** | **Mo. supply** | **Closings (Sep)** | **Median yr built** | **One-line reason** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 33604 | Tampa / Seminole Hts (Hillsborough) | $350K | 63 | 5.2 | 143 | 1963 | Older stock, high volume; flippers actively work it (~3% of working-flipper activity per Realinvestflow). |
| 2 | 34668 | Port Richey (Pasco) | $244K | 62 | 5.8 | 222 | 1980 | #1 zip in the Tampa MSA for investor deals: 53 buys + 22 flips May-Jun 2026, median investor buy $165,000. |
| 3 | 33714 | N. St. Pete (Pinellas) | $325K | 49 | 4.5 | 67 | 1968 | 1960s bungalows, 49 days, tight supply: quick exits. |
| 4 | 34205 | Bradenton (Manatee) | $299K | 55 | 5.6 | 104 | 1972 | Only Manatee zip that clears the screen; median price -8.9% YoY, so price carefully. |
| 5 | 34652 | New Port Richey (Pasco) | $236K | 80 | 7.3 | 168 | 1976 | Cheapest high-volume zip; investors buy at ~$130K median. Slower exits (80 days). |
| 6 | 34653 | New Port Richey (Pasco) | $245K | 50 | 3.9 | 143 | 1983 | Same price band as 34652 but faster (50 days, 3.9 mo supply). |
| 7 | 33778 | Largo (Pinellas) | $335K | 50 | 3.1 | 62 | 1978 | Tightest supply in the list; thinner buyer pool. |
| 8 | 33617 | Tampa / Temple Terrace (Hillsborough) | $347K | 54 | 5.0 | 116 | 1979 | 34% of listings price-cut; 116 closings. YoY figure is noise. |
| 9 | 33853 | Lake Wales (Polk) | $247K | 50 | 3.7 | 69 | 1976 | Cheap and fast, in Polk, the highest-foreclosure-rate large metro (ATTOM). Closings -21.6% YoY. |
| 10 | 33803 | Lakeland (Polk) | $301K | 62 | 5.0 | 88 | 1973 | Core Polk target; Lakeland metro has the worst foreclosure rate among large metros (ATTOM). |
| 11 | 33709 | Kenneth City / St. Pete (Pinellas) | $244K | 70 | 6.2 | 100 | 1971 | Lowest-priced Pinellas zip in the list; moderate speed. |
| 12 | 33605 | Ybor / East Tampa (Hillsborough) | $279K | 57 | 7.8 | 57 | 1966 | 35% price cuts, 60% renters (absentee-heavy), but soft: inventory +40% YoY. |
| 13 | 33563 | Plant City (Hillsborough) | $291K | 52 | 3.2 | 69 | 1981 | Closings +40.8% YoY, tight supply. |
| 14 | 33782 | Pinellas Park (Pinellas) | $313K | 65 | 3.9 | 94 | 1978 | Mid-price ranch stock; closings +17.5% YoY. |
| 15 | 33612 | North Tampa (Hillsborough) | $325K | 56 | 6.7 | 89 | 1974 | 63% renters (landlord exits), but inventory +93% YoY gives buyers leverage. |

**Next tier (in the CSV):** 34684 Palm Harbor, 34667 Hudson (59 investor buys + 9 flips, median buy $160,000, but 89 days to contract), 34690 Holiday (42% price cuts, only 42 closings).

**Caveats**

  - Pasco is overweighted because Pasco has the cheapest older stock and the most recorded investor activity. Hillsborough 33604/33617/33612/33605/33563 and Pinellas 33714/33778/33709/33782 give you more mid-price inventory.
  - The adjacent **Hernando County** zips 34608, 34609, 34613 and 34614 (Spring Hill / Weeki Wachee) are among the busiest investor zips in the MSA (Realinvestflow). Hernando wasn't in your five counties, but it's a natural add-on.
  - Distress mix by zip (foreclosure/tax-delinquency rate per zip) is not publicly available at zip level without paid data. I used price-cut share and vacancy as weak proxies only.

### Investor and wholesale-specific data points (Tampa MSA)

| **Fact** | **Figure** | **Source** |
| --- | --- | --- |
| Investor share of buyers, H1 2026 | 10.9% (2,999 purchases), median investor purchase $280,000, 23.3% below market median | Realtor.com, <https://www.realtor.com/research/investor-report-october-2026/\> |
| Investors paying all cash (national) | 55.5% of investor purchases vs 30.0% market-wide, H1 2026 | same |
| City of Tampa investor purchases, last 6 months | 275+, median investor price $304K, all-cash share 53% | T1F, <https://market.t1f.com/market/fl/tampa\> |
| Flipper exits (MSA, May-Jun 2026) | Median exit: built 1975, 1,404 sq ft, sold $320,000; 141-day median hold; 45.1% median gross margin | Realinvestflow, <https://realinvestflow.com/tampa/\> |
| Flip resales vs a year ago | 466 resales vs 771 (-40%); 820 flipper purchases vs 941 | same |
| Recorded wholesale assignments | Only 10 surfaced on recorded deeds (a floor) vs 26 a year ago; median spread $35,000 vs $28,888 | same (assignments only show if they touch a recorded deed) |
| Share of flip exits by county | Pinellas 36.5%, Hillsborough 30.9%, Pasco 23.6%, Hernando 9.0% | same |
| Foreclosure pace | Hillsborough: 104 sales scheduled over next 30 days (#1 of 67 FL counties); Pinellas: 56 (#10) | Goliath, <https://goliathdata.com/foreclosures/florida/hillsborough-county\> and <https://goliathdata.com/foreclosures/florida/pinellas-county\> |

**Takeaway:** buyers are still buying but exits are slowing (flip resales -40%), so price your assignments to a buyer's real exit, not a hopeful ARV. I could not find Polk or Manatee county-level investor-share data.

-----

## 2. Motivated-seller lead sources by county

**Legend:** FREE = no login/fee to search. BULK = downloadable file. PAID = subscription. "Not verified" = I found the link by search but did not open it.

**Tax deed / foreclosure caveat:** Tax deed and foreclosure-auction properties are already on the courthouse steps. Owners often can still redeem (tax deeds) or have little time left (foreclosure). The earlier you catch them, the better: lis pendens filings, tax-delinquent lists and probate are upstream of the auction.

### Hillsborough

| **Lead type** | **Source** | **Cost / format** |
| --- | --- | --- |
| Tax certificates / delinquent | Tax Collector: <https://www.hillstaxfl.gov/records-search/tax-certificate-search/\> and <https://www.hillstaxfl.gov/taxes/real-estate-tax/delinquent-property-tax/\> . Advertised list is published each May via LienHub; the 2026 sale was May 30, so the next list is May 2027. | FREE search; list posted once a year |
| Tax deeds | Clerk: <https://hillsclerk.com/taxdeeds\> . Sales Thursdays 10:00 AM at <https://hillsborough.realtaxdeed.com\> . Lands-available list: <https://pubrec6.hillsclerk.com/PAV/hillsboroughKWSearch.aspx?appname=TDLISTOFLANDS\&cqnum=285\> | FREE to view; registration + deposit to bid |
| Foreclosure auctions | Clerk: <https://www.hillsclerk.com/court-services/foreclosure-sales\> ; auctions weekdays 10:00 AM at <https://hillsborough.realforeclose.com\> | FREE to view (item list loads dynamically; my script was blocked by the site, see Section 3) |
| Lis pendens | Official Records search: <https://pubrec6.hillsclerk.com/ORIPublicAccess/customSearch.html\> . Choose Document Type "(LP) LIS PENDENS", set a date range, export CSV (not "RELLP", which is a release). | FREE; CSV export (per <https://countypull.com/how-to-pull/lis-pendens/fl/hillsborough-county\>) |
| Probate | **Daily probate-filing CSVs, ~30 days retained:** <https://publicrec.hillsclerk.com/Probate/dailyfilings/\> . Case lookup: <https://hover.hillsclerk.com/html/case/casesearch.html\> | FREE; BULK. Best free probate source I found. |
| Code enforcement | County: <https://hcfl.gov/residents/property-owners-and-renters/code-violations/search-code-violation-cases\> . City of Tampa: <https://aca-prod.accela.com/TAMPA/Cap/CapHome.aspx?TabName=Home\&module=Enforcement\> | FREE, search by address/case; no bulk download found |
| Vacant/absentee | Property Appraiser public downloads: <https://downloads.hcpafl.org/\> (current parcel zip ~149 MB, includes owner + mailing address). Also <https://hcpafl-hillsborough.hub.arcgis.com/datasets/hcpa-parcels-all\> | FREE; BULK. Absentee = mailing address ≠ site address (you do the match). |

### Pinellas

| **Lead type** | **Source** | **Cost / format** |
| --- | --- | --- |
| Tax certificates | Tax Collector: <https://www.pinellastaxcollector.gov/property-tax/tax-certificate-and-tax-deed/\> ; advertised list via LienHub (<https://lienhub.com/county/pinellas/certsale/main\>) | FREE |
| Tax deeds | Clerk realTDM: <https://taxdeedsales.mypinellasclerk.org/\> ; auctions via <https://pinellas.realtaxdeed.com\> | FREE to view; registration to bid |
| Foreclosure auctions | <https://pinellas.realforeclose.com\> (weekdays 10:00 AM; 5% deposit) | FREE to view |
| Lis pendens / official records | <https://officialrecords.mypinellasclerk.gov/search\> (select "Lis Pendens") | FREE |
| Probate | Case documents are **not free online**: require a paid registered-user account or a clerk terminal: <https://www.mypinellasclerk.gov/Home/Probate-Mental-Health\> . I found no free daily probate list. | PAID / in person |
| Code enforcement | Pinellas County Accela: <https://aca-prod.accela.com/PINELLAS/Cap/CapHome.aspx?TabName=Home\&module=Enforcement\> . St. Petersburg: <https://stpe-egov.aspgov.com/Click2GovCE/casesearch.html\> and GIS layer <https://egis.stpete.org/arcgis/rest/services/ServicesDOTS/Codes/MapServer/0\> . Clearwater active cases GIS layer: <https://gis.myclearwater.com/arcgis/rest/services/ProChamps/CodeViolations_WGS84/MapServer/0\> | FREE; the two GIS layers are queryable in bulk |
| Vacant/absentee | Property Appraiser raw files: <https://www.pcpao.gov/tools-data/data-downloads/raw-database-files\> (CSV/JSON/Excel/XML; RP_PROPERTY_INFO has owners, year built, values) | FREE; BULK |

### Pasco

| **Lead type** | **Source** | **Cost / format** |
| --- | --- | --- |
| Tax certificates / deeds | Tax Collector: <https://www.pascotaxes.com/\> (tax deed application info: <https://www.pascotaxes.com/taxes/tax-information/delinquent-real-estate-taxes/tax-certificate/tax-deed-application-general-information/\> ). Clerk tax deed info: <https://app.pascoclerk.com/public-sup-svcs-tax-deed-info.asp\> ; auctions <https://pasco.realtaxdeed.com\> | FREE to view |
| Foreclosure auctions | <https://pasco.realforeclose.com\> ; Clerk page <https://www.pascoclerk.com/648/Online-Property-Auctions-and-Sales\> | FREE to view |
| Lis pendens | <https://www.pascoclerk.com/333/Pasco-County-Official-Records-Search\> | FREE |
| Probate | Not verified. Start at the Clerk site <https://www.pascoclerk.com\> | Unknown |
| Code enforcement | <https://aca-prod.accela.com/PASCO/Cap/CapHome.aspx?module=Enforcement\> | FREE, search only |
| Vacant/absentee | <https://downloads.pascopa.com/\> : weekly CSVs (parcel.zip, owners.zip, site_addresses.zip, sales.zip) + parcel_summary.xlsx (78 MB, updated Dec 6, 2026) | FREE; BULK |

### Polk

| **Lead type** | **Source** | **Cost / format** |
| --- | --- | --- |
| Tax certificates | Tax Collector: <https://www.polktaxes.com/services/delinquency-and-tax-sale-information/\> ; certificate sale site per search: polkfl.realtaxlien.com (not opened) | FREE |
| Tax deeds | Clerk: <https://polkclerkfl.gov/189/Tax-Deeds\> ; auctions <https://polk.realtaxdeed.com\> | FREE to view |
| Foreclosure auctions | <https://polk.realforeclose.com\> | FREE to view |
| Lis pendens | <https://polkclerkfl.gov/184/Official-Records\> | FREE |
| Probate | Not verified. Start at <https://polkclerkfl.gov\> | Unknown |
| Code enforcement | <https://aca-prod.accela.com/POLKCO/Cap/CapHome.aspx?TabName=Home\&module=Enforcement\> | FREE, search only |
| Vacant/absentee | Property Appraiser: <https://polkpa.org/downloads/DataFiles.aspx\> ; ftp_owner.zip in <https://www.polkflpa.gov/FTPPage/ftpdefault.aspx?url=%5CAppraisalData\> (updated daily; has full mailing-address fields) | FREE; BULK. (The site returned an access-denied page to my script, so open it in a browser.) |

### Manatee

| **Lead type** | **Source** | **Cost / format** |
| --- | --- | --- |
| Tax certificates | Tax Collector: <https://www.taxcollector.com/\> (2026 sale was May 28, per <https://wiki.auctionblock.org/counties/manatee-fl\>; not primary) | FREE |
| Tax deeds / foreclosures | Clerk <https://www.manateeclerk.com\> ; auction site <https://manatee.realforeclose.com\> (tax deed vs foreclosure calendars: not verified) | FREE to view |
| Lis pendens | <https://records.manateeclerk.com/OfficialRecords/Search\> (party search, filter by instrument type and date) | FREE |
| Probate | Not verified. Start at <https://www.manateeclerk.com\> | Unknown |
| Code enforcement | <https://www.mymanatee.org/services-and-amenities/service-listing/service-details/search-accela-code-enforcement-records\> | FREE, search only |
| Vacant/absentee | <https://www.manateepao.gov/cama-reports/\> : Comprehensive CAMA file (manatee_ccdf.csv; ~50-60 MB zipped), updated nightly | FREE; BULK |

### Best free sources, in order

1.  **Hillsborough daily probate CSVs** (only free bulk probate list I found).
2.  **Property Appraiser bulk files** in all five counties (Hillsborough, Pinellas, Pasco, Polk, Manatee): filter mailing ≠ site address, older year built, and long ownership.
3.  **Lis pendens exports** (Hillsborough has CSV export): the earliest foreclosure signal.
4.  **Code enforcement GIS layers** (St. Pete, Clearwater): queryable in bulk.
5.  Tax deed / foreclosure calendars, as a last-chance list (see Section 3).

### Paid tools (public prices)

| **Tool** | **Price** | **Notes / source** |
| --- | --- | --- |
| PropStream | Essentials $99/mo, Pro $199/mo, Elite $699/mo (annual: $81/$165/$583 per mo). Skip trace 12¢/contact on Essentials; Connect add-on $30/mo (free skip tracing + dialing); postcards from 57¢; 7-day trial with 50 free leads | Per-unit prices from <https://www.propstream.com/pricing\> ; plan prices from a third-party review (competitor-published): <https://www.propertyreach.com/blog/propstream-pricing/\> (not shown on PropStream's rendered page) |
| BatchLeads | Growth $119/mo (10k leads), Professional $349/mo (35k), Scale $749/mo (75k); phones/emails included on every plan; extra imports 4¢ | <https://batchleads.io/pricing\> |
| DealMachine | Basic $99/user/mo (10,000 data credits), Pro $149/user/mo (20,000), Scale $599/mo (100k records, 10 seats); reveal contact = 1 credit; 4x6 postcard $0.75 (Basic) | <https://www.dealmachine.com/blog/how-dealmachine-pricing-works\> , <https://www.dealmachine.com/pricing\> |

### Skip tracing (getting phone numbers)

  - **County data has owner names and mailing addresses only, not phones.** No free official source gives phone numbers.
  - **Tracerfy** (<https://www.tracerfy.com/pricing>): $0.02 per successful trace (you supply name + address); $0.04 address-only; $0.30 enhanced; misses are free; **DNC / TCPA-litigator scrub $0.02 per phone**; phone line-type + DNC/TCPA risk flags $0.10 per hit. $20 minimum starting balance suggested.
  - **PropStream:** 12¢/contact, or free with Connect ($30/mo) or Pro. **BatchLeads / DealMachine:** contacts included in plan credits (see above).
  - **Others, from search summaries (secondary, not opened):** REISkip $0.15 per match with a 50-match minimum; BatchData starts at $2,000/mo (<https://batchdata.io/pricing>, <https://skipmatch.com/guides/batchdata-vs-reiskip-vs-tracerfy-skip-tracing>).
  - **Practical budget (from the prices above):** skip-tracing 1,000 owners ≈ $20 at Tracerfy's normal-trace rate if every record hits (hits only are charged); a DNC/TCPA scrub of 1,000 phones ≈ $20. Match rates vary and I have no verified hit-rate figure, so don't count on 100%.

-----

## 3. Starter lead sample

**File:** Tampa_Starter_Leads.csv (67 rows, pulled Dec 9, 2026).

**What's in it**

  - **32 foreclosure auctions** (Hillsborough and Pinellas), sales Dec 15, 2026 to Jan 7, 2027. I kept only single-family/townhouse/mobile-type properties where the final judgment is 15% to 90% of the county appraiser's market value, and dropped HOA-filed and tiny-judgment cases (where a senior mortgage usually survives). Columns: address, sale date, judgment, market value, property details, owner occupancy per source. Source listing: Goliath (a third-party aggregator of county sale calendars): <https://goliathdata.com/foreclosures/florida/hillsborough-county> and <https://goliathdata.com/foreclosures/florida/pinellas-county> . Official calendars: <https://hillsborough.realforeclose.com> , <https://pinellas.realforeclose.com> . Goliath says its coverage is partial, so it can miss sales.
  - 2 Hillsborough foreclosures with case numbers from published legal notices (individual property details omitted).
  - **33 tax deed lots still marked "Scheduled"**: Hillsborough Dec 10 (3) and Dec 17 (6); Pinellas Dec 16 (24). Includes case/parcel number, opening bid and assessed value. Source: SaleRolls (third-party mirror of the clerk lists): <https://salerolls.com/florida/hillsborough-county/tax-deed-sale-2026-12-17> , .../tax-deed-sale-2026-12-10 , <https://salerolls.com/florida/pinellas-county/tax-deed-sale-2026-12-16> . Official: <https://hillsborough.realtaxdeed.com> and <https://taxdeedsales.mypinellasclerk.org/> . Property type isn't listed, so check the Property Appraiser. Pinellas page showed 25 scheduled; my parser captured 24.

**Limits to know**

  - **I couldn't pull straight from the official auction sites.** realforeclose.com / realtaxdeed.com return 403 to scripts, and the page loads its item list dynamically, so I used the aggregators above. Verify each lead on the official site, since sales are redeemed, postponed or cancelled constantly (e.g., 10 of 16 Hillsborough Dec 17 tax-deed lots were already redeemed).
  - Owner names are masked at the source, so none are in the file. Foreclosure rows without a case number say "search address at county Clerk."
  - Pasco, Polk and Manatee are not in the sample.
  - No phone numbers are included. Skip tracing would be a separate step.

-----

## 4. Florida wholesaling rules and texting compliance

*General information, not legal advice. Have a Florida real estate attorney review your contracts and text workflow.*

### Wholesaling and licensing

  - **No wholesaling-specific Florida statute** (no registration, disclosure form or equitable-interest rule) and I found **no 2025-2026 bill that created one**. Bills that moved targeted the Real Estate Commission itself (2025 CS/SB 110 passed the House, then died; 2026 CS/HB 607 died in committee on Mar 13, 2026). Source: <https://frontporchoffers.com/research/wholesaler-laws/florida/> (commercial summary that links the statutes; I confirmed 475.43 and 501.1377 directly in the 2026 statutes).
  - **Licensing risk lives in Chapter 475.** A "broker" includes anyone who, for another and for compensation, sells or negotiates the sale of real property or procures buyers/sellers. The definition of real estate also mentions assignments (Fla. Stat. 475.01). Selling your **own** property is exempt (475.011). Unlicensed brokerage is a third-degree felony (475.42).
  - **Presumption you should know:** if you advertise or sell real estate **whose title is not in your name**, you are *presumed* to be acting as a broker and carry the burden to prove otherwise; contracts/options not based on **substantial consideration** can be void for this purpose, but unconditional contracts to purchase and options backed by substantial non-refundable consideration are excepted. Statute text: <https://www.flsenate.gov/Laws/Statutes/2026/475.43> (all 475 sections: <https://flsenate.gov/Laws/Statutes/2026/Chapter475/All>).
  - **Practical points from those sources:** assigning the *contract* (not marketing the house) is the common approach, a funded contract with meaningful earnest money and few outs is on the safer side, and a double close is generally argued to fit the owner exemption, but no court has decided it. Don't market "the house" before you have an interest; don't misstate who you are or hide that you may assign. Paying unlicensed "bird dogs" per deal is a risk.
  - **Disclosure:** no statute requires a buyer acting as principal to tell the seller it plans to assign or resell. Fraud/misrepresentation is still unlawful (475.42, 501.204). Disclose your intent in the contract anyway.
  - **Foreclosure homeowners (matters for lis pendens leads):** Fla. Stat. 501.1377 covers "foreclosure-rescue" deals once foreclosure is pending (e.g., leaseback/buyback). It requires detailed written agreements, a **3-business-day cancellation right**, and carries penalties up to $15,000 per violation. A straight sale where the owner keeps no interest is generally outside the "foreclosure-rescue" definition, but the rule is strict, so use an attorney for any lis-pendens deal. Statute: <https://www.flsenate.gov/Laws/Statutes/2026/501.1377>
  - **Reporting channels:** DBPR Unlicensed Activity Hotline (per frontporchoffers).

### Texting: Florida Telephone Solicitation Act (FTSA), Fla. Stat. 501.059

Statute: <https://www.flsenate.gov/Laws/Statutes/2026/501.059>

  - **Texts are covered.** "Telephonic sales call" includes a call, **text message**, or voicemail. "Consumer goods or services" includes **real property** used for personal/family/household purposes.
  - **Open question for wholesalers:** FTSA is written for *sales* solicitations, and you're *buying*. Some practitioners say a text offering to buy a home still falls inside it (a definition of "telephonic sales call" also includes "obtaining information that may be used for the direct solicitation of a sale"). I found no controlling case. **Safest approach: treat FTSA as applicable.**
  - **2023 amendment (CS/CS/HB 761, Ch. 2023-150, effective on becoming law in May 2023):** (a) the consent signature can be electronic, or an act showing express consent such as checking a box or **replying affirmatively to a text**; (b) the consent rule applies when you use an **automated system for selecting and dialing** numbers (or recorded message); (c) **before a damages suit over texts, the recipient must reply "STOP"; you then have 15 days to stop, and they may sue only if texts continue after 15 days**. Summary: <https://flsenate.gov/Committees/billsummaries/2023/html/761>
  - **Other FTSA points:** do not text anyone who's told you they don't want texts (501.059(5)); you must screen against the Florida "no sales solicitation calls" list (501.059(3)-(4)); private right of action is **the greater of actual damages or $500 per violation, up to 3x if willful** (501.059(10)); identify yourself by name and business when making an unsolicited call (501.059(2)). The yard-sign exemption in (4) covers only licensed 475 licensees.
  - **Practical reading:** if you send from a platform that auto-dials/bulk-selects numbers, get **prior express written consent**. Cold texting from skip-traced lists is the risk area. (Federal rule below on consent.) Honor STOP immediately (don't wait 15 days) and keep a suppression list.
  - **Quiet hours.** Florida's **8 a.m. to 8 p.m.** limit (and max **3 calls per 24 hours** on the same subject) is in the Telemarketing Act, Fla. Stat. 501.616(6), which by its text refers to "phone calls" by "commercial telephone sellers": <https://www.flsenate.gov/Laws/Statutes/2026/501.616> . It is not clearly written for texts, but the **safe rule: text only 8 a.m. to 8 p.m. recipient-local time and no more than 3 touches per 24 hours**. The federal window is **8 a.m. to 9 p.m. local** (47 CFR 64.1200; <https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-64/subpart-L/section-64.1200>).
  - **Federal TCPA overlay** (summary: <https://americanrealestatejournal.com/guides/tcpa-texting-rules-property-managers-agents-2026> ; secondary source, verify): marketing texts via autodialer need prior express written consent; National DNC Registry applies to texts to cell numbers; since Apr 11, 2025, opt-outs by any reasonable means must be honored within 10 business days (the same source says the FCC voted Sep 30, 2026 to loosen parts of that rule; confirm the current text); statutory damages of $500 per violation, up to 3x if willful. Carrier **10DLC registration** is also required for business texting (<https://www.campaignregistry.com/>).
  - **Workflow suggestions (for your attorney to review):** scrub every number against federal DNC, Florida's list and TCPA-litigator lists before texting (Tracerfy does this for $0.02/phone); put your name and company in the first text; include "Reply STOP to opt out"; log every opt-out; keep texting inside the hours above.

-----

## 5. Other hot Florida markets to expand into

"Hot" here means investor activity plus distress, since those matter for wholesaling. I did not pull metro price-trend data.

| **Metro** | **Why** | **Source** |
| --- | --- | --- |
| **Jacksonville** | Investors bought 1,647 homes in H1 2026 (11.2% of buyers) at a $240,000 median, **33.3% below** the market median (cheapest entry on this list). ATTOM foreclosure rate 0.31% of housing units in H1 2026, top 10 of 227 metros. | Realtor.com <https://www.realtor.com/research/investor-report-october-2026/\> ; ATTOM <https://www.attomdata.com/news/market-trends/foreclosures/2026-mid-year-foreclosure-market-report/\> |
| **Orlando-Kissimmee-Sanford** | Biggest buyer pool outside South Florida: 2,588 investor purchases (12.8% of buyers), $372,195 median investor price (-7.0% vs market). Closest to Tampa for a first expansion. | Realtor.com (same page) |
| **Ocala** | ATTOM foreclosure rate 0.31%, top 10 among 227 metros. Investor share: Realtor.com's metro table doesn't list Ocala, so I have no verified figure. | ATTOM (same page) |
| **Cape Coral-Fort Myers** | ATTOM foreclosure rate 0.35% (top 10); 987 investor purchases (7.9% of buyers). Investors pay **more** than the market median ($390,000, +9.9%), so the entry price is higher. | ATTOM; Realtor.com |
| **Palm Bay-Melbourne-Titusville** | 561 investor purchases (8.9% of buyers) at $292,500 (-17.6% vs market). | Realtor.com |
| **Deltona-Daytona Beach-Ormond Beach** | 690 investor purchases (9.0%) at $320,000 (-8.6% vs market). | Realtor.com |

**Also relevant:** Punta Gorda had the worst foreclosure rate among 227 metros (0.50%) and **Lakeland (Polk, in your five counties) was second at 0.48%** (ATTOM, same page). Florida overall had the nation's worst foreclosure rate: 0.27% of housing units, 27,494 filings, +32.65% YoY in H1 2026 (ATTOM). I have no verified Tampa-metro ATTOM rate (Tampa wasn't in ATTOM's top 10).

-----

## What I could not get (plainly)

  - Zip-level cash-sale/investor share and zip-level foreclosure or tax-delinquency counts.
  - Direct Redfin zip pages (blocked) and direct realforeclose/realtaxdeed item lists (blocked to scripts).
  - Probate sources for Pasco, Polk and Manatee, and some Manatee auction URLs (marked "not verified").
  - County-level investor data for Polk and Manatee.
  - Phone-match rates for skip tracing.
