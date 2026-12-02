/* ==========================================================================
     CSITM site behaviour (shared by every public page)
     Events are rendered on the server from the CMS, so this file only adds
     interaction and motion.
     2. Header: hide on scroll down, show on scroll up; mobile menu;
        scroll progress; back to top
     3. Scroll reveals
     4. Hero: headline word reveal, video pause/play, gentle parallax
     5. Pointer effects: card spotlight + tilt, button ripple
     ========================================================================== */
  (function () {
    'use strict';

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    function el(tag, className, text) {
      const node = document.createElement(tag);
      if (className) node.className = className;
      if (text !== undefined) node.textContent = text;   // never parsed as HTML
      return node;
    }

    /* ------------------------------------------------------------------------
       2. Header, scroll progress, back to top, mobile menu
       ------------------------------------------------------------------------ */
    function initScrollUI() {
      const header = document.querySelector('[data-header]');
      const nav = document.querySelector('[data-nav]');
      const toTop = document.querySelector('[data-to-top]');
      const root = document.documentElement;
      let lastY = window.scrollY;
      let ticking = false;

      function update() {
        const y = window.scrollY;
        const max = root.scrollHeight - window.innerHeight;
        root.style.setProperty('--progress', max > 0 ? (y / max).toFixed(4) : 0);

        if (header) {
          const delta = y - lastY;
          const menuOpen = nav && nav.classList.contains('is-open');
          header.classList.toggle('is-scrolled', y > 10);
          // Hide when scrolling down past the header, show again on any scroll up.
          // A small threshold ignores jitter from trackpads.
          if (y < 120 || menuOpen) header.classList.remove('is-hidden');
          else if (delta > 6) header.classList.add('is-hidden');
          else if (delta < -6) header.classList.remove('is-hidden');
        }
        if (toTop) toTop.classList.toggle('is-shown', y > 700);

        lastY = y;
        ticking = false;
      }

      window.addEventListener('scroll', () => {
        if (!ticking) { window.requestAnimationFrame(update); ticking = true; }
      }, { passive: true });
      update();

      // Show the header again when keyboard focus moves into it
      if (header) header.addEventListener('focusin', () => header.classList.remove('is-hidden'));

      if (toTop) {
        toTop.addEventListener('click', () => {
          window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
        });
      }
    }

    function initMobileMenu() {
      const toggle = document.querySelector('[data-menu-toggle]');
      const nav = document.querySelector('[data-nav]');
      if (!toggle || !nav) return;

      function setOpen(open) {
        nav.classList.toggle('is-open', open);
        toggle.setAttribute('aria-expanded', String(open));
        toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      }

      toggle.addEventListener('click', () => setOpen(!nav.classList.contains('is-open')));
      nav.addEventListener('click', (e) => { if (e.target.closest('a')) setOpen(false); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
      const wide = window.matchMedia('(min-width: 1101px)');
      (wide.addEventListener ? wide.addEventListener.bind(wide) : (t, f) => wide.addListener(f))('change', (e) => { if (e.matches) setOpen(false); });
    }

    /* ------------------------------------------------------------------------
       3. Scroll reveals
       ------------------------------------------------------------------------ */
    function prepareStagger() {
      document.querySelectorAll('[data-stagger]').forEach((group) => {
        Array.from(group.children).forEach((child, i) => {
          if (!child.hasAttribute('data-reveal')) child.setAttribute('data-reveal', '');
          child.style.setProperty('--d', `${Math.min(i * 0.07, 0.7)}s`);
        });
      });
    }

    function initReveal() {
      const targets = document.querySelectorAll('[data-reveal], .section__head');
      if (!('IntersectionObserver' in window)) {
        targets.forEach((t) => t.classList.add('is-visible'));
        return;
      }
      const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        });
      }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
      targets.forEach((t) => observer.observe(t));
    }

    /* ------------------------------------------------------------------------
       4. Hero
       ------------------------------------------------------------------------ */
    function splitHeadline() {
      const title = document.querySelector('[data-split-words]');
      if (!title) return;
      const text = title.textContent.trim();
      title.setAttribute('aria-label', text);
      title.textContent = '';
      text.split(/\s+/).forEach((word, i) => {
        const outer = el('span', 'word');
        outer.setAttribute('aria-hidden', 'true');
        const inner = el('span', '', word);
        inner.style.setProperty('--d', `${0.2 + i * 0.07}s`);
        outer.append(inner);
        title.append(outer, document.createTextNode(' '));
      });
      title.classList.add('is-split');
    }

    function initVideo() {
      const video = document.querySelector('[data-hero-video]');
      const toggle = document.querySelector('[data-video-toggle]');
      const label = document.querySelector('[data-video-label]');
      if (!video || !toggle) return;

      let userPaused = reduceMotion;
      video.muted = true;               // browsers only autoplay muted video
      if (reduceMotion) video.pause();

      const play = () => { const p = video.play(); if (p && p.catch) p.catch(() => {}); };
      function sync() {
        toggle.setAttribute('aria-pressed', String(video.paused));
        if (label) label.textContent = video.paused ? 'Play video' : 'Pause video';
      }

      toggle.addEventListener('click', () => {
        if (video.paused) { userPaused = false; play(); }
        else { userPaused = true; video.pause(); }
      });
      video.addEventListener('play', sync);
      video.addEventListener('pause', sync);
      sync();

      // Save battery: pause while the hero is off screen
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(([entry]) => {
          if (!entry.isIntersecting) video.pause();
          else if (!userPaused) play();
        }, { threshold: 0.05 }).observe(video);
      }
    }

    function initParallax() {
      const inner = document.querySelector('[data-hero-inner]');
      if (!inner || reduceMotion) return;
      let ticking = false;
      function update() {
        const y = Math.min(window.scrollY, 700);
        inner.style.transform = `translateY(${y * 0.25}px)`;
        inner.style.opacity = String(Math.max(1 - y / 650, 0));
        ticking = false;
      }
      window.addEventListener('scroll', () => {
        if (!ticking) { requestAnimationFrame(update); ticking = true; }
      }, { passive: true });
    }

    /* ------------------------------------------------------------------------
       5. Pointer effects (devices with a real pointer only)
       ------------------------------------------------------------------------ */
    function initPointerEffects() {
      if (reduceMotion || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;

      document.addEventListener('pointermove', (e) => {
        const card = e.target.closest('.card');
        if (!card) return;
        const r = card.getBoundingClientRect();
        const x = e.clientX - r.left;
        const y = e.clientY - r.top;
        card.style.setProperty('--mx', `${x}px`);
        card.style.setProperty('--my', `${y}px`);
        const rx = ((y / r.height) - 0.5) * -4;    // at most 2° each way
        const ry = ((x / r.width) - 0.5) * 4;
        card.classList.add('is-tilting');
        card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-4px)`;
      });
      document.addEventListener('pointerout', (e) => {
        const card = e.target.closest('.card');
        if (card && !card.contains(e.relatedTarget)) {
          card.classList.remove('is-tilting');
          card.style.transform = '';
        }
      });

      document.addEventListener('pointerdown', (e) => {
        const btn = e.target.closest('.cta-capsule__main, .cta-capsule__alt');
        if (!btn) return;
        const r = btn.getBoundingClientRect();
        const dot = el('span', 'ripple');
        dot.style.left = `${e.clientX - r.left}px`;
        dot.style.top = `${e.clientY - r.top}px`;
        btn.append(dot);
        dot.addEventListener('animationend', () => dot.remove());
      });
    }

    /* ------------------------------------------------------------------------
       6. Photo galleries: open in a lightbox with previous / next and Esc
       ------------------------------------------------------------------------ */
    function initGalleries() {
      document.querySelectorAll('[data-gallery]').forEach((gallery) => {
        const links = Array.from(gallery.querySelectorAll('a'));
        let box = null, img = null, count = null, index = 0, opener = null;

        function show(i) {
          index = (i + links.length) % links.length;
          img.src = links[index].href;
          count.textContent = `${index + 1} / ${links.length}`;
        }
        function close() {
          if (!box) return;
          box.remove(); box = null;
          document.removeEventListener('keydown', onKey);
          document.documentElement.style.overflow = '';
          if (opener) opener.focus();
        }
        function onKey(e) {
          if (e.key === 'Escape') close();
          else if (e.key === 'ArrowRight') show(index + 1);
          else if (e.key === 'ArrowLeft') show(index - 1);
        }
        function open(i, from) {
          opener = from;
          box = el('div', 'lightbox');
          box.setAttribute('role', 'dialog');
          box.setAttribute('aria-modal', 'true');
          box.setAttribute('aria-label', 'Photo viewer');
          img = el('img');
          img.alt = '';
          count = el('span', 'lightbox__count');
          const closeBtn = el('button', 'lightbox__close', '×');
          closeBtn.type = 'button'; closeBtn.setAttribute('aria-label', 'Close');
          closeBtn.addEventListener('click', close);
          box.append(img, count, closeBtn);
          if (links.length > 1) {
            const prev = el('button', 'lightbox__prev', '‹'), next = el('button', 'lightbox__next', '›');
            prev.type = next.type = 'button';
            prev.setAttribute('aria-label', 'Previous photo'); next.setAttribute('aria-label', 'Next photo');
            prev.addEventListener('click', () => show(index - 1));
            next.addEventListener('click', () => show(index + 1));
            box.append(prev, next);
          }
          box.addEventListener('click', (e) => { if (e.target === box) close(); });
          document.body.append(box);
          document.documentElement.style.overflow = 'hidden';
          document.addEventListener('keydown', onKey);
          show(i);
          requestAnimationFrame(() => box && box.classList.add('is-open'));
          closeBtn.focus();
        }
        links.forEach((a, i) => a.addEventListener('click', (e) => { e.preventDefault(); open(i, a); }));
      });
    }

    document.addEventListener('DOMContentLoaded', () => {
      initGalleries();
      splitHeadline();
      initVideo();
      initParallax();
      initPointerEffects();
      prepareStagger();
      initReveal();
      initScrollUI();
      initMobileMenu();
    });
  })();
