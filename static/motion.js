'use strict';
// Scroll effects for the page: blocks are revealed as they enter the viewport, the navigation marks the current section,
// a thin bar shows reading progress, and a button returns to the top. The page is complete without this script: nothing is
// hidden unless this file runs, and with "reduce motion" set nothing is animated.
(function () {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- reveal on scroll
  const SEL = ['.section-head', '.results-intro', '.lead-text', '.pair-notes > article', '.explain > .paper-figure', '.explain-copy > :not(.steps)', '.steps > li',
               '.method-cards > article', '.paradigm-grid > article', '.evidence-grid > article', '.resource-grid > article', '.section > .paper-figure', 'h3.sub'].join(',');
  if (!reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => entries.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target, delay = parseInt(el.dataset.revealDelay || '0', 10);
      el.classList.add('in'); io.unobserve(el);
      // once shown, drop the helper classes so the element's own hover transitions are not delayed
      setTimeout(() => { el.classList.remove('reveal', 'in'); el.style.removeProperty('--d'); }, 800 + delay);
    }), { threshold: 0.08, rootMargin: '0px 0px -6% 0px' });
    document.querySelectorAll(SEL).forEach(el => {
      const siblings = [...el.parentElement.children].filter(x => x.matches(SEL));
      const delay = Math.min(siblings.indexOf(el), 5) * 60;
      el.dataset.revealDelay = delay; el.style.setProperty('--d', delay + 'ms'); el.classList.add('reveal'); io.observe(el);
    });
  }

  // ---- current section in the navigation, reading progress, back to top
  const nav = document.querySelector('.nav'), bar = document.querySelector('.scroll-progress span'), top = document.querySelector('.to-top');
  const links = [...document.querySelectorAll('.nav nav a[href^="#"]')];
  const sections = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  let ticking = false;
  function update() {
    ticking = false;
    const y = window.scrollY, max = document.documentElement.scrollHeight - window.innerHeight;
    if (bar) bar.style.transform = `scaleX(${max > 0 ? Math.min(1, y / max) : 0})`;
    if (nav) nav.classList.toggle('scrolled', y > 8);
    if (top) top.classList.toggle('show', y > window.innerHeight * 0.9);
    const line = window.innerHeight * 0.4;
    let current = null;
    sections.forEach(s => { if (s.getBoundingClientRect().top <= line) current = s; });
    links.forEach(a => { if (current && a.getAttribute('href') === '#' + current.id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  window.addEventListener('resize', update);
  if (top) top.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }));
  update();
})();
