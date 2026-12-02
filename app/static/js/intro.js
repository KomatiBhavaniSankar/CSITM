/* Opening intro: emblem appears → slides left while the IIMB name reveals →
   CSITM logo → the intro window lifts up. Runs only when the inline <head>
   script has added .intro-on (first visit in this browser session). */
(function () {
  'use strict';
  var root = document.documentElement;
  var intro = document.getElementById('intro');
  if (!intro) return;
  if (!root.classList.contains('intro-on')) { intro.remove(); return; }

  var reveal = document.getElementById('intro-reveal');
  var skip = document.getElementById('intro-skip');

  // Timeline (ms): tweak these to change the pacing
  var T = {
    emblemIn: 50,    // emblem fades/scales in
    slide: 410,      // emblem moves left + IIMB name reveals
    iimbOut: 1100,   // IIMB logo moves up and fades out
    deptIcon: 1250,  // CSITM logo grows in
    deptText: 1475,  // CSITM name + full title rise in
    hold: 2000,      // short pause on the CSITM screen
    liftUp: 2060,    // window goes up
    finish: 2500     // intro removed (total intro length: 2.5 seconds)
  };
  var SAFETY = 4500;  // never keep the site covered longer than this

  var timers = [];
  var at = function (ms, fn) { timers.push(setTimeout(fn, ms)); };
  var finished = false;

  function remember() {
    try { sessionStorage.setItem('csitm-intro', '1'); } catch (e) { /* private mode */ }
  }
  function release() {           // site becomes scrollable, hero animations start
    root.classList.remove('intro-on');
    remember();
  }
  function finish() {
    if (finished) return;
    finished = true;
    timers.forEach(clearTimeout);
    document.removeEventListener('keydown', onKey);
    release();
    intro.remove();
  }
  function onKey(e) { if (e.key === 'Escape') finish(); }

  var targetWidth = function () { return reveal.scrollWidth + 'px'; };

  function start() {
    at(T.emblemIn, function () { intro.classList.add('s1'); });
    at(T.slide, function () { reveal.style.width = targetWidth(); intro.classList.add('s2'); });
    at(T.iimbOut, function () { intro.classList.add('s3'); });
    at(T.deptIcon, function () { intro.classList.add('s4'); });
    at(T.deptText, function () { intro.classList.add('s5'); });
    at(T.hold, function () { intro.classList.add('s6'); });
    at(T.liftUp, function () { intro.classList.add('s7'); });
    at(T.liftUp + 100, release);  // the hero animates in as the curtain lifts
    at(T.finish, finish);
  }

  // keep the reveal width right if the window is resized mid-animation
  window.addEventListener('resize', function () {
    if (!finished && intro.classList.contains('s2')) {
      reveal.style.transition = 'none';
      reveal.style.width = 'auto';
      reveal.style.width = targetWidth();
    }
  });

  skip.addEventListener('click', finish);
  document.addEventListener('keydown', onKey);
  setTimeout(finish, SAFETY);

  // wait for the logo images so nothing pops in half-loaded
  var imgs = Array.prototype.slice.call(intro.querySelectorAll('img'));
  Promise.all(imgs.map(function (img) {
    return img.complete ? Promise.resolve() : new Promise(function (r) { img.onload = img.onerror = r; });
  })).then(start);
})();
