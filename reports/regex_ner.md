# Detector evaluation: `regex_ner` on the dev set

All data is synthetic. Clean = formats the regexes were designed for. Noisy = realistic formats they were not designed for. The dev set uses the templates the rules were checked on.

## Clean (600 examples)

### Strict matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 145 | 145 | 20 | 0 | 0.879 | 1.000 | 0.935 |
| PAN | 131 | 131 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PHONE | 330 | 330 | 1 | 0 | 0.997 | 1.000 | 0.998 |
| UPI | 101 | 101 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IFSC | 83 | 83 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EMAIL | 133 | 133 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PIN_CODE | 185 | 185 | 165 | 0 | 0.529 | 1.000 | 0.692 |
| PERSON | 510 | 395 | 212 | 115 | 0.651 | 0.775 | 0.707 |
| LOCATION | 318 | 92 | 29 | 226 | 0.760 | 0.289 | 0.419 |
| **Overall (pattern types)** | 1108 | 1108 | 186 | 0 | 0.856 | 1.000 | 0.923 |
| **Overall (all types)** | 1936 | 1595 | 427 | 341 | 0.789 | 0.824 | 0.806 |

#### Missed (FN) by entity and format

| Entity | Format | Count |
|---|---|---:|
| LOCATION | title | 226 |
| PERSON | title | 115 |

#### Wrongly flagged (FP) by entity and cause

| Entity | Cause | Count |
|---|---|---:|
| PIN_CODE | distractor:OTP | 119 |
| PERSON | other_text | 108 |
| PERSON | other_entity:LOCATION | 54 |
| PIN_CODE | distractor:AMOUNT | 46 |
| PERSON | boundary_mismatch | 40 |
| AADHAAR | distractor:ORDER_REF | 17 |
| LOCATION | other_text | 12 |
| LOCATION | other_entity:PERSON | 7 |
| LOCATION | other_entity:PHONE | 6 |
| AADHAAR | other_entity:PHONE | 3 |
| PERSON | distractor:OTP | 2 |
| LOCATION | other_entity:UPI | 2 |
| PERSON | other_entity:PAN | 2 |
| PERSON | distractor:ORDER_REF | 2 |
| PERSON | other_entity:UPI | 2 |
| PHONE | distractor:ORDER_REF | 1 |
| LOCATION | other_entity:PAN | 1 |
| PERSON | other_entity:AADHAAR | 1 |
| LOCATION | other_entity:IFSC | 1 |
| PERSON | distractor:TXN | 1 |

#### Examples

- FN LOCATION (format:title): `IFSC UTIB0117550, branch [[Sambalpur]]. Reference TXN26577442.`
- FN LOCATION (format:title): `Hi, I'm Udant Dewan from [[Bongaigaon]]. My Aadhaar is 722713332`
- FN LOCATION (format:title): `IFSC CNRB0077975, branch [[Muzaffarnagar]]. Reference TXN85131999.`
- FN PERSON (format:title): `a from Mau reported that [[Arunima Dugal]] has not repaid ₹12000 se`
- FN PERSON (format:title): `Send the documents to [[Nandini Loyal]], Rajpur Sonarpur 478 845`
- FN PERSON (format:title): `Delivery for [[Lakshit Upadhyay]] at Mysore, PIN 380 902. `
- FP PERSON (other_entity:LOCATION): `Hi, I'm Udant Dewan from [[Bongaigaon]]. My Aadhaar is 722713332`
- FP PIN_CODE (distractor:AMOUNT): `MPK2596D). Monthly rent ₹[[125000]].`
- FP PERSON (other_entity:LOCATION): `IFSC CNRB0077975, branch [[Muzaffarnagar]]. Reference TXN85131999.`
- FP PIN_CODE (distractor:OTP): `0. Ref 508904077145, OTP [[377932]].`
- FP PERSON (other_entity:LOCATION): `e this: Abeer Dutta from [[Mau]] reported that Arunima Du`
- FP LOCATION (other_entity:PERSON): `a from Mau reported that [[Arunima Dugal]] has not repaid ₹12000 se`
- FP PERSON (other_text): `ar from Tiruchirappalli. [[My Aadhaar]] is 2062-9802-6214 and my`
- FP PERSON (other_text): `Your [[OTP]] for login is 348237. Do `
- FP PIN_CODE (distractor:OTP): `Your OTP for login is [[348237]]. Do not share it. Order `
- FP AADHAAR (distractor:ORDER_REF): `. Do not share it. Order [[498807398882]] will reach Nadiad 511124`
- FP PIN_CODE (distractor:AMOUNT): `Please transfer ₹[[450000]] to account holder Ekbal `
- FP PIN_CODE (distractor:OTP): `0. Ref 531243408379, OTP [[120480]].`
- FP PIN_CODE (distractor:AMOUNT): `Please transfer ₹[[450000]] to account holder Yatin `
- FP PERSON (other_text): `Your [[OTP]] for login is 256445. Do `
- FP PERSON (boundary_mismatch): `721@freecharge? it's for [[Aadi Naik's]] birthday gift. call me o`
- FP LOCATION (other_text): ` holder Damyanti Khatri, [[IFSC]] PUNB0929625, branch New `
- FP PERSON (distractor:OTP): ` Jalandhar, PIN 341 230. [[OTP 728437]]. Call +916032123071 on a`
- FP PERSON (boundary_mismatch): `348@okhdfcbank? it's for [[Unni Bhagat's]] birthday gift. call me o`
- FP PERSON (boundary_mismatch): `guneet.773@axl? it's for [[Guneet Bhat's]] birthday gift. call me o`
- FP LOCATION (other_entity:PHONE): `irthday gift. call me on [[+91]] 74467 53040 if it fails`
- FP AADHAAR (distractor:ORDER_REF): `: total Rs. 1,200, order [[480439751014]]. Thank you for shopping.`
- FP AADHAAR (distractor:ORDER_REF): `. Do not share it. Order [[809889433302]] will reach Jamalpur 213 `
- FP PHONE (distractor:ORDER_REF): `26: total INR 450, order [[917820269346]]. Thank you for shopping.`
- FP LOCATION (other_entity:PERSON): `Delivery for [[Bhavani Dugar]] at Tinsukia, PIN 396090.`
- FP LOCATION (other_text): ` holder Chandani Chawla, [[IFSC]] UTIB0211764, branch Bila`
- FP LOCATION (other_entity:PERSON): `Delivery for [[Janya Baral]] at Bhagalpur, PIN 187 95`
- FP LOCATION (other_entity:PAN): `or 7838803066. My PAN is [[KHSPD2670P.]]`
- FP PERSON (other_entity:AADHAAR): `Verification: [[Aadhaar 7459-2321-1680]], mobile 62817 93028, ema`
- FP AADHAAR (other_entity:PHONE): `8104285160, old one was +[[918847203596]]. Email me at patrickvasa`
- FP LOCATION (other_entity:UPI): `Dara says UPI payment to [[zaid398@paytm]] failed on 17/08/2026. Am`
- FP LOCATION (other_text): `unt holder Tanmayi Deol, [[IFSC]] HDFC0951253, branch Bett`
- FP PERSON (distractor:OTP): `t Jamnagar, PIN 754 328. [[OTP 764259]]. Call 94930 13038 on arr`
- FP LOCATION (other_entity:PHONE): `espalla25@example.org or [[+91]] 76507 95606. My PAN is C`
- FP LOCATION (other_entity:PHONE): `283 9570 and my phone is [[+91]] 98515 49025. My refund o`
- FP PERSON (other_entity:PAN): `eta_sagar54@example.com, [[PAN HFBPS0831Q.]]`
- FP PERSON (other_entity:PAN): `Name: Charles Date, PAN: [[DYIPD6668M]], Aadhaar: 8034-3963-1616`
- FP AADHAAR (other_entity:PHONE): `un 2026. Patient phone: +[[917695562010]]. Hospital: City Care, Bi`
- FP AADHAAR (other_entity:PHONE): `3811 03791, old one was +[[919991446177]]. Email me at christopher`
- FP PERSON (distractor:ORDER_REF): `get approved: INR 12000. [[Ref 954520757820]], OTP 479279.`
- FP PERSON (other_entity:UPI): `ey can u send ₹12,000 to [[kai14@axl]]? it's for Kai Chad's bir`
- FP LOCATION (other_entity:IFSC): `der Garima Mahajan, IFSC [[BARB0738306]], branch Arrah. Reference`
- FP LOCATION (other_entity:UPI): `repaid INR 4500 sent via [[mitali_291@waicici]] on 28/09/2026.`
- FP PERSON (distractor:ORDER_REF): `. Budget approved: ₹450. [[Ref 869124152834]], OTP 186997.`
- FP PERSON (other_entity:UPI): `awan says UPI payment to [[jasmit_710@axl]] failed on 22/12/2026. Am`
- FP PERSON (distractor:TXN): `Invoice [[TXN76901000]] dated 01/05/2026: total `

### Lenient matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 145 | 145 | 20 | 0 | 0.879 | 1.000 | 0.935 |
| PAN | 131 | 131 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PHONE | 330 | 330 | 1 | 0 | 0.997 | 1.000 | 0.998 |
| UPI | 101 | 101 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IFSC | 83 | 83 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EMAIL | 133 | 133 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PIN_CODE | 185 | 185 | 165 | 0 | 0.529 | 1.000 | 0.692 |
| PERSON | 510 | 435 | 172 | 75 | 0.717 | 0.853 | 0.779 |
| LOCATION | 318 | 92 | 29 | 226 | 0.760 | 0.289 | 0.419 |
| **Overall (pattern types)** | 1108 | 1108 | 186 | 0 | 0.856 | 1.000 | 0.923 |
| **Overall (all types)** | 1936 | 1635 | 387 | 301 | 0.809 | 0.845 | 0.826 |

### Leak rate (any-type coverage)

Share of gold spans with at least one non-space character left unmasked.

| Entity | Gold | Fully hidden | Leak rate |
|---|---:|---:|---:|
| AADHAAR | 145 | 145 | 0.000 |
| PAN | 131 | 131 | 0.000 |
| PHONE | 330 | 330 | 0.000 |
| UPI | 101 | 101 | 0.000 |
| IFSC | 83 | 83 | 0.000 |
| EMAIL | 133 | 133 | 0.000 |
| PIN_CODE | 185 | 185 | 0.000 |
| PERSON | 510 | 437 | 0.143 |
| LOCATION | 318 | 145 | 0.544 |
| **All** | 1936 | 1690 | 0.127 |

## Noisy (300 examples)

### Strict matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 80 | 0 | 15 | 80 | 0.000 | 0.000 | 0.000 |
| PAN | 79 | 0 | 0 | 79 | 0.000 | 0.000 | 0.000 |
| PHONE | 161 | 0 | 50 | 161 | 0.000 | 0.000 | 0.000 |
| UPI | 49 | 0 | 0 | 49 | 0.000 | 0.000 | 0.000 |
| IFSC | 40 | 0 | 0 | 40 | 0.000 | 0.000 | 0.000 |
| EMAIL | 72 | 0 | 0 | 72 | 0.000 | 0.000 | 0.000 |
| PIN_CODE | 105 | 0 | 82 | 105 | 0.000 | 0.000 | 0.000 |
| PERSON | 260 | 122 | 81 | 138 | 0.601 | 0.469 | 0.527 |
| LOCATION | 160 | 21 | 14 | 139 | 0.600 | 0.131 | 0.215 |
| **Overall (pattern types)** | 586 | 0 | 147 | 586 | 0.000 | 0.000 | 0.000 |
| **Overall (all types)** | 1006 | 143 | 242 | 863 | 0.371 | 0.142 | 0.206 |

#### Missed (FN) by entity and format

| Entity | Format | Count |
|---|---|---:|
| PERSON | upper | 86 |
| LOCATION | upper | 80 |
| PIN_CODE | hyphen | 68 |
| LOCATION | lower | 59 |
| PERSON | lower | 52 |
| PHONE | paren_plus91 | 48 |
| PHONE | dot_5_5 | 44 |
| PHONE | pairs | 44 |
| PAN | spaced | 40 |
| PAN | hyphen | 39 |
| EMAIL | bracket_at | 37 |
| PIN_CODE | dot | 37 |
| EMAIL | words | 35 |
| PHONE | line_break | 25 |
| UPI | spaced_at | 25 |
| UPI | bracket_at | 24 |
| IFSC | spaced | 22 |
| AADHAAR | mixed_sep | 21 |
| AADHAAR | dots | 20 |
| AADHAAR | double_space | 20 |
| AADHAAR | line_break | 19 |
| IFSC | hyphen | 18 |

#### Wrongly flagged (FP) by entity and cause

| Entity | Cause | Count |
|---|---|---:|
| PIN_CODE | distractor:OTP | 64 |
| PERSON | other_text | 50 |
| PHONE | boundary_mismatch | 48 |
| PIN_CODE | distractor:AMOUNT | 18 |
| PERSON | boundary_mismatch | 17 |
| AADHAAR | distractor:ORDER_REF | 15 |
| LOCATION | other_entity:PHONE | 7 |
| PERSON | other_entity:LOCATION | 5 |
| PERSON | other_entity:EMAIL | 4 |
| LOCATION | other_entity:PERSON | 3 |
| LOCATION | other_entity:EMAIL | 3 |
| PERSON | distractor:ORDER_REF | 2 |
| PHONE | distractor:ORDER_REF | 2 |
| PERSON | other_entity:UPI | 2 |
| PERSON | other_entity:PAN | 1 |
| LOCATION | other_text | 1 |

#### Examples

- FN LOCATION (format:upper): ` 704356222253 will reach [[THANJAVUR]] 361-044 by 12/05/2026.`
- FN PIN_CODE (format:hyphen): `253 will reach THANJAVUR [[361-044]] by 12/05/2026.`
- FN EMAIL (format:bracket_at): `nalyst role. Reach me at [[wakeetadesai38[at]example.net]] or +91 75638\n83379. My P`
- FN PHONE (format:line_break): `esai38[at]example.net or [[+91 75638\n83379]]. My PAN is NDPPD 2989 A.`
- FN PAN (format:spaced): `1 75638\n83379. My PAN is [[NDPPD 2989 A]].`
- FN PERSON (format:upper): `ppointment confirmed for [[YAMINI SIDHU]] on 16 Sep 2026. Patient `
- FN PHONE (format:dot_5_5): `Sep 2026. Patient phone: [[91049.54311]]. Hospital: City Care, ne`
- FN LOCATION (format:lower): `11. Hospital: City Care, [[nellore]] 153-027.`
- FN PIN_CODE (format:hyphen): `ital: City Care, nellore [[153-027]].`
- FN UPI (format:spaced_at): `ANAN says UPI payment to [[isaiah803 @ ibl]] failed on 02/11/2026. Am`
- FN LOCATION (format:lower): `uments to aarini grewal, [[naihati]] 278-187. Mobile (+91) 88`
- FN PIN_CODE (format:hyphen): `o aarini grewal, naihati [[278-187]]. Mobile (+91) 88124 2689`
- FN PHONE (format:paren_plus91): ` naihati 278-187. Mobile [[(+91) 88124 26892]]. Bank IFSC UTIB 0648842.`
- FN IFSC (format:spaced): `) 88124 26892. Bank IFSC [[UTIB 0648842]].`
- FN PERSON (format:upper): `Can you summarise this: [[CHAKRIKA HANS]] from PHAGWARA reported t`
- FN LOCATION (format:upper): `this: CHAKRIKA HANS from [[PHAGWARA]] reported that nidra sane`
- FN PERSON (format:lower): `m PHAGWARA reported that [[nidra sane]] has not repaid INR 45000`
- FN UPI (format:spaced_at): `paid INR 450000 sent via [[chakrika_769 @ ybl]] on 22 Sep 2026.`
- FN AADHAAR (format:line_break): ` GABRIEL RATTAN (Aadhaar [[9965 6070\n5304]]) and GIRISH GOYAL (PAN X`
- FN PAN (format:spaced): `4) and GIRISH GOYAL (PAN [[XCGPR 2394 F]]). Monthly rent Rs. 125,0`
- FN PAN (format:hyphen): `: Name: LOGAN SOOD, PAN: [[JTCPS-9060-C]], Aadhaar: 9114 8141-0866`
- FN AADHAAR (format:mixed_sep): `: JTCPS-9060-C, Aadhaar: [[9114 8141-0866]], Address: KULTI - 684.55`
- FN LOCATION (format:upper): `9114 8141-0866, Address: [[KULTI]] - 684.555. Contact logan`
- FN PIN_CODE (format:dot): `1-0866, Address: KULTI - [[684.555]]. Contact logan_sood31[at`
- FN EMAIL (format:bracket_at): `KULTI - 684.555. Contact [[logan_sood31[at]example.com]].`
- FN PHONE (format:pairs): `Jun 2026. Patient phone: [[+91 75 75 31 51 73]]. Hospital: City Care, NO`
- FN PERSON (format:upper): `KYC details: Name: [[SANYA LOKE]], PAN: DBEPL-1885-I, Aadh`
- FN PAN (format:hyphen): `: Name: SANYA LOKE, PAN: [[DBEPL-1885-I]], Aadhaar: 5477 1609\n1251`
- FN AADHAAR (format:line_break): `: DBEPL-1885-I, Aadhaar: [[5477 1609\n1251]], Address: BARASAT - 687.`
- FN PIN_CODE (format:dot): `1251, Address: BARASAT - [[687.047]]. Contact sanyaloke83 at `
- FN EMAIL (format:words): `RASAT - 687.047. Contact [[sanyaloke83 at example dot org]].`
- FN PIN_CODE (format:dot): `ents to ADVAY LAL, NOIDA [[285.002]]. Mobile 78253.26433. Ban`
- FN PHONE (format:dot_5_5): `L, NOIDA 285.002. Mobile [[78253.26433]]. Bank IFSC CNRB 0104618.`
- FN IFSC (format:spaced): `e 78253.26433. Bank IFSC [[CNRB 0104618]].`
- FN PERSON (format:lower): `Delivery for [[udyati mohanty]] at MACHILIPATNAM, PIN 18`
- FN PHONE (format:dot_5_5): `81.046. OTP 447553. Call [[73501.75056]] on arrival.`
- FN AADHAAR (format:dots): `rom SAGAR. My Aadhaar is [[7746.2051.4470]] and my phone is +91 69 1`
- FN PHONE (format:pairs): `051.4470 and my phone is [[+91 69 18 37 76 17]]. My refund of INR 450 is`
- FN LOCATION (format:lower): ` this: OJASVI SINHA from [[shahjahanpur]] reported that FINN VORA `
- FN UPI (format:bracket_at): `t repaid ₹4,500 sent via [[ojasvi.242[at]axl]] on 19 Dec 2026.`
- FN PERSON (format:lower): `Can you summarise this: [[sanya wable]] from SOLAPUR reported th`
- FN UPI (format:spaced_at): `paid Rs. 25,000 sent via [[sanya.164 @ ibl]] on 04/02/2026.`
- FN AADHAAR (format:double_space): ` DEHRADUN. My Aadhaar is [[9897  6104  0288]] and my phone is +91 60 8`
- FN PHONE (format:pairs): `04  0288 and my phone is [[+91 60 83 05 96 81]]. My refund of INR 12000 `
- FN UPI (format:bracket_at): `MDAR says UPI payment to [[aarush_605[at]okicici]] failed on 25/12/2026. Am`
- FN AADHAAR (format:double_space): `Verification: Aadhaar [[2205  9084  4855]], mobile (+91) 74360 2922`
- FN PHONE (format:paren_plus91): `2205  9084  4855, mobile [[(+91) 74360 29225]], email elijah dot bath31`
- FN EMAIL (format:words): `(+91) 74360 29225, email [[elijah dot bath31 at example dot org]], PAN ABBPB-8589-A.`
- FN PAN (format:hyphen): ` at example dot org, PAN [[ABBPB-8589-A]].`
- FN AADHAAR (format:double_space): `: ZFRPP-2129-R, Aadhaar: [[4526  0690  1721]], Address: HOSUR - 545-76`
- FN EMAIL (format:bracket_at): `HOSUR - 545-762. Contact [[pallavi_padmanabhan94[at]example.com]].`
- FN PHONE (format:paren_plus91): `83550.98802, old one was [[(+91) 71417 74162]]. Email me at darpan_bisw`
- FN PHONE (format:line_break): `LAPPUZHA 129-112. Mobile [[+91 61356\n19733]]. Bank IFSC BARB 0158216.`
- FN IFSC (format:spaced): `1 61356\n19733. Bank IFSC [[BARB 0158216]].`
- FN AADHAAR (format:line_break): `PRANIT DESHMUKH (Aadhaar [[9361 0403\n9960]]) and osha prasad (PAN ZW`
- FN AADHAAR (format:dots): `een ladli karpe (Aadhaar [[2220.0392.1020]]) and yug sharma (PAN KIL`
- FN AADHAAR (format:dots): `Verification: Aadhaar [[5813.1692.4205]], mobile 94080.42481, ema`
- FN AADHAAR (format:mixed_sep): `etween ONI BABU (Aadhaar [[6876 5675-1450]]) and wridesh jhaveri (PA`
- FN PHONE (format:line_break): `Jan 2026. Patient phone: [[+91 63683\n83754]]. Hospital: City Care, am`
- FN IFSC (format:hyphen): `der chanakya konda, IFSC [[BARB-0824906]], branch rewa. Reference `
- FN EMAIL (format:words): `91 76 60 88 24 30, email [[revakaur1 at example dot org]], PAN SYTPK 5179 S.`
- FN PAN (format:spaced): ` at example dot org, PAN [[SYTPK 5179 S]].`
- FN AADHAAR (format:mixed_sep): `Verification: Aadhaar [[2621 1926-8267]], mobile +91 68 13 10 18 `
- FN UPI (format:bracket_at): `ohit says UPI payment to [[amrita248[at]okaxis]] failed on 25 Dec 2026. A`
- FN IFSC (format:hyphen): `) 70446 61155. Bank IFSC [[PUNB-0873157]].`
- FN IFSC (format:hyphen): `) 80774 64301. Bank IFSC [[PUNB-0096291]].`
- FP PIN_CODE (distractor:OTP): `0. Ref 848294954862, OTP [[646579]].`
- FP PERSON (other_text): `Your [[OTP]] for login is 592126. Do `
- FP PIN_CODE (distractor:OTP): `Your OTP for login is [[592126]]. Do not share it. Order `
- FP PIN_CODE (distractor:OTP): `0. Ref 861678616752, OTP [[585166]].`
- FP PERSON (other_text): `ng for the analyst role. [[Reach]] me at wakeetadesai38[at]`
- FP PHONE (boundary_mismatch): `ti 278-187. Mobile (+91) [[88124 26892]]. Bank IFSC UTIB 0648842.`
- FP PERSON (boundary_mismatch): `summarise this: CHAKRIKA [[HANS]] from PHAGWARA reported t`
- FP PIN_CODE (distractor:AMOUNT): ` sane has not repaid INR [[450000]] sent via chakrika_769 @ `
- FP PERSON (other_entity:LOCATION): `YADAVI MUKHOPADHYAY from [[SAGAR]]. My Aadhaar is 7746.2051`
- FP PERSON (other_text): `MUKHOPADHYAY from SAGAR. [[My Aadhaar]] is 7746.2051.4470 and my`
- FP LOCATION (other_entity:PERSON): `Can you summarise this: [[sanya]] wable from SOLAPUR repor`
- FP PERSON (other_entity:LOCATION): `e this: sanya wable from [[SOLAPUR]] reported that isaac bhat`
- FP PHONE (boundary_mismatch): `9084  4855, mobile (+91) [[74360 29225]], email elijah dot bath31`
- FP PHONE (boundary_mismatch): `98802, old one was (+91) [[71417 74162]]. Email me at darpan_bisw`
- FP LOCATION (other_entity:PHONE): `irthday gift. call me on [[+91]] 77 17 86 24 68 if it fai`
- FP PIN_CODE (distractor:AMOUNT): `K-1613-N). Monthly rent ₹[[450000]].`
- FP PERSON (other_entity:EMAIL): `91 76 60 88 24 30, email [[revakaur1]] at example dot org, PAN `
- FP PERSON (other_entity:EMAIL): `91 68 13 10 18 40, email [[logan dot thakur20]] at example dot com, PAN `
- FP PIN_CODE (distractor:AMOUNT): `767.93675. My refund of ₹[[125000]] is 3 weeks late (order 6`
- FP AADHAAR (distractor:ORDER_REF): `0 is 3 weeks late (order [[615165257182]]). Please help.`
- FP PERSON (boundary_mismatch): `Hi, I'm nilima [[dixit]] from GANDHINAGAR. My Aad`
- FP LOCATION (other_entity:PHONE): `370\n8823 and my phone is [[+91]] 73 77 80 42 63. My refun`
- FP AADHAAR (distractor:ORDER_REF): `. Do not share it. Order [[543409682547]] will reach ROHTAK 771-10`
- FP PERSON (boundary_mismatch): `Delivery for balveer [[bora]] at DHARMAVARAM, PIN 158-`
- FP PERSON (other_entity:LOCATION): `y for siddharth gupta at [[NANGLOI JAT]], PIN 781-339. OTP 579389`
- FP AADHAAR (distractor:ORDER_REF): `total Rs. 450,000, order [[272204421741]]. Thank you for shopping.`
- FP LOCATION (other_entity:PHONE): `irthday gift. call me on [[+91]] 64 30 22 04 22 if it fai`
- FP PERSON (other_entity:PAN): `ri94 at example dot com, [[PAN YNVPC]] 8998 J.`
- FP LOCATION (other_entity:EMAIL): `nalyst role. Reach me at [[rajeshri_kata67[at]example.org]] or (+91) 99395 00543. My`
- FP PERSON (distractor:ORDER_REF): `et approved: INR 125000. [[Ref 250774521556]], OTP 267044.`
- FP LOCATION (other_entity:EMAIL): `nalyst role. Reach me at [[balhaarparsa11]] at example dot com or 63`
- FP PHONE (distractor:ORDER_REF): `0 is 3 weeks late (order [[916357779476]]). Please help.`
- FP PERSON (other_entity:EMAIL): `85381.82491. Email me at [[poojashere16]] at example dot net.`
- FP PERSON (distractor:ORDER_REF): `get approved: Rs. 4,500. [[Ref 240124106607]], OTP 194167.`
- FP LOCATION (other_entity:PERSON): `BONGAIGAON reported that [[tejas]] sandal has not repaid ₹1`
- FP PHONE (distractor:ORDER_REF): `026: total ₹25000, order [[919374657151]]. Thank you for shopping.`
- FP LOCATION (other_entity:PERSON): `lima.263 @ ibl? it's for [[neelima butala's]] birthday gift. call me o`
- FP PERSON (other_entity:UPI): `AKTA says UPI payment to [[jagvi366 @]] okhdfcbank failed on 13 `
- FP PERSON (other_entity:UPI): `d ₹125,000 to xalak687 @ [[axl]]? it's for xalak ganesan'`
- FP LOCATION (other_entity:EMAIL): `79157\n36334. Email me at [[balendrasaini3]] at example dot org.`
- FP LOCATION (other_text): `ount holder yuvraj saha, [[IFSC]] SBIN-0321304, branch GOP`

### Lenient matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 80 | 0 | 15 | 80 | 0.000 | 0.000 | 0.000 |
| PAN | 79 | 0 | 0 | 79 | 0.000 | 0.000 | 0.000 |
| PHONE | 161 | 48 | 2 | 113 | 0.960 | 0.298 | 0.455 |
| UPI | 49 | 0 | 0 | 49 | 0.000 | 0.000 | 0.000 |
| IFSC | 40 | 0 | 0 | 40 | 0.000 | 0.000 | 0.000 |
| EMAIL | 72 | 0 | 0 | 72 | 0.000 | 0.000 | 0.000 |
| PIN_CODE | 105 | 0 | 82 | 105 | 0.000 | 0.000 | 0.000 |
| PERSON | 260 | 139 | 64 | 121 | 0.685 | 0.535 | 0.600 |
| LOCATION | 160 | 21 | 14 | 139 | 0.600 | 0.131 | 0.215 |
| **Overall (pattern types)** | 586 | 48 | 99 | 538 | 0.327 | 0.082 | 0.131 |
| **Overall (all types)** | 1006 | 208 | 177 | 798 | 0.540 | 0.207 | 0.299 |

### Leak rate (any-type coverage)

Share of gold spans with at least one non-space character left unmasked.

| Entity | Gold | Fully hidden | Leak rate |
|---|---:|---:|---:|
| AADHAAR | 80 | 0 | 1.000 |
| PAN | 79 | 0 | 1.000 |
| PHONE | 161 | 0 | 1.000 |
| UPI | 49 | 0 | 1.000 |
| IFSC | 40 | 0 | 1.000 |
| EMAIL | 72 | 1 | 0.986 |
| PIN_CODE | 105 | 0 | 1.000 |
| PERSON | 260 | 126 | 0.515 |
| LOCATION | 160 | 26 | 0.838 |
| **All** | 1006 | 153 | 0.848 |

