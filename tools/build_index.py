#!/usr/bin/env python3
"""One-off composer of index.html for the OPERA paper site (plan: docs/WEBSITE_PLAN.md). Keeps three blocks of the previous page
verbatim (Era3D Sketchfab picker, Era3D object comparison, multi-view dataset figure: their ids are used by static/app.js) and
writes the new page order around them. Numbers are copied from docs/paper_evidence.md (transcribed from the paper), not computed.
usage: build_index.py tools/legacy_blocks.txt      (the three kept blocks of the previous page, separated by a line =====)"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
picker, showcase, multiview = open(sys.argv[1], encoding='utf-8').read().split('\n=====\n')
P = 'static/images/paper/'


def fig(src, w, h, alt, cap, zoom_title, cls=''):
    return (f'<figure class="paper-figure {cls}"><button class="zoom" data-zoom="{P}{src}" data-description="{zoom_title}" aria-label="Enlarge: {zoom_title}">'
            f'<img src="{P}{src}" alt="{alt}" loading="lazy" width="{w}" height="{h}"><span class="zoom-hint" aria-hidden="true">Enlarge ⤢</span></button><figcaption>{cap}</figcaption></figure>')


def steps(items):
    """Numbered explanation steps shown to the right of a diagram. Each item: (colour key of the matching block in the diagram, title, text)."""
    return '<ol class="steps">' + ''.join(f'<li style="--dot:var(--c-{c})"><h4>{t}</h4><p>{p}</p></li>' for c, t, p in items) + '</ol>'


def explain(figure, copy, cls=''):
    """A diagram on the left with its explanation on the right (stacked on narrow screens)."""
    return f'<div class="explain {cls}">{figure}<div class="explain-copy">{copy}</div></div>'


# ---- wording follows the manuscript (CVIU/main.tex: abstract, introduction, Sections 3-5); nothing is added that the manuscript does not state ----
GENERAL = ('<p class="kicker">General framework</p><h3>A single input image serves two roles.</h3>'
           '<p class="lead">It conditions the generative backbone, and a pretrained perception model extracts from it the perceptual target that guides sampling.</p>'
           + steps([
               ('target', 'Fixed perceptual target', 'A pretrained perception model extracts features from the input image to form a perceptual target that stays fixed throughout sampling.'),
               ('backbone', 'Intermediate features', 'As the frozen generator processes the current latent, we extract its intermediate features.'),
               ('gpam', 'GPAM prediction', 'A generation–perception alignment module (GPAM) predicts the target from these features and the sampling time. Only the alignment modules are trained; the generator and the perception model remain frozen.'),
               ('disc', 'Perceptual discrepancy', 'At each sampling step, the discrepancy between GPAM’s current prediction and the target serves as the guidance energy.'),
               ('disc', 'Update the latent', 'OPERA uses the gradient of the discrepancy to update the latent. Each gradient is normalised separately and scaled by its guidance strength.'),
               ('backbone', 'Sampler step', 'From the updated state, the backbone takes a denoising step for multiview diffusion or an Euler step for native 3D flow matching.')])
           + '<p class="after">After sampling, the diffusion pipeline reconstructs a surface from the generated views, while the flow pipeline decodes its 3D latents into an object.</p>')
PARADIGMS = (
    '<article><p class="kicker">Native 3D flow matching · TRELLIS.2</p><h3>Velocity guidance for sequential flows</h3>'
    '<p class="lead">Given a single image, TRELLIS.2 generates an object’s sparse structure, shape, and material in sequence. OPERA guides the structure and material stages; the shape stage is unguided.</p>'
    '<ul><li><strong>Structure guidance</strong> uses geometric features from VGGT. The structure decoder then produces the layout on which the shape stage generates geometry.</li>'
    '<li><strong>Material guidance</strong> uses DINOv3 features that describe the appearance and arrangement of object parts, optionally with an input-view RGB discrepancy. Geometry stays fixed during material sampling.</li>'
    '<li><strong>Guided sampling.</strong> The backbone evaluates its velocity at the updated latent and takes the Euler step. Structure + Material enables both stages without joint retraining.</li></ul></article>'
    '<article><p class="kicker">Multiview diffusion · Era3D</p><h3>Gradient-based denoising guidance across views</h3>'
    '<p class="lead">Given a single image of an object, Era3D jointly generates multiple views for surface reconstruction. OPERA trains a GPAM to predict each perceptual target from intermediate U-Net features across views.</p>'
    '<ul><li><strong>Perceptual targets.</strong> Spatial DINO and depth targets are compared pointwise in the input-aligned view and structurally in neighbouring views; a Caption-T5 target describes the object as a whole.</li>'
    '<li><strong>GPAM.</strong> Feature Aggregation combines U-Net activations into a compact multiview representation, and Perception Mapping projects it into the target space.</li>'
    '<li><strong>Guided sampling.</strong> The gradient of the discrepancy updates the joint latent before the next denoising step. After the final step, the generated views pass to surface reconstruction.</li></ul></article>')
COMPONENTS_FLOW = ('<p class="kicker">TRELLIS.2</p><h3>Structure and Material guidance improve complementary aspects of instance fidelity.</h3>'
                   '<p><strong>Structure</strong> guidance acts on the sparse layout, on which the shape stage then generates geometry.</p>'
                   '<p><strong>Material</strong> guidance changes appearance on fixed geometry.</p>'
                   '<p><strong>Structure + Material</strong>, labelled “Combined” in the figure and in the gallery, enables both stages without joint retraining; the material stage uses the geometry generated from the guided layout.</p>'
                   '<p class="after">Material guidance needs a camera fitted to the generated geometry. A fitted silhouette IoU below 0.8 disables material guidance for that object. Such objects stay in the reported cohorts and are labelled in the gallery; they are not counted as guided results.</p>')
COMPONENTS_DIFFUSION = ('<p class="kicker">Era3D</p><h3>Depth and semantic guidance carry different evidence.</h3>'
                        '<p><strong>Depth</strong> guidance carries geometric cues: relative depth, surface layout and depth boundaries.</p>'
                        '<p><strong>Semantic</strong> guidance carries object identity, parts and their visual organisation, from DINO patch features or a Caption-T5 target.</p>'
                        '<p class="after">Each GPAM is trained separately and the gradients are mixed at sampling time. On the two benchmarks they help differently: depth alone gives most of the geometric gain on GSO, while the semantic signal matters more on OmniObject3D.</p>')
CROSS_DOMAIN = ('<p class="kicker">Cross-domain transfer</p><h3>No additional training on the target domains.</h3>'
                '<p class="lead">Beyond the standard benchmarks, we evaluate cross-domain transfer on the Smithsonian 3D collections, MedShapeNet, Medical Sketchfab and AntScan, covering archaeology, biology, cultural heritage, medical anatomy and insects.</p>'
                '<p>Each row shows TRELLIS.2, OPERA, and the ground truth. Each ground-truth mesh is rendered from a single frontal view, which is the only input to both TRELLIS.2 and OPERA; untextured meshes are rendered with a uniform grey material.</p>'
                '<p>On the untextured MedShapeNet and AntScan meshes, appearance scores primarily reflect silhouette and shading.</p>'
                '<p class="cta"><a class="button" href="#explore">Explore these objects in 3D <span aria-hidden="true">↑</span></a></p>')


def table(head, rows, ours=()):
    h = ''.join(f'<th scope="col">{c}</th>' for c in head)
    b = ''.join('<tr' + (' class="ours"' if i in ours else '') + '>' + ''.join((f'<th scope="row">{c}</th>' if j == 0 else f'<td>{c}</td>') for j, c in enumerate(r)) + '</tr>' for i, r in enumerate(rows))
    return f'<div class="table-scroll"><table class="evidence"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


viewer = lambda s, lab: f'''<div class="fg-viewer viewer-output" data-slot="{s}"><div class="viewer-heading"><label class="fg-select"><span class="sr">{lab}</span><select aria-label="{lab}"></select></label><span class="fg-actions"><button class="text-button fg-full">Fullscreen</button><button class="text-button fg-unload" hidden>Unload</button></span></div>
        <div class="viewer-stage"><div class="viewer-cover"><img alt="" loading="lazy"><button class="button">Load interactive 3D ↗</button><p></p></div><iframe allow="autoplay; fullscreen; xr-spatial-tracking" allowfullscreen referrerpolicy="no-referrer" hidden></iframe></div>
        <div class="fg-foot"><span class="fg-method-note"></span><a class="text-button fg-link" target="_blank" rel="noopener noreferrer" hidden>Open on Sketchfab ↗</a></div></div>'''

html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <meta name="referrer" content="no-referrer">
  <meta name="description" content="OPERA guides pretrained single-image 3D generators with perceptual knowledge: lightweight alignment modules map generative representations to perceptual targets, and their discrepancy guides sampling for multiview diffusion and native 3D flow matching.">
  <meta name="color-scheme" content="light">
  <title>OPERA · Learning Perceptual Alignment to Guide Single-Image 3D Generation</title>
  <link rel="icon" href="static/icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="static/style.css?v=20261128a">
  <script src="static/app.js?v=20261117" defer></script>
  <script src="static/gallery.js?v=20261119b" defer></script>
  <script src="static/motion.js?v=20261128a" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="scroll-progress" aria-hidden="true"><span></span></div>
<header class="nav"><a class="wordmark" href="#">OPERA<span class="mark">✳</span></a><nav aria-label="Main navigation"><a href="#motivation">Motivation</a><a href="#method">Approach</a><a href="#explore">Explore 3D</a><a href="#components">Components</a><a href="#evidence">Evidence</a><a href="#resources">Resources</a></nav><span class="edition">Anonymous supplement</span></header>
<main id="main">
  <section class="hero hero-v3 wrap">
    <p class="eyebrow">PERCEPTION → GENERATION</p>
    <h1>OPERA</h1>
    <h2>Learning Perceptual Alignment to Guide Single-Image 3D Generation</h2>
    <p class="hero-abstract">We propose OPERA, a unified framework for perceptually guided 3D generation. A lightweight generation–perception alignment module (GPAM) maps intermediate generative representations to perceptual representations, and discrepancies between its predictions and perceptual targets extracted from the input image guide the sampling trajectory. We instantiate OPERA on Era3D for multiview diffusion and TRELLIS.2 for native 3D flow matching, using gradient-based denoising guidance and velocity guidance, respectively. Only the alignment modules are trained; both generators and the perception models remain frozen.</p>
    <div class="hero-actions"><a class="button" href="#explore">Explore 3D <span aria-hidden="true">↓</span></a><span class="button button-soon" role="link" aria-disabled="true" title="The paper is not public yet">Paper <small>coming soon</small></span><span class="button button-soon" role="link" aria-disabled="true" title="The code is not public yet">Code <small>coming soon</small></span></div>
    <figure class="hero-teaser"><img src="static/images/teaser_v2_1600.webp" alt="OPERA teaser: a museum scene with plinths labelled Archaeology, Medical, Art and Biology carrying a Triceratops and a mammoth skeleton, an anatomical skeleton, statues, a tortoise and corals around the word OPERA." width="1600" height="901" fetchpriority="high"></figure>
  </section>

  <span id="background"></span>
  <section class="section wrap" id="motivation" aria-labelledby="motivation-title">
    <p class="eyebrow">01 / MOTIVATION</p>
    <h2 id="motivation-title">Visual plausibility does not guarantee instance fidelity.</h2>
    <p class="lead-text">Given incomplete evidence from a single image, generators rely on learnt priors to infer unobserved geometry and appearance. These priors can favour plausible configurations over the distinctive features of the input instance. Image conditioning alone does not reliably preserve object-specific evidence, even when the generated result is visually convincing.</p>
    {fig('fig02_motivation.webp', 2909, 725, 'Figure 2 of the paper: one Era3D example and one TRELLIS.2 example where a plausible result departs from the input object.', '<strong>Instance fidelity errors in existing generative backbones.</strong> One example for multiview diffusion (Era3D) and one for native 3D flow matching (TRELLIS.2). Figure 2 of the paper.', 'Figure 2 · Instance fidelity errors in existing generative backbones')}
    <div class="pair-notes">
      <article><h3>Multiview diffusion · Era3D</h3><p>Era3D reconstructs the book without fine cover details, as an excessively thick box. Multiview synthesis can introduce errors that propagate into surface reconstruction.</p></article>
      <article><h3>Native 3D flow matching · TRELLIS.2</h3><p>TRELLIS.2 produces sharper book-like forms but alters the collection’s arrangement and cover colours. Native 3D generation still requires inferred structure and appearance to remain faithful to the input.</p></article>
    </div>
  </section>

  <section class="section wrap" id="method" aria-labelledby="method-title">
    <div class="section-head"><div><p class="eyebrow">02 / OUR APPROACH</p><h2 id="method-title">Let perception guide generation.</h2></div><p>A common alignment principle for diffusion and flow-matching models, without modifying or fine-tuning the pretrained generators.</p></div>
    {explain(fig('fig05_unified_v2.webp', 2900, 1725, 'Method overview: a perception model computes a fixed target from the input image; GPAM predicts that target from the features of the generative backbone; the perceptual discrepancy gives a state gradient that updates the sampling state before the sampler continues.', '<strong>Perceptual alignment and guidance in OPERA.</strong> Figure 3 of the paper.', 'Figure 3 · Perceptual alignment and guidance in OPERA', 'framework-figure'), GENERAL)}
    <h3 class="sub">Perceptual targets and training</h3>
    <div class="method-cards"><article><span class="step">Geometric perception</span><h3>Shape and spatial organisation</h3><p>Geometric knowledge relates image content to the shape and spatial organisation of the depicted object. Depth Anything V2 features serve as depth targets, and VGGT features as geometry-aware targets for native 3D generation.</p></article><article><span class="step">Semantic perception</span><h3>Identity, parts and their organisation</h3><p>Semantic cues describe object identity, parts, and their visual organisation. DINOv2 and DINOv3 patch features form targets for local visual content and its arrangement. For multiview diffusion, a caption encoded by T5 (Caption-T5) also describes the object as a whole.</p></article><article><span class="step">Efficient adaptation</span><h3>Only the alignment modules are trained</h3><p>GPAMs are trained on 1,000 Objaverse objects while the generative backbones and perception models remain frozen. Independently trained structure and material modules can be combined without joint retraining, and trained modules can be reused across target domains and datasets.</p></article></div>
    <h3 class="sub">Two generative paradigms</h3>
    <div class="paradigm-grid">{PARADIGMS}</div>
  </section>

  <section class="section gallery-section explore" id="explore" aria-labelledby="explore-title">
    <div class="wrap">
      <div class="section-head"><div><p class="eyebrow">03 / EXPLORE 3D</p><h2 id="explore-title">Turn the results around.</h2></div><p>Selected examples, chosen to show what guidance changes. They are not a representative sample; the evidence section reports the full cohorts.</p></div>
      <div class="choice-row tabs" role="group" aria-label="Choose a gallery" data-tabs="gallery"><button class="choice active" data-tab="flow" aria-pressed="true">Flow matching <span>TRELLIS.2</span></button><button class="choice" data-tab="diffusion" aria-pressed="false">Diffusion <span>Era3D</span></button></div>

      <div id="flow-gallery" data-panel-of="gallery" data-panel="flow">
        <div class="choice-row fg-filters" role="group" aria-label="Choose a collection"></div>
        <div class="model-picker fg-picker" role="group" aria-label="Choose an object"></div>
        <div class="fg-head"><h3 class="fg-name"></h3><p class="fg-credit"></p><span class="fg-links"><a class="text-button fg-source" target="_blank" rel="noopener noreferrer" hidden>Source ↗</a><a class="text-button fg-native" target="_blank" rel="noopener noreferrer" hidden>Full research gallery ↗</a></span></div>
        <div class="fg-compare">
          <figure class="viewer-input fg-input"><figcaption>Input image <span>the only image every method sees</span></figcaption><img alt="" loading="lazy"></figure>
          {viewer('a', 'Method shown in the first viewer')}
          {viewer('b', 'Method shown in the second viewer')}
          <div class="fg-viewer fg-gt viewer-output" data-slot="gt"><div class="viewer-heading"><span class="fg-gt-title">Ground truth <small>reference, not a generated result</small></span><span class="fg-actions"><button class="text-button fg-full">Fullscreen</button><button class="text-button fg-unload" hidden>Unload</button></span></div>
        <div class="viewer-stage"><div class="viewer-cover"><img alt="" loading="lazy"><button class="button">Load interactive 3D ↗</button><p></p></div><iframe allow="autoplay; fullscreen; xr-spatial-tracking" allowfullscreen referrerpolicy="no-referrer" hidden></iframe></div>
        <div class="fg-foot"><span class="fg-method-note"></span><a class="text-button fg-link" target="_blank" rel="noopener noreferrer" hidden>Open on Sketchfab ↗</a></div></div>
          <div class="fg-linkonly viewer-output"><div class="viewer-cover"><span class="viewer-orbit" aria-hidden="true">↻</span><h3>Shown in the cross-domain gallery</h3><p>The original outputs for this object are not hosted on this page yet.</p><a class="button" target="_blank" rel="noopener noreferrer">Open in the cross-domain gallery ↗</a></div></div>
        </div>
        <div class="fg-more"><p class="fg-more-label">More comparisons</p><div class="choice-row fg-methods" role="group" aria-label="Show another method"></div></div>
        <p class="reference-note fg-status" aria-live="polite"></p>
        <p class="reference-note">The ground truth is always shown next to the results: the reference model itself, hosted on our Sketchfab account under its source licence with attribution (one model is too large to host and is shown from its author’s page). Baseline and filled results marked “decimated for the web” are reduced-detail copies of the paper-run meshes. Each viewer is an independent Sketchfab embed: cameras are not synchronised, and models keep the frame they were generated in. For matched-camera views and the surface-normal row, use the research gallery linked above. ReconViaGen and Hi3DGen are external methods run at their release settings; Hi3DGen outputs geometry only.</p>
        <noscript><p>The interactive gallery requires JavaScript. The models are listed in the <a href="https://sketchfab.com/idea0907/collections/3f8664bfe9414ad69461e8f6b0f23a47">Sketchfab collection</a>.</p></noscript>
      </div>

      <div data-panel-of="gallery" data-panel="diffusion" hidden>
        <div class="gallery-intro" id="gallery-3d"><h3>Era3D with OPERA guidance</h3><p>Choose an object to explore its reconstruction.</p></div>
        {picker}<noscript><p>The interactive selector requires JavaScript. The Thinker model is available through the Sketchfab link above.</p></noscript>
      </div>
    </div>
  </section>

  <section class="section wrap" id="components" aria-labelledby="components-title">
    <div class="section-head"><div><p class="eyebrow">04 / COMPONENTS</p><h2 id="components-title">What each signal contributes.</h2></div><p>Geometry and appearance are guided by different signals, alone or together.</p></div>
    <div class="choice-row tabs" role="group" aria-label="Choose a paradigm" data-tabs="components"><button class="choice active" data-tab="flow" aria-pressed="true">Flow matching <span>structure · material</span></button><button class="choice" data-tab="diffusion" aria-pressed="false">Diffusion <span>semantic · depth</span></button></div>
    <div data-panel-of="components" data-panel="flow">
      {explain(fig('fig12_flow_components.webp', 2861, 2400, 'Figure 8 of the paper: TRELLIS.2, structure, material and combined results with ground truth, and ReconViaGen and Hi3DGen as external comparisons.', '<strong>Qualitative results with TRELLIS.2.</strong> Insets highlight local details; ReconViaGen and Hi3DGen provide external comparisons. Selected objects. Figure 8 of the paper.', 'Figure 8 · Qualitative results with TRELLIS.2'), COMPONENTS_FLOW)}
    </div>
    <div data-panel-of="components" data-panel="diffusion" hidden>
      {explain(fig('fig10_diffusion_components_multiview.webp', 2830, 1336, 'Figure 6 of the paper: foreground error maps over six generated views for baseline, depth, semantic and combined guidance on one object.', '<strong>Effects of perceptual guidance on multi-view generation.</strong> Error maps show the pixel-wise discrepancy between generated pixels and their ground truth; mean absolute errors are reported per view and averaged across the six views. The percentage printed in the figure is the error of this single example, not a dataset result. Figure 6 of the paper.', 'Figure 6 · Effects of perceptual guidance on multi-view generation'), COMPONENTS_DIFFUSION)}
      <h3 class="sub">Same backbone, with and without guidance</h3>
      {showcase}<noscript><p>Enable JavaScript to switch examples; the book comparison is shown above.</p></noscript>
    </div>
  </section>

  <span id="results"></span>
  <section class="results-region" id="evidence" aria-labelledby="evidence-title">
    <div class="wrap results-intro"><p class="eyebrow">05 / EVIDENCE</p><h2 id="evidence-title">What the benchmarks show.</h2><p>Means over fixed cohorts, copied from the paper. The comparison that matters is each backbone with and without OPERA. Arrows give the better direction. Not every object improves, and not every difference is statistically established; the notes under each table say which are.</p></div>
    <div class="wrap evidence-grid">
      <article><h3>Multiview diffusion · Era3D</h3><p class="ev-meta">GSO, 30 objects · OmniObject3D, 100 objects · one sampling seed · Chamfer distance in units of 10⁻³</p>
        {table(['GSO', 'CD ↓', 'F1@0.1 ↑', 'PSNR ↑', 'LPIPS ↓'], [['Era3D', '16.46', '0.801', '21.54', '0.0705'], ['+ Depth', '11.64', '0.833', '22.21', '0.0624'], ['+ Semantic', '15.51', '0.803', '21.70', '0.0690'], ['+ Combined', '11.45', '0.842', '22.42', '0.0613']], ours=(3,))}
        {table(['OmniObject3D', 'CD ↓', 'F1@0.1 ↑', 'PSNR ↑', 'LPIPS ↓'], [['Era3D', '35.78', '0.683', '20.44', '0.0842'], ['+ Depth', '33.49', '0.698', '20.71', '0.0804'], ['+ Semantic', '28.89', '0.693', '21.02', '0.0773'], ['+ Combined', '26.89', '0.705', '21.25', '0.0746']], ours=(3,))}
        <p class="ev-note">Mean Chamfer distance falls by 30.4% on GSO and 24.8% on OmniObject3D with combined guidance. Paired tests do not establish the GSO Chamfer improvement (p = 0.280); on OmniObject3D the adjusted evidence is for PSNR and LPIPS. Settings were selected on these sets, so the analysis is exploratory. The semantic target is Caption-T5 on GSO and DINOv3 on OmniObject3D. Table 1 of the paper.</p></article>
      <article><h3>Native 3D flow matching · TRELLIS.2</h3><p class="ev-meta">Toys4K, fixed cohort of 1,250 objects · one generation seed · geometry on the 1,083 objects that pass the ground-truth check</p>
        {table(['Toys4K geometry', 'CD-L2 ↓', 'F1@0.01 ↑', 'F1@0.02 ↑'], [['TRELLIS.2', '0.010546', '0.4161', '0.6503'], ['+ Structure', '0.009387', '0.4273', '0.6612']], ours=(1,))}
        {table(['Toys4K appearance', 'PSNR ↑', 'SSIM ↑', 'LPIPS ↓'], [['TRELLIS.2', '23.8986', '0.9436', '0.0728'], ['+ Structure', '24.0595', '0.9441', '0.0702'], ['+ Material', '24.1887', '0.9438', '0.0723'], ['+ Structure + Material', '24.3769', '0.9444', '0.0697']], ours=(3,))}
        <p class="ev-note">Structure guidance lowers CD-L2 by 11.0% (p = 0.1075, not established) and raises both F1 scores (p = 0.0001 and 0.0003). All appearance differences against the baseline have p ≤ 0.0132. The material result includes 99 camera-gated objects and 3 memory fallbacks that ran unguided. Tables 6 and 7 of the paper.</p></article>
      <article><h3>Across domains, without retraining</h3><p class="ev-meta">30 objects per dataset · TRELLIS.2 against OPERA (structure + material) · alignment modules trained on Objaverse only</p>
        {table(['Dataset', 'CD-L2 ↓ TRELLIS.2', 'CD-L2 ↓ OPERA', 'PSNR ↑ TRELLIS.2', 'PSNR ↑ OPERA'], [['MedShapeNet', '0.0448', '0.0389', '26.47', '27.24'], ['Medical Sketchfab', '0.0304', '0.0248', '19.23', '19.46'], ['Smithsonian', '0.0198', '0.0150', '24.72', '25.61'], ['AntScan', '0.0196', '0.0159', '26.19', '26.31']])}
        <p class="ev-note">CD-L2 falls by 13.2%, 18.6%, 24.4% and 19.0%. The paper prints no significance tests for this table, and SSIM drops slightly on AntScan. Untextured sources are rendered grey, which limits what appearance metrics can show. Table 10 of the paper.</p></article>
      <article><h3>External methods, for context</h3><p class="ev-meta">Toys4K, same input images and protocol · complete systems, not controlled ablations</p>
        {table(['Method', 'CD-L2 ↓', 'F1@0.01 ↑', 'PSNR ↑', 'LPIPS ↓'], [['TRELLIS', '0.014117', '0.3355', '21.376', '0.0850'], ['Hi3DGen (geometry only)', '0.014728', '0.2986', '–', '–'], ['ReconViaGen v0.5', '0.014378', '0.2861', '22.587', '0.0924'], ['TRELLIS.2', '0.010546', '0.4161', '23.899', '0.0728'], ['OPERA (Structure + Material)', '0.009387', '0.4273', '24.3769', '0.0697']], ours=(4,))}
        <p class="ev-note">Hi3DGen builds on the earlier TRELLIS backbone and outputs geometry only. OPERA’s gain is measured against its own backbone, TRELLIS.2; the other rows place it among complete systems. Table 8 of the paper.</p></article>
    </div>
    <div class="wrap"><h3 class="sub">Cross-domain examples</h3>
      {explain(fig('fig13_cross_domain_v2.webp', 3000, 2818, 'Figure 9 of the paper: TRELLIS.2, OPERA and ground truth for archaeology, ant-scan, medical and biology objects.', '<strong>Qualitative cross-domain results.</strong> Selected examples. Figure 9 of the paper.', 'Figure 9 · Qualitative cross-domain results'), CROSS_DOMAIN, 'square-fig')}
    </div>
  </section>

  <section class="section gallery-section" id="multiview" aria-labelledby="multiview-title">
    <div class="wrap"><div class="section-head"><div><p class="eyebrow">MORE QUALITATIVE RESULTS · DIFFUSION</p><h2 id="multiview-title">Across objects, datasets<br>and viewpoints.</h2></div><p>Selected colour and normal outputs with combined guidance, across two backbones and three datasets.</p></div>
    {multiview}</div>
  </section>

  <section class="section wrap" id="resources" aria-labelledby="resources-title">
    <p class="eyebrow">06 / RESOURCES</p><h2 id="resources-title">Resources and credits.</h2>
    <div class="resource-grid">
      <article><h3>Paper and code</h3><p>The paper and code are not public yet. Links and a citation entry will be added here once the final bibliographic details are available.</p></article>
      <article><h3>Interactive 3D</h3><ul><li><a href="https://sketchfab.com/idea0907/collections/3f8664bfe9414ad69461e8f6b0f23a47" target="_blank" rel="noopener noreferrer">OPERA · Native 3D Flow Matching</a> (Sketchfab collection)</li><li><a href="https://sketchfab.com/idea0907/collections/p4g-era3d-4f3f6464097c4e16a16811222eb00636" target="_blank" rel="noopener noreferrer">OPERA · Era3D</a> (Sketchfab collection)</li><li><a href="https://ood-results.vercel.app/" target="_blank" rel="noopener noreferrer">Cross-domain results gallery</a></li><li><a href="https://smithsonian-supervisor-gallery.vercel.app/3d/" target="_blank" rel="noopener noreferrer">Method comparison gallery</a>, with matched cameras and surface normals</li></ul></article>
      <article><h3>Data and models</h3><p>Benchmarks: GSO, OmniObject3D and Toys4K. Cross-domain collections: Smithsonian 3D, MedShapeNet, Medical Sketchfab and AntScan, each under its own licence; each gallery object names its source. Backbones: Era3D and TRELLIS.2. Perception models: VGGT and DINOv3 for flow matching; Depth Anything V2, DINO features and a Caption-T5 target for diffusion. External methods: ReconViaGen and Hi3DGen, run from their official releases.</p></article>
    </div>
  </section>
</main>
<footer class="wrap"><a class="wordmark" href="#">OPERA<span class="mark">✳</span></a><p>Learning Perceptual Alignment to Guide Single-Image 3D Generation</p><span>Anonymous supplementary website · Selected results</span></footer>
<button class="to-top" type="button" aria-label="Back to top">↑</button>
<dialog id="lightbox" aria-label="Enlarged research figure"><div class="lightbox-bar"><p id="lightbox-title"></p><button id="close-lightbox" autofocus aria-label="Close enlarged figure">Close ×</button></div><img id="lightbox-image" alt=""></dialog>
</body>
</html>
'''
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html', len(html))
