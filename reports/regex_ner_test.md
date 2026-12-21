# Detector evaluation: `regex_ner` on the test set

All data is synthetic. Clean = formats the regexes were designed for. Noisy = realistic formats they were not designed for. The test set uses held-out templates never used to tune the context rules.

## Clean (600 examples)

### Strict matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 101 | 101 | 17 | 0 | 0.856 | 1.000 | 0.922 |
| PAN | 50 | 50 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PHONE | 146 | 146 | 2 | 0 | 0.986 | 1.000 | 0.993 |
| UPI | 88 | 88 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IFSC | 58 | 58 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EMAIL | 94 | 94 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PIN_CODE | 101 | 101 | 165 | 0 | 0.380 | 1.000 | 0.550 |
| PERSON | 453 | 322 | 105 | 131 | 0.754 | 0.711 | 0.732 |
| LOCATION | 253 | 93 | 18 | 160 | 0.838 | 0.368 | 0.511 |
| **Overall (pattern types)** | 638 | 638 | 184 | 0 | 0.776 | 1.000 | 0.874 |
| **Overall (all types)** | 1344 | 1053 | 307 | 291 | 0.774 | 0.783 | 0.779 |

#### Missed (FN) by entity and format

| Entity | Format | Count |
|---|---|---:|
| LOCATION | title | 160 |
| PERSON | title | 131 |

#### Wrongly flagged (FP) by entity and cause

| Entity | Cause | Count |
|---|---|---:|
| PIN_CODE | distractor:OTP | 108 |
| PIN_CODE | distractor:AMOUNT | 57 |
| PERSON | boundary_mismatch | 53 |
| PERSON | other_entity:LOCATION | 32 |
| AADHAAR | distractor:ORDER_REF | 17 |
| PERSON | other_entity:PAN | 12 |
| LOCATION | other_entity:PERSON | 8 |
| LOCATION | other_entity:PAN | 7 |
| PERSON | distractor:ORDER_REF | 4 |
| PERSON | other_text | 3 |
| PHONE | distractor:ORDER_REF | 2 |
| LOCATION | other_entity:EMAIL | 1 |
| LOCATION | boundary_mismatch | 1 |
| LOCATION | other_entity:PHONE | 1 |
| PERSON | distractor:TXN | 1 |

#### Examples

- FN PERSON (format:title): `Beneficiary [[Abhimanyu Chana]] added. IFSC SBIN0098060.`
- FN LOCATION (format:title): `eck-in at Hotel Sunrise, [[Raichur]] on 17/02/2026.`
- FN LOCATION (format:title): `9610-4020-3155 | Ward 7, [[Pune]] Civil Hospital`
- FN PERSON (format:title): `Beneficiary [[Ubika Dixit]] added. IFSC BARB0281191.`
- FN PERSON (format:title): `Regards,\n[[Yahvi Sur]]\nyahvi_sur68@example.com `
- FN LOCATION (format:title): `eck-in at Hotel Sunrise, [[Aurangabad]] on 12 Jan 2026.`
- FP PERSON (boundary_mismatch): `[[Beneficiary Abhimanyu Chana]] added. IFSC SBIN0098060.`
- FP PERSON (boundary_mismatch): `[[Beneficiary Ubika Dixit]] added. IFSC BARB0281191.`
- FP LOCATION (other_entity:PERSON): `Regards,\n[[Yahvi Sur]]\nyahvi_sur68@example.com `
- FP PERSON (distractor:ORDER_REF): `[[Policy 774030205096]] renewed on 11 Jan 2026. `
- FP PIN_CODE (distractor:OTP): `[[894724]] is your verification cod`
- FP PIN_CODE (distractor:OTP): `Code [[197380]] for your order of ₹12500`
- FP PIN_CODE (distractor:AMOUNT): `97380 for your order of ₹[[125000]]. Delivery to Kolkata - 5`
- FP PIN_CODE (distractor:AMOUNT): `90884347290. COD amount ₹[[450000]].`
- FP PIN_CODE (distractor:OTP): `Code [[609776]] for your order of INR 12`
- FP PIN_CODE (distractor:AMOUNT): `76 for your order of INR [[125000]]. Delivery to Sagar - 649`
- FP PERSON (other_entity:LOCATION): ` INR 125000. Delivery to [[Sagar]] - 649 318 tomorrow.`
- FP PERSON (distractor:ORDER_REF): `[[Policy 767545140582]] renewed on 23 Jun 2026. `
- FP PERSON (other_entity:LOCATION): `eck-in at Hotel Sunrise, [[Katni]] on 20 Mar 2026.`
- FP PERSON (boundary_mismatch): `[[Beneficiary Anusha Kala]] added. IFSC UTIB0579099.`
- FP PERSON (other_entity:PAN): `Pls update my KYC. [[pan GZJPM4026S]], aadhar 353800605257. my`
- FP LOCATION (other_entity:EMAIL): `353800605257. my mail is [[lajita_morar65@example.org]]`
- FP PERSON (other_entity:LOCATION): `der of ₹450. Delivery to [[Gulbarga]] - 143180 tomorrow.`
- FP AADHAAR (distractor:ORDER_REF): `470 915. Consignment no. [[505773383140]]. COD amount ₹12000.`
- FP LOCATION (other_entity:PERSON): ` signed by Jai Banik and [[Tejas Walla]] for a flat in Siwan. Dep`
- FP LOCATION (other_entity:PERSON): `Contact [[Ojas Prashad]] at +919514178037 or ojas`
- FP AADHAAR (distractor:ORDER_REF): `Booking ID [[313617351315]] confirmed. Guest: Bimala`
- FP AADHAAR (distractor:ORDER_REF): `UTR [[483947732475]]: ₹450 credited from Zarn`
- FP LOCATION (other_entity:PAN): `Pls update my KYC. pan [[TINPK6165W]], aadhar 9550 7502 3437. `
- FP PERSON (other_entity:PAN): `Pls update my KYC. [[pan WTVPM1678I]], aadhar 2732 1890 8341. `
- FP PERSON (other_text): ` 34 | UID 401911176833 | [[Ward 7]], Navi Mumbai Civil Hospi`
- FP PERSON (distractor:ORDER_REF): `[[Policy 751960750308]] renewed on 6 Mar 2026. P`
- FP PERSON (other_entity:PAN): `Pls update my KYC. [[pan VAFPD2392X]], aadhar 7026-6472-8907. `
- FP LOCATION (other_entity:PAN): `Pls update my KYC. [[pan WEXPB1642Y]], aadhar 254874047256. my`
- FP LOCATION (boundary_mismatch): `ng address: 14, MG Road, [[Hubli]]–Dharwad, 445176. Consign`
- FP LOCATION (other_entity:PAN): `Pls update my KYC. [[pan VNFPS9016A]], aadhar 7759-0926-9633. `
- FP PERSON (other_text): `4 | UID 9985 0103 8088 | [[Ward 7]], Ulhasnagar Civil Hospit`
- FP LOCATION (other_entity:PHONE): `Contact Radhika Tak at [[+91]] 86503 06317 or radhika_8`
- FP PERSON (other_text): `4 | UID 2996 9041 0372 | [[Ward 7]], Navi Mumbai Civil Hospi`
- FP PERSON (distractor:TXN): `osit Rs. 25,000, receipt [[TXN81797178]].`
- FP PHONE (distractor:ORDER_REF): `Policy [[919494463721]] renewed on 11 Dec 2026. `
- FP PHONE (distractor:ORDER_REF): `Policy [[916724848131]] renewed on 8 Jun 2026. P`

### Lenient matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 101 | 101 | 17 | 0 | 0.856 | 1.000 | 0.922 |
| PAN | 50 | 50 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PHONE | 146 | 146 | 2 | 0 | 0.986 | 1.000 | 0.993 |
| UPI | 88 | 88 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IFSC | 58 | 58 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EMAIL | 94 | 94 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| PIN_CODE | 101 | 101 | 165 | 0 | 0.380 | 1.000 | 0.550 |
| PERSON | 453 | 374 | 53 | 79 | 0.876 | 0.826 | 0.850 |
| LOCATION | 253 | 94 | 17 | 159 | 0.847 | 0.372 | 0.516 |
| **Overall (pattern types)** | 638 | 638 | 184 | 0 | 0.776 | 1.000 | 0.874 |
| **Overall (all types)** | 1344 | 1106 | 254 | 238 | 0.813 | 0.823 | 0.818 |

### Leak rate (any-type coverage)

Share of gold spans with at least one non-space character left unmasked.

| Entity | Gold | Fully hidden | Leak rate |
|---|---:|---:|---:|
| AADHAAR | 101 | 101 | 0.000 |
| PAN | 50 | 50 | 0.000 |
| PHONE | 146 | 146 | 0.000 |
| UPI | 88 | 88 | 0.000 |
| IFSC | 58 | 58 | 0.000 |
| EMAIL | 94 | 94 | 0.000 |
| PIN_CODE | 101 | 101 | 0.000 |
| PERSON | 453 | 380 | 0.161 |
| LOCATION | 253 | 124 | 0.510 |
| **All** | 1344 | 1142 | 0.150 |

## Noisy (300 examples)

### Strict matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 53 | 0 | 12 | 53 | 0.000 | 0.000 | 0.000 |
| PAN | 29 | 0 | 0 | 29 | 0.000 | 0.000 | 0.000 |
| PHONE | 71 | 0 | 21 | 71 | 0.000 | 0.000 | 0.000 |
| UPI | 55 | 0 | 0 | 55 | 0.000 | 0.000 | 0.000 |
| IFSC | 23 | 0 | 0 | 23 | 0.000 | 0.000 | 0.000 |
| EMAIL | 49 | 0 | 0 | 49 | 0.000 | 0.000 | 0.000 |
| PIN_CODE | 58 | 0 | 70 | 58 | 0.000 | 0.000 | 0.000 |
| PERSON | 215 | 80 | 51 | 135 | 0.611 | 0.372 | 0.462 |
| LOCATION | 128 | 27 | 6 | 101 | 0.818 | 0.211 | 0.335 |
| **Overall (pattern types)** | 338 | 0 | 103 | 338 | 0.000 | 0.000 | 0.000 |
| **Overall (all types)** | 681 | 107 | 160 | 574 | 0.401 | 0.157 | 0.226 |

#### Missed (FN) by entity and format

| Entity | Format | Count |
|---|---|---:|
| PERSON | upper | 71 |
| PERSON | lower | 64 |
| LOCATION | upper | 52 |
| LOCATION | lower | 49 |
| PIN_CODE | dot | 33 |
| UPI | spaced_at | 29 |
| EMAIL | bracket_at | 28 |
| UPI | bracket_at | 26 |
| PIN_CODE | hyphen | 25 |
| PHONE | pairs | 24 |
| EMAIL | words | 21 |
| PHONE | paren_plus91 | 21 |
| PAN | hyphen | 19 |
| AADHAAR | dots | 17 |
| AADHAAR | line_break | 16 |
| PHONE | line_break | 13 |
| PHONE | dot_5_5 | 13 |
| IFSC | spaced | 12 |
| AADHAAR | double_space | 11 |
| IFSC | hyphen | 11 |
| PAN | spaced | 10 |
| AADHAAR | mixed_sep | 9 |

#### Wrongly flagged (FP) by entity and cause

| Entity | Cause | Count |
|---|---|---:|
| PIN_CODE | distractor:OTP | 52 |
| PERSON | boundary_mismatch | 32 |
| PHONE | boundary_mismatch | 21 |
| PIN_CODE | distractor:AMOUNT | 18 |
| AADHAAR | distractor:ORDER_REF | 12 |
| PERSON | other_entity:EMAIL | 6 |
| PERSON | distractor:ORDER_REF | 3 |
| LOCATION | other_entity:PERSON | 3 |
| PERSON | other_entity:LOCATION | 2 |
| PERSON | other_entity:UPI | 2 |
| PERSON | other_entity:PAN | 2 |
| LOCATION | other_entity:UPI | 1 |
| PERSON | distractor:AMOUNT | 1 |
| PERSON | other_text | 1 |
| PERSON | other_entity:IFSC | 1 |
| PERSON | distractor:TXN | 1 |
| LOCATION | other_entity:PHONE | 1 |
| LOCATION | distractor:ORDER_REF | 1 |

#### Examples

- FN LOCATION (format:upper): ` of ₹12,000. Delivery to [[VISAKHAPATNAM]] - 660.352 tomorrow.`
- FN PIN_CODE (format:dot): `ivery to VISAKHAPATNAM - [[660.352]] tomorrow.`
- FN PERSON (format:upper): `Lease signed by [[DEEPA SAINI]] and parth muni for a fla`
- FN PERSON (format:lower): `igned by DEEPA SAINI and [[parth muni]] for a flat in mangalore.`
- FN LOCATION (format:lower): `ng address: 14, MG Road, [[rajpur sonarpur]], 686-593. Consignment no`
- FN PIN_CODE (format:hyphen): `G Road, rajpur sonarpur, [[686-593]]. Consignment no. 7598230`
- FN LOCATION (format:lower): ` of ₹25,000. Delivery to [[dindigul]] - 677.420 tomorrow.`
- FN PIN_CODE (format:dot): `. Delivery to dindigul - [[677.420]] tomorrow.`
- FN PERSON (format:upper): `Lease signed by [[DEV GANESAN]] and UTKARSH NANDA for a `
- FN PERSON (format:upper): `igned by DEV GANESAN and [[UTKARSH NANDA]] for a flat in GHAZIABAD.`
- FN LOCATION (format:lower): `ng address: 14, MG Road, [[giridih]], 171-918. Consignment no`
- FN PIN_CODE (format:hyphen): `s: 14, MG Road, giridih, [[171-918]]. Consignment no. 4387311`
- FN PIN_CODE (format:dot): `4, MG Road, madanapalle, [[273.823]]. Consignment no. 2128893`
- FN PIN_CODE (format:hyphen): `s: 14, MG Road, belgaum, [[554-293]]. Consignment no. 7211407`
- FN AADHAAR (format:line_break): `dika guha | Age 34 | UID [[4777 9997\n3119]] | Ward 7, jaunpur Civil `
- FN PERSON (format:lower): `Regards,\n[[sudiksha sachdeva]]\nsudikshasachdeva34 at ex`
- FN EMAIL (format:words): `gards,\nsudiksha sachdeva\n[[sudikshasachdeva34 at example dot com]] | +91 82932\n24909`
- FN PHONE (format:line_break): `a34 at example dot com | [[+91 82932\n24909]]`
- FN PERSON (format:lower): `Rs. 25,000 credited from [[samesh bir]] via samesh195[at]ibl on `
- FN UPI (format:bracket_at): `ited from samesh bir via [[samesh195[at]ibl]] on 4 Sep 2026.`
- FN LOCATION (format:upper): `DVAY SATHE for a flat in [[JEHANABAD]]. Deposit INR 125000, rec`
- FN UPI (format:spaced_at): `ted from eshana wali via [[eshana_954 @ ibl]] on 14 Dec 2026.`
- FN AADHAAR (format:double_space): `iya misra | Age 34 | UID [[4724  1015  1873]] | Ward 7, MEHSANA Civil `
- FN LOCATION (format:upper): `24  1015  1873 | Ward 7, [[MEHSANA]] Civil Hospital`
- FN AADHAAR (format:double_space): `lsa comar | Age 34 | UID [[8528  9552  9884]] | Ward 7, burhanpur Civi`
- FN IFSC (format:spaced): `A NARASIMHAN added. IFSC [[UTIB 0055649]]. Transfer limit ₹125000.`
- FN PHONE (format:pairs): `ontact JAGRATI RATTAN at [[+91 80 34 55 52 73]] or jagrati.36 @ jupitera`
- FN UPI (format:spaced_at): `at +91 80 34 55 52 73 or [[jagrati.36 @ jupiteraxis]] for the refund of ₹450.`
- FN AADHAAR (format:dots): `ani varty | Age 34 | UID [[6909.6075.5336]] | Ward 7, MADHYAMGRAM Ci`
- FN PHONE (format:pairs): `Contact LADLI DYAL at [[+91 63 71 42 47 94]] or ladli_414[at]freechar`
- FN UPI (format:bracket_at): `at +91 63 71 42 47 94 or [[ladli_414[at]freecharge]] for the refund of ₹450,0`
- FN EMAIL (format:words): `Regards,\nsachi chad\n[[sachi_chad80 at example dot org]] | (+91) 98166 32785`
- FN PHONE (format:paren_plus91): `d80 at example dot org | [[(+91) 98166 32785]]`
- FN AADHAAR (format:double_space): `AVI HAYER | Age 34 | UID [[3531  4668  0082]] | Ward 7, mangalore Civi`
- FN PHONE (format:line_break): `st: vanya mannan, mobile [[+91 61558\n28305]]. Check-in at Hotel Sunri`
- FN PHONE (format:paren_plus91): `Contact kashish kota at [[(+91) 83473 53122]] or kashish.179[at]jupite`
- FN UPI (format:bracket_at): ` at (+91) 83473 53122 or [[kashish.179[at]jupiteraxis]] for the refund of ₹45000`
- FN AADHAAR (format:line_break): `KET VARTY | Age 34 | UID [[6352 8155\n7334]] | Ward 7, YAMUNANAGAR Ci`
- FN EMAIL (format:words): `Regards,\nAMRUTA SHAH\n[[amrutashah48 at example dot net]] | (+91) 87113 27544`
- FN PHONE (format:paren_plus91): `h48 at example dot net | [[(+91) 87113 27544]]`
- FN PAN (format:hyphen): `Pls update my KYC. pan [[OYWPM-1027-P]], aadhar 2273.8901.2199. `
- FN AADHAAR (format:dots): `pan OYWPM-1027-P, aadhar [[2273.8901.2199]]. my mail is mayamann50[a`
- FN EMAIL (format:bracket_at): `73.8901.2199. my mail is [[mayamann50[at]example.net]]`
- FN EMAIL (format:bracket_at): `Regards,\nODIKA DEOL\n[[odika.deol17[at]example.com]] | (+91) 89931 47960`
- FN PHONE (format:pairs): `prisha jayaraman, mobile [[+91 64 80 89 56 93]]. Check-in at Hotel Sunri`
- FN IFSC (format:hyphen): `WATI WARRIOR added. IFSC [[ICIC-0145242]]. Transfer limit INR 2500`
- FN UPI (format:spaced_at): `ted from kala sharaf via [[kala.566 @ okicici]] on 11 Mar 2026.`
- FN AADHAAR (format:line_break): `ana chand | Age 34 | UID [[5100 6716\n7379]] | Ward 7, ambattur Civil`
- FN IFSC (format:hyphen): `irindra deep added. IFSC [[BARB-0808258]]. Transfer limit ₹12000. `
- FN PAN (format:hyphen): `Pls update my KYC. pan [[FBOPS-2952-B]], aadhar 7229 7492\n7758. `
- FN EMAIL (format:bracket_at): `29 7492\n7758. my mail is [[pallavi.sachdeva7[at]example.com]]`
- FN PAN (format:hyphen): `Pls update my KYC. pan [[OJVPP-8198-K]], aadhar 2811.1420.3686. `
- FN AADHAAR (format:dots): `pan OJVPP-8198-K, aadhar [[2811.1420.3686]]. my mail is tanayprabhu6`
- FN PAN (format:spaced): `Pls update my KYC. pan [[NVNPR 7309 W]], aadhar 8500  0360  1579`
- FN IFSC (format:spaced): ` FALAN SATHE added. IFSC [[SBIN 0770508]]. Transfer limit Rs. 4,50`
- FN PHONE (format:dot_5_5): `est: faras madan, mobile [[66767.26775]]. Check-in at Hotel Sunri`
- FN PHONE (format:line_break): `hdeva18[at]example.org | [[+91 65479\n34758]]`
- FN PHONE (format:dot_5_5): `Contact UPASNA SETHI at [[88698.56212]] or upasna872 @ waicici f`
- FN PHONE (format:dot_5_5): `est: yashvi char, mobile [[65171.66624]]. Check-in at Hotel Sunri`
- FN PAN (format:spaced): `Pls update my KYC. pan [[FUKPM 0201 Y]], aadhar 4395.4731.5866. `
- FN IFSC (format:spaced): `ry unni guha added. IFSC [[PUNB 0597032]]. Transfer limit INR 1250`
- FN AADHAAR (format:mixed_sep): `venkatesh | Age 34 | UID [[9657 2647-4474]] | Ward 7, hyderabad Civi`
- FN PAN (format:spaced): `Pls update my KYC. pan [[YOGPN 6838 V]], aadhar 7770  9131  6621`
- FN IFSC (format:hyphen): `DRAN WARRIOR added. IFSC [[ICIC-0342115]]. Transfer limit Rs. 450.`
- FN AADHAAR (format:mixed_sep): `DVAY BORA | Age 34 | UID [[5171 2463-3016]] | Ward 7, chennai Civil `
- FN AADHAAR (format:mixed_sep): `pan JCMPM-1126-M, aadhar [[3747 8005-9826]]. my mail is idikamorar71`
- FP PIN_CODE (distractor:OTP): `Code [[208384]] for your order of ₹12,00`
- FP PERSON (other_entity:LOCATION): `ng address: 14, MG Road, [[rajpur sonarpur]], 686-593. Consignment no`
- FP AADHAAR (distractor:ORDER_REF): `686-593. Consignment no. [[759823057614]]. COD amount Rs. 1,200.`
- FP PIN_CODE (distractor:OTP): `Code [[586707]] for your order of ₹25,00`
- FP PIN_CODE (distractor:OTP): `[[824334]] is your verification cod`
- FP PERSON (distractor:ORDER_REF): `[[Policy 237345506659]] renewed on 15 Mar 2026. `
- FP AADHAAR (distractor:ORDER_REF): `Policy [[237345506659]] renewed on 15 Mar 2026. `
- FP PIN_CODE (distractor:AMOUNT): `n JEHANABAD. Deposit INR [[125000]], receipt TXN83356376.`
- FP PERSON (boundary_mismatch): ` ₹1,200. Nominee: ekapad [[rana]].`
- FP PERSON (boundary_mismatch): `Rs. 12,000 credited from [[eshana wali via eshana_954 @ ibl]] on 14 Dec 2026.`
- FP PERSON (boundary_mismatch): `[[Beneficiary RADHA NARASIMHAN]] added. IFSC UTIB 0055649`
- FP PIN_CODE (distractor:AMOUNT): `0055649. Transfer limit ₹[[125000]]. Ticket #26082.`
- FP PHONE (boundary_mismatch): ` example dot org | (+91) [[98166 32785]]`
- FP PHONE (boundary_mismatch): `ct kashish kota at (+91) [[83473 53122]] or kashish.179[at]jupite`
- FP PIN_CODE (distractor:AMOUNT): `raxis for the refund of ₹[[450000]].`
- FP PERSON (other_entity:EMAIL): `Regards,\nAMRUTA SHAH\n[[amrutashah48]] at example dot net | (+9`
- FP PHONE (boundary_mismatch): ` example dot net | (+91) [[87113 27544]]`
- FP LOCATION (other_entity:UPI): `ted from kala sharaf via [[kala.566]] @ okicici on 11 Mar 2026`
- FP AADHAAR (distractor:ORDER_REF): `UTR [[343324437031]]: Rs. 450,000 credited fr`
- FP PERSON (other_entity:EMAIL): `11.1420.3686. my mail is [[tanayprabhu66]] at example dot org`
- FP PERSON (other_entity:UPI): `A BASSI via lavanya707 @ [[axl]] on 17 Mar 2026.`
- FP PERSON (other_entity:EMAIL): `16 5580\n1707. my mail is [[urvashi dot dayal43]] at example dot net`
- FP PERSON (distractor:AMOUNT): `for a flat in anantapur. [[Deposit ₹]]450, receipt TXN21221467.`
- FP PERSON (other_text): `4 | UID 9657 2647-4474 | [[Ward 7]], hyderabad Civil Hospita`
- FP PERSON (distractor:ORDER_REF): `[[Policy 979140590978]] renewed on 15 Dec 2026. `
- FP LOCATION (other_entity:PERSON): `Regards,\nniharika [[chad]]\nniharikachad38 at exampl`
- FP PERSON (other_entity:PAN): `Pls update my KYC. [[pan WSWPP-9958-G]], aadhar 5411  7658  5068`
- FP PERSON (distractor:ORDER_REF): `[[Policy 947819398082]] renewed on 18 Sep 2026. `
- FP PERSON (other_entity:LOCATION): `eck-in at Hotel Sunrise, [[kavali]] on 10/08/2026.`
- FP PERSON (other_entity:IFSC): ` deepa sibal added. IFSC [[BARB 0031768]]. Transfer limit ₹1200. T`
- FP PERSON (other_entity:PAN): `Pls update my KYC. [[pan BPBPV 0315 D]], aadhar 9276  4953  4949`
- FP PERSON (other_entity:UPI): `4 84 58 or nachiket174 @ [[axl]] for the refund of ₹25000`
- FP LOCATION (other_entity:PERSON): `: INR 1200 credited from [[IKBAL]] DATE via ikbal.502[at]ok`
- FP PERSON (distractor:TXN): `. Deposit ₹1200, receipt [[TXN30234928]].`
- FP LOCATION (other_entity:PERSON): `Patient: [[pavani]] kumer | Age 34 | UID 622`
- FP LOCATION (other_entity:PHONE): `ontact baghyawati dar at [[+91]] 77 60 13 18 34 or baghya`
- FP LOCATION (distractor:ORDER_REF): `Booking ID [[794978002291]] confirmed. Guest: yug pr`

### Lenient matching

| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |
|--------|-----:|---:|---:|---:|----------:|-------:|---:|
| AADHAAR | 53 | 0 | 12 | 53 | 0.000 | 0.000 | 0.000 |
| PAN | 29 | 0 | 0 | 29 | 0.000 | 0.000 | 0.000 |
| PHONE | 71 | 21 | 0 | 50 | 1.000 | 0.296 | 0.457 |
| UPI | 55 | 0 | 0 | 55 | 0.000 | 0.000 | 0.000 |
| IFSC | 23 | 0 | 0 | 23 | 0.000 | 0.000 | 0.000 |
| EMAIL | 49 | 0 | 0 | 49 | 0.000 | 0.000 | 0.000 |
| PIN_CODE | 58 | 0 | 70 | 58 | 0.000 | 0.000 | 0.000 |
| PERSON | 215 | 112 | 19 | 103 | 0.855 | 0.521 | 0.647 |
| LOCATION | 128 | 27 | 6 | 101 | 0.818 | 0.211 | 0.335 |
| **Overall (pattern types)** | 338 | 21 | 82 | 317 | 0.204 | 0.062 | 0.095 |
| **Overall (all types)** | 681 | 160 | 107 | 521 | 0.599 | 0.235 | 0.338 |

### Leak rate (any-type coverage)

Share of gold spans with at least one non-space character left unmasked.

| Entity | Gold | Fully hidden | Leak rate |
|---|---:|---:|---:|
| AADHAAR | 53 | 0 | 1.000 |
| PAN | 29 | 2 | 0.931 |
| PHONE | 71 | 0 | 1.000 |
| UPI | 55 | 1 | 0.982 |
| IFSC | 23 | 1 | 0.957 |
| EMAIL | 49 | 0 | 1.000 |
| PIN_CODE | 58 | 0 | 1.000 |
| PERSON | 215 | 96 | 0.553 |
| LOCATION | 128 | 29 | 0.773 |
| **All** | 681 | 129 | 0.811 |

