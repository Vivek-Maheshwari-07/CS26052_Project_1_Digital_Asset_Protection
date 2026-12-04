# Head-to-head on the external sets (Day 9, 28 Oct 2026)

Baseline thresholds (orient3) set on 611 leave-one-out negatives: 1% FPR = pHash 0.844, PDQ 0.664, CLIP 0.922, DINOv2 0.889, SSCD 0.493

### Baselines at the 1% false-positive threshold

| set | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| whatsapp | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_high | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_low | 120 | 100.0% | 100.0% | 94.2% | 100.0% | 100.0% | 79.2% | 100.0% |
| copydays_strong | 229 | 3.5% | 7.9% | 3.5% | 11.8% | 41.0% | 25.8% | 74.2% |
| MagicBrush: <5% changed | 36 | 88.9% | 100.0% | 66.7% | 86.1% | 100.0% | 97.2% | 100.0% |
| MagicBrush: 5-15% | 22 | 40.9% | 95.5% | 18.2% | 50.0% | 100.0% | 27.3% | 100.0% |
| MagicBrush: >15% | 14 | 7.1% | 71.4% | 21.4% | 42.9% | 78.6% | 0.0% | 100.0% |

### Baselines at zero false positives on the 611 negatives

| set | n | pHash | PDQ | CLIP | DINOv2 | SSCD | gate evidence | gate any claim |
|---|---|---|---|---|---|---|---|---|
| whatsapp | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_high | 120 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| facebook_low | 120 | 100.0% | 100.0% | 80.8% | 100.0% | 100.0% | 79.2% | 100.0% |
| copydays_strong | 229 | 3.5% | 3.5% | 2.2% | 2.6% | 20.5% | 25.8% | 74.2% |
| MagicBrush: <5% changed | 36 | 88.9% | 97.2% | 50.0% | 69.4% | 100.0% | 97.2% | 100.0% |
| MagicBrush: 5-15% | 22 | 40.9% | 59.1% | 18.2% | 36.4% | 100.0% | 27.3% | 100.0% |
| MagicBrush: >15% | 14 | 7.1% | 35.7% | 7.1% | 35.7% | 57.1% | 0.0% | 100.0% |
