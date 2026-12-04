390 checks at 2,890 works, 0 errors; matched with the 890-work run: 390

| edit | n | retrieved at 890 | retrieved at 2,890 | evidence at 890 | evidence at 2,890 |
|---|---|---|---|---|---|
| blur_s1 | 30 | 30/30 | 30/30 | 18/30 | 18/30 |
| facebook_low | 30 | 30/30 | 30/30 | 21/30 | 21/30 |
| jpeg_q15 | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| o05_border_frame | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| o07_collage_2up | 30 | 21/30 | 15/30 | 11/30 | 11/30 |
| o08_collage_4grid | 30 | 12/30 | 2/30 | 8/30 | 2/30 |
| o10_blur_region | 30 | 30/30 | 30/30 | 22/30 | 22/30 |
| resize_25 | 30 | 30/30 | 30/30 | 24/30 | 24/30 |
| s01_social_crop | 30 | 30/30 | 30/30 | 29/30 | 29/30 |
| s03_mirror_crop_bright | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| s07_gray_crop | 30 | 30/30 | 30/30 | 29/30 | 30/30 |
| s08_chat_chain | 30 | 30/30 | 30/30 | 24/30 | 24/30 |
| whatsapp | 30 | 30/30 | 30/30 | 30/30 | 30/30 |
| **all** | 390 | 363 | 347 | 306 | 301 |

grade transitions (890 -> 2,890): {('evidence', 'evidence'): 300, ('lead', 'lead'): 45, ('none', 'none'): 28, ('none', 'evidence'): 1, ('evidence', 'none'): 6, ('lead', 'none'): 10}

claims on the 2,000 extra works (all false by definition): 61 [('suspects/vis_D02_0012__o07_collage_2up.jpg', 'xtra_coco_000000384949', 'lead'), ('suspects/vis_D02_0012__o08_collage_4grid.jpg', 'xtra_coco_000000255965', 'lead'), ('suspects/vis_D02_0012__o08_collage_4grid.jpg', 'xtra_coco_000000163155', 'lead'), ('suspects/vis_D02_0015__o07_collage_2up.jpg', 'xtra_coco_000000395801', 'lead'), ('suspects/vis_D02_0015__o08_collage_4grid.jpg', 'xtra_coco_000000364297', 'lead')]
wrong-work evidence claims: 29 {('vis_D03_0028', 'vis_D03_0019'): 7, ('vis_D03_0028', 'vis_D03_0027'): 6, ('vis_D02_0028', 'xtra_coco_000000121506'): 1, ('vis_D02_0029', 'xtra_coco_000000066135'): 1, ('vis_D02_0036', 'xtra_coco_000000401446'): 1, ('vis_D03_0006', 'xtra_coco_000000334417'): 1, ('vis_D03_0009', 'xtra_coco_000000100238'): 1, ('vis_D03_0010', 'xtra_coco_000000280779'): 1, ('vis_D03_0012', 'xtra_coco_000000347370'): 1, ('vis_D03_0012', 'xtra_coco_000000537812'): 1, ('vis_D03_0028', 'xtra_coco_000000098839'): 1, ('vis_D03_0038', 'xtra_coco_000000470173'): 1, ('vis_D06_0006', 'xtra_coco_000000002431'): 1, ('vis_D06_0016', 'xtra_coco_000000400044'): 1, ('vis_D06_0018', 'xtra_coco_000000134856'): 1, ('vis_D06_0021', 'xtra_coco_000000311190'): 1, ('vis_D06_0021', 'xtra_coco_000000310200'): 1, ('vis_D06_0039', 'xtra_coco_000000213171'): 1}

latency (s), same checks: stage | median 890 | p95 890 | median 2,890 | p95 2,890
  g1_retrieve: 1.61 | 2.92 | 1.27 | 1.84
  total: 6.14 | 11.37 | 4.90 | 7.10
  mean candidates verified per check: 4.51 -> 4.47
