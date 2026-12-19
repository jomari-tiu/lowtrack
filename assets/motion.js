/**
 * motion.js: the theme's small, dependency-free motion engine.
 *
 * Sections opt in with data attributes. No section has its own scroll listener;
 * everything runs in ONE requestAnimationFrame loop that only runs while the
 * page is actually moving.
 *
 *   data-reveal            fade + rise when scrolled into view (style="--i: 2" staggers)
 *   data-reveal="lines"    headline lines slide up one by one
 *   data-parallax="0.2"    moves at a different speed than the page (negative = opposite)
 *   data-hscroll           pinned section: vertical scroll drives a horizontal track
 *   data-hover-reveal      list whose image preview follows the cursor
 *   data-scramble          text decodes like a split-flap board (on a [data-scramble-trigger] parent)
 *   data-header            hide on scroll down / show on scroll up / solid after scrolling
 *
 * Also exposes --scroll-velocity on <html> for scroll-speed-based effects.
 */
(() => {
  const root = document.documentElement;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const enabled = root.dataset.motion !== 'off' && !reducedMotion;
  const strength = parseFloat(root.dataset.parallaxStrength || '1');
  const desktop = window.matchMedia('(min-width: 990px)');

  if (enabled) root.classList.add('motion-ok');

  /* ------------------------------------------------------------------ */
  /* Reveal on scroll                                                    */
  /* ------------------------------------------------------------------ */
  const revealObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        revealObserver.unobserve(entry.target);
      });
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }
  );

  /* ------------------------------------------------------------------ */
  /* Parallax: only elements near the viewport are updated               */
  /* ------------------------------------------------------------------ */
  const parallaxVisible = new Set();
  const parallaxObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) parallaxVisible.add(entry.target);
        else parallaxVisible.delete(entry.target);
      });
      requestTick();
    },
    { rootMargin: '25% 0px' }
  );

  function updateParallax(viewportHeight) {
    parallaxVisible.forEach((el) => {
      // Measure the PARENT, not the element: the element itself is being moved,
      // so measuring it would feed our own transform back into the maths (jitter).
      const rect = el.parentElement.getBoundingClientRect();
      const distanceFromCenter = rect.top + rect.height / 2 - viewportHeight / 2;
      const speed = parseFloat(el.dataset.parallax) * strength;
      el.style.setProperty('--parallax-y', `${(-distanceFromCenter * speed).toFixed(1)}px`);
    });
  }

  /* ------------------------------------------------------------------ */
  /* Pinned horizontal scroll                                            */
  /* ------------------------------------------------------------------ */
  const rails = new Set();

  function setupRail(rail) {
    const sticky = rail.querySelector('[data-hscroll-sticky]');
    const track = rail.querySelector('[data-hscroll-track]');
    if (!sticky || !track) return;

    const state = { rail, sticky, track, distance: 0 };

    state.measure = () => {
      if (!desktop.matches) {
        rail.style.height = '';
        track.style.transform = '';
        state.distance = 0;
        return;
      }
      state.distance = Math.max(0, track.scrollWidth - sticky.clientWidth);
      // The section becomes as tall as the horizontal distance, so scrolling
      // down by N pixels moves the track sideways by N pixels.
      rail.style.height = `${state.distance + window.innerHeight}px`;
    };

    state.update = () => {
      if (!state.distance) return;
      const top = rail.getBoundingClientRect().top;
      const progress = Math.min(1, Math.max(0, -top / state.distance));
      track.style.transform = `translate3d(${(-progress * state.distance).toFixed(1)}px, 0, 0)`;
      rail.style.setProperty('--progress', progress.toFixed(4));
    };

    state.measure();
    rails.add(state);
  }

  /* ------------------------------------------------------------------ */
  /* Cursor-follow image preview                                         */
  /* ------------------------------------------------------------------ */
  function setupHoverReveal(list) {
    const preview = list.querySelector('[data-hover-preview]');
    if (!preview) return;
    const images = preview.querySelectorAll('[data-hover-image]');
    const pos = { x: 0, y: 0, tx: 0, ty: 0, raf: null };

    const follow = () => {
      pos.x += (pos.tx - pos.x) * 0.14;
      pos.y += (pos.ty - pos.y) * 0.14;
      const tilt = Math.max(-8, Math.min(8, (pos.tx - pos.x) * 0.08));
      preview.style.transform = `translate3d(${pos.x}px, ${pos.y}px, 0) translate(-50%, -50%) rotate(${tilt}deg)`;
      pos.raf = Math.abs(pos.tx - pos.x) + Math.abs(pos.ty - pos.y) > 0.3 ? requestAnimationFrame(follow) : null;
    };

    list.addEventListener('pointermove', (event) => {
      if (event.pointerType !== 'mouse') return;
      pos.tx = event.clientX;
      pos.ty = event.clientY;
      if (!preview.classList.contains('is-active')) {
        pos.x = pos.tx;
        pos.y = pos.ty;
      }
      const item = event.target.closest('[data-hover-index]');
      if (item) {
        images.forEach((img, i) => img.classList.toggle('is-active', i === Number(item.dataset.hoverIndex)));
        preview.classList.add('is-active');
      }
      if (!pos.raf) pos.raf = requestAnimationFrame(follow);
    });

    list.addEventListener('pointerleave', () => preview.classList.remove('is-active'));
  }

  /* ------------------------------------------------------------------ */
  /* Split-flap text: characters cycle through random glyphs, then lock   */
  /* in left to right, like an airport / stadium results board.              */
  /* ------------------------------------------------------------------ */
  const GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';

  function scramble(el) {
    const final = el.dataset.final ?? (el.dataset.final = el.textContent.trim());
    cancelAnimationFrame(el._scrambleFrame);
    let frame = 0;

    const tick = () => {
      const locked = Math.floor(frame / 3); // one more character settles every 3 frames
      el.textContent = [...final]
        .map((char, i) => (i < locked || char === ' ' ? char : GLYPHS[Math.floor(Math.random() * GLYPHS.length)]))
        .join('');
      frame += 1;
      if (locked < final.length) el._scrambleFrame = requestAnimationFrame(tick);
    };
    tick();
  }

  const scrambleObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.querySelectorAll('[data-scramble]').forEach((el, i) => {
          setTimeout(() => scramble(el), i * 120); // stagger across the cells
        });
        scrambleObserver.unobserve(entry.target);
      });
    },
    { threshold: 0.4 }
  );

  function setupScramble(trigger) {
    scrambleObserver.observe(trigger);
    trigger.addEventListener('pointerenter', () => {
      trigger.querySelectorAll('[data-scramble]').forEach(scramble);
    });
  }

  /* ------------------------------------------------------------------ */
  /* Header: solid after scrolling, hide on scroll down, show on scroll up */
  /* ------------------------------------------------------------------ */
  const header = document.querySelector('[data-header]');
  const headerSection = header?.closest('.shopify-section');
  let lastHeaderY = window.scrollY;

  function updateHeader(y) {
    if (!header) return;
    header.classList.toggle('is-scrolled', y > 40);
    const menuOpen = header.querySelector('details[open]');
    if (headerSection && enabled && !menuOpen) {
      const goingDown = y > lastHeaderY + 4;
      const goingUp = y < lastHeaderY - 4;
      if (goingDown && y > 400) headerSection.classList.add('is-hidden');
      if (goingUp || y < 400) headerSection.classList.remove('is-hidden');
    }
    if (Math.abs(y - lastHeaderY) > 4) lastHeaderY = y;
  }

  /* ------------------------------------------------------------------ */
  /* The single animation loop                                           */
  /* ------------------------------------------------------------------ */
  let running = false;
  let lastY = window.scrollY;
  let velocity = 0;

  function frame() {
    const y = window.scrollY;
    const viewportHeight = window.innerHeight;

    // Smoothed scroll speed in px/frame
    velocity += (y - lastY - velocity) * 0.12;
    lastY = y;
    root.style.setProperty('--scroll-velocity', velocity.toFixed(2));

    updateHeader(y);
    if (enabled) {
      updateParallax(viewportHeight);
      rails.forEach((state) => (state.rail.isConnected ? state.update() : rails.delete(state)));
    }

    // Keep looping only while things are still moving
    if (Math.abs(velocity) > 0.05) {
      requestAnimationFrame(frame);
    } else {
      root.style.setProperty('--scroll-velocity', '0');
      running = false;
    }
  }

  function requestTick() {
    if (running) return;
    running = true;
    requestAnimationFrame(frame);
  }

  window.addEventListener('scroll', requestTick, { passive: true });
  window.addEventListener('resize', () => {
    rails.forEach((state) => state.measure());
    requestTick();
  });

  /* ------------------------------------------------------------------ */
  /* Init (also re-run when the theme editor re-renders a section)       */
  /* ------------------------------------------------------------------ */
  function init(scope) {
    scope.querySelectorAll('[data-reveal]').forEach((el) => {
      if (!enabled) {
        el.classList.add('is-visible');
        return;
      }
      // Already on screen at load (e.g. the bottom row of the hero): play the reveal now.
      // The observer's -8% margin is for content you scroll to, not content you land on.
      const top = el.getBoundingClientRect().top;
      if (top < window.innerHeight && top > -el.offsetHeight) {
        requestAnimationFrame(() => el.classList.add('is-visible'));
      } else {
        revealObserver.observe(el);
      }
    });

    if (!enabled) return;

    scope.querySelectorAll('[data-parallax]').forEach((el) => parallaxObserver.observe(el));
    scope.querySelectorAll('[data-hscroll]').forEach(setupRail);
    scope.querySelectorAll('[data-hover-reveal]').forEach(setupHoverReveal);
    scope.querySelectorAll('[data-scramble-trigger]').forEach(setupScramble);
    requestTick();
  }

  init(document);
  desktop.addEventListener('change', () => rails.forEach((state) => state.measure()));
  window.addEventListener('load', () => rails.forEach((state) => state.measure()));

  // Theme editor: a section was added/changed and its HTML replaced
  document.addEventListener('shopify:section:load', (event) => init(event.target));
})();
