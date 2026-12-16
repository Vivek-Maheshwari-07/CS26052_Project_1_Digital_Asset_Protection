/**
 * Pipeline walkthrough content for the "How it works" page.
 *
 * Rules for this file (see docs/evaluation/CLAIMS_AUDIT.md):
 *  - Settings and limits quoted here come from backend/app/gate/config.yaml or from the code.
 *  - Numbers that illustrate a step are labelled "example"; they are not measurements of a real run.
 *  - Results quoted here come from the stored evaluation run (src/data/results.json), never from memory.
 *  - Comparisons with other techniques say whether WE tested them. Most were not tested.
 */

export const SCENARIOS = [
  {
    id: 'registration',
    title: 'Registering a work',
    subtitle: 'From upload to a hash-chained, timestamped record',
    badge: 'Registration',
    description: 'When a creator registers an original, we read it safely, compute six fingerprint layers, add it to a tamper-evident SHA-256 hash chain, and request a timestamp through OpenTimestamps (anchored in Bitcoin).',
    steps: [
      {
        stepIndex: 1,
        code: 'REG_01',
        title: 'Safe ingestion',
        tech: ['pil'],
        summary: 'Size guard, orientation fix and colour-space conversion.',
        explanation: 'Phone photos often store rotation in an EXIF tag. If it is ignored, the same photo produces different fingerprints. We apply the orientation, convert to RGB (transparent pixels on white), and refuse files over 20 MB or images over the decompression-bomb limit.',
        metrics: { 'Upload limit': '20 MB', 'Colour space': 'RGB 8-bit', 'Transparency': 'Composited on white' },
        visualType: 'image_normalize',
        activeTech: 'pil'
      },
      {
        stepIndex: 2,
        code: 'REG_02',
        title: 'Perceptual hash (pHash)',
        tech: ['phash'],
        summary: 'A 64-bit fingerprint of the picture\'s coarse structure.',
        explanation: 'The image is converted to grayscale, shrunk to 32 by 32 pixels and transformed with a 2D discrete cosine transform. The lowest-frequency 8 by 8 block is compared with its median to give 64 bits. Similar images give hashes that differ in only a few bits.',
        metrics: { 'Working size': '32 × 32 px', 'Frequencies kept': '8 × 8 (lowest)', 'Output': '64 bits' },
        visualType: 'dct_mosaic',
        activeTech: 'phash'
      },
      {
        stepIndex: 3,
        code: 'REG_03',
        title: 'Two embeddings',
        tech: ['clip', 'dinov2'],
        summary: 'OpenCLIP (512 numbers) and DINOv2-small (384 numbers, plus five crops).',
        explanation: 'OpenCLIP ViT-B/32 describes what the picture shows. DINOv2-small describes visual structure; we also store five crop vectors (four quadrants and the centre) so that a cropped copy can still be retrieved. Both are compared by cosine similarity.',
        metrics: { 'OpenCLIP vector': '512 numbers', 'DINOv2 vector': '384 numbers + 5 crop vectors', 'Runs on': 'CPU' },
        visualType: 'vector_space',
        activeTech: 'clip'
      },
      {
        stepIndex: 4,
        code: 'REG_04',
        title: 'Local features (SIFT)',
        tech: ['sift'],
        summary: 'Distinctive points and their descriptors, cached for later checks.',
        explanation: 'SIFT finds distinctive points (corners and textures) and describes each with 128 numbers. We keep up to 4,000 per image and cache them on disk so a later check does not recompute them for every registered work.',
        metrics: { 'Max keypoints': '4,000', 'Descriptor': '128 numbers each', 'Working size': 'Long side up to 1,024 px' },
        visualType: 'sift_points',
        activeTech: 'sift'
      },
      {
        stepIndex: 5,
        code: 'REG_05',
        title: 'Hash chain',
        tech: ['hash_chain'],
        summary: 'Each record includes the previous record\'s hash.',
        explanation: 'The entry hash is the SHA-256 of a canonical JSON record (id, creator, title, pHash, embedding, time, previous hash and a few more fields). Changing any earlier record changes its hash and breaks every later link, so tampering is detectable.',
        metrics: { 'Hash': 'SHA-256', 'Structure': 'Linear hash chain', 'First entry': 'Links to GENESIS' },
        visualType: 'hash_chain_block',
        activeTech: 'hash_chain'
      },
      {
        stepIndex: 6,
        code: 'REG_06',
        title: 'Timestamp and certificate',
        tech: ['opentimestamps', 'certificate'],
        summary: 'The entry hash is sent to OpenTimestamps; a two-page PDF certificate is issued.',
        explanation: 'We submit the entry hash to public OpenTimestamps calendar servers. A few hours later the calendar commits it to Bitcoin, and the .ots proof can then be verified independently. The certificate lists the record, a QR link to the public page, and the six fingerprint layers.',
        metrics: { 'Timestamp': 'OpenTimestamps (Bitcoin)', 'Confirmation': 'A few hours', 'Public page': '/verify/<id>' },
        visualType: 'certificate_pdf',
        activeTech: 'opentimestamps'
      }
    ]
  },
  {
    id: 'classical',
    title: 'Checking a cropped or recompressed copy',
    subtitle: 'Crops, rotations, flips and recompression',
    badge: 'Pixel evidence',
    description: 'For a copy that was cropped, mirrored or recompressed, the gate aligns it onto the original, compares the pixels that should agree, and grades the result. Values on the cards are examples; the limits are our actual settings.',
    steps: [
      {
        stepIndex: 1,
        code: 'G0',
        title: 'Normalise',
        tech: ['pil'],
        summary: 'Same orientation and colour handling as at registration, plus border trimming.',
        explanation: 'Uniform light or dark bars around an image are trimmed so a letterboxed copy lines up with the original. Suspects, stored works and targets all pass through the same function.',
        metrics: { 'Border trim': 'Flat light or dark bands', 'Example': 'Letterbox removed' },
        visualType: 'crop_trim',
        activeTech: 'pil'
      },
      {
        stepIndex: 2,
        code: 'G1',
        title: 'Find candidate originals',
        tech: ['clip', 'dinov2'],
        summary: 'The suspect is embedded as-is, mirrored and flipped; the best matches among your own works are kept.',
        explanation: 'Each registered work is scored with OpenCLIP and DINOv2 (whole image and five crops). We keep the top three from each model and merge them. On our scripted edits the true original was in this list 99.7% of the time.',
        metrics: { 'Views': 'As-is, mirrored, flipped', 'Candidates kept': 'Top 3 per model, merged', 'Test result': '99.7% of scripted edits' },
        visualType: 'vector_search',
        activeTech: 'dinov2'
      },
      {
        stepIndex: 3,
        code: 'G2',
        title: 'Is it a transformed copy? (SIFT + MAGSAC)',
        tech: ['sift', 'magsac'],
        summary: 'Match points, fit a transform, and reject accidental fits.',
        explanation: 'SIFT points are matched between the images and a robust solver fits a 3 by 3 transform. We accept it only if enough matches agree, they are spread over the image, they cover enough of it (or one image sits inside the other for crops), and most of them agree tightly. These guards stop repeated patterns and shared logos from passing.',
        metrics: { 'Inliers needed': '30 (12 for flat art)', 'Tight fit': '50% within 2 px', 'Orientations': 'As-is and mirrored' },
        visualType: 'homography_mesh',
        activeTech: 'magsac'
      },
      {
        stepIndex: 4,
        code: 'G3',
        title: 'Compare the pixels',
        tech: ['dense_flow', 'photometric'],
        summary: 'Warp onto the original, correct brightness and colour, then measure the difference.',
        explanation: 'The suspect is warped into the original\'s frame (long side up to 1,024 px). A colour matrix and tone curve cancel global brightness, colour and contrast edits. We then measure the residual, the share of changed pixels, optical flow and fine-detail correlation, only on pixels that have texture, because blank areas match trivially.',
        metrics: { 'Residual limit': 'Median 4, 90th percentile 20', 'Flow limit': 'Median 3 px (1 px on route B)', 'Measured on': 'Textured pixels only' },
        visualType: 'optical_flow',
        activeTech: 'dense_flow'
      },
      {
        stepIndex: 5,
        code: 'G4_G5',
        title: 'Grade and show',
        tech: ['evidence'],
        summary: 'Tier 1 pixel evidence, or a lead, or nothing, with images to check.',
        explanation: 'If every limit holds, the result is graded Tier 1: the unchanged regions agree pixel for pixel. We save an aligned overlay, a difference heat-map and a changed-region mask so a person can check the result.',
        metrics: { 'Grade': 'Tier 1 (pixel evidence)', 'Our test': '0 of 70 look-alikes called evidence', 'Meaning': 'Evidence of derivation, not legal proof' },
        visualType: 'heatmap_tier1',
        activeTech: 'evidence'
      }
    ]
  },
  {
    id: 'ai_light',
    title: 'Checking a locally edited copy',
    subtitle: 'Showing where an edit changed the picture',
    badge: 'Local edits',
    description: 'When only part of an image was changed (for example an object was inpainted), the unchanged background still aligns, and the difference map shows where the picture was altered. Values on the cards are examples.',
    steps: [
      {
        stepIndex: 1,
        code: 'G1_AI',
        title: 'Retrieval from what survives',
        tech: ['clip', 'dinov2'],
        summary: 'The original is found from the content that was not edited.',
        explanation: 'Even when part of the subject is changed, the rest of the scene (here the pillar and tiled floor) keeps the embeddings close, so the original usually appears among the candidates.',
        metrics: { 'Candidate': 'Original retrieved', 'Basis': 'Unedited background' },
        visualType: 'vector_search',
        activeTech: 'clip'
      },
      {
        stepIndex: 2,
        code: 'G2_AI',
        title: 'Alignment from the unchanged area',
        tech: ['sift', 'magsac'],
        summary: 'Matches come from the background; the edited region has few or none.',
        explanation: 'Generative edits change the pixels they touch, so keypoints there stop matching. The untouched background still provides consistent matches, which is enough to fit the transform.',
        metrics: { 'Inliers': 'From the unchanged background', 'Edited region': 'Few or no matches' },
        visualType: 'homography_mesh',
        activeTech: 'sift'
      },
      {
        stepIndex: 3,
        code: 'G3_AI',
        title: 'Where the images differ',
        tech: ['dense_flow', 'photometric'],
        summary: 'After alignment, the edited region stands out in the difference map.',
        explanation: 'The unchanged regions show a small residual. In the edited region the residual and the fine-detail mismatch are large, and the changed-pixel mask marks it.',
        metrics: { 'Background': 'Small residual', 'Edited region': 'Large residual', 'Changed area': 'Shown on the mask' },
        visualType: 'optical_flow',
        activeTech: 'dense_flow'
      },
      {
        stepIndex: 4,
        code: 'G4_AI',
        title: 'Grade',
        tech: ['evidence'],
        summary: 'Small edits can still pass as evidence; larger ones become a lead.',
        explanation: 'On our test set, light AI edits reached Tier 1 evidence in 72% of cases and medium edits became a lead (40%) or no claim. A lead is shown as "related image, review needed" and a person must compare the images. The heat-map shows where they differ.',
        metrics: { 'Light edits (our test)': '72% evidence', 'Medium edits (our test)': '0% evidence, 40% lead', 'Human review': 'Required for leads' },
        visualType: 'heatmap_ai',
        activeTech: 'evidence'
      }
    ]
  },
  {
    id: 'heavy_sibling',
    title: 'Where pixel evidence stops',
    subtitle: 'Heavy regeneration, and look-alike shots',
    badge: 'Limits',
    description: 'Pixel methods cannot link an image that was regenerated from scratch, and two photos of the same scene can look alike. This page shows how the gate behaves in both cases and where it can still be wrong.',
    steps: [
      {
        stepIndex: 1,
        code: 'CASE_A',
        title: 'Heavy regeneration',
        tech: ['sift', 'magsac'],
        summary: 'A new image made from a prompt shares no pixels with the original.',
        explanation: 'If an image is regenerated rather than edited, there are too few consistent matches to fit a transform, so the geometry step rejects it. Holistic similarity may still be moderate; on our test set only 44% of heavy AI edits were even retrieved.',
        metrics: { 'Inliers needed': '30 (12 for flat art)', 'Result': 'No credible geometry', 'Our test': 'No claim for heavy edits' },
        visualType: 'heavy_ai_reject',
        activeTech: 'magsac'
      },
      {
        stepIndex: 2,
        code: 'DECISION_A',
        title: 'No claim',
        tech: ['evidence'],
        summary: 'Without geometry the system does not claim derivation.',
        explanation: 'A high embedding score alone can occur for images that merely share a theme. Without a credible alignment the gate issues no evidence, even though the image may be derived. This is a limit of pixel methods, not a statement that the image is original.',
        metrics: { 'Pixel evidence': 'None issued', 'Reason': 'No credible geometry' },
        visualType: 'no_claim_state',
        activeTech: 'evidence'
      },
      {
        stepIndex: 3,
        code: 'CASE_B',
        title: 'Two shots of the same scene',
        tech: ['dense_flow'],
        summary: 'Burst photos can align closely but are different photographs.',
        explanation: 'Two shots seconds apart align well, but their pixels differ slightly. The gate requires the median residual and fine-detail correlation to be within strict limits, which kept all 20 look-alike pairs in our test from being called evidence (nine appeared as leads). We also log a sensor-noise correlation, but it is not yet used to grade.',
        metrics: { 'Residual median limit': '4 levels', 'Fine-detail correlation': 'Must be at least 0.1', 'Our test': '0 of 20 look-alikes called evidence' },
        visualType: 'sibling_burst',
        activeTech: 'dense_flow'
      },
      {
        stepIndex: 4,
        code: 'DECISION_B',
        title: 'Related image: a lead',
        tech: ['evidence'],
        summary: 'Shown as "review needed", never as evidence.',
        explanation: 'When the geometry is credible but the pixels do not agree, the result is a lead for a person to review. Known limit: two near-identical frames from a fixed camera could still pass as evidence.',
        metrics: { 'Result': 'Related image (lead)', 'Evidence claim': 'None', 'Known limit': 'Tripod frames may pass' },
        visualType: 'related_lead',
        activeTech: 'evidence'
      }
    ]
  }
];

// "Not tested here" means we did not evaluate that alternative in this project; the strength/limit text is general knowledge.
export const TECH_SPECS = {
  phash: {
    name: 'pHash (discrete cosine transform hash)',
    role: 'Compact 64-bit fingerprint of coarse structure',
    category: 'Perceptual fingerprinting',
    equation: 'F(u, v) = (1/4) · C(u) · C(v) · ∑ ∑ f(x, y) · cos((2x + 1)uπ / 64) · cos((2y + 1)vπ / 64)',
    plainFormula: 'Shrink the image to 32 by 32 brightness values, convert to frequencies, keep the lowest 8 by 8, and set each bit by whether it is above the median.',
    whatItIs: 'A perceptual hash: a short fingerprint that changes little when an image is recompressed or slightly resized.',
    howItWorks: 'Grayscale, resize to 32 by 32, 2D DCT, keep the lowest-frequency 8 by 8 block, compare each value with the median. Two hashes are compared by counting differing bits (Hamming distance).',
    whyWeChoseIt: [
      'Very cheap to compute and to compare in memory.',
      'Tolerates recompression and mild resizing.',
      'Easy to explain; used as one of six fingerprint layers.'
    ],
    comparison: [
      { name: 'aHash, dHash, wHash', pro: 'Similar cost', con: 'Differ in what they capture', ourVerdict: 'Tested on one real case (4 images): dHash added nothing; wHash and aHash scored the added-person image higher than pHash, so blending them would have hurt.' },
      { name: 'pHash (Our Choice)', pro: 'Cheap, compact', con: 'Fails on crops, flips and heavy edits', ourVerdict: 'In our first draft it caught 72.9% of synthetic edits at 1% false positives, but 0% of horizontal flips and 10% of 40% crops. Used as a weak signal only.' }
    ]
  },
  clip: {
    name: 'OpenCLIP (ViT-B/32, LAION-2B weights)',
    role: 'Content embedding (512 numbers)',
    category: 'Learned representation',
    equation: 'similarity = (q · t) / (‖q‖ ‖t‖)',
    plainFormula: 'Turn each image into 512 numbers; the more alike two pictures are in content, the closer their numbers are.',
    whatItIs: 'A vision transformer trained on image-text pairs that maps an image to a vector in a space where similar content is close.',
    howItWorks: 'The image is resized and centre-cropped to 224 by 224 and encoded; the vector is normalised so cosine similarity is a dot product. We compare a suspect with every registered work of the same user.',
    whyWeChoseIt: [
      'Finds similar content after filters and colour changes.',
      'Small enough to run on a CPU.',
      'Weakness we measured: the centre-crop drops the edges of tall images.'
    ],
    comparison: [
      { name: 'Pad-to-square input', pro: 'Keeps the whole image', con: 'Shrinks the subject', ourVerdict: 'Tested on 4 images: similarity fell by 0.17 to 0.43, so rejected.' },
      { name: 'Multi-crop embedding', pro: 'Covers edges', con: 'About 3 times the compute', ourVerdict: 'Tested on 4 images: neutral to slightly positive, did not separate the hard case; not adopted.' },
      { name: 'Larger CLIP or copy-detection models (for example SSCD)', pro: 'May retrieve better', con: 'More compute or weights', ourVerdict: 'Not tested here yet; planned comparison.' },
      { name: 'OpenCLIP ViT-B/32 (Our Choice)', pro: 'Light and widely used', con: 'Not trained for copy detection', ourVerdict: 'Paired with DINOv2 crops for retrieval.' }
    ]
  },
  dinov2: {
    name: 'DINOv2-small',
    role: 'Structural embedding (384 numbers, plus five crops)',
    category: 'Self-supervised vision transformer',
    equation: 'score = max over views and crops of (q · crop_c)',
    plainFormula: 'Compare the suspect with the whole image and with four quadrants and the centre of each registered work; keep the best score.',
    whatItIs: 'A self-supervised vision transformer from Meta that captures visual structure without text labels.',
    howItWorks: 'At registration we store one whole-image vector and five crop vectors. At check time the suspect, in three orientations, is compared with all of them and the best similarity is used.',
    whyWeChoseIt: [
      'Crop vectors let a cropped copy match part of a larger original.',
      'Adds structure information that CLIP lacks.',
      'Small model, CPU friendly.'
    ],
    comparison: [
      { name: 'CLIP alone', pro: 'Good with content', con: 'Misses crops at the edges', ourVerdict: 'Combined with DINOv2 crops; on our scripted edits the true original was in the candidate list 99.7% of the time (10% crops: 97%).' },
      { name: 'Other self-supervised models', pro: 'Various', con: 'Various', ourVerdict: 'Not tested here.' },
      { name: 'DINOv2-small + crops (Our Choice)', pro: 'Finds many crops', con: 'Five extra vectors per work', ourVerdict: 'Adopted.' }
    ]
  },
  sift: {
    name: 'SIFT (scale-invariant feature transform)',
    role: 'Distinctive local points for alignment',
    category: 'Classical computer vision',
    equation: 'DoG(x, y, σ) = (G(x, y, kσ) − G(x, y, σ)) ∗ I(x, y)',
    plainFormula: 'Find points that stay recognisable when an image is scaled or rotated, and describe each with 128 numbers.',
    whatItIs: 'A classical method that detects stable points across scales and describes the local gradients around each.',
    howItWorks: 'Difference-of-Gaussians extrema give candidate points; weak or edge-like ones are dropped; each gets an orientation and a 128-number descriptor. Points in two images are matched with a ratio test (0.70) and a mutual-match check.',
    whyWeChoseIt: [
      'Handles scale, rotation and (with a mirrored attempt) flips.',
      'Deterministic and runs on a CPU.',
      'Matches can be drawn, which makes the result checkable.'
    ],
    comparison: [
      { name: 'ORB, AKAZE', pro: 'Faster or alternative', con: 'Different robustness', ourVerdict: 'Not tested here.' },
      { name: 'Learned matchers (for example LightGlue)', pro: 'Can match blurred images', con: 'More weights and compute', ourVerdict: 'Not tested yet; planned as a fallback.' },
      { name: 'SIFT (Our Choice)', pro: 'Robust and explainable', con: 'Few points on flat art, blur and tiny crops', ourVerdict: 'Flat art uses an ECC alignment fallback; blur and 10% crops are our weakest cases (blur 25% Tier 1).' }
    ]
  },
  magsac: {
    name: 'MAGSAC (robust transform fitting, via OpenCV USAC)',
    role: 'Fit the 3 by 3 transform between two images',
    category: 'Robust geometric estimation',
    equation: '[x\', y\', 1]ᵀ ~ H · [x, y, 1]ᵀ',
    plainFormula: 'Find the single transform that most matched points agree with, ignoring the points that do not.',
    whatItIs: 'A robust estimator in the RANSAC family that is less sensitive to the choice of inlier threshold.',
    howItWorks: 'We call OpenCV\'s findHomography with the USAC MAGSAC method and a 5 px threshold, then apply our own checks: enough inliers, spread, coverage (or containment for crops), tight reprojection, and a plausible scale and perspective.',
    whyWeChoseIt: [
      'Tolerates many wrong matches.',
      'Available in OpenCV, so no extra dependency.',
      'The extra checks guard against accidental fits.'
    ],
    comparison: [
      { name: 'Plain RANSAC and other USAC variants', pro: 'Simple or fast', con: 'More threshold sensitive', ourVerdict: 'Not compared here.' },
      { name: 'MAGSAC (Our Choice)', pro: 'Robust', con: 'A transform can still fit by accident', ourVerdict: 'Guarded by the coverage and tight-fit checks in config.yaml.' }
    ]
  },
  dense_flow: {
    name: 'Dense comparison: tone correction and DIS optical flow',
    role: 'Measure how well the aligned pixels agree',
    category: 'Dense image comparison',
    equation: 'residual(x, y) = | original(x, y) − normalised_suspect(x, y) |',
    plainFormula: 'Line the images up, cancel overall brightness and colour changes, and measure what is still different, only where there is detail.',
    whatItIs: 'The measurements behind the grade: residual, changed-pixel share, optical-flow displacement and fine-detail correlation.',
    howItWorks: 'The suspect is warped onto the original and nudged with a small ECC alignment. A global colour matrix and tone curve are fitted, clipped pixels are ignored, and the statistics are taken on textured pixels. DIS optical flow measures leftover displacement.',
    whyWeChoseIt: [
      'Global corrections cannot hide a local edit.',
      'Runs on a CPU.',
      'Makes the result visible (heat-map and mask).'
    ],
    comparison: [
      { name: 'Deep optical flow (for example RAFT)', pro: 'Accurate', con: 'Heavier; usually wants a GPU', ourVerdict: 'Not tested here.' },
      { name: 'Farneback flow', pro: 'Classical', con: 'Slower on large frames', ourVerdict: 'Not compared here.' },
      { name: 'DIS flow + tone correction (Our Choice)', pro: 'CPU friendly', con: 'Needs a good alignment first', ourVerdict: 'Limits chosen on the dev split and confirmed on the test split.' }
    ]
  },
  hash_chain: {
    name: 'SHA-256 hash chain',
    role: 'Tamper-evident registry',
    category: 'Cryptographic record keeping',
    equation: 'H[i] = SHA-256( canonical_record[i] including H[i − 1] )',
    plainFormula: 'Each record contains the hash of the one before it, so changing an old record changes every later hash.',
    whatItIs: 'An append-only list of records linked by hashes, starting from a GENESIS value.',
    howItWorks: 'On registration the record (id, creator, title, pHash, embedding, time, previous hash and a few more fields) is serialised with sorted keys and hashed. Verification recomputes the chain and reports the first mismatch.',
    whyWeChoseIt: [
      'Simple and checkable by anyone with the record file.',
      'Gives a hash to timestamp externally.',
      'Detects changes, but cannot prevent them.'
    ],
    comparison: [
      { name: 'Ordinary database rows', pro: 'Easy', con: 'Changes leave no trace', ourVerdict: 'The chain makes changes detectable.' },
      { name: 'Public blockchain per record', pro: 'Decentralised', con: 'Cost and complexity', ourVerdict: 'Not used; we anchor through OpenTimestamps instead.' },
      { name: 'Hash chain (Our Choice)', pro: 'Cheap and simple', con: 'The database owner could rebuild the whole chain', ourVerdict: 'External timestamps on entries limit that risk.' }
    ]
  },
  opentimestamps: {
    name: 'OpenTimestamps',
    role: 'Timestamp a hash through Bitcoin',
    category: 'Timestamping',
    equation: 'proof: entry hash → calendar Merkle tree → Bitcoin transaction',
    plainFormula: 'A public calendar collects many hashes, later commits one combined hash to Bitcoin, and gives you a proof that links yours to that commitment.',
    whatItIs: 'An open protocol that lets anyone show that a piece of data existed before a given Bitcoin block.',
    howItWorks: 'We send the entry hash to two public calendar servers and store the returned pending proof. After Bitcoin confirms (a few hours), the proof can be upgraded and verified with the standard ots client.',
    whyWeChoseIt: [
      'Free to use.',
      'Verifiable without trusting us.',
      'Shows existence at a time; says nothing about authorship.'
    ],
    comparison: [
      { name: 'Smart-contract timestamp', pro: 'Programmable', con: 'Fees', ourVerdict: 'Not tested here.' },
      { name: 'RFC 3161 timestamp authority', pro: 'Standard, fast', con: 'Relies on one organisation', ourVerdict: 'Not tested here.' },
      { name: 'OpenTimestamps (Our Choice)', pro: 'Free, independently verifiable', con: 'Confirmation takes hours', ourVerdict: 'Legal weight of a timestamp has not been reviewed.' }
    ]
  },
  c2pa: {
    name: 'C2PA / Content Credentials and IPTC tags',
    role: 'Read what the file declares about its origin',
    category: 'File metadata',
    equation: 'manifest valid = verify( signature, certificate chain, file hash )',
    plainFormula: 'If a file carries a signed record of how it was made, we read it; if it carries none, we say so and conclude nothing.',
    whatItIs: 'C2PA is an open standard for signed provenance metadata. IPTC DigitalSourceType tags can declare that content is AI-generated.',
    howItWorks: 'On each check we look for a C2PA manifest and IPTC/XMP tags and report what they say. We read only; we do not write or inject manifests.',
    whyWeChoseIt: [
      'Declared AI generation is a strong signal when present: 75 of 75 Gemini edits in our set declared it.',
      'Missing metadata is reported as "none found", never as "real".',
      'Metadata is easily lost: none of our 49 WhatsApp copies kept any.'
    ],
    comparison: [
      { name: 'Invisible watermarks', pro: 'Can survive some edits', con: 'Must be embedded before release; can be attacked', ourVerdict: 'Not tested here.' },
      { name: 'EXIF text only', pro: 'Common', con: 'Easily edited', ourVerdict: 'Treated as information only.' },
      { name: 'C2PA / IPTC read (Our Choice)', pro: 'Signed when present', con: 'Often stripped', ourVerdict: 'Useful when present, silent otherwise.' }
    ]
  },
  pil: {
    name: 'Pillow image ingestion',
    role: 'Read uploads safely and consistently',
    category: 'Ingestion',
    equation: 'frame = to_RGB( exif_transpose( upload ) )',
    plainFormula: 'Apply the photo\'s rotation tag, convert to RGB (transparent pixels on white), and refuse files that are too large.',
    whatItIs: 'The Python imaging library, used with explicit safety limits.',
    howItWorks: 'Uploads over 20 MB are refused; images above the decompression-bomb limit are rejected; EXIF orientation is applied; transparency is composited on white. Stored originals currently keep their EXIF metadata (a known gap).',
    whyWeChoseIt: [
      'Every stage sees the same pixels a person would see.',
      'Avoids orientation bugs we hit in early tests.',
      'Known gap: stored originals still keep their EXIF metadata.'
    ],
    comparison: [
      { name: 'Reading files directly with OpenCV', pro: 'Fast', con: 'Ignores the orientation tag', ourVerdict: 'Caused orientation problems in early tests.' },
      { name: 'Pillow with exif_transpose (Our Choice)', pro: 'Consistent orientation', con: 'Needs conversion for OpenCV', ourVerdict: 'Adopted.' }
    ]
  },
  evidence: {
    name: 'Evidence images',
    role: 'Let a person check the result',
    category: 'Reporting',
    equation: 'difference(x, y) = | original(x, y) − aligned_suspect(x, y) |',
    plainFormula: 'Show the images on top of each other, a map of where they differ, and the regions that changed.',
    whatItIs: 'An aligned overlay, a difference heat-map and a changed-region mask for the strongest candidate.',
    howItWorks: 'After alignment and tone correction, the per-pixel difference is rendered as a heat-map and thresholded into a mask. The images are stored under the check and shown on the evidence page.',
    whyWeChoseIt: [
      'A score alone cannot be checked; images can.',
      'Leads are labelled as leads.',
      'A person decides what to do with the result.'
    ],
    comparison: [
      { name: 'A single similarity percentage', pro: 'Simple', con: 'Hard to justify to someone else', ourVerdict: 'We show it only as a secondary signal.' },
      { name: 'Evidence images (Our Choice)', pro: 'Checkable', con: 'More computation', ourVerdict: 'Evidence of derivation, not legal proof or proof of infringement.' }
    ]
  }
};
