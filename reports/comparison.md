# Detector comparison (ablation)

Strict matching unless noted. Pattern = the 7 regex entity types. Leak = share of gold PII spans (all types) not fully hidden by any prediction.

## dev / clean

| Detector | Pattern P | Pattern R | Pattern F1 | PIN P | AADHAAR P | PERSON R (lenient) | LOCATION R (lenient) | All-types F1 | Leak rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline_regex | 0.856 | 1.000 | 0.923 | 0.529 | 0.879 | 0.000 | 0.000 | 0.686 | 0.428 |
| regex_context | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.728 | 0.428 |
| regex_ner | 0.856 | 1.000 | 0.923 | 0.529 | 0.879 | 0.853 | 0.289 | 0.806 | 0.127 |
| full_sm | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.745 | 0.239 | 0.851 | 0.161 |
| full | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.853 | 0.289 | 0.869 | 0.127 |

## dev / noisy

| Detector | Pattern P | Pattern R | Pattern F1 | PIN P | AADHAAR P | PERSON R (lenient) | LOCATION R (lenient) | All-types F1 | Leak rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline_regex | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| regex_context | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| regex_ner | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.535 | 0.131 | 0.206 | 0.848 |
| full_sm | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.254 | 0.031 | 0.107 | 0.930 |
| full | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.535 | 0.131 | 0.230 | 0.849 |

## test / clean

| Detector | Pattern P | Pattern R | Pattern F1 | PIN P | AADHAAR P | PERSON R (lenient) | LOCATION R (lenient) | All-types F1 | Leak rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline_regex | 0.776 | 1.000 | 0.874 | 0.380 | 0.856 | 0.000 | 0.000 | 0.589 | 0.525 |
| regex_context | 0.980 | 1.000 | 0.990 | 1.000 | 0.902 | 0.000 | 0.000 | 0.640 | 0.525 |
| regex_ner | 0.776 | 1.000 | 0.874 | 0.380 | 0.856 | 0.826 | 0.371 | 0.779 | 0.150 |
| full_sm | 0.980 | 1.000 | 0.990 | 1.000 | 0.902 | 0.733 | 0.320 | 0.787 | 0.190 |
| full | 0.980 | 1.000 | 0.990 | 1.000 | 0.902 | 0.826 | 0.371 | 0.844 | 0.150 |

## test / noisy

| Detector | Pattern P | Pattern R | Pattern F1 | PIN P | AADHAAR P | PERSON R (lenient) | LOCATION R (lenient) | All-types F1 | Leak rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline_regex | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| regex_context | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| regex_ner | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.521 | 0.211 | 0.226 | 0.811 |
| full_sm | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.233 | 0.031 | 0.097 | 0.931 |
| full | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.521 | 0.211 | 0.259 | 0.816 |

