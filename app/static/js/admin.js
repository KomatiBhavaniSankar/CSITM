/* ==========================================================================
   CSITM admin widgets
   - [data-image-field]   one image: Upload (or drag & drop), Choose from library, Remove
   - [data-gallery-field] several images: upload many, pick from library, reorder, remove
   - [data-rte]           rich text editor (headings, bold, italic, underline, lists, links, images …)
   - [data-lib]           shared media library dialog (also has its own Upload button)
   - repeatable rows      admAdd(id) clones <template id="id-tpl">; rows can move up/down/remove
   Uploads go to /iimbcsitmpanel/media/upload.json and land in local storage or S3,
   whichever the server is configured for.
   ========================================================================== */
(function () {
  'use strict';

  const UPLOAD_URL = '/iimbcsitmpanel/media/upload.json';
  const LIST_URL = '/iimbcsitmpanel/media.json';
  const ACCEPT = '.png,.jpg,.jpeg,.webp,.gif,.svg';
  let dirty = false;

  /* ---------- helpers ---------- */
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  async function upload(files) {
    const fd = new FormData();
    Array.from(files).forEach((f) => fd.append('files', f));
    let res;
    try {
      res = await fetch(UPLOAD_URL, { method: 'POST', body: fd, credentials: 'same-origin' });
    } catch (e) {
      throw new Error('Could not reach the server. Check your connection and try again.');
    }
    if (res.redirected || res.status === 303 || res.status === 401) throw new Error('Your session has expired. Sign in again in a new tab, then retry.');
    let data = {};
    try { data = await res.json(); } catch (e) { /* not JSON */ }
    if (!res.ok) {
      const err = new Error(data.error || `Upload failed (${res.status}).`);
      err.items = data.items || [];
      throw err;
    }
    return data.items || [];
  }

  function toast(msg, kind) {
    let box = $('.adm-toast');
    if (!box) { box = document.createElement('div'); box.className = 'adm-toast'; box.setAttribute('role', 'status'); document.body.append(box); }
    box.textContent = msg;
    box.dataset.kind = kind || 'ok';
    box.classList.add('is-shown');
    clearTimeout(box._t);
    box._t = setTimeout(() => box.classList.remove('is-shown'), 3200);
  }

  function setBusy(el, busy) { if (el) el.classList.toggle('is-busy', !!busy); }

  function dropZone(zone, onFiles) {
    if (!zone) return;
    ['dragenter', 'dragover'].forEach((t) => zone.addEventListener(t, (e) => {
      if (!e.dataTransfer || !Array.from(e.dataTransfer.types || []).includes('Files')) return;
      e.preventDefault(); zone.classList.add('is-drag');
    }));
    ['dragleave', 'drop'].forEach((t) => zone.addEventListener(t, () => zone.classList.remove('is-drag')));
    zone.addEventListener('drop', (e) => {
      if (!e.dataTransfer || !e.dataTransfer.files.length) return;
      e.preventDefault(); onFiles(e.dataTransfer.files);
    });
  }

  /* ---------- media library dialog ---------- */
  const Library = {
    dlg: null, opts: null, picked: [],
    init() {
      this.dlg = $('[data-lib]');
      if (!this.dlg) return;
      $('[data-lib-close]', this.dlg).addEventListener('click', () => this.close());
      this.dlg.addEventListener('click', (e) => { if (e.target === this.dlg) this.close(); });
      $('[data-lib-filter]', this.dlg).addEventListener('input', (e) => this.filter(e.target.value));
      $('[data-lib-done]', this.dlg).addEventListener('click', () => this.finish());
      const file = $('[data-lib-file]', this.dlg);
      file.addEventListener('change', async () => {
        if (!file.files.length) return;
        await this.uploadInto(file.files);
        file.value = '';
      });
      dropZone($('[data-lib-grid]', this.dlg), (files) => this.uploadInto(files));
    },
    async uploadInto(files) {
      const grid = $('[data-lib-grid]', this.dlg);
      setBusy(this.dlg, true);
      try {
        const items = await upload(files);
        items.forEach((it) => grid.prepend(this.tile(it)));
        $('[data-lib-empty]', this.dlg).hidden = true;
        toast(`${items.length} image${items.length === 1 ? '' : 's'} uploaded`);
        if (!this.opts.multiple && items.length) { this.close(); this.opts.onPick(items.slice(0, 1)); }
        else items.forEach((it) => this.toggle(it, grid.querySelector(`[data-ref="${CSS.escape(it.ref)}"]`)));
      } catch (e) { toast(e.message, 'err'); }
      setBusy(this.dlg, false);
    },
    tile(it) {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'lib__tile'; b.dataset.ref = it.ref; b.dataset.name = it.name.toLowerCase();
      b.title = it.name;
      const img = document.createElement('img'); img.src = it.url; img.alt = ''; img.loading = 'lazy';
      const cap = document.createElement('span'); cap.textContent = it.name.replace(/^[0-9a-f]{6}-/, '');
      b.append(img, cap);
      b.addEventListener('click', () => {
        if (this.opts.multiple) this.toggle(it, b);
        else { this.close(); this.opts.onPick([it]); }
      });
      return b;
    },
    toggle(it, tile) {
      if (!tile) return;
      const i = this.picked.findIndex((p) => p.ref === it.ref);
      if (i >= 0) { this.picked.splice(i, 1); tile.classList.remove('is-picked'); }
      else { this.picked.push(it); tile.classList.add('is-picked'); }
      const done = $('[data-lib-done]', this.dlg);
      done.disabled = !this.picked.length;
      done.textContent = this.picked.length ? `Add ${this.picked.length} selected` : 'Add selected';
    },
    filter(q) {
      q = q.trim().toLowerCase();
      $$('.lib__tile', this.dlg).forEach((t) => { t.hidden = q && !t.dataset.name.includes(q); });
    },
    async open(opts) {
      if (!this.dlg) return;
      this.opts = opts; this.picked = [];
      this.dlg.classList.toggle('is-multi', !!opts.multiple);
      $('[data-lib-title]', this.dlg).textContent = opts.title || 'Media library';
      const done = $('[data-lib-done]', this.dlg); done.disabled = true; done.textContent = 'Add selected';
      $('[data-lib-filter]', this.dlg).value = '';
      const grid = $('[data-lib-grid]', this.dlg);
      grid.replaceChildren();
      $('[data-lib-empty]', this.dlg).hidden = true;
      this.dlg.showModal();
      setBusy(this.dlg, true);
      try {
        const res = await fetch(LIST_URL, { credentials: 'same-origin' });
        const data = await res.json();
        (data.items || []).forEach((it) => grid.append(this.tile(it)));
        $('[data-lib-empty]', this.dlg).hidden = (data.items || []).length > 0;
      } catch (e) { toast('Could not load the media library.', 'err'); }
      setBusy(this.dlg, false);
    },
    finish() { const picked = this.picked.slice(); this.close(); if (picked.length) this.opts.onPick(picked); },   // close first: a modal dialog keeps focus away from the editor
    close() { if (this.dlg && this.dlg.open) this.dlg.close(); },
  };

  /* ---------- single image field ---------- */
  function initImageField(box) {
    const input = $('[data-value]', box), img = $('[data-preview]', box), zone = $('[data-drop]', box);
    const file = $('[data-file]', box), err = $('[data-error]', box), remove = $('[data-remove]', box);
    function set(ref, url) {
      input.value = ref || '';
      img.src = url || ''; img.hidden = !ref;
      zone.classList.toggle('is-empty', !ref);
      remove.hidden = !ref;
      dirty = true;
    }
    async function send(files) {
      err.hidden = true; setBusy(box, true);
      try {
        const items = await upload([files[0]]);
        if (items[0]) { set(items[0].ref, items[0].url); toast('Image uploaded. Save the page to keep it.'); }
      } catch (e) { err.textContent = e.message; err.hidden = false; }
      setBusy(box, false);
    }
    file.addEventListener('change', () => { if (file.files.length) send(file.files); file.value = ''; });
    dropZone(zone, send);
    zone.addEventListener('click', () => { if (!input.value) file.click(); });
    $('[data-library]', box).addEventListener('click', () => Library.open({ title: 'Choose an image', onPick: (items) => set(items[0].ref, items[0].url) }));
    remove.addEventListener('click', () => set('', ''));
    remove.hidden = !input.value;
  }

  /* ---------- gallery ---------- */
  function initGallery(box) {
    const grid = $('[data-items]', box), add = $('[data-add]', box), file = $('[data-file]', box);
    const tpl = $('template', box), err = $('[data-error]', box), counter = $('[data-count]', box);
    function refresh() {
      const n = $$('[data-item]', grid).length;
      if (counter) counter.textContent = n ? `${n} photo${n === 1 ? '' : 's'}` : 'No photos yet';
    }
    function addItem(it) {
      if ($$('[data-item] input', grid).some((i) => i.value === it.ref)) return;
      const node = tpl.content.firstElementChild.cloneNode(true);
      $('img', node).src = it.url; $('input', node).value = it.ref;
      grid.insertBefore(node, add);
      dirty = true; refresh();
    }
    async function send(files) {
      err.hidden = true; setBusy(box, true);
      try {
        const items = await upload(files);
        items.forEach(addItem);
        toast(`${items.length} photo${items.length === 1 ? '' : 's'} added. Save to keep them.`);
      } catch (e) {
        (e.items || []).forEach(addItem);
        err.textContent = e.message; err.hidden = false;
      }
      setBusy(box, false);
    }
    file.addEventListener('change', () => { if (file.files.length) send(file.files); file.value = ''; });
    dropZone(box, send);
    $('[data-library]', box).addEventListener('click', () => Library.open({ title: 'Add photos to the gallery', multiple: true, onPick: (items) => items.forEach(addItem) }));
    grid.addEventListener('click', (e) => {
      const btn = e.target.closest('button'); if (!btn) return;
      const item = btn.closest('[data-item]'); if (!item) return;
      if (btn.hasAttribute('data-del')) item.remove();
      else if (btn.hasAttribute('data-left') && item.previousElementSibling) grid.insertBefore(item, item.previousElementSibling);
      else if (btn.hasAttribute('data-right') && item.nextElementSibling && item.nextElementSibling !== add) grid.insertBefore(item.nextElementSibling, item);
      dirty = true; refresh();
    });
    refresh();
  }

  /* ---------- rich text editor ---------- */
  function cleanPasted(html) {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    doc.querySelectorAll('script,style,meta,link,title,iframe,object,embed,svg,o\\:p').forEach((n) => n.remove());
    doc.body.querySelectorAll('*').forEach((n) => {
      Array.from(n.attributes).forEach((a) => { if (!['href', 'src', 'alt'].includes(a.name)) n.removeAttribute(a.name); });
    });
    doc.body.querySelectorAll('span,font').forEach((n) => n.replaceWith(...n.childNodes));
    return doc.body.innerHTML;
  }

  function initEditor(box) {
    const area = $('[data-area]', box), out = $('[data-out]', box), block = $('[data-block]', box);
    const count = $('[data-count]', box);
    let saved = null;

    const sync = () => {
      out.value = area.innerHTML.replace(/^(<p><br><\/p>|<br>)$/, '');
      if (count) {
        const words = (area.innerText || '').trim().split(/\s+/).filter(Boolean).length;
        count.textContent = `${words} word${words === 1 ? '' : 's'}`;
      }
    };
    const remember = () => {
      const sel = window.getSelection();
      if (sel.rangeCount && area.contains(sel.anchorNode)) saved = sel.getRangeAt(0).cloneRange();
    };
    const restore = () => {
      area.focus();
      if (saved) { const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(saved); }
    };
    const exec = (cmd, val) => { restore(); document.execCommand(cmd, false, val); sync(); updateState(); dirty = true; };

    function updateState() {
      $$('[data-cmd]', box).forEach((b) => {
        let on = false;
        try { on = document.queryCommandState(b.dataset.cmd); } catch (e) { /* unsupported */ }
        b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', String(on));
      });
      let fb = '';
      try { fb = (document.queryCommandValue('formatBlock') || '').toLowerCase(); } catch (e) { /* */ }
      if (block) block.value = ['h2', 'h3', 'h4', 'blockquote'].includes(fb) ? fb : 'p';
    }

    try { document.execCommand('defaultParagraphSeparator', false, 'p'); } catch (e) { /* old browsers */ }
    if (!area.innerHTML.trim()) area.innerHTML = '<p><br></p>';

    box.querySelector('.rte__bar').addEventListener('mousedown', (e) => {
      if (e.target.closest('button')) e.preventDefault();      // keep the text selection
    });
    $$('[data-cmd]', box).forEach((b) => b.addEventListener('click', () => exec(b.dataset.cmd)));
    if (block) block.addEventListener('change', () => exec('formatBlock', `<${block.value}>`));

    $('[data-action="link"]', box).addEventListener('click', () => {
      remember();
      const sel = window.getSelection();
      const current = sel.anchorNode && sel.anchorNode.parentElement && sel.anchorNode.parentElement.closest('a');
      const url = window.prompt('Link address (https://…, /events/…, mailto:…)', current ? current.getAttribute('href') : 'https://');
      if (url === null) return;
      const clean = url.trim();
      if (!clean || clean === 'https://') { exec('unlink'); return; }
      if (!/^(https?:\/\/|mailto:|tel:|\/|#)/i.test(clean)) { toast('Links must start with https://, /, mailto: or tel:', 'err'); return; }
      restore();
      if (window.getSelection().isCollapsed) exec('insertHTML', `<a href="${clean.replace(/"/g, '&quot;')}">${clean.replace(/</g, '&lt;')}</a>`);
      else exec('createLink', clean);
    });
    $('[data-action="image"]', box).addEventListener('click', () => {
      remember();
      Library.open({ title: 'Insert an image', onPick: (items) => exec('insertHTML', `<img src="${items[0].url}" alt="">`) });
    });

    area.addEventListener('paste', (e) => {
      const files = e.clipboardData && Array.from(e.clipboardData.files || []).filter((f) => f.type.startsWith('image/'));
      if (files && files.length) {                     // pasted screenshot: upload it
        e.preventDefault(); remember(); setBusy(box, true);
        upload(files).then((items) => items.forEach((it) => exec('insertHTML', `<img src="${it.url}" alt="">`)))
          .catch((err) => toast(err.message, 'err')).finally(() => setBusy(box, false));
        return;
      }
      const html = e.clipboardData && e.clipboardData.getData('text/html');
      if (html) { e.preventDefault(); document.execCommand('insertHTML', false, cleanPasted(html)); sync(); }
    });
    area.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); $('[data-action="link"]', box).click(); }
    });
    area.addEventListener('input', () => { sync(); dirty = true; });
    ['keyup', 'mouseup', 'focus'].forEach((t) => area.addEventListener(t, () => { remember(); updateState(); }));
    dropZone(area, (files) => {
      remember(); setBusy(box, true);
      upload(files).then((items) => items.forEach((it) => exec('insertHTML', `<img src="${it.url}" alt="">`)))
        .catch((err) => toast(err.message, 'err')).finally(() => setBusy(box, false));
    });
    sync();
  }

  /* ---------- repeatable rows ---------- */
  function init(root) {
    $$('[data-image-field]', root).forEach((b) => { if (!b._init) { b._init = 1; initImageField(b); } });
    $$('[data-gallery-field]', root).forEach((b) => { if (!b._init) { b._init = 1; initGallery(b); } });
    $$('[data-rte]', root).forEach((b) => { if (!b._init) { b._init = 1; initEditor(b); } });
  }

  window.admAdd = function (id) {
    const wrap = document.getElementById(id), tpl = document.getElementById(`${id}-tpl`);
    if (!wrap || !tpl) return;
    const frag = tpl.content.cloneNode(true);
    const node = frag.firstElementChild;
    wrap.append(frag);
    init(node);
    const first = node.querySelector('input:not([type=hidden]),textarea,[contenteditable]');
    if (first) first.focus();
    dirty = true;
  };

  document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-row-remove],[data-row-up],[data-row-down]');
    if (!btn) return;
    const row = btn.closest('.row-item');
    if (btn.hasAttribute('data-row-remove')) {
      if (row.querySelector('[data-area]') && (row.querySelector('[data-area]').innerText || '').trim().length > 40
          && !window.confirm('Remove this section and its text?')) return;
      row.remove();
    } else if (btn.hasAttribute('data-row-up') && row.previousElementSibling) row.parentNode.insertBefore(row, row.previousElementSibling);
    else if (btn.hasAttribute('data-row-down') && row.nextElementSibling) row.parentNode.insertBefore(row.nextElementSibling, row);
    dirty = true;
  });

  /* ---------- forms: sync editors, auto slug, unsaved-changes warning ---------- */
  document.addEventListener('submit', (e) => {
    $$('[data-rte]', e.target).forEach((b) => { $('[data-out]', b).value = $('[data-area]', b).innerHTML; });
    dirty = false;
  });
  document.addEventListener('input', (e) => { if (e.target.closest('form[data-track]')) dirty = true; });
  window.addEventListener('beforeunload', (e) => {
    if (dirty && document.querySelector('form[data-track]')) { e.preventDefault(); e.returnValue = ''; }
  });

  function initSlug() {
    const title = $('[data-slug-source]'), slug = $('[data-slug]');
    if (!title || !slug) return;
    const make = (s) => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80);
    let touched = !!slug.value;
    slug.addEventListener('input', () => { touched = true; });
    title.addEventListener('input', () => { if (!touched) slug.value = make(title.value); });
    const preview = $('[data-slug-preview]');
    const show = () => { if (preview) preview.textContent = slug.value || make(title.value) || '…'; };
    title.addEventListener('input', show); slug.addEventListener('input', show); show();
  }

  /* ---------- sidebar (small screens) ---------- */
  function initShell() {
    const shell = $('[data-shell]'), btn = $('[data-menu]');
    if (!shell || !btn) return;
    const set = (open) => { shell.classList.toggle('is-open', open); btn.setAttribute('aria-expanded', String(open)); };
    btn.addEventListener('click', () => set(!shell.classList.contains('is-open')));
    $('[data-scrim]').addEventListener('click', () => set(false));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') set(false); });
  }

  document.addEventListener('DOMContentLoaded', () => {
    initShell();
    Library.init();
    init(document);
    initSlug();
    $$('input[type=file][data-file],input[type=file][data-lib-file]').forEach((i) => { if (!i.accept) i.accept = ACCEPT; });
  });
})();
