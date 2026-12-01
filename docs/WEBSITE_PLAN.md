# OPERA paper website: implementation plan

Owner-approved on 17 Nov 2026 (via Codex). This file is the working plan for the site at https://opera-3d.github.io. Keep the domain and the GitHub organisation; nothing is renamed.

## Sources of truth

- **Paper:** the current OPERA PDF. It is read only; the manuscript is never edited from here.
- **Bibliographic data:** the PDF title and authors are placeholders, so no placeholder bibliographic data is published. The site keeps its current verified identity ("Anonymous supplement") until final metadata is supplied.
- **Design base:** the existing diffusion site. Its style stays: warm white, dark type, generous spacing, one OPERA accent, no dashboard clutter.
- **Diffusion 3D models:** the existing Sketchfab collection `idea0907 / P4G-Era3D` (7 models). It is not re-uploaded, duplicated or renamed.
- **Flow 3D models:** one new Sketchfab collection, "OPERA — Native 3D Flow Matching", on the owner's account.

## Page order

1. **Hero.**
   - OPERA, plus one paper-grounded sentence: perceptual alignment for instance-faithful single-image 3D generation, across multiview diffusion and native 3D flow matching.
   - Verified Paper / Code links only, and a prominent "Explore 3D" anchor.
   - Figure 1 teaser.
2. **Motivation.**
   - Plausibility versus instance fidelity, one example per paradigm (Figure 2 and current resources).
   - Short; not the abstract again.
3. **Our approach** (central).
   - Figure 5: the unified perceptual-alignment and guidance diagram, large and click-to-enlarge.
   - Tabs below it: Multiview Diffusion (Era3D), Figure 6; Native 3D Flow Matching (TRELLIS.2), Figure 8.
   - Figures 7 and 9 are optional expandable details.
   - Text covers: frozen backbone and frozen perception, lightweight GPAM, sampling-time guidance, and stage dependencies as in the paper.
   - Figures are the paper's own: original assets, or tight crops of the PDF. No redrawn equations and no generated diagrams.
4. **Interactive gallery** (main attraction).
   - Two branches: Diffusion and Flow Matching.
   - Diffusion reuses the current images and the P4G collection.
   - Flow Matching layout:
     - Five collection filters with three objects each (list below), a thumbnail selector, and one active object.
     - The default is Mammuthus, with input + TRELLIS.2 stock + OPERA Combined as the primary comparison.
     - "More comparisons" exposes the available GT, +Structure, +Material only, ReconViaGen, Hi3DGen (and Era3D for Mammuthus).
     - Desktop: at most two active 3D viewers plus the input. Mobile: one viewer with a method toggle.
   - Viewer behaviour:
     - Fullscreen, a link to Sketchfab, descriptive names and attribution.
     - Lazy loading: inactive iframes are unloaded, with a poster fallback.
     - Same-view camera sync only if the Sketchfab Viewer API supports it in testing.
     - Appearance / Geometry control only if reliable; otherwise labelled matched-camera normal stills.
   - Links to the native research galleries stay.
5. **Components.**
   - Diffusion: baseline, semantic, depth, combined. Flow: baseline, structure, material, combined.
   - Geometry and appearance are kept distinct.
   - Only available outputs are shown, and the gated fallback is explained.
   - No claim that every selected object improves on every metric.
6. **Evidence.**
   - Compact tables and figures from the current paper for GSO, OmniObject3D, Toys4K and cross-domain results.
   - Each is sourced with cohort, metric direction, seed and coverage.
   - Old-site headline percentages are not carried over unless the current paper supports them.
   - External methods are within-backbone contextual comparisons; Hi3DGen is geometry only.
   - The qualitative gallery is labelled selected, not representative.
7. **Resources.**
   - Citation with verified metadata only; dataset and model attribution and licences.

## Flow showcase: 15 objects (IDs immutable)

Each object uses the campaign and version of the gallery it is linked from.

| group | object id | linked gallery |
|---|---|---|
| A Fossils & Natural History | `si01_triceratops_view2` | ood-results |
| A | `si02_mammuthus` | ood-results |
| A | `si25v2_a01_brachyceratops_montanensis_gilmo` | ood-results |
| B Insects / AntScan | `ant_124` | ood-results |
| B | `ant_4008` | ood-results |
| B | `ant_392` | ood-results |
| C Medical Anatomy | `ov13_10_lymphatic_system` | smithsonian-supervisor-gallery /3d/ |
| C | `f7aa60639c60483f8e82fc182d2b0514` | ood-results |
| C | `e903b83694d5455da1d71c2943dd7bab` | ood-results |
| D Biological Specimens | `si05_corallium` | ood-results |
| D | `si25_17_subhyracodon_gidleyi_wood_1927` | ood-results |
| D | `si25v2_c38_geochelone_carbonaria` | ood-results |
| E Cultural Heritage | `ov13_03_badge_of_the_black_prince` | smithsonian-supervisor-gallery /3d/ |
| E | `ov13_06_statue_of_liberty` | smithsonian-supervisor-gallery /3d/ |
| E | `ov13_02_armillary_sphere_1771` | smithsonian-supervisor-gallery /3d/ |

## Sketchfab upload rules

- **Order:** the Mammuthus pilot (8 entries) first; then the 15 objects, stock + Combined first, then the available ablation and external arms. Missing methods are not generated.
- **Files:** self-contained GLBs from the original high-quality sources, never the ~12k-face previews. Textures or vertex colours are preserved. Hi3DGen is geometry only.
- **No duplicates:** a model already uploaded is reused by UID. UIDs are recorded immediately.
- **Licences:** no new open redistribution licence is granted without the owner's choice. Models are published for viewing without a download licence.
- **GT:** uploaded only where redistribution is clearly permitted; otherwise the original public source is linked and the entry is marked pending.
- **Era3D Mammuthus:** belongs with the diffusion branch logically and is linked across, not uploaded twice.
- **Display:** every display transform and frame difference is recorded. No per-method alignment.
- **Credentials:** the API token lives only in `~/.config/opera-sketchfab/token` on the owner's machine. It is never in Git, the frontend, logs or chat.
- **Repo contents:** manifests and scripts live in Git (OPERA-Flow `tools/sketchfab_export/`, and `static/data/` here). Heavy assets stay on RDS.

## Acceptance before publishing

- Responsive on desktop and mobile; figures readable.
- Models load, with correct labels and the exact selected IDs.
- No broken links and no secrets.
- Old resources and URLs are preserved where feasible.
- Other galleries (Vercel) are not replaced.
- Anything missing (account access, rights, metadata) is stated on the page or in the report, never papered over.

## Amendments (owner steering, 19 Nov 2026)

These override the corresponding lines above.

- **Hero:** title, one abstract paragraph, the teaser as a plain image, and exactly three buttons: Explore 3D, Paper (coming soon), Code (coming soon). No expandable abstract, no teaser lightbox, no PDF button.
- **Ground truth:** shown from our own Sketchfab account, using our local/RDS GT files (the student release's `gt.glb` where we had none), under the source licence with attribution. An original-author embed or a still remains only where a concrete blocker exists, and the blocker is stated.
- **Licences:** free download under the per-object source licence was approved on 17 Nov 2026; generated outputs carry the licence of the source object.
- **Student release:** `Dyrekk/opera-cross-domain-120` at revision `743c809ab8ab` fills missing arms; its TRELLIS.2 stock mesh is preferred as the baseline where the object exists; every other existing result is kept.
- **Flow gallery:** Era3D is not listed in the flow-matching branch; the ground truth is a fixed third viewer.
- **Progress:** `docs/WEBSITE_RELEASE_PROGRESS.md`.
- **Approach diagram (28 Nov 2026):** only the general framework diagram (owner-supplied `1.pdf`) is shown; the diffusion and flow-matching diagrams are removed. The section holds only the heading, this diagram and its numbered explanation: no intro paragraph, no target cards, no paradigm cards (owner, 28 Nov). See `docs/paper_figure_map.md`.
- **Wording (28 Nov 2026):** title, hero paragraph, motivation, approach, components and cross-domain text follow the current manuscript (`CVIU/main.tex`); figure numbers follow its source order. Evidence numbers were re-checked against the manuscript tables and are unchanged.
- **Layout (28 Nov 2026):** page width 1320 px; each diagram sits on the left with its explanation on the right (stacked on narrow screens) and can be enlarged; sticky navigation with the current section marked, a reading-progress bar, reveal-on-scroll and a back-to-top button (`static/motion.js`). Nothing is hidden without JavaScript and nothing animates under "reduce motion".
- **Authors (28 Nov 2026):** the owner asked for the authors to be shown. Names and affiliations are those of the manuscript front matter, under the title; the navigation and footer say "Project page" instead of "Anonymous supplement". The corresponding author's e-mail address is not published. This supersedes the "no bibliographic data" line under Sources of truth; Paper and Code stay "coming soon".
- **Explore 3D loads automatically (28 Nov 2026):** the viewers of the selected object load by themselves once the gallery is near the viewport, and again when another object or method is chosen; there is no load or unload button. The Diffusion tab starts the Era3D viewer the same way and frees the flow viewers. Visitors' browsers therefore contact Sketchfab without a click.
- **Resources section removed (28 Nov 2026)** on the owner's instruction, with its navigation link. Per-object credit and source links remain in the gallery; the page no longer lists the Sketchfab collections, the other galleries or the dataset/model credits paragraph.

## Amendment, 1 Dec 2026

- **Code button:** links to the public repository https://github.com/opera-3d/OPERA (initial release: pretrained checkpoints and inference code). The Paper button stays "coming soon". Nothing else on the page changed.
