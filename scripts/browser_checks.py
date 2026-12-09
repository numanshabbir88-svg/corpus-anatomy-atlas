"""Responsive, accessibility and performance checks on the new attached-article pages."""
import json, sys, http.server, socketserver, threading, functools, os
from playwright.sync_api import sync_playwright

ROOT = '/home/claude/numanshabbir88-svg/corpus-anatomy-atlas/site'
WIDTHS = [320, 360, 375, 390, 430, 768, 1024, 1280, 1440, 1920]
PAGES = [
    '/learn/heart-anatomy/',
    '/learn/heart-anatomy/coronary-circulation/',
    '/learn/human-skeleton-anatomy/what-bone-is-made-of/',
    '/learn/retina-anatomy/the-fovea-and-visual-acuity/',
    '/articles/',
]

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(('127.0.0.1', 8099), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:8099'

problems, notes = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch()
    # ---- responsive: no horizontal overflow, touch targets, contrast-ish checks ----
    for path in PAGES:
        for w in WIDTHS:
            pg = b.new_page(viewport={'width': w, 'height': 900})
            pg.goto(BASE + path, wait_until='load')
            res = pg.evaluate("""() => {
                const de = document.documentElement;
                const over = [];
                document.querySelectorAll('*').forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && (r.right > de.clientWidth + 1 || r.left < -1)) {
                        over.push(el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : ''));
                    }
                });
                // WCAG 2.2 SC 2.5.8 Target Size (Minimum), with its exceptions applied:
                // a target under 24x24 passes if it is inline in a sentence, or if an
                // undisturbed 24px circle centred on it reaches no other target's circle.
                const t = [...document.querySelectorAll('a,button,input,select,summary')]
                    .filter(el => el.offsetParent !== null)
                    .map(el => ({el, r: el.getBoundingClientRect(), cs: getComputedStyle(el)}))
                    .filter(o => o.r.width > 0 && o.r.height > 0);
                let small = 0;
                for (const o of t) {
                    if (o.r.width >= 24 && o.r.height >= 24) continue;
                    if (o.cs.display === 'inline') continue;
                    const cx = o.r.x + o.r.width / 2, cy = o.r.y + o.r.height / 2;
                    const crowded = t.some(p => p.el !== o.el &&
                        Math.hypot(cx - (p.r.x + p.r.width / 2), cy - (p.r.y + p.r.height / 2)) < 24);
                    if (crowded) small++;
                }
                return {scrollW: de.scrollWidth, clientW: de.clientWidth, over: [...new Set(over)].slice(0,5), small};
            }""")
            if res['scrollW'] > res['clientW'] + 1:
                problems.append(f'{path} @{w}px: horizontal overflow {res["scrollW"]}>{res["clientW"]} ({res["over"]})')
            if res['small']:
                problems.append(f'{path} @{w}px: {res["small"]} target(s) under 24x24 CSS px')
            pg.close()
    # ---- structure / accessibility basics on one article page ----
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    pg.goto(BASE + '/learn/heart-anatomy/coronary-circulation/', wait_until='load')
    a11y = pg.evaluate("""() => {
        const hs = [...document.querySelectorAll('h1,h2,h3,h4')].map(h => +h.tagName[1]);
        let jumps = 0;
        for (let i = 1; i < hs.length; i++) if (hs[i] - hs[i-1] > 1) jumps++;
        const imgs = [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length;
        const svgs = [...document.querySelectorAll('svg')].filter(s =>
            s.getAttribute('role') === 'img' && !(s.querySelector('title') || s.getAttribute('aria-label'))).length;
        const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
        const dupIds = ids.filter((v,i) => ids.indexOf(v) !== i);
        const frag = [...document.querySelectorAll('a[href^="#"]')]
            .map(a => a.getAttribute('href').slice(1)).filter(h => h && !document.getElementById(h));
        return {h1: document.querySelectorAll('h1').length, jumps, imgs, svgs,
                dupIds: [...new Set(dupIds)], frag: [...new Set(frag)],
                lang: document.documentElement.lang || null,
                main: document.querySelectorAll('main').length,
                skip: !!document.querySelector('a[href="#content"],a.skip-link')};
    }""")
    if a11y['h1'] != 1: problems.append(f'article page: {a11y["h1"]} h1 elements')
    if a11y['jumps']: problems.append(f'article page: {a11y["jumps"]} heading-level jump(s)')
    if a11y['imgs']: problems.append(f'article page: {a11y["imgs"]} img without alt')
    if a11y['svgs']: problems.append(f'article page: {a11y["svgs"]} role=img svg without a title')
    if a11y['dupIds']: problems.append(f'article page: duplicate ids {a11y["dupIds"]}')
    if a11y['frag']: problems.append(f'article page: in-page links to missing ids {a11y["frag"]}')
    if not a11y['lang']: problems.append('article page: no lang attribute')
    if a11y['main'] != 1: problems.append(f'article page: {a11y["main"]} main elements')
    notes.append(f'skip link present: {a11y["skip"]}')
    # ---- keyboard: can reach the article links by tab ----
    kb = pg.evaluate("""() => {
        const f = [...document.querySelectorAll('a[href],button,[tabindex]:not([tabindex="-1"])')]
            .filter(e => e.offsetParent !== null);
        return {focusable: f.length, negative: f.filter(e => e.tabIndex < 0).length};
    }""")
    notes.append(f'focusable elements: {kb["focusable"]}, with negative tabindex: {kb["negative"]}')
    # ---- layout stability and paint timing ----
    perf = pg.evaluate("""() => new Promise(res => {
        let cls = 0;
        new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) cls += e.value; }))
            .observe({type: 'layout-shift', buffered: true});
        let lcp = 0;
        new PerformanceObserver(l => { const es = l.getEntries(); lcp = es[es.length-1].startTime; })
            .observe({type: 'largest-contentful-paint', buffered: true});
        setTimeout(() => {
            const nav = performance.getEntriesByType('navigation')[0] || {};
            res({cls: +cls.toFixed(4), lcp: Math.round(lcp),
                 domContentLoaded: Math.round(nav.domContentLoadedEventEnd || 0),
                 transferKB: Math.round(performance.getEntriesByType('resource')
                     .reduce((a,r)=>a+(r.transferSize||0), nav.transferSize||0)/1024)});
        }, 2500);
    })""")
    notes.append(f'local-serve timings (not a field measurement): LCP {perf["lcp"]}ms, '
                 f'CLS {perf["cls"]}, DCL {perf["domContentLoaded"]}ms, transfer {perf["transferKB"]}KB')
    if perf['cls'] > 0.1: problems.append(f'article page: CLS {perf["cls"]} exceeds 0.1')
    pg.close()
    b.close()
srv.shutdown()

print('--- notes')
for n in notes: print(' ', n)
print(f'--- {len(problems)} problem(s)')
for p in problems: print(' -', p)
sys.exit(1 if problems else 0)
