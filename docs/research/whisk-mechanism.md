# Mechanical whisking: motion, speed, torque and noise

> Historical notes. The [evidence review](whisk-review.md) supersedes this first pass. Exclude unverified claims from design decisions.

Researched 2026-12-25. Tags after a finding: **[opened]** = I read the page or PDF myself; **[abstract]** = only the abstract or index record was readable; **[snippet]** = seen only in a search result. Items under "Inferences" are my own calculations or judgement, not published results. Some scanned PDFs were read by machine text recognition, so check a figure against the original before it goes on a drawing.

## 1. What do experiments and product tests on matcha say about speed, time, foam, clumps, large bubbles, splashing and bitterness?

### Takeaway
The only matcha data that ties foam to a described mechanism is for a bamboo chasen driven in a straight back-and-forth stroke: foam peaks at 400 strokes/min, falls at 450, and stops growing after about 1.5 min. A 2026 paper found 5,000 rpm best for a mechanised whisk and matched hand whisking on taste, but its whisk size was not readable, so that rpm cannot be copied to another head.

### Cited Findings
**Ikeda 1999, machine-driven chasen, back-and-forth stroke (0.8 g matcha, 50 mL water at 80 °C, bowl 12 cm wide x 7 cm high, 5 repeats)** — [J. Cookery Sci. Japan 32(3) 234](https://www.jstage.jst.go.jp/article/cookeryscience1995/32/3/32_234/_pdf) [opened]

| Strokes/min, 30 s | Foam volume (mL) | Foam : liquid | Foam left after 10 min |
|---|---|---|---|
| 300 | 20.6 ± 1.4 | 0.5 | 77.7 % |
| 350 | 36.4 ± 1.0 | 0.9 | 75.8 % |
| 400 | 50.2 ± 2.6 | 1.5 | 74.5 % |
| 450 | 43.2 ± 3.2 | 1.3 | 72.5 % |

- Foam grew until 1.5 min at every speed (about 70 mL at 1 min and 80 mL at 1.5 min for 400/min, read from the graph), then levelled off. Faster and longer whisking made finer but less stable foam — [same paper](https://www.jstage.jst.go.jp/article/cookeryscience1995/32/3/32_234/_pdf) [opened]
- The author judged 300/min for 30 s (foam : liquid about 0.5) the best balance to drink. After 4 min at 400 to 450/min the cup was nearly all foam with no body, though bitterness was clearly softened — [same paper](https://www.jstage.jst.go.jp/article/cookeryscience1995/32/3/32_234/_pdf) [opened]
- The tea fell from 80 °C to about 55 to 59 °C during 30 s of whisking in a 25 °C room; faster whisking cooled it more — [same paper, Fig. 8](https://www.jstage.jst.go.jp/article/cookeryscience1995/32/3/32_234/_pdf) [opened]
- Nine tea-ceremony practitioners whisked for 23.4 s on average (15.4 to 33.8 s), the first 13.5 s fast, and made 16.7 mL of foam. The paper describes the usual finish: once foam forms, lift the whisk slightly and slow down to break up big bubbles — [same paper, Table 2](https://www.jstage.jst.go.jp/article/cookeryscience1995/32/3/32_234/_pdf) [opened]

**High-speed video of two tea masters (1.5 g, about 56 g water, 12.6 cm bowl; only one person per group)** — [AHFE proceedings](https://openaccess-api.cms-conferences.org/articles/download/978-1-4951-2106-7_40) [opened]
- The 30-year expert took 27.2 s and 154 back-and-forth strokes: 7.7 per second in the first half, 3.6 per second in the second half. At the end no bubble was over 0.5 mm² and most were under 0.1 mm².
- The 20-year "non-expert" took 21.3 s at 6.8 then 4.3 strokes per second and left many bubbles over 0.5 mm².

**Other matcha measurements**
- Same style of rig, 80-tine chasen, 400 strokes/min for 30 s, 1 g in 50 mL at 80 °C: median bubble diameter 0.24 to 0.34 mm straight after whisking and 0.55 to 0.92 mm after 10 min. Finer powder gave up to 2.2 times the foam volume. A 2 % suspension measured 1.26 to 1.41 mPa·s at 22 °C — [Sawamura et al. 2012](https://www.jstage.jst.go.jp/article/nskkk/59/3/59_109/_pdf) [opened]
- With bowl temperature held constant (0.8 g in 60 mL, 400/min, 30 s) foam volume rose up to 60 to 70 °C and fell above 70 °C, because evaporation bursts the surface bubbles — [Ikeda 1999, temperature paper](https://www.jstage.jst.go.jp/article/cookeryscience1995/32/3/32_214/_pdf) [opened, by text recognition]
- LWT, October 2026: of the whisking frequencies tested, 5,000 rpm performed best. Optimum was 76 °C, 3.5 min and 1.20 g; foaming capacity 128 %, 60-min stability 63.5 %, sensory score 8.33, comparable to hand whisking — [LWT 258, 120061](https://doi.org/10.1016/j.lwt.2026.120061), read through [OpenAlex](https://api.openalex.org/works/doi:10.1016/j.lwt.2026.120061) [abstract]
- Electric agitator at 500, 800 and 1,100 rpm for 30 s, 1 min and 2 min (1 g in 100 mL at 75 °C, 440 mL bowl): aroma was richest at 500 rpm for 30 s. Bitterness and astringency were **higher** at low speed and short time. Total taste score for one sample fell from 22.1 to 13.0 between the gentlest and strongest treatment, with more umami and sweetness at high speed — [Li et al. 2024, PMC11415815](https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/PMC11415815/unicode) [opened]

**Side-by-side tool test (one tea retailer, 2 g pre-sifted in 60 mL, no scores or speeds given)** — [Japanese Tea SG](https://japanesetea.sg/japanese-tea-pedia/behind-the-leaves/bamboo-whisk-alternatives-for-matcha-cafe/) [opened]
- Bamboo chasen: dense foam, no clumps, smoothest. Battery frother: no clumps, but airy foam and slightly more astringent. Screen-type "nano foamer": dense foam, but dry powder left at the bowl base. Resin chasen: no clumps, airier. Shaker bottle: least foam and grainy.

**Producer's own method** — [Marukyu Koyamaen leaflet](https://www.marukyu-koyamaen.co.jp/leaflet/enjoy_making_ja.pdf) [opened]
- About 1.5 g sieved matcha, about 70 mL at 70 to 85 °C. First mix slowly to lift powder off the bottom. Then raise the chasen a little and shake it back and forth so the water does **not** rotate. When foam forms, bring the tips up to the foam and move slowly to make the bubbles fine, then lift out gently.

### Inferences
- With an assumed 30 to 50 mm stroke, 300 to 460 strokes/min is only about 0.5 to 1.2 m/s peak tine speed. A 22 mm frother at 10,000 rpm runs near 11.5 m/s. The chasen makes good foam at one tenth the speed because it has about 80 thin tines.
- Usable acceptance targets: foam : liquid 0.5 to 1.5, median bubble 0.35 mm or less, no bubble over about 0.8 mm across (0.5 mm²), whisk time 20 to 40 s.
- The common claim that over-whisking makes matcha bitter is not supported by the measured data I found; it points the other way.

### Gaps
- LWT 2026 full text was blocked (HTTP 403). Not seen: whisk type and diameter, the other speeds, bubble sizes.
- The stroke length of the Ikeda and Sawamura rigs is not stated in the papers I could read.
- No test measured splashing against speed in a matcha bowl. No matcha study on tine count was found.

## 2. What are the speeds, torque, power and whisk sizes of frothers, jug frothers, electric matcha whisks and commercial machines?

### Takeaway
Handheld frothers are sold on no-load speeds of roughly 10,000 to 15,000 rpm with heads near 23 mm; loaded speed is almost never published. Jug-type machines that froth about 50 mL use bigger whisks at 1,500 to 4,000 rpm, which is the better model for this machine.

### Cited Findings
- A frother maker's spec guide (Aug 2026) puts tiers at about 10,000, 13,000+ and 15,000+ rpm, warns that suppliers quote no-load speed, and says milk can slow a weak motor by 30 to 40 % — [Blossom](https://www.zjblossom.com/news/milk-frother-spec-sheet-explained/) [opened; supplier marketing, not independent]
- One review site read 13,000 rpm no-load with a laser tachometer on a Circle Joy frother and called it overpowered for shallow cups, with overflow; it advises a tall vessel one third full — [CoffeeXplore](https://coffeexplore.com/circle-joy-rechargeable-milk-frother-review/) [opened; affiliate site, low reliability]
- Variable-speed handhelds exist. Typhur InstaWhisk listings disagree: 2,100 to 8,000 rpm or 1,600 to 10,000 rpm — [Newegg listing](https://www.newegg.com/brentwood-mf03-typhur/p/1C2-02VF-003P7) [snippet]
- One spare frother rod lists a 0.9 in (about 23 mm) whisk — [manuals.plus](https://manuals.plus/asin/B0CWR5Z92N) [snippet]
- Nestec jug frother (about 50 mL of milk to stable foam at 75 °C in under 30 s): whisk at 1,500 rpm or more, preferably 1,800 to 2,500 rpm, driven by magnets through the wall — [EP 1656866 A1](https://data.epo.org/publication-server/rest/v1.2/patents/EP1656866NWA1/document.html) [opened]
- Nestlé 2024 patent: a whisk nearly as wide as a 70 to 90 mm vessel at 2,500 rpm for fine liquid foam and 4,000 rpm for thick foam, giving milk bubbles of about 50 µm. Small whisks need much higher speed — [US 11,957,274 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11957274) [opened]
- Nestlé magnetic-drive patent: impeller 300 to 10,000 rpm, for example 800 to 5,000 — [US 11,206,941 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11206941) [opened]
- Drink-vending whipper, rotor about 18 to 35 mm, powder plus water, flow-through — [US 6,698,625 B2, Table 1](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6698625) [opened]

| Product | rpm | Energy (J/mL) | Foam : liquid |
|---|---|---|---|
| Coffee | 3,500 to 4,500 | 0.2 to 0.4 | 10 to 15 % |
| Espresso style | 5,000 to 8,000 | 0.4 to 0.7 | about 30 % |
| Foamed coffee | 9,000 to 20,000 | 0.8 to 2.5 | 40 to 120 % |
| Milk froth | 10,000 to 15,000 | 1 to 2.5 | 60 to 120 % |

- Café matcha machine LHMC0110 (July 2026): 18 whisk levels, 5 to 120 s, 40 to 120 mL cup, 6 W (4 W elsewhere on the page), and a **separate adjustable foam-elimination time**; no rpm given — [Dazheng product page](https://coffeedazheng.com/product/matcha-maker/), [blog](https://coffeedazheng.com/2026/07/15/matcha-made-easy-the-automatic-matcha-maker-for-shop-or-home/) [opened]
- Charaku (Japan, 2023): battery handle that oscillates a normal bamboo chasen, foam in about 10 s, no speed given — [SoraNews24](https://soranews24.com/2023/06/30/electric-matcha-whisk-from-japan-serves-up-frothy-green-tea-in-seconds/) [opened]
- Cuzen home machine: a small magnetic stirrer in the cup; no speed given — [Engadget 2020](https://www.engadget.com/2020-01-08-cuzen-matcha-hands-on.html) [opened]

### Inferences
- Calculated loaded speed of a 22 mm head on a Mabuchi FA-130RA-2270 (motor data in section 6, power number 0.1 to 0.3): about 6,300 to 9,200 rpm at 3 V against 16,400 rpm no-load, and 4,400 to 6,100 rpm at 1.5 V against 9,100. Label rpm should not be used as a design value.

### Gaps
- No independent measurement of handheld frother speed, torque or current in liquid.
- No published whisk rpm for Cuzen, Sharp Tea-Cere, Charaku, Dazheng, Terra Kaffe Aero or Nespresso Aeroccino.

## 3. Which foaming physics carries over (tip speed, vortex, bubble size, wires, depth, offset, reversal, slow finish)?

### Takeaway
In a shallow bowl, air is drawn in from only a few hundred rpm, so more speed is not needed to start foaming; it mainly adds splash and spin. Bubble size improves slowly with power. Offset, periodic reversal and a slow last stage all have direct support.

### Cited Findings
- 2 % sodium caseinate, continuous whipper, 10 mL/s: 5,000 / 7,500 / 10,000 / 15,000 rpm took 1.6 / 4.5 / 7.3 / 16.8 W net and gave 66 / 53 / 55 / 42 µm mean bubbles. Ten times the power made bubbles only 37 % smaller. Going from 4 to 6 blades cut bubble size about 20 % — [Indrawati et al. 2008, J. Food Eng. 88](https://engineering.purdue.edu/ABE/people/Papers/ganesan.narsimhan.1/mechwhip) [opened; protein foam, not matcha]
- Wider whisk (smaller wall gap) and whisk nearer the bottom give more shear and smaller bubbles; best height is about half the liquid depth (range one quarter to three quarters). Wall gap matters more than height — [US 11,957,274 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11957274) [opened; milk]
- Wire count: a 22-wire whisk took egg whites to stiff peaks in less than half the time of a 12-wire whisk, but the gain nearly vanishes with little liquid (about 5 % for 1 cup of cream) — [Cook's Illustrated](https://www.americastestkitchen.com/cooksillustrated/how_tos/13331-why-you-should-use-visual-cues-not-time-when-whipping-cream-or-eggs) [opened]
- Wire thickness: thick wires leave larger air cells and may need 2 to 4 times as many strokes; cells shrink with longer beating — [Experimental Cookery, older textbook](https://chestofbooks.com/food/science/Experimental-Cookery/Whipping-Eggs-And-Egg-Whites-Continued.html) [opened]
- Vortex depth grows with speed squared for a stir bar in an unbaffled cylinder — [Halász et al. 2007](https://arxiv.org/pdf/physics/0702199) [opened]
- In unbaffled tanks air ingestion starts when the vortex reaches the impeller: 59 rpm for a 0.35 m rotor and 72 rpm for a 0.25 m rotor, which is about 1.1 and 0.9 m/s tip speed — [ScienceAsia 35, 2009](https://www.scienceasia.org/2009.35.n2/scias35_183.pdf) [opened; tip speed is my arithmetic]
- A 63 mm turbine under deep water in a 0.19 m tank was not aerated at 600 rpm and was aerated at 800 rpm. Past that point the power number drops as blades run in air — [Schembri et al. 2025](https://iris.unipa.it/retrieve/c7387aca-9e40-4c3b-91db-9214087171e0/Schembri_CES_2025.pdf) [opened]
- Offset and reversal: Nestec puts the whisk off the vessel axis because coaxial stirring turns the liquid in rings that do not mix, and reverses direction at about 0.3 to 1 Hz so liquid and foam fall back onto the whisk — [EP 1656866 A1](https://data.epo.org/publication-server/rest/v1.2/patents/EP1656866NWA1/document.html) [opened]
- Not letting the water rotate, and a slow finish at the foam surface, are both in the producer method — [Marukyu Koyamaen](https://www.marukyu-koyamaen.co.jp/leaflet/enjoy_making_ja.pdf) [opened]. The expert's second half ran at under half the first-half stroke rate — [AHFE](https://openaccess-api.cms-conferences.org/articles/download/978-1-4951-2106-7_40) [opened]

### Inferences
- Critical speed for a 40 mm whisk under 10 to 14 mm of liquid: about 180 to 310 rpm by three routes (Froude number 0.035 from ScienceAsia, Schembri scaled by submergence, Halász equation 12). For a 22 mm head, about 240 to 560 rpm. All three are used outside their tested geometry, so treat this as "a few hundred rpm".
- Turbulent break-up theory predicts 0.16 to 0.6 mm bubbles at 1 W in 70 g, which brackets the measured 0.24 to 0.34 mm. Size varies with power to about the -0.4, so doubling power gains only about 24 %.
- Use many thin wires on a wide head, not a few on a small fast head.

### Gaps
- No controlled test isolates the slow finishing stage or whisk reversal for matcha. Support is craft practice, patents and one two-person video study.

## 4. How can power and torque be estimated for a wire whisk in 60 to 80 mL of water?

### Takeaway
No power number for a wire whisk was found. Using P = Np ρ N³ D⁵ with Np 0.1 to 0.5, a 40 mm whisk at 2,000 to 2,500 rpm needs about 0.4 to 3.6 W and 2 to 14 mN·m. The energy method gives 1 to 2.5 W, inside that band.

### Cited Findings
- Correlations for unbaffled paddles, propellers and anchors exist and depend on diameter, blade height and liquid depth — [Furukawa et al. 2012, SlideShare copy](https://www.slideshare.net/ArcangeloDiTano/correlation-of-powerconsumptionforseveralkinds) [opened; the journal PDF was blocked]
- Measured fit for an unbaffled turbine: Np = 19.5 Re^-0.3 before the vortex reaches it; after aeration Np falls roughly as 1/Re — [Schembri et al. 2025](https://iris.unipa.it/retrieve/c7387aca-9e40-4c3b-91db-9214087171e0/Schembri_CES_2025.pdf) [opened]
- Energy for about 30 % foam in a powder drink is 0.4 to 0.7 J/mL; 0.8 to 2.5 J/mL gives 40 to 120 % — [US 6,698,625 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6698625) [opened]

### Inferences
Worked range: water at 60 °C (983 kg/m³), Np 0.1 to 0.5, torque = P / (2πN).

| Whisk | rpm | Tip speed (m/s) | Power (W) | Torque (mN·m) |
|---|---|---|---|---|
| 40 mm | 1,500 | 3.1 | 0.16 to 0.79 | 1.0 to 5.0 |
| 40 mm | 2,000 | 4.2 | 0.37 to 1.9 | 1.8 to 8.9 |
| 40 mm | 2,500 | 5.2 | 0.73 to 3.6 | 2.8 to 14 |
| 40 mm | 3,000 | 6.3 | 1.3 to 6.3 | 4.0 to 20 |
| 22 mm | 5,000 | 5.8 | 0.29 to 1.5 | 0.6 to 2.8 |
| 22 mm | 8,000 | 9.2 | 1.2 to 6.0 | 1.4 to 7.2 |

- Cross-check with the Furukawa/Kamei correlation, solid two-blade 40 x 8 mm paddle, 80 mm cup, 14 mm of water: Np about 0.11 to 0.14, 0.44 W and 2.1 mN·m at 2,000 rpm, 1.4 W and 4.3 mN·m at 3,000 rpm. Real wires should sit near or below this; the depth is outside the correlation's tested range.
- Energy route: 70 mL x 0.4 to 0.7 J/mL = 28 to 49 J. Over 20 to 30 s that is 0.9 to 2.5 W at the shaft.
- Size the drive for 20 mN·m at 3,000 rpm. Whisk power does not heat the drink (1 J/mL is 0.24 °C).
- Back-and-forth chasen at 400 strokes/min, 30 to 50 mm stroke, 60 to 120 g moving mass: inertia is 1.6 to 5.3 N peak against about 0.5 N of liquid drag, so crank torque is about 12 to 66 mN·m peak. Moving mass, not matcha, sets the motor size and the vibration.

### Gaps
- Np for wire whisks, and any correlation for liquid only 10 to 20 mm deep. A supply-current test (loaded minus unloaded) on the prototype would replace this estimate.

## 5. What breaks up 10 to 100 µm clumps, and in what order should powder and water go in?

### Takeaway
I found no matcha figure for the shear or tip speed that breaks clumps. The evidence says wetting is the bottleneck: fine tea powder floats and stays clumped under gentle stirring, so sieve or spread it, get it under moving water early, and sweep the bowl floor.

### Cited Findings
- Jet-milled green tea (median about 8 µm) clumped so strongly that it floated and would not disperse in about 50 mL of water stirred for about 10 s. Shop matcha measured about 15 µm median and 50 µm at 90 %, with slight clumping. Granulating with 5 % dextrin fixed dispersion — [Mie Prefecture Industrial Research Institute 2016](https://www.pref.mie.lg.jp/common/content/000673844.pdf) [opened]
- Food powders tipped into 1.6 L in a 125 mm beaker: a vortex formed from 400 rpm; skim milk dispersed fully from 500 rpm, milk protein isolate only at 750 rpm, and caseinate lumps survived 750 rpm. Skin-forming powders got worse in hotter water — [Fitzpatrick et al. 2017, KONA 34](https://www.jstage.jst.go.jp/article/kona/34/0/34_2017019/_html) [opened; not tea]
- Matcha foam researchers sieved the powder before every test — [Sawamura et al. 2012](https://www.jstage.jst.go.jp/article/nskkk/59/3/59_109/_pdf) [opened]; so does the producer, who also starts with slow mixing at the bottom — [Marukyu Koyamaen](https://www.marukyu-koyamaen.co.jp/leaflet/enjoy_making_ja.pdf) [opened]
- Drink-vending practice: start the water first, start powder 0.1 to 3 s later (preferably 0.3 to 1 s) into the swirling water, and keep water running at least about 1 s after the powder stops — [US 6,698,625 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6698625) [opened]
- A 2025 matcha latte machine sieves powder through a basket into liquid that is already being whisked — [Ideal Home](https://www.idealhome.co.uk/all-rooms/coffee/matcha-latte-magic-whisk-first-look) [opened]

### Inferences
- At 1 W in 70 g the average turbulent shear rate is about 5,000 /s (about 3 Pa), perhaps 30,000 /s (about 14 Pa) near the wires, with the smallest eddies about 4 to 9 µm. Eddies are therefore small enough to act on 10 to 100 µm clumps once they are wet. Whether 3 to 14 Pa is enough for matcha is untested.
- Suggested order: about 10 to 15 mL of water, sieved powder, slow bottom-sweeping mix for 5 to 10 s, then the rest of the water, then foaming. Compare with powder-first in the first test series.

### Gaps
- No comparison of powder-first and water-first for matcha, no clump strength value, no wetting time for matcha.

## 6. Which motor, drive, seal and coupling suit 100 to 12,000 rpm above hot liquid?

### Takeaway
A 385-class 12 V brushed motor, direct drive, speed-controlled at 500 to 3,000 rpm, has several times the torque a 40 mm whisk needs. A 130-class motor suits only a small head. Keep the motor above a splash barrier with a drained gap rather than relying on a tight seal.

### Cited Findings
**Mabuchi catalogue data** — [Mabuchi catalogue copy](https://mikrocontroller.net/attachment/641472/Mabuchi_Motors_Complete.pdf) [opened; old edition]

| Motor | Volts | No-load rpm | Best-efficiency point | Stall |
|---|---|---|---|---|
| FF-N20PA-10190 | 3 | 12,100 | 9,390 rpm, 0.21 mN·m, 0.20 W | 0.92 mN·m, 0.54 A |
| FA-130RA-2270 | 1.5 | 9,100 | 6,990 rpm, 0.59 mN·m, 0.43 W | 2.55 mN·m, 2.2 A |
| FA-130RA-2270 | 3 | 16,400 | 13,200 rpm, 0.84 mN·m, 1.16 W | 4.32 mN·m, 3.9 A |
| RF-370CA-15370 | 12 | 5,600 | 4,840 rpm, 2.48 mN·m, 1.25 W | 18.3 mN·m, 1.06 A |
| RS-385SH-2270 | 12 | 9,800 | 8,190 rpm, 7.15 mN·m, 6.1 W | 43.6 mN·m, 3.9 A |

- N20 gearmotor, 30:1, 12 V: 1,100 rpm no-load, 0.39 kg·cm (38 mN·m) extrapolated stall, run at 25 % of stall current or less, USD 26.45 each — [Pololu 3038](https://www.pololu.com/product/3038) [opened 2026-12-25]
- Small brushless example, 24 mm, 12 V: 3,000 rpm no-load, 11 mN·m starting, 0.9 W maximum, 5,000 h life at 20 °C — [MinebeaMitsumi BML3](https://product.minebeamitsumi.com/en/product/category/rotary/brushless/smallbrushless/parts/BML3.pdf) [opened]
- NEMA 17 stepper 17HS19-2004S1: 0.59 N·m holding, 6,000 h or more at 24 V and 300 rpm, up to 80 °C temperature rise — [datasheet](https://static.maritex.eu/file/display/5sXxpHH1SP-JwnhJEZ0lhfX-xdYKZRi3/17HS19-2004S1_Full_Datasheet.pdf) [opened]
- Brush life falls steeply with voltage: 3 V-class FA-130 motors ran 14 to 17.5 h at 4 V, 15.5 h at 5 V, 5.5 h at 6 V and 1.7 h at 7.2 V; life at 3 V was over four times the 4 V figure — [Pololu test](https://www.pololu.com/docs/0J11/all) [opened; one or two motors per voltage]
- Magnetic drive: no shaft through the wall, so no seal to clean — [EP 1656866 A1](https://data.epo.org/publication-server/rest/v1.2/patents/EP1656866NWA1/document.html) [opened]. Nestlé gives a 2 to 15 mm magnet gap (typically 4 to 7 mm) and a removal pull of 5 to 10 N — [US 11,206,941 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11206941) [opened]. An off-axis stirrer can lose magnetic grip at high speed because of its inertia — [EP 2000067 A1](https://data.epo.org/publication-server/rest/v1.2/patents/EP2000067NWA1/document.xml) [opened]
- Seals: Nestec's vending whipper adds a drain channel behind its O-ring so any leak misses the motor — [US 6,698,625 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6698625) [opened]. A rubber V-ring works as a splash seal or flinger; nitrile is rated to 8 m/s and 100 °C, FKM to 6.5 m/s and 200 °C unsecured — [Freudenberg VA datasheet](https://products.fst.com/pim/assets/category/datasheet/productdatasheet_va_en.pdf) [opened]. SKF lists V-rings for shafts from 2.7 mm — [SKF](https://www.skf.com/group/products/industrial-seals/power-transmission-seals/v-ring-seals) [snippet]
- A student team built a two-axis crank mechanism for a chasen from acrylic and printed parts. Link slack, slipping joints and gear alignment were the main problems; no foam result was reported — [UT Austin wiki](https://cloud.wikis.utexas.edu/wiki/spaces/RMD/pages/1271431169) [opened]
- Resin chasen are springy and their tips resist breaking — [my-best guide, updated 2026-12-24](https://my-best.com/5069) [opened]

### Inferences
- Torque available at 2,500 rpm on 12 V (straight-line motor curve): RS-385SH about 32 mN·m, RF-370CA-15370 about 10 mN·m. Need: 2.8 to 14 mN·m for a 40 mm whisk. The 385 has margin; the 370 is a quieter-looking option to test for a lighter whisk.
- At 30 s a cup, 17.5 h of brush life is about 2,100 cups. Run brushed motors at or below rated voltage.
- A 3 mm shaft at 10,000 rpm is only 1.6 m/s at the surface, so seal speed is not the limit; steam and tea residue are.
- The 30:1 N20 gearmotor is too weak for a reciprocating chasen (12 to 66 mN·m peak against 38 mN·m stall).
- **Design choice this evidence supports.** Whisk: multi-wire stainless head, 35 to 45 mm. Motion: rotary, offset from the bowl axis, reversing every 1 to 3 s. Speed: 300 to 600 rpm for 5 to 10 s near the floor, 1,500 to 2,500 rpm for 15 to 25 s, then 300 to 500 rpm for 5 to 10 s while rising through the foam. Limit software to 3,000 rpm. Motor: RS-385 class, 12 V, direct, with speed feedback. Backup: resin or bamboo chasen on a crank at 300 to 450 strokes/min, the only geometry with published matcha foam curves, but harder to build quietly.
- A loose magnetic whisk in a drinking bowl is a swallowing risk that needs its own safety review; not researched here.

### Gaps
- No acoustic dB data for any of these motors, no brush life for 370 or 385 classes, and no numeric torque at 1,000 rpm for the stepper.
- No standard for food-safe quick-release whisk couplings was found, only push-fit frother rods, bayonet latches and magnets.
- No heat rating found for resin chasen.

## 7. How loud are frothers, small mixers and matcha grinders?

### Takeaway
Published figures are informal and often lack a distance. Plan on 65 to 75 dB(A) at 1 m for small fast frothers and mid-50s to mid-60s for jug types. No matcha grinder figure was found.

### Cited Findings
- Handheld frother tiers at 100 cm: about 75 dB value, under 70 dB mainstream, under 65 dB premium — [Blossom, Aug 2026](https://www.zjblossom.com/news/milk-frother-spec-sheet-explained/) [opened; supplier claim]
- Circle Joy handheld: about 65 dB with the meter right beside the handle — [CoffeeXplore](https://coffeexplore.com/circle-joy-rechargeable-milk-frother-review/) [opened; low reliability]
- Smeg jug frother: 65 dBA measured by a reviewer (distance not given) against 75 dBA in the specification — [Homes & Gardens, June 2024](https://homesandgardens.com/reviews/smeg-milk-frother-review) [opened]
- Five jug frothers: 53 to 57 dB, no distance; two figures contradict each other within the article (the Smeg appears as 56 and 52 dB) — [Testix, 2026](https://testix.co.uk/test/best-milk-frothers) [opened; low reliability]
- Proxy for a matcha mill: eight burr coffee grinders at 62 to 78 dB at 3 ft — [Complete Home Barista](https://completehomebarista.com/coffee-grinders/burr-grinder-noise-comparison/) [opened; undated]
- Test method: IEC 60704-2-11:2025 covers mains or battery food-preparation appliances on counters or in the hand, reports sound power, and excludes coffee grinders — [IEC sample](https://cdn.standards.iteh.ai/samples/iec/iec-60704-2-11-2025/c745ae52ffc448fc9c6baf42bf3b557b/iec-60704-2-11-2025.pdf) [opened]

### Inferences
- The 10 dB gap on the Smeg is what you would expect if the specification is sound power and the reviewer measured sound pressure at some distance; neither page says so.
- Reasonable prototype target: 65 dB(A) or less at 1 m while foaming. Record dB(A) at 0.3 m and 1 m with background level.

### Gaps
- No dB(A) figure for Cuzen, Sharp Tea-Cere or any electric matcha mill. No small-mixer or bare-motor figure with a stated distance.
