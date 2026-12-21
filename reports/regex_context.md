# Detector evaluation: `regex_context` on the dev set

All data is synthetic. Clean = formats the regexes were designed for. Noisy = realistic formats they were not designed for. The dev set uses the templates the rules were checked on.

## Clean (600 examples)

### Strict matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 145 | 145 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PAN | 131 | 131 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PHONE | 330 | 330 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UPI | 101 | 101 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IFSC | 83 | 83 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EMAIL | 133 | 133 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PIN_CODE | 185 | 185 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PERSON | 510 | 0 | 0 | 510 | 0.000 | 0.000 | 0.000 |
| LOCATION | 318 | 0 | 0 | 318 | 0.000 | 0.000 | 0.000 |
| **Overall (pattern types)** | 1108 | 1108 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| **Overall (all types)** | 1936 | 1108 | 0 | 828 | 1.000 | 0.572 | 0.728 |

#### Missed (FN) by entity and format

| Entity | Format | Count |
|---|---|---:|
| PERSON | title | 510 |
| LOCATION | title | 318 |

#### Wrongly flagged (FP) by entity and cause

| Entity | Cause | Count |
|---|---|---:|

#### Examples

- FN PERSON (format:title): `r ₹450 to account holder [[Isaac Bakshi]], IFSC UTIB0117550, branc`
- FN LOCATION (format:title): `IFSC UTIB0117550, branch [[Sambalpur]]. Reference TXN26577442.`
- FN PERSON (format:title): `Hi, I'm [[Udant Dewan]] from Bongaigaon. My Aadh`
- FN LOCATION (format:title): `Hi, I'm Udant Dewan from [[Bongaigaon]]. My Aadhaar is 722713332`
- FN PERSON (format:title): `Rent agreement between [[Gagan Sami]] (Aadhaar 9396 5687 2030)`
- FN LOCATION (format:title): `IFSC CNRB0077975, branch [[Muzaffarnagar]]. Reference TXN85131999.`

### Lenient matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 145 | 145 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PAN | 131 | 131 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PHONE | 330 | 330 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UPI | 101 | 101 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IFSC | 83 | 83 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EMAIL | 133 | 133 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PIN_CODE | 185 | 185 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PERSON | 510 | 0 | 0 | 510 | 0.000 | 0.000 | 0.000 |
| LOCATION | 318 | 0 | 0 | 318 | 0.000 | 0.000 | 0.000 |
| **Overall (pattern types)** | 1108 | 1108 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| **Overall (all types)** | 1936 | 1108 | 0 | 828 | 1.000 | 0.572 | 0.728 |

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
| PERSON | 510 | 0 | 1.000 |
| LOCATION | 318 | 0 | 1.000 |
| **All** | 1936 | 1108 | 0.428 |

## Noisy (300 examples)

### Strict matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 80 | 0 | 0 | 80 | 0.000 | 0.000 | 0.000 |
| PAN | 79 | 0 | 0 | 79 | 0.000 | 0.000 | 0.000 |
| PHONE | 161 | 0 | 48 | 161 | 0.000 | 0.000 | 0.000 |
| UPI | 49 | 0 | 0 | 49 | 0.000 | 0.000 | 0.000 |
| IFSC | 40 | 0 | 0 | 40 | 0.000 | 0.000 | 0.000 |
| EMAIL | 72 | 0 | 0 | 72 | 0.000 | 0.000 | 0.000 |
| PIN_CODE | 105 | 0 | 0 | 105 | 0.000 | 0.000 | 0.000 |
| PERSON | 260 | 0 | 0 | 260 | 0.000 | 0.000 | 0.000 |
| LOCATION | 160 | 0 | 0 | 160 | 0.000 | 0.000 | 0.000 |
| **Overall (pattern types)** | 586 | 0 | 48 | 586 | 0.000 | 0.000 | 0.000 |
| **Overall (all types)** | 1006 | 0 | 48 | 1006 | 0.000 | 0.000 | 0.000 |

#### Missed (FN) by entity and format

| Entity | Format | Count |
|---|---|---:|
| PERSON | lower | 131 |
| PERSON | upper | 129 |
| LOCATION | upper | 87 |
| LOCATION | lower | 73 |
| PIN_CODE | hyphen | 68 |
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
| PHONE | boundary_mismatch | 48 |

#### Examples

- FN LOCATION (format:upper): ` 704356222253 will reach [[THANJAVUR]] 361-044 by 12/05/2026.`
- FN PIN_CODE (format:hyphen): `253 will reach THANJAVUR [[361-044]] by 12/05/2026.`
- FN PERSON (format:lower): `Dear HR, I am [[wakeeta desai]], applying for the analys`
- FN EMAIL (format:bracket_at): `nalyst role. Reach me at [[wakeetadesai38[at]example.net]] or +91 75638\n83379. My P`
- FN PHONE (format:line_break): `esai38[at]example.net or [[+91 75638\n83379]]. My PAN is NDPPD 2989 A.`
- FN PAN (format:spaced): `1 75638\n83379. My PAN is [[NDPPD 2989 A]].`
- FN PERSON (format:upper): `ppointment confirmed for [[YAMINI SIDHU]] on 16 Sep 2026. Patient `
- FN PHONE (format:dot_5_5): `Sep 2026. Patient phone: [[91049.54311]]. Hospital: City Care, ne`
- FN LOCATION (format:lower): `11. Hospital: City Care, [[nellore]] 153-027.`
- FN PIN_CODE (format:hyphen): `ital: City Care, nellore [[153-027]].`
- FN PERSON (format:upper): `Ticket #24085: customer [[ISAIAH NARAYANAN]] says UPI payment to isai`
- FN UPI (format:spaced_at): `ANAN says UPI payment to [[isaiah803 @ ibl]] failed on 02/11/2026. Am`
- FN PERSON (format:lower): `Send the documents to [[aarini grewal]], naihati 278-187. Mobile`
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
- FN PAN (format:hyphen): `: Name: SANYA LOKE, PAN: [[DBEPL-1885-I]], Aadhaar: 5477 1609\n1251`
- FN AADHAAR (format:line_break): `: DBEPL-1885-I, Aadhaar: [[5477 1609\n1251]], Address: BARASAT - 687.`
- FN PIN_CODE (format:dot): `1251, Address: BARASAT - [[687.047]]. Contact sanyaloke83 at `
- FN EMAIL (format:words): `RASAT - 687.047. Contact [[sanyaloke83 at example dot org]].`
- FN PIN_CODE (format:dot): `ents to ADVAY LAL, NOIDA [[285.002]]. Mobile 78253.26433. Ban`
- FN PHONE (format:dot_5_5): `L, NOIDA 285.002. Mobile [[78253.26433]]. Bank IFSC CNRB 0104618.`
- FN IFSC (format:spaced): `e 78253.26433. Bank IFSC [[CNRB 0104618]].`
- FN PHONE (format:dot_5_5): `81.046. OTP 447553. Call [[73501.75056]] on arrival.`
- FN AADHAAR (format:dots): `rom SAGAR. My Aadhaar is [[7746.2051.4470]] and my phone is +91 69 1`
- FN PHONE (format:pairs): `051.4470 and my phone is [[+91 69 18 37 76 17]]. My refund of INR 450 is`
- FN LOCATION (format:lower): ` this: OJASVI SINHA from [[shahjahanpur]] reported that FINN VORA `
- FN UPI (format:bracket_at): `t repaid ₹4,500 sent via [[ojasvi.242[at]axl]] on 19 Dec 2026.`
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
- FP PHONE (boundary_mismatch): `ti 278-187. Mobile (+91) [[88124 26892]]. Bank IFSC UTIB 0648842.`
- FP PHONE (boundary_mismatch): `9084  4855, mobile (+91) [[74360 29225]], email elijah dot bath31`
- FP PHONE (boundary_mismatch): `98802, old one was (+91) [[71417 74162]]. Email me at darpan_bisw`

### Lenient matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 80 | 0 | 0 | 80 | 0.000 | 0.000 | 0.000 |
| PAN | 79 | 0 | 0 | 79 | 0.000 | 0.000 | 0.000 |
| PHONE | 161 | 48 | 0 | 113 | 1.000 | 0.298 | 0.459 |
| UPI | 49 | 0 | 0 | 49 | 0.000 | 0.000 | 0.000 |
| IFSC | 40 | 0 | 0 | 40 | 0.000 | 0.000 | 0.000 |
| EMAIL | 72 | 0 | 0 | 72 | 0.000 | 0.000 | 0.000 |
| PIN_CODE | 105 | 0 | 0 | 105 | 0.000 | 0.000 | 0.000 |
| PERSON | 260 | 0 | 0 | 260 | 0.000 | 0.000 | 0.000 |
| LOCATION | 160 | 0 | 0 | 160 | 0.000 | 0.000 | 0.000 |
| **Overall (pattern types)** | 586 | 48 | 0 | 538 | 1.000 | 0.082 | 0.151 |
| **Overall (all types)** | 1006 | 48 | 0 | 958 | 1.000 | 0.048 | 0.091 |

### Leak rate (any-type coverage)

Share of gold spans with at least one non-space character left unmasked.

| Entity | Gold | Fully hidden | Leak rate |
|---|---:|---:|---:|
| AADHAAR | 80 | 0 | 1.000 |
| PAN | 79 | 0 | 1.000 |
| PHONE | 161 | 0 | 1.000 |
| UPI | 49 | 0 | 1.000 |
| IFSC | 40 | 0 | 1.000 |
| EMAIL | 72 | 0 | 1.000 |
| PIN_CODE | 105 | 0 | 1.000 |
| PERSON | 260 | 0 | 1.000 |
| LOCATION | 160 | 0 | 1.000 |
| **All** | 1006 | 0 | 1.000 |

