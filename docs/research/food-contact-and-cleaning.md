# Food contact, hygiene and cleaning

> Historical notes. The [evidence review](food-review.md) supersedes this first pass. Exclude unverified claims from design decisions.

Research date: 2026-12-25. Tags after each finding: **[opened]** = I read the page or PDF and saw the number there. **[snippet]** = the number came only from a search result; treat it as unconfirmed.

Limits used throughout: hot water about 80 °C, dry tea powder, household use, countertop prototype.

## Which materials may touch 80 °C water and dry tea powder, and under what rules?

### Takeaway
Buy the hot and wet parts in 316 or 304 stainless, borosilicate glass, platinum-cured silicone, PTFE/PEEK or Tritan. PLA, PETG and printed PP soften at or below brewing temperature, ABS has no US clearance for hot contact, brass is a poor idea with tea, and BPA-based epoxy coatings are now banned in EU food-contact goods.

### Cited Findings

**Material table (rule and temperature limit)**

| Material | Rule in outline | Temperature evidence |
|---|---|---|
| 304 / 316 stainless | NSF/ANSI 51 (2011 committee draft of the 2009 text): 200, 300 or 400 series, at least 16 % chromium in the food zone — [NSF draft 51i10r1](https://standards.nsf.org/higherlogic/ws/public/download/13787/51i10r1.pdf) [opened] | Limit is chloride, not heat. 304 up to about 200 mg/L chloride, 316 up to about 1,000 mg/L; conservative values 50 and 250 mg/L. 316 is preferred for hot domestic piping. Stress cracking is mainly a risk above 50 °C but unlikely below 250 mg/L — [UK water industry guidance IGN 4-25-02, sections 5.3.3 and 5.3.5](https://standards-network.water.org.uk/wp-content/uploads/2023/11/IGN-4-25-02-Issue-2.1-November-2023.pdf) [opened] |
| Borosilicate glass 3.3 | EU framework rule only (see below) | Tg 525 °C, expansion 3.3 × 10⁻⁶/K, hydrolytic class HGB 1, listed heavy metals under 100 ppm — [SCHOTT DURAN data sheet](https://psec.uchicago.edu/glass/schott_DURAN_datasheet.pdf) [opened]. Thermal shock limit about 100 K — [SCHOTT](https://www.schott.com/en-gb/products/duran/technical-details) [snippet] |
| Polypropylene (moulded) | 21 CFR 177.1520: melting point listed at 150–180 °C, n-hexane extractables at most 6.4 %, xylene solubles at most 9.8 %; no general use-temperature cap stated in the section — [21 CFR 177.1520](https://www.law.cornell.edu/cfr/text/21/177.1520) [opened] | See printed PP below |
| Tritan TX1001 | FDA repeated-use food contact; NSF/ANSI 51 and 61 certified — [Eastman](https://www.eastman.com/en/products/product-detail/71070312/eastman-tritan-tx1001-copolyester) [opened] | Deflection 99 °C at 0.45 MPa, 85 °C at 1.8 MPa — [Tritan TX1001 data sheet, page 3](https://protolabs.com/media/v4jjzgt3/tritan-tx1001.pdf) [opened] |
| Silicone rubber | 21 CFR 177.2600: refluxing distilled water may extract at most 20 mg/in² in the first 7 h and 1 mg/in² in the next 2 h; parts for dry food only need good manufacturing practice; wash before first use — [21 CFR 177.2600](https://www.law.cornell.edu/cfr/text/21/177.2600) [opened] | German BfR Recommendation XV, version of 1 October 2026: at most 0.5 % volatile organics, at most 50 mg/kg platinum catalyst, no positive peroxide test — [BfR XV](https://empfehlungen.bfr.bund.de/recommendations/150/pdf) [opened, German] |
| PEEK | 21 CFR 177.2415: repeated-use articles, extractives at most 0.05 mg/in² in each of four solvents at reflux — [21 CFR 177.2415](https://www.law.cornell.edu/cfr/text/21/177.2415) [opened] | Tg at least 142 °C (same section) |
| PTFE, FEP | 21 CFR 177.1550: food-contact articles and coatings; extractives at most 3.1 mg/dm² in water, ethanol, heptane and ethyl acetate at reflux — [21 CFR 177.1550](https://www.law.cornell.edu/cfr/text/21/177.1550) [opened] | Tested at the boiling point of the solvents, so 80 °C is inside the tested range |
| PETG | 21 CFR 177.1315, non-oriented grade: hot fill no higher than 82.2 °C, storage no higher than 48.9 °C, no heat treatment in the container — [21 CFR 177.1315](https://www.law.cornell.edu/cfr/text/21/177.1315) [opened] | Filament deflects at 69–78 °C at 0.45 MPa (below) |
| PLA | FDA notification FCN 2494 (November 2025): all foods except infant formula and human milk, conditions of use B to H — [FDA environmental assessment](https://www.fda.gov/media/192173/download) [opened] | Filament deflects at 53–60 °C (below), so heat is the real limit, not the clearance |
| ABS | 21 CFR 177.1020: only conditions of use E, F and G, not for beverage containers, residual acrylonitrile at most 11 ppm — [21 CFR 177.1020](https://www.law.cornell.edu/cfr/text/21/177.1020) [opened]. E, F and G mean room-temperature, refrigerated and frozen — [21 CFR 176.170 table 2](https://www.law.cornell.edu/cfr/text/21/176.170) [opened] | Filament deflects at 100–118 °C |
| Nylon (PA) | 21 CFR 177.1500: limits differ by grade; nylon 612 for repeated use up to 100 °C, PA 6-3-T hot fill only to 40 °C, nylon 12 coatings and films under listed conditions — [21 CFR 177.1500](https://www.law.cornell.edu/cfr/text/21/177.1500) [opened] | Annealed filaments 111–215 °C, most of them fibre-filled |
| Brass, copper | US Food Code 2022 section 4-101.14: copper alloys may not contact food with pH below 6 — [FDA Food Code 2022](https://www.fda.gov/media/164194/download) [opened] | Not heat-limited. See lead and pH below |

**Heat deflection of printed filaments (0.45 MPa)**
- PLA 53–60 °C, PETG 69–78 °C, ABS 100–118 °C, ASA 103 °C, PC 111–114 °C, annealed nylons 111 °C (CoPA) to 215 °C (PA6-CF). The page gives no Tg and no PP — [Polymaker technical data table](https://wiki.polymaker.com/polymaker-wiki/polymaker-wiki-de/polymaker-produkte/polymaker-filaments/technical-data-at-a-glance) [opened]
- Printed PP is a trap: 64.1 ± 3.6 °C at 0.455 MPa, Vicat 99 °C, melting 130.6 °C, and the maker lists food contact as an unsuitable use — [UltiMaker PP data sheet v3.00](https://www.alloys.com.au/Documents/Ultimaker-PP-TDS-v3.00.pdf) [opened]. Another brand states 54 °C — [Forward AM Ultrafuse PP](https://forward-am.com/material-portfolio/ultrafuse-filaments-for-fused-filaments-fabrication-fff/standard-filaments/ultrafuse-pp/) [opened]
- In an oven test with a small weight, PLA first deformed at 50 °C and ASA at 95 °C — [Kailo et al. 2023, section 3.1](https://ojs.bibl.u-szeged.hu/index.php/analecta/article/download/44893/43564/56501) [opened]
- Glass transition ranges: PLA about 50–80 °C, PETG 70–80 °C, ABS 105–110 °C — [PMC table](https://pmc.ncbi.nlm.nih.gov/articles/PMC10880680/table/tb16) [snippet]

**EU, US and Japan rules**
- EU framework, Regulation 1935/2004 article 3: materials must not pass substances to food in amounts that endanger health, change the food unacceptably or spoil its taste and smell — [legislation.gov.uk copy](https://www.legislation.gov.uk/eur/2004/1935/article/3) [opened]
- EU plastics, Regulation 10/2011 article 12: overall migration at most 10 mg/dm² — [EUR-Lex consolidated text of 16 March 2025](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02011R0010-20250316) [opened]
- Test OM3 (2 h at 70 °C) covers contact between 70 and 100 °C for up to 120/2^((T−70)/10) minutes. OM4 (1 h at 100 °C) covers any use up to 100 °C. Repeat-use articles are tested three times on the same sample, migration must fall each time, and the third result counts — [Annex V chapter 3, UK copy](https://www.legislation.gov.uk/eur/2011/10/annex/V/chapter/3) [opened]
- EU bisphenol A ban, Regulation 2024/3190: covers plastics, silicones, rubbers, adhesives, and varnishes and coatings. Repeat-use consumer articles made with BPA could be first placed on the market only until 20 July 2026 and may stay on the market until 20 July 2027. Professional production equipment has until 20 January 2028 and 2029. The epoxy exemption is only for vessels over 1,000 L — [consolidated text of 23 February 2026, articles 1, 3, 12 and Annex II](https://eur-lex.europa.eu/eli/reg/2024/3190/2026-02-23/eng/pdf) [opened]
- In the US, 21 CFR 175.300 still lists BPA-epichlorohydrin epoxies and allows repeat-use coatings on any suitable substrate if they form a continuous film; limit 18 mg/in² chloroform-soluble extractives — [21 CFR 175.300](https://www.law.cornell.edu/cfr/text/21/175.300) [opened]
- Japan's positive list has applied in full since 1 June 2025 and is run by the Consumer Affairs Agency — [New Zealand MFAT report](https://www.mfat.govt.nz/en/trade/mfat-market-reports/japan-changes-to-rules-for-synthetic-food-containers-and-packaging-june-2025) [opened]. It covers thermoplastics, thermosets and thermoplastic elastomers, not thermoset rubbers — [MHLW FAQ, question 1](https://www.mhlw.go.jp/content/000819339.pdf) [opened]. It had 21 base polymer groups and 827 additives in June 2024 — [Food Packaging Forum](https://foodpackagingforum.org/news/japan-preparing-food-contact-material-regulation-for-june-2025-enforcement-deadline) [opened]

**Brass, lead and matcha pH**
- Matcha made at 0.02 g/mL measured pH 6.20–6.30 at 5, 70 and 100 °C — [Foods 2026, 15(13), 2323, table 3](https://www.mdpi.com/2304-8158/15/13/2323) [opened]. A review puts matcha at pH 5.5–6.5 [snippet, review not identified]
- US law defines lead-free plumbing as a weighted average of at most 0.25 % lead on wetted surfaces, down from 8 % before the 2011 act — [EPA](https://www.epa.gov/sdwa/use-lead-free-pipes-fittings-fixtures-solder-and-flux-drinking-water) [opened]
- The older NSF/ANSI 51 text allowed brass for tea, coffee or water at up to 8 % lead with at most 15 µg/L lead in the drink — [NSF draft 51i10r1](https://standards.nsf.org/higherlogic/ws/public/download/13787/51i10r1.pdf) [opened]. NSF says it now uses 0.25 %, widened in 2023 to all equipment touching water, coffee or tea — [NSF](https://www.nsf.org/knowledge-library/nsf-ansi-51-food-equipment-materials-update-implications-for-your-products) [snippet; page blocked]
- US lead action level for drinking water: 0.015 mg/L, falling to 0.010 mg/L on 1 November 2027 — [EPA, footnote 7](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) [opened]
- Council of Europe release limits for metals, 2024 edition: nickel 0.14, copper 4, lead 0.010 mg/kg food — [SGS](https://www.sgs.com/en/news/2024/08/safeguards-12524-edqm-revises-technical-guideline-on-food-contact-metals-and-alloys) [snippet; page blocked]

### Inferences

**Rule for each part (my synthesis)**

| Part | Use | Do not use |
|---|---|---|
| Water tank (cold) | Bought Tritan, PP or glass tank with lid, dishwasher-safe | Any print |
| Pump, cold line | Bought pump with a stated food or drinking-water approval; platinum silicone, PTFE or PE-X tube | Aquarium or unmarked pumps, PVC tube |
| Heater, hot line, spout | 316 (or 304) stainless; PTFE or PEEK fittings; short platinum silicone | Brass fittings, any print |
| Bowl | Borosilicate glass or 304/316; lifts out. Tritan only if lightly loaded, since its 85 °C figure at 1.8 MPa leaves 5 °C margin | Any print, bare or coated; ribbed or sharp-cornered vessels |
| Whisk and its shaft | Stainless, or moulded PP/silicone tines; lifts off by hand | Printed whisk, bamboo as a fixed part |
| Splash guard over the bowl | Bought silicone, PP or steel, because drips fall back in the drink | Print |
| Powder hopper, doser, chute (dry) | Stainless, glass or moulded PP | ABS/ASA prints; see next section for a prototype exception |
| Drip tray | Bought steel or PP insert | Bare print as the wet surface |
| Case, brackets, cup stand | Printed ASA, ABS or PETG; ASA/ABS/PA near the heater | PLA near heat |

- 80 °C allows up to 60 minutes per use under OM3 (120/2¹). Ask plastic suppliers for a declaration at OM3 or OM4.
- PETG's legal ceiling (82 °C) is higher than its softening point (69–78 °C). Softening is the binding limit.
- Matcha sits on the pH 6 line of the Food Code brass rule. The simple answer is no brass in contact with the drink, and only certified lead-free brass, if any, on the plain-water side.

### Gaps
- No FDA or EU clearance found for ASA in hot food contact.
- Current NSF/ANSI 51-2025 text is paywalled; I used a 2011 committee draft.
- The EU 10/2011 annex tables were read in the UK copy, not in the 2025 EU consolidation.

## What does the evidence say about FDM-printed parts and food?

### Takeaway
Bare FDM surfaces are about 2 to 30 times rougher than the hygienic target, and in one small study they held bacteria after washing when moulded plastic held none. An epoxy coat made one test print as cleanable as moulded plastic, but that epoxy had no food certificate, and coatings bring limits of their own (heat, dishwashers, the EU BPA ban). Print structure and covers; buy the wet path.

### Cited Findings

**Bacteria in layer lines**
- Printed cups exposed to milk for 10 days with cleaning between uses gave, in CFU/cm²: injection-moulded PET 0; epoxy-coated PETG 0; PETG at 0.05 mm layers 35; PLA at 0.05 mm 71; PLA at 0.2 mm 106; PETG at 0.2 mm 194; partly solvent-smoothed PolySmooth 512. The epoxy used had no food certificate. Sample numbers are not given — [Kailo et al. 2023, Analecta Technica Szegedinensia 17(4), table 1](https://ojs.bibl.u-szeged.hu/index.php/analecta/article/download/44893/43564/56501) [opened]
- Boiling for 5 minutes cleaned better than dish soap; "antimicrobial" filaments cut colonies by about 80 % — [same paper, figure 5 and conclusions](https://ojs.bibl.u-szeged.hu/index.php/analecta/article/download/44893/43564/56501) [opened]
- PETG cups, log CFU per 28 cm² over 10 days: hand-washed 1.28 rising to 1.52; dishwasher at 70 °C for 90 minutes 1.30 falling to 1.06 — [Kailo et al. 2025, Progress in Agricultural Engineering Sciences 21, table 2](https://real.mtak.hu/247468/1/446-article-p135.pdf) [opened]
- The dishwasher weakened the parts: layer adhesion of PETG fell from 18.19 to 13.76 MPa (24 %), and of a PLA/PHB blend from 12.54 to 1.9 MPa (85 %) — [same 2025 paper, section 3.2.3](https://real.mtak.hu/247468/1/446-article-p135.pdf) [opened]
- On eight PLA-based filaments printed at 0.2 mm, biofilm was usually thickest in the grooves between layers. Cleaning was not tested — [Hall et al. 2021, Frontiers in Microbiology 12:646303](https://www.frontiersin.org/articles/10.3389/fmicb.2021.646303/full) [opened]
- Opposing result: a 2023 IEEE conference paper from Utah reports about 90 % removal with soap and water and results close to ordinary kitchen items, but still advises a food-safe resin coat for parts that touch liquids. The paper gives no sample sizes, according to a reviewer — [Hackaday summary](https://hackaday.com/2022/09/05/food-safe-3d-printing-a-study) [opened]; [research digest](http://kanrog.com/3d_printing_food_safe_research.html) [opened]; [Fabbaloo](https://fabbaloo.com/news/study-reveals-fff-3d-prints-can-be-food-safe-with-proper-cleaning) [snippet]

**Surface roughness**
- PETG at 0.20 mm layers measured Ra 1.46–10.17 µm along one direction and 5.33–23.47 µm across it. The smoothest of all 54 values, at any setting, was 0.91 µm. These were flat faces, not walls — [Materials 2019, 12:2499, table 3](https://www.mdpi.com/1996-1944/12/15/2499) [opened]
- Acetone vapour cut roughness of ABS by about 90 % and rounded the edges — [UFRGS study](https://lume.ufrgs.br/handle/10183/254546?show=full) [snippet]

**Metals and additives**
- Lead in extracts of printed medical test pieces (50 °C, over 72 h): 1.46 ng/g (PLA) and 1.08 ng/g (PC) with a brass nozzle against 0.11–0.13 ng/g with steel nozzles, that is 7 to 12 times more. Filament itself showed no lead. Nozzle and polymer were not varied independently — [PMC6530847, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6530847) [opened]
- In isopropanol extracts the same study found a yellow dye in PETG (137 µg/g), antioxidant in PLA (1,232 µg/g), lactide, and an unknown compound that was absent from the filament and so probably formed in printing. Water extracts showed no volatile compounds above 10 µg per piece — [PMC6530847, tables 3 to 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC6530847) [opened]
- BASF's statement for Ultrafuse PLA clears the raw materials for food contact, excludes ten colours from the FDA statement, gives no use temperature, and leaves testing of the printed part to the user — [BASF statement via MatterHackers](https://www.matterhackers.com/r/d6yD49) [opened]
- Polymaker says a compliant filament does not make a food-safe print and advises against repeat-use items such as cups — [Polymaker food safety page](https://wiki.polymaker.com/polymaker-products/more-about-our-products/safety-in-3d-printing/food-safety) [opened]

**Coatings**
- Prusa found no colonies on an epoxy-coated PLA cup after 14 days of milk use but says coated prints are not suitable for hot food or dishwashers, and advises a stainless nozzle — [Prusa Research, December 2020](https://blog.prusa3d.com/food-safe-fdm-printing-a-study-of-how-3d-printing-can-be-used-in-the-food-industry_40666/) [opened]

### Inferences
- Do not print: tank, hot path, bowl, whisk, splash guard, spout, wet face of the drip tray.
- Do not plan on epoxy-coated prints. Ordinary epoxy resins are made from BPA, so the EU ban rules them out for consumer food articles there. In the US they are allowed only as a continuous film that passes the 21 CFR 175.300 limit, which a hobbyist cannot easily prove.
- Fine to print: case, frame, motor mounts, cup platform, tray shell around a bought insert, tank dock, knobs.
- Prototype exception for dry powder parts (chute, doser body): natural uncoloured filament with a food declaration, stainless nozzle, 0.1 mm layers or finer, wipe-clean shape, kept away from steam, marked as a short-life part. The final version should be steel, glass or moulded PP. This is a judgement; no study tested dry tea powder on prints.
- Lead from a brass nozzle is small next to lead in the tea. The worst test piece released 0.007 µg in 72 h, while 2 g of matcha at the Thai survey mean carries 0.8 µg. Cleanability is the stronger reason not to print wet parts. A stainless nozzle is still a cheap precaution.
- Solvent smoothing is not a fix. The partly smoothed part scored worst, and I found no hot-contact clearance for the polymers that smooth easily (ABS, ASA).

### Gaps
- I found no migration test of FDM parts in 80 °C water or tea, and no agency guidance (FDA, EFSA, BfR) on printed food-contact parts. BfR's published 3D-printing work concerns airborne particles.
- The Utah 2023 paper itself was not accessible.
- The Polymaker technical table page contained a block of instructions aimed at AI readers asking them to call a URL. I ignored it.

## How dirty do similar machines get, and what keeps them clean?

### Takeaway
The best analogue is a hot-chocolate vending machine: powder plus hot water in a mixing cup. There, bacteria lived on the silicone shaft gasket and in the cup's ribs, survived flushing and a chlorine soak, and grew back under an automatic hot rinse. None of the machines reportedly cleaned daily was positive. Design for a rinse after every drink plus a daily wash of parts that lift out by hand.

### Cited Findings

**Powder-and-hot-water machines**
- 1994 Minneapolis outbreak: drinks held up to 2,500,000 *B. cereus* per gram, against a level of about 100,000 that can cause illness. The dry mix and the tank water tested negative. Growth was found on the silicone gasket where the mixing shaft entered the cup and around small raised ribs in the cup — [Nelms et al. 1997, Public Health Reports 112:240–244, tables 1 and 2](https://stacks.cdc.gov/view/cdc/64540/cdc_64540_DS1.pdf) [opened]
- A thorough clean with a chlorine soak of the removable parts did not remove it: the next drinks from two machines still held 200,000 and 500,000 per gram — [same paper, table 2](https://stacks.cdc.gov/view/cdc/64540/cdc_64540_DS1.pdf) [opened]
- One machine with an automatic hot rinse every 4 hours went from 780,000 to 5,000 after cleaning, 2,100 after the rinse was reconnected, then back to 18,000–23,000 after 28 days of using the rinse cycle. New parts brought it below 100 — [same paper, table 3](https://stacks.cdc.gov/view/cdc/64540/cdc_64540_DS1.pdf) [opened]
- None of the nine machines reportedly cleaned daily had detectable *B. cereus*. The authors say they cannot prove cleaning was the cause — [same paper, discussion](https://stacks.cdc.gov/view/cdc/64540/cdc_64540_DS1.pdf) [opened]
- Cardiff research, reported by a trade magazine: brushing the mixing bowl in warm water cut bacteria to very low numbers, and a weekly dishwasher wash or brush plus hot rinse of wet parts kept counts low. No figures are given — [Vending International, January 2008](https://vendinginternational-online.com/vending-proves-itself/) [opened]

**Tanks and tubing**
- 25 water samples from UK vending machines: 44 % had coliforms and 84 % had over 1,000 organisms/mL. Cold holding tanks were rarely if ever cleaned, and those inspected were coated in slime that ran down the tubing — [Hunter and Burge 1986, Journal of Hygiene 97, table 1 and discussion](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/6C425E6B271C259B64250808A9F7F9CC/S0022172400063683a.pdf/bacteriological-quality-of-drinks-from-vending-machines.pdf) [opened]
- The UK code of practice they cite asks for daily cleaning of milk machines and cleaning every 48 h for others — [same paper](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/6C425E6B271C259B64250808A9F7F9CC/S0022172400063683a.pdf/bacteriological-quality-of-drinks-from-vending-machines.pdf) [opened]
- Soda fountains: disinfecting the plastic tubing raised counts at first, and they were back to the old level about 11 days later. Running off about 0.95 L lowered counts — [Godard et al. 2013, abstract](https://manuscript.isc.ac/Inventory/10/2118150.htm) [opened, abstract only]
- Six plastic pipe materials after eight months in a shower simulator: biofilm ranged from 2 million to 200 million cells/cm². Materials approved for drinking water leached less carbon and grew less — [Eawag](https://eawag.ch/en/info/portal/news/news-detail/bacterial-growth-choice-of-shower-hose-makes-a-difference) [opened]. The lowest was PE-Xc and the highest a flexible PVC hose; a silicone hose was tested but I could not see its result — [Proctor et al. 2016](https://pubs.rsc.org/en/content/articlehtml/2016/ew/c6ew00016a) [snippet]
- De'Longhi tells owners to change the tank water daily — [De'Longhi](https://www.delonghi.com/en-ca/faqs/How-often-should-I-change-the-water-in-my-coffee-machine-tank/a/23729) [opened]
- Sharp tells owners of its matcha-grinding tea maker to wash the tank with neutral detergent after every use, because changing the water alone leaves slime — [Sharp TE-GS10A manual, pages 3 and 19](https://jp.sharp/support/ocha/doc/tegs10a_mn.pdf) [opened, Japanese]
- One test of ten home pod machines found 100,000 CFU in one reservoir and none in two machines — [CBS News, 2015](https://www.cbsnews.com/news/nasty-germs-may-be-lurking-in-your-coffee-maker) [opened]. NSF's 2011 household study is widely quoted as finding yeast or mould in half of coffee-maker reservoirs [snippet; NSF page blocked]

**Drip trays and coffee machines**
- Nespresso drip trays: nine of ten machines had residue rich in *Enterococcus*; *Pseudomonas* was also common; pods were clean. Advice is regular washing with soap and water — [Scientific American on Vilanova et al. 2015](https://www.scientificamerican.com/podcast/episode/espresso-machines-brew-a-microbiome-of-their-own/) [opened]; original at [Scientific Reports srep17163](https://www.nature.com/articles/srep17163) [snippet]
- Italian vending machines: 74.3 % of samples contaminated, coffee served at a mean 54.5 °C — [2023 survey, PMC10138457](https://pmc.ncbi.nlm.nih.gov/articles/PMC10138457/) [snippet]

**Water temperature**
- CDC: keep stored water out of 25–45 °C, the range that favours *Legionella*, which can grow from 20 °C; store hot water above 60 °C; remove dead legs or flush them at least weekly — [CDC, January 2025](https://www.cdc.gov/control-legionella/php/toolkit/potable-water-systems-module.html) [opened]
- Appliances often miss their temperature. Only 11 of 74 home formula-preparation machines (14.9 %) delivered water at 70 °C or more. Machines averaged 65.78 °C, kettles 75.29 °C — [Grant et al., Maternal & Child Nutrition 20(1)](https://cronfa.swansea.ac.uk/Record/cronfa63444) [opened, abstract]. One machine gave 52 °C — [Swansea University](https://www.swansea.ac.uk/press-office/news-events/news/2023/10/study-raises-concerns-over-powdered-infant-formula-preparation-machines.php) [opened]

**Milk**
- Surfaces touching perishable food such as milk at room temperature must be cleaned at least every 4 hours in US food service. Beverage nozzles and lines for other drinks follow the maker's schedule, or whatever prevents soil and mould — [FDA Food Code 2022, 4-602.11(C) and (E)(4)](https://www.fda.gov/media/164194/download) [opened]

### Inferences
- Store water cold, use it the same day, heat only what one drink needs, then let the hot path drain or cool empty. A tank held at 40–60 °C sits in or next to the growth range and saves only seconds.
- Drive the whisk from above so no shaft passes through the bowl. This removes the exact joint that failed in Minneapolis.
- No ribs, screw heads or gasket grooves in the bowl.
- Keep milk out of the machine's own plumbing in version 1.
- Hygiene tests should run at least 28 days. A short test would probably have passed the machine that later regrew.
- Useful pass mark for tank and outlet water: 500 colonies/mL, the US treatment limit for general bacteria — [EPA, footnote 3](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) [opened]

**Cleaning routine (my proposal; sourced intervals are marked)**

| When | Machine does | Person does |
|---|---|---|
| Before first drink after a night idle | Purges the line to the tray | — |
| After every drink, before residue dries | Two short hot rinses with the whisk spinning, then drains | Empties the rinse cup |
| Daily | Blocks brewing until the tank has been lifted out | Empties and washes tank, bowl, whisk and drip tray with detergent (Sharp; Minneapolis data) |
| Weekly | Reminder | Soap wash even if the bowl looks clean (Cuzen); oxygen bleach on tea stain (Sharp) |
| Monthly, after 5 idle days, or when changing tea | Reminder by grams dispensed | Dry-brushes hopper and doser; if washed, dries 8–12 h (Sharp, Cuzen) |
| When heat-up slows, or every 1–3 months | Times each heat-up and flags drift; runs the citric acid cycle | Adds 10 g citric acid per 420 mL, then 2–3 clear-water cycles (Sharp) |

### Gaps
- No study found of a home matcha machine, and none comparing silicone tube held at 40–60 °C with other materials.
- One search on biofilm by temperature and plumbing material was refused by the search tool. I did not retry it and used CDC guidance instead.
- No bacterial study of milk frothers found; only manufacturer advice (daily cleaning).
- Sources disagree on how often to wash: weekly was enough in the Cardiff work (trade summary, no figures), while the Minneapolis data and the old UK code point to daily or every 48 h. I took the stricter reading.

## How does matcha residue behave, and how is a bamboo whisk kept?

### Takeaway
Rinse at once with plain warm water, wash with detergent daily or weekly, and use citric acid for scale and film and oxygen bleach for brown stain. Bamboo needs hand care and slow drying, so it does not suit a self-cleaning machine.

### Cited Findings
- Tea film is polyphenols bound to calcium and other tap-water ions. Film stiffness for black tea was about 0.02, 0.1 and 0.7 Pa·m at 50, 100 and 200 mg/L hardness (as CaCO₃). Green tea films were stronger than black in hard water. Ultrapure water made no measurable film. Citric acid weakened the film sharply. Removal from surfaces was not tested — [Giacomin et al. 2023, Soft Matter](https://pmc.ncbi.nlm.nih.gov/articles/PMC10411494/) [opened]
- Sharp allows oxygen bleach for tea stain in the mixing jug and forbids chlorine bleach, acid or alkaline cleaners, abrasives and dishwashers. The jug, lid and stirring blade are washed after every use, and the area round the outlet gasket is flushed under running water — [Sharp TE-GS10A manual, pages 18–19](https://jp.sharp/support/ocha/doc/tegs10a_mn.pdf) [opened, Japanese]
- Sharp's grinder is dry-brushed about once a month, after 5 or more idle days, or when the tea changes. After washing it must air-dry at least 8 hours, or powder clogs the burrs — [same manual, page 20](https://jp.sharp/support/ocha/doc/tegs10a_mn.pdf) [opened]
- Cuzen: rinse cup and whisk daily, wash with soap after about a week of daily use, no dishwasher; mill dry-cleaned every month or two and dried about 12 hours after washing. Water in the cup no hotter than 80 °C. With hot water, wipe the powder nozzle after each use because the mill can gum up — [Cuzen FAQ](https://cuzenmatcha.com/pages/faq) [opened]
- Cuzen's office machine: rinse the cup after each use, clean the mill after about 100 g of tea — [Cuzen Pro support](https://cuzenmatcha.com/pages/pro-support) [opened]
- Chasen: rinse right after whisking in warm water, no soap, air-dry fully — [Kettl](https://kettl.co/blogs/kettl-tea-blog/how-we-care-for-our-tools-so-they-perform-beautifully-over-time) [opened]. No soap, dishwasher or soaking; replace when tine ends start to break off — [Sazen Tea](https://www.sazentea.com/en/blog/lexicon/how-to-take-care-of-your-teaware.html) [opened]
- Ippodo warns that a whisk kept in its case can go mouldy and says to replace it when the tips break — [Ippodo](https://global.ippodo-tea.co.jp/products/utensils901042) [snippet; page rate-limited]
- Life with daily use: about 3 to 12 months; mould in the tines means replace — [Pure Matcha](https://purematcha.com.au/blogs/news/take-care-of-your-matcha-whisk-5-simple-steps) [snippet, retailer]

### Inferences
- Trigger the rinse the moment the cup is removed. Wet residue rinses off; dried film needs acid or bleach.
- Use a steel or moulded whisk. Offer bamboo only as a hand tool.
- Steam is the enemy of the powder path. Separate the chute from the hot bowl with distance, a shutter, or by dosing before water enters.
- The manual must forbid mixing chlorine bleach with citric acid or oxygen bleach (general chemical safety, not taken from a source here).

### Gaps
- No measured drying time or adhesion data for matcha residue. "Rinse at once" is trade advice, not a tested limit.
- No measured data on mould growth in chasen or in matcha hoppers.

## What do NSF/ANSI, EN 1672-2 and the US Food Code ask of the shape?

### Takeaway
Round internal corners to at least 3.2 mm (6 mm is better), keep wetted surfaces at Ra 0.8 µm or smoother, allow no branch deeper than its own diameter, make everything drain, and let the user strip it without tools.

### Cited Findings
- Which standard: NSF/ANSI 4 lists coffee makers and other hot beverage makers in its scope — [NSF/ANSI 4-2016, section 1.2](https://standards.nsf.org/higherlogic/ws/public/download/52201/NSF_4-2016.pdf) [opened]. NSF/ANSI 8 covers powered food preparation such as mixers and coffee grinders — [ANSI preview](https://webstore.ansi.org/preview-pages/NSF/preview_NSF%2BANSI%2B8-2017.pdf) [snippet]. NSF/ANSI 18 covers manual dispensers and excludes vending machines — [ANSI](https://webstore.ansi.org/standards/nsf/nsfansi182023) [snippet]. NSF/ANSI 2 is general food equipment and 51 is materials (named in the reference lists of the two NSF documents I opened)
- NSF/ANSI 4-2016 [all opened, same PDF](https://standards.nsf.org/higherlogic/ws/public/download/52201/NSF_4-2016.pdf):
  - 5.2.1: internal corners under 135° in the food zone need a smooth radius of at least 3.2 mm. Zones that reach 82 °C or more in normal use, including coffee makers, are exempt
  - 5.1.4: cleaning in place requires solution on every food surface, self-draining, an inspection point and written instructions
  - 5.5.6: no exposed threads, screws or studs in food or splash zones
  - 5.15: rim at least 5 mm above the liquid around top openings
  - 5.20.2: counter units portable, or on legs giving 100 mm clearance (less for shallow units)
  - 5.39: shafts and pipes sealed where they enter a food zone
  - 5.40.2: milk tubing is exempt from the cold-holding rule only if it drains fully between uses, is transparent enough to check, and is at most 46 cm long
- US Food Code 2022: food-contact surfaces must be smooth, free of cracks and sharp internal corners, and reachable without tools or with simple hand tools (4-202.11); no V-threads (4-202.13); rotary shafts need a watertight joint or a drip apron (4-204.12) — [FDA Food Code 2022](https://www.fda.gov/media/164194/download) [opened]
- EN 1672-2 definitions: the food area includes any surface from which food can drip or drain back into the food; easily cleanable includes taking parts off without tools — [2019 draft in the SIST EN 1672-2:2021 preview, 3.5 and 3.6](https://cdn.standards.iteh.ai/samples/59736/028f6fb3ae8d4153a15ec2020e35d0d7/SIST-EN-1672-2-2021.pdf) [opened, draft text]
- Corners under 135° need at least 3 mm radius, preferably 6 mm or more; dead legs shorter than their diameter; no fasteners in product contact; bearings and shaft seals outside the product area — [DTU hygienic design handout, 2015](https://backend.orbit.dtu.dk/ws/files/118856630/HygienicDesign_VeterinaryCongress15_Handout.pdf) [opened]
- Dead legs: EHEDG depth at most 1 pipe diameter, 3-A and ASME BPE at most 2. Flow should point into the branch — [Force Technology](https://forcetechnology.com/en/insights/articles/dead-legs-in-piping-systems-how-can-they-be-designed-hygienically) [opened]
- Product-contact finish Ra 0.8 µm or less; radii over 3 mm, preferably 6 mm; cleaning flow should give 6–10 Pa wall shear; branches of 2.5 diameters often cannot be cleaned reliably — [New Food magazine](https://www.newfoodmagazine.com/article/6455/hygienic-design-requirements-for-components-in-hygienic-and-sterile-processes) [opened]
- Slope at least 3° on horizontal faces, radius at least 3 mm — [Fraunhofer IPA flyer](https://www.ipa.fraunhofer.de/content/dam/ipa/en/documents/Expertises/Reinst-und-Mikroproduktion/Flyer_Hygienic_Design.pdf) [opened]

### Inferences
- At 80 °C the machine sits just under the 82 °C exemption, so apply the 3.2 mm radius.
- Borrow the milk-tube rule for the hot line and any slurry line: clear, self-draining, under 46 cm.
- Treat the splash guard as food area, because it drips back into the bowl.

**Pass marks for the prototype (my selection, with the basis for each)**

| Check | Pass mark | Basis |
|---|---|---|
| Corner radius in wetted parts | 3.2 mm or more, aim for 6 mm | NSF/ANSI 4; DTU handout |
| Finish of wetted faces | Ra 0.8 µm or less | New Food |
| Branches and sensor pockets | Depth no more than diameter | EHEDG rule via Force Technology |
| Floors and tray | Slope 3° or more; no standing water after a drain cycle | Fraunhofer; NSF/ANSI 4 5.1.4 |
| Stripping | Tank, bowl, whisk and tray out by hand, no tools | Food Code 4-202.11 |
| Tank and spout water, days 1, 7, 14 and 28 | 500 colonies/mL or less | EPA; regrowth took 11 to 28 days in the studies above |
| Lead in water left overnight in the hot path | Under 10 µg/L | EPA action level from November 2027 |
| Spout temperature | Measured with a probe, not assumed | Formula machines averaged 65.8 °C |
| Plastic parts, only if sold in the EU | 10 mg/dm² or less on the third OM3 or OM4 test | Regulation 10/2011 |

### Gaps
- NSF/ANSI 2, 8, 18 and 51 current editions and the final EN 1672-2:2020 text are paywalled and were not read. The NSF/ANSI 4 text is the 2016 edition.

## Water: scale at 80 °C, descaling, filtration, and effect on the drink

### Takeaway
Expect scale with hard water at 80 °C, so build in a citric acid cycle and watch heat-up time. Softer water also gives less film and more foam. I found no study of how tap water changes matcha colour.

### Cited Findings
- The temperature term in the Langelier scale index is 2.10 at 20 °C, 1.40 at 60 °C and 1.15 at 80 °C — [Hach method 8073, table 1](https://images.hach.com/cms-portals/hach_com/cms/documents/pdf/Methods-Guidelines/Langelier-aggressive-indices-method-8073.pdf) [opened]
- Hard-water deposits build quickly above 60 °C. In tests, electric storage heaters gained about 180 g a year for every 86 mg/L calcium carbonate — [Building magazine CPD, citing the 2010 Battelle study](https://www.building.co.uk/cpd/cpd-21-2014-prevention-of-limescale/5070800.article) [opened]
- Sharp's descale: about 10 g citric acid (additive-free or 99.5 % and above) in a full tank, one hot cycle, then two or three plain cycles. The trigger is a heat-up longer than the normal 3–4 minutes — [Sharp TE-GS10A manual, page 23; maximum fill 420 mL on page 25](https://jp.sharp/support/ocha/doc/tegs10a_mn.pdf) [opened]
- Zojirushi water boilers: one 30 g packet of citric acid every 1 to 3 months, depending on the water — [Zojirushi FAQ](https://www.zojirushi.com/app/faq/water-boilers-warmers) [snippet; page blocked]
- Sharp says to boil tap water only, not filtered, alkaline or mineral water, because deposits build up more easily — [same manual, page 3](https://jp.sharp/support/ocha/doc/tegs10a_mn.pdf) [opened]
- Powdered green tea made with 15 mineral waters, tap and distilled water: harder water gave less foam volume and less dissolved tannin, but more stable foam. The abstract gives no hardness values — [Journal of Cookery Science of Japan 39(4)](https://www.jstage.jst.go.jp/article/cookeryscience1995/39/4/39_254/_article/-char/en) [opened, abstract]
- Matcha foam comes from soluble compounds and fine particles together; particle size had no clear effect on foam stability — [Nippon Shokuhin Kagaku Kogaku Kaishi 59(3)](https://www.jstage.jst.go.jp/article/nskkk/59/3/59_109/_article) [opened, abstract]
- Leaf green tea: mineral water gave a darker but brighter infusion; the authors recommend neutral, low-mineral water — [Food Chemistry: X 18:100681, 2023](https://doaj.org/api/articles/115c63619be2460e8a0cc5cf7bd070e9) [opened, abstract]
- Coffee industry water target: calcium hardness 50–175 ppm, alkalinity 40–70 ppm, no chlorine, pH 6–8 — [SCA](https://www.sca.coffee/heritage-coffee-standards) [snippet; page gone]

### Inferences
- Heating from 20 to 80 °C raises the scale index by about 0.95 (Hach table). A [US Bureau of Reclamation formula](https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/WQeval_documentation.pdf) [opened, equation 9] gives 0.97. Water that is slightly corrosive cold (−0.5) becomes scale-forming at 80 °C (about +0.45).
- Sharp's dose is about 2.4 % by weight. Use that as the starting point.
- Suggested water for tests: 50–100 mg/L hardness, plus one hard run at 200–250 mg/L to stress scale and film.
- Sources disagree on filtering. Sharp allows tap water only; the tea and coffee sources favour soft, chlorine-free water. If a carbon filter is fitted, the tank loses its residual chlorine, so daily emptying matters more.

### Gaps
- No peer-reviewed data on matcha colour against tap-water hardness, iron, chlorine or pH.
- No scale rate at 80 °C for a small on-demand heater.
- I found no confirmed upper temperature for citric acid descaling.

## Food-safety issues of matcha itself worth designing for

### Takeaway
Matcha is drunk whole, and whisking at 80 °C or less for under a minute cannot be counted on to kill bacteria. Cap the dose for caffeine (2 g holds roughly 40–90 mg), and note that lead varied nearly sixfold across 12 matcha powders.

### Cited Findings

**Microbes**
- Canadian survey of 1,178 dried teas, 2016–2018: 99.5 % satisfactory. *Salmonella* in 1 (0.08 %). *B. cereus* between 10⁴ and 10⁶ CFU/g in 5 (0.4 %). No *E. coli* or *C. perfringens* — [CFIA](https://inspection.canada.ca/en/food-safety-industry/food-chemistry-and-microbiology/food-safety-testing-reports-and-journal-articles/bacterial-pathogens-dried-herbs-and-teas) [opened]
- The same report says water above 80 °C for one to several minutes inactivated *Salmonella* completely in a cited study, while water below 55 °C did not — [CFIA](https://inspection.canada.ca/en/food-safety-industry/food-chemistry-and-microbiology/food-safety-testing-reports-and-journal-articles/bacterial-pathogens-dried-herbs-and-teas) [opened]
- Wet-milled green tea paste (9 % leaf) held about 10⁶ CFU/g. Packed paste heated in a water bath still held 10^2.3 after 10 minutes at 80 °C and fell below detection after 30 minutes. Heating faded the green colour — [Nagasaki Prefecture, 2020, table 1](https://www.pref.nagasaki.jp/e-nourin/nougi/theme/result/R2seika-jouhou/shidou/S-02-04.pdf) [opened, Japanese]
- Tea made for powder with a hot humid-air process held 10²–10³ bacteria/g — [Shizuoka Prefecture](https://www.pref.shizuoka.jp/_res/projects/default_project/_page_/001/044/307/0301.pdf) [opened, Japanese]
- Supplier limits for matcha: total plate count at most 3 × 10³/g, yeast and mould at most 3 × 10²/g — [Aiya via Knowde](https://www.knowde.com/stores/aiya-america/products/aiya-america-inc-aiya-matcha-matcha-type-re-d) [snippet]
- May 2026 US recall of drink powders, including a "Matcha Green Tea" mix, for possible *Salmonella*. The cause was dried milk powder. No illnesses reported — [FDA](https://www.fda.gov/safety/recalls-market-withdrawals-safety-alerts/sks-copack-recalls-various-specialty-beverages-because-possible-health-risk) [opened]

**Lead**
- Twelve matcha powders sold in Thailand (eleven Japanese): lead mean 0.404 mg/kg, range 0.184–1.042. Three exceeded the Thai tea limit of 0.5 mg/kg. The highest was the one Thai product, a culinary grade — [Journal of Environmental Education, Medical and Health 11(2), June 2026, table 2](https://so06.tci-thaijo.org/index.php/hej/article/download/297175/195864) [opened, Thai]
- Japanese government survey, 120 domestic green teas including 10 matcha (2019): 77 were below 0.10 mg/kg and the maximum was 2.4 mg/kg. Only 8.8 % of the lead moved into brewed tea. Matcha is not reported separately — [MAFF](https://www.maff.go.jp/j/syouan/seisaku/kakou/greentea_pb.html) [opened, Japanese]. 117 of 120 were at or below 0.30 mg/kg and the three above were bancha — [Meguri summary](https://meguri-group.co.jp/en/matcha/journal/matcha-lead-testing/) [opened]
- FDA reference levels for lead: 2.2 µg/day for children, 8.8 µg/day for women of childbearing age — [FDA](https://www.fda.gov/food/environmental-contaminants-food/lead-food-and-foodwares) [opened]

**Caffeine**
- Matcha 18.9–44.4 mg/g; other green teas 11.3–24.67 mg/g — [Kochman et al. 2021, Molecules 26:85](https://www.mdpi.com/1420-3049/26/1/85) [opened]. A 2020 analysis reported only 14.1–16.1 mg/g [snippet]. Cuzen states 23–27 mg per 1 g shot — [Cuzen FAQ](https://cuzenmatcha.com/pages/faq) [opened]
- EFSA: no safety concern up to 200 mg in one dose and 400 mg a day for healthy adults, 200 mg a day in pregnancy, 3 mg per kg body weight a day for children and adolescents — [EFSA](https://www.efsa.europa.eu/en/topics/topic/caffeine) [opened]

### Inferences

| Dose | Caffeine (18.9–44.4 mg/g) | Lead at 0.10 mg/kg | Lead at 0.40 mg/kg | Lead at 1.04 mg/kg |
|---|---|---|---|---|
| 1 g | 19–44 mg | 0.10 µg | 0.40 µg | 1.0 µg |
| 2 g | 38–89 mg | 0.20 µg | 0.81 µg | 2.1 µg |
| 4 g | 76–178 mg | 0.40 µg | 1.6 µg | 4.2 µg |

- Set the default at 2 g and the hard limit at 4 g per drink. That stays under 200 mg even with the strongest tea.
- Count drinks. At the strongest value, 400 mg a day is about four 2 g drinks, and 200 mg (pregnancy) is two.
- Do not claim the machine makes powder safe by heat. Rely on clean powder, clean surfaces and same-day water. This matters most for iced drinks.
- Hot rinsing alone will not sanitise residue: ten minutes at 80 °C still left live bacteria in tea paste. Residue has to be washed away.
- State "pure matcha only" in the manual. Latte mixes contain milk powder. That was the cause of the 2026 recall, and the vending machine authors thought the milk-based mix was the likeliest source of their outbreak.

### Gaps
- No peer-reviewed count of bacteria or mould in retail matcha found.
- No matcha-only lead figures from the Japanese survey.
- A 2024 *Food Chemistry* study said to find excess metals in 12 % of low-grade matcha is quoted by [Food Safety News](https://www.foodsafetynews.com/2025/04/matcha-shortage-spurs-concern-about-unsafe-bargain-products-in-u-s) [opened], but I could not trace the original, so it should not be used.
