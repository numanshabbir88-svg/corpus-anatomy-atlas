// Browser smoke audit for old and new pages, run after a production-style build.
// Screenshots and any findings are saved under browser-audit/ (CI artifact).
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { createReadStream, existsSync, mkdirSync, statSync, writeFileSync } from 'node:fs';
import { extname, join, resolve, sep } from 'node:path';

const root = resolve('site');
if (!existsSync(join(root, 'index.html'))) throw new Error('Build site/ before running the browser audit');
const mime = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.css': 'text/css', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.json': 'application/json' };
const server = createServer((req, res) => {
  let path;
  try { path = resolve(root, '.' + decodeURIComponent(new URL(req.url, 'http://local').pathname)); }
  catch { res.writeHead(400).end(); return; }
  if (path !== root && !path.startsWith(root + sep)) { res.writeHead(403).end(); return; }
  if (existsSync(path) && statSync(path).isDirectory()) path = join(path, 'index.html');
  if (!existsSync(path) || !statSync(path).isFile()) { res.writeHead(404).end(); return; }
  res.setHeader('Content-Type', mime[extname(path)] || 'application/octet-stream');
  createReadStream(path).pipe(res);
});
await new Promise(resolveListen => server.listen(0, '127.0.0.1', resolveListen));
const base = `http://127.0.0.1:${server.address().port}`;
const pages = ['/', '/learn/heart-anatomy/', '/learn/heart-anatomy/coronary-circulation/', '/articles/',
  '/histology/epithelial-tissue/', '/histology/bone-tissue/', '/bacteriology/bacterial-cell-overview/',
  '/virology/introduction-to-virus-architecture/', '/mycology/fungal-cell-overview/', '/mycology/hyphae/',
  '/virology/bacteriophages/', '/bacteriology/flagella-and-motility/', '/mycology/yeasts/', '/histology/skin-histology/',
  '/histology/histological-methods/', '/virology/helical-symmetry/', '/mycology/spores-and-conidia/',
  '/histology/introduction-to-microanatomy/', '/histology/introduction-to-microanatomy/building-organs-from-tissues/',
  '/histology/adipose-tissue/', '/histology/smooth-muscle-tissue/', '/histology/nervous-tissue-and-neurons/',
  '/histology/glands-and-glandular-epithelium/', '/mycology/yeasts/budding-and-the-yeast-cell-cycle/',
  '/histology/cardiac-muscle-tissue/', '/mycology/molds/', '/mycology/mycelium/', '/mycology/dimorphic-fungi/',
  '/mycology/fungal-membrane-and-ergosterol/', '/virology/viral-envelope/',
  '/histology/respiratory-tract-histology/', '/histology/neuroglia/', '/mycology/nucleus-and-organelles/', '/mycology/reproductive-structures/',
  '/histology/introduction-to-microanatomy/the-four-basic-tissues/', '/bacteriology/bacterial-cell-overview/layers-of-the-bacterial-cell/',
  '/virology/spikes-and-glycoproteins/', '/virology/spikes-and-glycoproteins/anatomy-of-a-viral-spike/', '/virology/helical-symmetry/geometry-of-a-helical-capsid/',
  '/virology/bacteriophages/anatomy-of-a-tailed-phage/', '/virology/viral-envelope/envelope-fragility-and-disinfection/',
  '/virology/viral-envelope/how-virions-acquire-an-envelope/', '/virology/viral-envelope/lipids-of-the-viral-envelope/',
  '/bacteriology/bacterial-cell-wall/peptidoglycan-sacculus-architecture/', '/bacteriology/bacterial-cell-wall/peptidoglycan-building-blocks/'];
const gramArticles = [
  ['/bacteriology/gram-positive-cell-envelope/anatomy-of-the-gram-positive-envelope/', 5, '#layer-1-the-plasma-membrane'],
  ['/bacteriology/gram-positive-cell-envelope/teichoic-acid-chemistry/', 2, '#wall-teichoic-acids-versus-lipoteichoic-acids'],
  ['/bacteriology/gram-positive-cell-envelope/functions-of-the-gram-positive-envelope/', 3, '#mechanical-protection'],
  ['/bacteriology/gram-positive-cell-envelope/comparing-gram-positive-envelopes/', 3, '#comparison-in-brief'],
  ['/bacteriology/gram-positive-cell-envelope/gram-positive-envelope-in-the-clinic/', 3, '#staining'],
  ['/bacteriology/gram-negative-cell-envelope/compartments-of-the-gram-negative-envelope/', 6, '#the-periplasm'],
  ['/bacteriology/gram-negative-cell-envelope/lipopolysaccharide-structure/', 4, '#three-parts'],
  ['/bacteriology/gram-negative-cell-envelope/functions-of-the-gram-negative-envelope/', 5, '#energy-and-active-transport'],
  ['/bacteriology/gram-negative-cell-envelope/gram-negative-envelopes-compared/', 4, '#pseudomonas-aeruginosa'],
  ['/bacteriology/gram-negative-cell-envelope/gram-negative-envelope-in-disease/', 4, '#periplasmic-enzymes'],
];
const membraneArticles = [
  ['/bacteriology/bacterial-plasma-membrane/structure-of-the-bacterial-membrane/', 6, '#proteins-in-the-membrane'],
  ['/bacteriology/bacterial-plasma-membrane/bacterial-membrane-lipids-and-proteins/', 4, '#membrane-proteins'],
  ['/bacteriology/bacterial-plasma-membrane/functions-of-the-bacterial-membrane/', 2, '#transport'],
  ['/bacteriology/bacterial-plasma-membrane/comparing-bacterial-and-other-membranes/', 3, '#bacterial-versus-archaeal-membranes'],
  ['/bacteriology/bacterial-plasma-membrane/the-membrane-as-a-drug-target/', 2, '#why-target-the-membrane'],
  ['/bacteriology/transport-and-energy-generation/the-bilayer-as-a-barrier/', 4, '#why-ions-cannot-cross'],
  ['/bacteriology/transport-and-energy-generation/channels-carriers-and-pumps/', 2, '#channels-an-open-route'],
  ['/bacteriology/transport-and-energy-generation/the-proton-motive-force/', 5, '#how-the-gradient-is-made'],
  ['/bacteriology/transport-and-energy-generation/spending-the-gradient/', 5, '#making-atp'],
  ['/bacteriology/transport-and-energy-generation/getting-past-the-outer-membrane/', 5, '#the-periplasm-as-a-working-compartment'],
];
const neuroArticles = [
  ['/histology/nervous-tissue-and-neurons/reading-the-neuron-cell-body/', 6, '#three-features-that-identify-the-cell-body'],
  ['/histology/nervous-tissue-and-neurons/dendrites-axons-and-neuron-shapes/', 4, '#two-kinds-of-process-built-for-opposite-jobs'],
  ['/histology/nervous-tissue-and-neurons/grey-matter-white-matter-and-neuropil/', 4, '#two-textures-one-tissue'],
  ['/histology/nervous-tissue-and-neurons/peripheral-nerve-in-cross-section/', 6, '#three-layers-three-jobs'],
  ['/histology/nervous-tissue-and-neurons/staining-nervous-tissue/', 5, '#basic-dyes-cell-bodies-and-nothing-else'],
  ['/histology/neuroglia/telling-the-glial-types-apart/', 4, '#the-nuclear-clues-and-how-far-they-go'],
  ['/histology/neuroglia/astrocytes-and-the-neural-environment/', 3, '#a-cell-defined-by-what-it-touches'],
  ['/histology/neuroglia/myelinating-glia-and-the-sheath/', 3, '#building-an-internode'],
  ['/histology/neuroglia/microglia-and-ependymal-cells/', 3, '#the-ependymal-layer'],
  ['/histology/neuroglia/glial-reactions-to-injury/', 4, '#reactive-astrocytes-and-the-glial-scar'],
];
const muscleArticles = [
  ['/histology/skeletal-muscle-tissue/the-muscle-fibre/', 4, '#the-word-fibre-is-a-trap'],
  ['/histology/skeletal-muscle-tissue/sarcomeres-and-striations/', 7, '#the-sarcomere'],
  ['/histology/skeletal-muscle-tissue/endomysium-perimysium-epimysium/', 5, '#three-layers-from-the-fibre-outwards'],
  ['/histology/skeletal-muscle-tissue/motor-units-and-the-neuromuscular-junction/', 6, '#the-neuromuscular-junction'],
  ['/histology/skeletal-muscle-tissue/growth-repair-and-fibre-types/', 4, '#why-growth-is-a-problem-for-muscle'],
  ['/histology/cardiac-muscle-tissue/the-cardiac-muscle-cell/', 6, '#short-and-branched'],
  ['/histology/cardiac-muscle-tissue/intercalated-discs/', 4, '#the-problem-of-being-made-of-separate-cells'],
  ['/histology/cardiac-muscle-tissue/automaticity-and-conduction/', 5, '#the-pacemaker-and-the-route'],
  ['/histology/cardiac-muscle-tissue/why-cardiac-muscle-cannot-rest/', 4, '#a-tissue-with-no-off-duty-hours'],
  ['/histology/cardiac-muscle-tissue/why-heart-muscle-does-not-regenerate/', 4, '#what-the-healed-region-looks-like'],
];
const matrixArticles = [
  ['/histology/connective-tissue-proper/cells-of-connective-tissue/', 4, '#the-fibroblast'],
  ['/histology/connective-tissue-proper/fibres-and-ground-substance/', 4, '#collagen'],
  ['/histology/connective-tissue-proper/loose-and-dense-connective-tissue/', 4, '#dense-regular-connective-tissue'],
  ['/histology/connective-tissue-proper/connective-tissue-in-repair/', 4, '#stage-2-granulation-tissue'],
  ['/histology/connective-tissue-proper/connective-tissue-disorders/', 4, '#faults-in-collagen'],
  ['/histology/cartilage/chondrocytes-and-lacunae/', 5, '#chondroblast-and-chondrocyte'],
  ['/histology/cartilage/cartilage-matrix-and-proteoglycans/', 4, '#the-material-that-does-the-work'],
  ['/histology/cartilage/the-three-types-of-cartilage/', 4, '#one-tissue-three-fibre-arrangements'],
  ['/histology/cartilage/how-cartilage-grows/', 4, '#interstitial-growth'],
  ['/histology/cartilage/why-cartilage-heals-poorly/', 4, '#three-structural-reasons'],
];
const boneFatArticles = [
  ['/histology/bone-tissue/the-bone-cells/', 4, '#osteocytes-the-buried-maintainers'],
  ['/histology/bone-tissue/the-bone-matrix/', 4, '#lamellae-the-geometry-of-the-collagen'],
  ['/histology/bone-tissue/the-osteon-and-compact-bone/', 4, '#what-an-osteon-is'],
  ['/histology/bone-tissue/spongy-bone-and-marrow/', 4, '#two-arrangements-of-one-material'],
  ['/histology/bone-tissue/ossification-and-remodelling/', 4, '#two-routes-to-the-first-bone'],
  ['/histology/adipose-tissue/the-white-adipocyte/', 4, '#a-cell-reduced-to-a-container'],
  ['/histology/adipose-tissue/brown-adipose-tissue/', 4, '#a-second-kind-of-fat'],
  ['/histology/adipose-tissue/organisation-and-blood-supply/', 4, '#fat-has-an-architecture'],
  ['/histology/adipose-tissue/what-adipose-tissue-does/', 4, '#four-roles-one-material'],
  ['/histology/adipose-tissue/adipose-tissue-in-sections/', 4, '#the-most-instructive-artefact-in-histology'],
];
const smoothBloodArticles = [
  ['/histology/smooth-muscle-tissue/the-smooth-muscle-cell/', 4, '#a-modest-cell'],
  ['/histology/smooth-muscle-tissue/why-smooth-muscle-has-no-striations/', 4, '#the-same-proteins-arranged-differently'],
  ['/histology/smooth-muscle-tissue/smooth-muscle-in-sheets-and-layers/', 4, '#smooth-muscle-is-almost-never-solitary'],
  ['/histology/smooth-muscle-tissue/how-smooth-muscle-is-controlled/', 4, '#not-one-master-but-several'],
  ['/histology/smooth-muscle-tissue/smooth-muscle-growth-and-repair/', 4, '#smooth-muscle-and-cell-division'],
  ['/histology/blood-and-formed-elements/plasma-and-the-formed-elements/', 4, '#the-formed-elements'],
  ['/histology/blood-and-formed-elements/the-erythrocyte/', 4, '#the-biconcave-shape'],
  ['/histology/blood-and-formed-elements/granulocytes/', 4, '#neutrophils'],
  ['/histology/blood-and-formed-elements/lymphocytes-and-monocytes/', 4, '#the-lymphocyte'],
  ['/histology/blood-and-formed-elements/platelets-and-the-blood-film/', 4, '#why-blood-is-examined-as-a-film'],
];
const epitheliumGlandArticles = [
  ['/histology/epithelial-tissue/classifying-epithelia/', 4, '#the-simple-epithelia'],
  ['/histology/epithelial-tissue/junctions-and-epithelial-polarity/', 4, '#polarity'],
  ['/histology/epithelial-tissue/the-basement-membrane/', 4, '#what-it-does'],
  ['/histology/epithelial-tissue/surface-specialisations-and-glands/', 4, '#microvilli'],
  ['/histology/epithelial-tissue/epithelium-in-health-and-disease/', 4, '#continuous-renewal'],
  ['/histology/glands-and-glandular-epithelium/exocrine-and-endocrine-glands/', 5, '#what-a-duct-makes-possible'],
  ['/histology/glands-and-glandular-epithelium/how-glands-develop/', 5, '#the-common-beginning'],
  ['/histology/glands-and-glandular-epithelium/ducts-and-secretory-units/', 5, '#two-independent-observations'],
  ['/histology/glands-and-glandular-epithelium/modes-of-secretion/', 5, '#the-question-the-classification-answers'],
  ['/histology/glands-and-glandular-epithelium/serous-and-mucous-cells/', 4, '#why-serous-cells-look-the-way-they-do'],
];
const digestiveRespiratoryArticles = [
  ['/histology/digestive-tract-histology/the-four-tunics/', 4, '#naming-the-four-tunics-in-order'],
  ['/histology/digestive-tract-histology/oesophagus-and-stomach-junction/', 4, '#the-oesophageal-wall'],
  ['/histology/digestive-tract-histology/gastric-mucosa-pits-and-glands/', 4, '#surface-pits-and-glands'],
  ['/histology/digestive-tract-histology/small-intestinal-mucosa/', 4, '#villus-and-crypt-are-not-the-same-thing'],
  ['/histology/digestive-tract-histology/colon-and-identifying-the-region/', 4, '#what-the-colon-is-for-structurally'],
  ['/histology/respiratory-tract-histology/respiratory-epithelium/', 4, '#the-cells-present-and-what-each-contributes'],
  ['/histology/respiratory-tract-histology/trachea-and-bronchial-wall/', 4, '#the-layers-from-the-lumen-outward'],
  ['/histology/respiratory-tract-histology/bronchioles/', 4, '#a-definition-by-absence'],
  ['/histology/respiratory-tract-histology/the-alveolar-wall/', 4, '#the-free-cells'],
  ['/histology/respiratory-tract-histology/naming-the-airway-level/', 4, '#the-sequence-cheapest-observation-first'],
];
const histologyMycologyArticles = [
  ['/histology/histological-methods/fixation-processing-and-sectioning/', 4, '#fixation'],
  ['/histology/histological-methods/how-hematoxylin-and-eosin-work/', 4, '#what-hematoxylin-stains-and-why'],
  ['/histology/histological-methods/special-stains-and-immunohistochemistry/', 4, '#immunohistochemistry'],
  ['/histology/histological-methods/microscopes-used-in-histology/', 4, '#the-bright-field-light-microscope'],
  ['/histology/histological-methods/artefacts-and-pitfalls/', 4, '#every-slide-is-a-processed-object'],
  ['/histology/lymphoid-organ-histology/lymphoid-tissue-basics/', 4, '#why-the-framework-cannot-be-seen-with-a-routine-stain'],
  ['/histology/lymphoid-organ-histology/lymph-node-architecture/', 4, '#the-route-stage-by-stage'],
  ['/histology/lymphoid-organ-histology/spleen-red-and-white-pulp/', 4, '#white-pulp'],
  ['/histology/lymphoid-organ-histology/thymus-cortex-and-medulla/', 4, '#lobules-cortex-and-medulla'],
  ['/histology/lymphoid-organ-histology/telling-lymphoid-organs-apart/', 4, '#the-decision-sequence'],
  ['/histology/skin-histology/the-strata-of-the-epidermis/', 4, '#stratum-corneum'],
  ['/histology/skin-histology/keratinocyte-differentiation/', 4, '#stage-five-controlled-self-destruction'],
  ['/histology/skin-histology/papillary-and-reticular-dermis/', 4, '#why-the-dermis-is-not-uniform'],
  ['/histology/skin-histology/melanocytes-and-other-epidermal-cells/', 4, '#melanocytes'],
  ['/histology/skin-histology/appendages-and-thick-versus-thin-skin/', 4, '#the-hair-follicle'],
  ['/mycology/fungal-cell-overview/inside-the-fungal-cell/', 4, '#a-eukaryotic-cell-with-a-wall'],
  ['/mycology/fungal-cell-overview/fungal-membrane-and-ergosterol/', 4, '#the-membrane-itself'],
  ['/mycology/fungal-cell-overview/fungi-compared-with-bacteria-and-human-cells/', 4, '#fungi-versus-human-cells'],
  ['/mycology/fungal-cell-overview/how-fungi-grow-and-reproduce/', 4, '#yeast-growth'],
  ['/mycology/fungal-cell-overview/fungal-cell-structure-in-medicine/', 4, '#seeing-fungi-the-wall-makes-it-possible'],
];
pages.push(...histologyMycologyArticles.map(([path]) => path));
pages.push(...digestiveRespiratoryArticles.map(([path]) => path));
pages.push(...epitheliumGlandArticles.map(([path]) => path));
pages.push(...smoothBloodArticles.map(([path]) => path));
pages.push(...boneFatArticles.map(([path]) => path));
pages.push(...matrixArticles.map(([path]) => path));
pages.push(...muscleArticles.map(([path]) => path));
pages.push(...neuroArticles.map(([path]) => path));
pages.push(...gramArticles.map(([path]) => path));
pages.push(...membraneArticles.map(([path]) => path));
const errors = [], findings = [];
mkdirSync('browser-audit', { recursive: true });
let browser;
try {
  browser = await chromium.launch({ headless: true, channel: process.env.PLAYWRIGHT_BROWSER_CHANNEL || undefined });
  for (const width of [390, 1440]) {
    const context = await browser.newContext({ viewport: { width, height: 900 } });
    // External ads/fonts are not part of the local site audit.
    await context.route('**/*', route => route.request().url().startsWith(base) ? route.continue() : route.abort());
    for (const path of pages) {
      const page = await context.newPage();
      const pageErrors = [];
      page.on('pageerror', error => pageErrors.push(error.message));
      page.on('response', response => {
        if (response.url().startsWith(base) && response.status() >= 400) pageErrors.push(`${response.status()} ${new URL(response.url()).pathname}`);
      });
      const response = await page.goto(base + path, { waitUntil: 'load' });
      await page.evaluate(async () => {
        const images = [...document.images];
        for (const img of images) img.loading = 'eager';
        await Promise.race([Promise.all(images.map(img => img.decode().catch(() => {}))),
                            new Promise(resolve => setTimeout(resolve, 10000))]);
      });
      const info = await page.evaluate(() => ({
        title: document.title, h1: document.querySelectorAll('h1').length,
        scrollWidth: document.documentElement.scrollWidth, width: document.documentElement.clientWidth,
        missingAlt: [...document.images].filter(img => !img.hasAttribute('alt')).length,
        brokenImages: [...document.images].filter(img => img.complete && !img.naturalWidth).map(img => img.getAttribute('src')),
        main: document.querySelectorAll('main').length,
      }));
      if (!response || response.status() !== 200) pageErrors.push(`page HTTP ${response?.status()}`);
      if (!info.title || info.h1 !== 1) pageErrors.push(`title/h1 invalid (${info.h1} h1)`);
      if (info.scrollWidth > info.width + 1) pageErrors.push(`horizontal overflow ${info.scrollWidth} > ${info.width}`);
      if (info.missingAlt) pageErrors.push(`${info.missingAlt} images missing alt`);
      if (info.brokenImages.length) pageErrors.push(`broken images: ${info.brokenImages.join(', ')}`);
      findings.push({ path, width, ...info, errors: pageErrors });
      errors.push(...pageErrors.map(error => `${path} @${width}: ${error}`));
      if (['/', '/histology/introduction-to-microanatomy/', '/histology/nervous-tissue-and-neurons/', '/mycology/yeasts/', '/virology/viral-envelope/', '/mycology/nucleus-and-organelles/', '/histology/bone-tissue/', '/bacteriology/bacterial-cell-overview/', '/mycology/hyphae/', '/virology/bacteriophages/', '/virology/bacteriophages/anatomy-of-a-tailed-phage/', '/virology/viral-envelope/how-virions-acquire-an-envelope/', '/virology/viral-envelope/lipids-of-the-viral-envelope/', '/bacteriology/bacterial-cell-wall/peptidoglycan-building-blocks/', '/bacteriology/gram-positive-cell-envelope/anatomy-of-the-gram-positive-envelope/', '/bacteriology/gram-negative-cell-envelope/compartments-of-the-gram-negative-envelope/', '/bacteriology/bacterial-plasma-membrane/structure-of-the-bacterial-membrane/', '/bacteriology/transport-and-energy-generation/the-proton-motive-force/'].includes(path)) {
        const filename = (path === '/' ? 'home' : path.replace(/^\/+|\/+$/g, '').replaceAll('/', '-'));
        if (path !== '/') await page.locator('.render-plate').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `browser-audit/${filename}-${width}.png` });
      }
      await page.close();
    }
    // Curated labels must lead to real headings even with scripts disabled.
    const noJs = await browser.newContext({ viewport: { width, height: 900 }, javaScriptEnabled: false });
    await noJs.route('**/*', route => route.request().url().startsWith(base) ? route.continue() : route.abort());
    const probe = await noJs.newPage();
    const guides = [
      ['/histology/introduction-to-microanatomy/', 5], ['/histology/adipose-tissue/', 4],
      ['/histology/smooth-muscle-tissue/', 3], ['/histology/nervous-tissue-and-neurons/', 4],
      ['/histology/glands-and-glandular-epithelium/', 3], ['/mycology/yeasts/', 5],
      ['/histology/cardiac-muscle-tissue/', 3], ['/mycology/molds/', 3], ['/mycology/mycelium/', 3],
      ['/mycology/dimorphic-fungi/', 3], ['/mycology/fungal-membrane-and-ergosterol/', 4], ['/virology/viral-envelope/', 4],
      ['/histology/respiratory-tract-histology/', 3], ['/histology/neuroglia/', 3], ['/histology/skin-histology/', 4],
      ['/mycology/nucleus-and-organelles/', 4], ['/mycology/reproductive-structures/', 5],
      ['/virology/helical-symmetry/', 5], ['/virology/spikes-and-glycoproteins/', 4], ['/virology/bacteriophages/', 5],
    ];
    for (const [path, count] of guides) {
      await probe.goto(base + path, { waitUntil: 'load' });
      const labels = probe.locator('.visual-label');
      if (await labels.count() !== count || await probe.locator('.diagram-plate').count() !== 0) errors.push(`visual guide structure ${path} @${width}`);
      const first = labels.first();
      const href = await first.getAttribute('href');
      const destination = new URL(href, probe.url());
      await first.focus();
      if (!(await first.evaluate(el => el === document.activeElement))) errors.push(`visual label not keyboard focusable ${path} @${width}`);
      await first.press('Enter');
      if (probe.url() !== destination.href || !(await probe.locator(destination.hash).count())) errors.push(`visual label destination ${path} @${width}`);
    }
    for (const path of ['/histology/introduction-to-microanatomy/the-four-basic-tissues/', '/bacteriology/bacterial-cell-overview/layers-of-the-bacterial-cell/', '/virology/spikes-and-glycoproteins/anatomy-of-a-viral-spike/', '/virology/helical-symmetry/geometry-of-a-helical-capsid/', '/virology/bacteriophages/anatomy-of-a-tailed-phage/', '/virology/viral-envelope/envelope-fragility-and-disinfection/']) {
      await probe.goto(base + path, { waitUntil: 'load' });
      if (await probe.locator('.article-faq dt').count() !== 5 || await probe.locator('.article-faq dd').count() !== 5)
        errors.push(`FAQ count ${path} @${width}`);
      if (!(await probe.locator('.article-faq dd').first().isVisible())) errors.push(`FAQ answer not visible ${path} @${width}`);
    }
    // Detailed article diagrams must remain usable on desktop, mobile and without JS.
    for (const [path, count, keyboardHash] of [
      ...gramArticles,
      ...membraneArticles,
      ...neuroArticles,
      ...muscleArticles,
      ...matrixArticles,
      ...boneFatArticles,
      ...smoothBloodArticles,
      ...epitheliumGlandArticles,
      ...digestiveRespiratoryArticles,
      ...histologyMycologyArticles,
      ['/virology/bacteriophages/anatomy-of-a-tailed-phage/', 8, '#the-portal-vertex'],
      ['/virology/viral-envelope/how-virions-acquire-an-envelope/', 7, '#step-three-the-nucleocapsid-is-recruited'],
      ['/virology/viral-envelope/lipids-of-the-viral-envelope/', 7, '#amphipathic-molecules-and-spontaneous-assembly'],
      ['/bacteriology/bacterial-cell-wall/peptidoglycan-sacculus-architecture/', 6, '#the-basic-mesh'],
      ['/bacteriology/bacterial-cell-wall/peptidoglycan-building-blocks/', 6, '#the-peptide-stem'],
    ]) {
      await probe.goto(base + path, { waitUntil: 'load' });
      if ([...gramArticles, ...membraneArticles, ...neuroArticles, ...muscleArticles, ...matrixArticles, ...boneFatArticles, ...smoothBloodArticles, ...epitheliumGlandArticles, ...digestiveRespiratoryArticles, ...histologyMycologyArticles].some(([articlePath]) => articlePath === path) &&
          (await probe.locator('.article-faq dt').count() !== 5 || await probe.locator('.article-faq dd').count() !== 5))
        errors.push(`Article FAQ count ${path} @${width}`);
      const plate = probe.locator('.visual-plate').first();
      const labels = plate.locator('.visual-label');
      if (await labels.count() !== count || await plate.locator('.visual-leaders line').count() !== count)
        errors.push(`article annotation count ${path} @${width}`);
      const rects = await labels.evaluateAll(els => els.map(el => {
        const r = el.getBoundingClientRect(); return { left: r.left, right: r.right, top: r.top, bottom: r.bottom };
      }));
      for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
        const a = rects[i], b = rects[j];
        if (a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top)
          errors.push(`article labels overlap ${path} @${width}: ${i + 1} and ${j + 1}`);
      }
      for (let i = 0; i < await labels.count(); i++) {
        const label = labels.nth(i), destination = new URL(await label.getAttribute('href'), probe.url());
        if (!(await probe.locator(destination.hash).count())) errors.push(`article destination missing ${path} @${width}: ${destination.hash}`);
      }
      const keyboardLabel = plate.locator(`.visual-label[href$="${keyboardHash}"]`).first();
      await keyboardLabel.focus();
      await keyboardLabel.press('Enter');
      if (!probe.url().endsWith(keyboardHash)) errors.push(`article keyboard navigation ${path} @${width}`);
    }
    await noJs.close();
    await context.close();
  }
} finally {
  if (browser) await browser.close();
  server.close();
  writeFileSync('browser-audit/report.json', JSON.stringify({ findings, errors }, null, 2) + '\n');
}
if (errors.length) { console.error(errors.join('\n')); process.exitCode = 1; }
else console.log(`Browser audit PASS: ${pages.length} pages at mobile and desktop widths, screenshots and report saved.`);
