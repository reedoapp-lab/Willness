"""Interactive layer for the planner pages: animated cover, dumbbell cursor,
tick celebrations and the missed-goal alert with context quotes.
Pure CSS/JS strings, used by build_html.py. Print output hides all of it."""
import urllib.parse


def dumbbell_cursor(main):
    """Small dumbbell cursor in the edition colour (SVG data URI)."""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='26' height='26' viewBox='0 0 26 26'>"
           f"<rect x='9' y='11' width='8' height='4' rx='1' fill='{main}' stroke='#2b2b2b' stroke-width='1'/>"
           f"<rect x='3' y='7' width='6' height='12' rx='2.5' fill='{main}' stroke='#2b2b2b' stroke-width='1.2'/>"
           f"<rect x='17' y='7' width='6' height='12' rx='2.5' fill='{main}' stroke='#2b2b2b' stroke-width='1.2'/>"
           "</svg>")
    return "url(\"data:image/svg+xml," + urllib.parse.quote(svg, safe="=:/'") + "\")"


FX_CSS = """
/* ---- cursor: dumbbell everywhere on the planner ---- */
@media screen and (pointer:fine) {
  html, body, a, button, label, select, summary, input, textarea { cursor: var(--cur) 13 13, pointer; }
}
/* ---- cover: full-screen first page with an animated aura ---- */
@media screen {
  .hero { min-height:100vh; display:flex; flex-direction:column; justify-content:center; align-items:center;
    padding:72px 24px 96px; isolation:isolate; background: radial-gradient(circle at 30% 20%, rgba(255,255,255,.18), transparent 55%), var(--main); }
  .hero .aura { position:absolute; inset:-20%; z-index:-1; pointer-events:none; }
  .hero .aura i { position:absolute; border-radius:50%; filter: blur(36px); opacity:.55; background: radial-gradient(circle, rgba(255,255,255,.55), rgba(255,255,255,0) 70%); }
  .hero .aura i:nth-child(1){ width:46vmax; height:46vmax; left:-8%; top:-10%; animation: drift1 16s ease-in-out infinite alternate; }
  .hero .aura i:nth-child(2){ width:36vmax; height:36vmax; right:-6%; top:20%; animation: drift2 19s ease-in-out infinite alternate; }
  .hero .aura i:nth-child(3){ width:30vmax; height:30vmax; left:30%; bottom:-14%; animation: drift3 14s ease-in-out infinite alternate; }
  .hero .sparks { position:absolute; inset:0; z-index:-1; pointer-events:none; overflow:hidden; }
  .hero .sparks span { position:absolute; bottom:-12px; width:7px; height:7px; border-radius:50%; background:rgba(255,255,255,.85); animation: rise linear infinite; }
  .hero .logo-plate { animation: bob 6s ease-in-out infinite; }
  .hero svg { animation: swing 5s ease-in-out infinite; transform-origin:50% 50%; }
  .hero .badge { animation: glow 3.2s ease-in-out infinite; }
  .hero .quote { animation: fadeUp 1.1s ease-out both; }
  .scroll-cue { position:absolute; bottom:26px; left:50%; transform:translateX(-50%); color:#fff; font-weight:800; text-decoration:none;
    padding:8px 16px; border-radius:999px; background:rgba(255,255,255,.14); border:2px solid rgba(255,255,255,.5); transition: background .2s, transform .2s; }
  .scroll-cue:hover { background:rgba(255,255,255,.3); transform:translateX(-50%) translateY(-2px); }
  .scroll-cue:focus-visible { outline:3px solid #fff; outline-offset:3px; }
  .scroll-cue span { display:inline-block; animation: nudge 1.6s ease-in-out infinite; }
}
@keyframes drift1 { to { transform: translate(8vmax, 6vmax) scale(1.12); } }
@keyframes drift2 { to { transform: translate(-7vmax, -4vmax) scale(.9); } }
@keyframes drift3 { to { transform: translate(-5vmax, -6vmax) scale(1.08); } }
@keyframes rise { 0% { transform: translateY(0) scale(.6); opacity:0; } 15% { opacity:.9; } 100% { transform: translateY(-110vh) scale(1.1); opacity:0; } }
@keyframes bob { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
@keyframes swing { 0%,100% { transform: rotate(-4deg); } 50% { transform: rotate(4deg); } }
@keyframes glow { 0%,100% { box-shadow: 0 0 0 0 rgba(255,255,255,.0); } 50% { box-shadow: 0 0 26px 4px rgba(255,255,255,.55); } }
@keyframes fadeUp { from { opacity:0; transform: translateY(14px); } to { opacity:1; transform:none; } }
@keyframes nudge { 0%,100% { transform: translateY(0); } 50% { transform: translateY(4px); } }

/* ---- aura that follows the cursor ---- */
.aura-dot { position:fixed; left:0; top:0; width:260px; height:260px; margin:-130px 0 0 -130px; border-radius:50%; pointer-events:none;
  background: radial-gradient(circle, var(--main) 0%, transparent 65%); opacity:.22; z-index:0; filter: blur(14px); will-change: transform; }

/* ---- buttons, links and boxes: clear hover, press and focus states ---- */
.topnav a, .topnav button, .topnav select { transition: background .18s ease, color .18s ease, transform .12s ease, box-shadow .18s ease; }
.topnav a:hover { background: var(--tint); transform: translateY(-1px); box-shadow: 0 4px 10px rgba(0,0,0,.08); }
.topnav button:hover, .topnav select:hover { background: var(--main); color:#fff; transform: translateY(-1px); box-shadow: 0 6px 14px rgba(0,0,0,.14); }
.topnav button:active, .topnav select:active, .topnav a:active { transform: scale(.97); }
.topnav a:focus-visible, .topnav button:focus-visible, .topnav select:focus-visible, summary:focus-visible, .scroll-cue:focus-visible {
  outline:3px solid var(--main); outline-offset:3px; }
summary { transition: background .18s ease, color .18s ease; border-radius:10px; }
summary:hover { background: var(--tint); }
.tk .box { transition: transform .14s ease, box-shadow .18s ease, background .18s ease; }
.tk:hover .box { box-shadow: 0 0 0 4px var(--tint); background: var(--tint); transform: scale(1.1) rotate(-3deg); }
.tk:active .box { transform: scale(.9); }
.tk input:checked + .box { animation: pulse .35s ease-out; }
input.field, textarea.field, select { transition: border-color .18s ease, box-shadow .18s ease; }
input.field:hover, textarea.field:hover { border-color: var(--main); }
input.field:focus, textarea.field:focus { outline:none; border-color: var(--main); box-shadow: 0 0 0 4px var(--tint); }
.card, .stat, .recipe { transition: transform .25s ease, box-shadow .25s ease; }
@media (hover:hover) and (prefers-reduced-motion: no-preference) {
  .stat:hover { transform: translateY(-3px); box-shadow: 0 12px 26px rgba(0,0,0,.12); }
  .recipe:hover { transform: translateY(-2px); }
}
@keyframes pulse { 0% { transform: scale(.8); } 60% { transform: scale(1.18); } 100% { transform: scale(1); } }

/* ---- tick celebration ---- */
.pop { position:fixed; z-index:60; pointer-events:none; font-weight:900; font-size:1.05rem; color:var(--main); white-space:nowrap;
  text-shadow:0 2px 0 #fff, 0 0 12px rgba(255,255,255,.9); transform:translate(-50%,-50%); animation: popup 3.8s ease-out forwards; }
@keyframes popup { 0% { opacity:0; transform:translate(-50%,-30%) scale(.5); } 7% { opacity:1; transform:translate(-50%,-70%) scale(1.15); }
  14% { transform:translate(-50%,-80%) scale(1); } 75% { opacity:1; transform:translate(-50%,-110%) scale(1); }
  100% { opacity:0; transform:translate(-50%,-150%) scale(1); } }
.confetti { position:fixed; z-index:59; width:9px; height:9px; border-radius:2px; pointer-events:none; animation: burst 1.8s ease-out forwards; }
@keyframes burst { to { transform: translate(var(--dx), var(--dy)) rotate(var(--r)); opacity:0; } }

/* ---- missed goal: red flash, sad face, motivational quote ---- */
.miss-flash { position:fixed; inset:0; z-index:58; pointer-events:none; background: radial-gradient(circle at center, rgba(198,40,40,0) 30%, rgba(198,40,40,.42) 100%); animation: flash 1s ease-out forwards; }
@keyframes flash { 0% { opacity:0; } 15% { opacity:1; } 100% { opacity:0; } }
.shake { animation: shake .5s ease-in-out; }
@keyframes shake { 0%,100% { transform:translateX(0); } 20% { transform:translateX(-7px); } 40% { transform:translateX(7px); } 60% { transform:translateX(-5px); } 80% { transform:translateX(4px); } }
.sad-toast { position:fixed; right:18px; bottom:18px; z-index:61; max-width:360px; display:flex; gap:14px; align-items:center;
  background:#c62828; color:#fff; border-radius:20px; padding:16px 18px; box-shadow:0 14px 34px rgba(120,0,0,.35); animation: slideIn .45s cubic-bezier(.2,.9,.3,1.2) both; }
.sad-toast p { margin:0; font-weight:700; line-height:1.4; }
.sad-toast .sad-face { flex:none; animation: sway 1.4s ease-in-out 2; transform-origin:50% 90%; }
.sad-toast button { margin-left:auto; align-self:flex-start; background:rgba(255,255,255,.2); color:#fff; border:2px solid rgba(255,255,255,.6); border-radius:999px; width:30px; height:30px; font-weight:900; cursor:pointer; flex:none; transition: background .18s ease, transform .12s ease; }
.sad-toast button:hover { background:rgba(255,255,255,.38); }
.sad-toast button:active { transform: scale(.92); }
.sad-toast button:focus-visible { outline:3px solid #fff; outline-offset:2px; }
@keyframes slideIn { from { transform: translateY(30px) scale(.96); opacity:0; } to { transform:none; opacity:1; } }
@keyframes sway { 0%,100% { transform: rotate(0deg); } 25% { transform: rotate(-7deg); } 75% { transform: rotate(7deg); } }
@media (prefers-reduced-motion: reduce) {
  .shake, .miss-flash, .confetti, .pop, .aura-dot, .sad-toast .sad-face { animation:none !important; }
  .hero .aura, .hero .sparks, .scroll-cue span { display:none; }
  .hero .logo-plate, .hero svg, .hero .badge, .hero .quote { animation:none !important; }
}
@media print {
  .aura-dot, .sparks, .aura, .pop, .confetti, .miss-flash, .sad-toast, .scroll-cue { display:none !important; }
  html, body, a, button, label, select, summary, input, textarea { cursor: default !important; }
}
"""

FX_JS = r"""
(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(pointer: fine)').matches;

  // sparks rising behind the cover
  var hero = document.querySelector('.hero');
  if (hero && !reduce) {
    var box = document.createElement('div'); box.className = 'sparks'; box.setAttribute('aria-hidden', 'true');
    for (var i = 0; i < 18; i++) {
      var s = document.createElement('span');
      s.style.left = (Math.random() * 100) + '%';
      s.style.animationDuration = (9 + Math.random() * 10) + 's';
      s.style.animationDelay = (-Math.random() * 12) + 's';
      s.style.width = s.style.height = (4 + Math.random() * 8) + 'px';
      box.appendChild(s);
    }
    hero.insertBefore(box, hero.firstChild);
  }
  if (hero) {
    var aura = document.createElement('div'); aura.className = 'aura'; aura.setAttribute('aria-hidden', 'true');
    aura.innerHTML = '<i></i><i></i><i></i>';
    hero.insertBefore(aura, hero.firstChild);
    var cue = document.createElement('a'); cue.className = 'scroll-cue'; cue.href = '#progress-top';
    cue.innerHTML = 'Start planning <span aria-hidden="true">↓</span>';
    hero.appendChild(cue);
  }

  // aura that follows the cursor
  if (fine && !reduce) {
    var dot = document.createElement('div'); dot.className = 'aura-dot'; dot.setAttribute('aria-hidden', 'true');
    document.body.appendChild(dot);
    var tx = -999, ty = -999, x = -999, y = -999;
    document.addEventListener('pointermove', function (e) { tx = e.clientX; ty = e.clientY; }, { passive: true });
    (function loop(){
      x += (tx - x) * 0.18; y += (ty - y) * 0.18;
      dot.style.transform = 'translate(' + x + 'px,' + y + 'px)';
      requestAnimationFrame(loop);
    })();
  }

  var QUOTES = {
    workout: [
      'A missed session is information, not failure. Lace up tomorrow.',
      'Progress comes from the days you come back, not the days you never miss.',
      'Rest is part of training. Start again when you are ready.'
    ],
    meal: [
      'One skipped prep day is fixed by one good plate. Cook it tomorrow.',
      'Nobody preps perfectly every week. Keep the next box ticked.',
      'Simple food, eaten regularly, beats a perfect plan you never start.'
    ],
    habit: [
      'Missed water or sleep today? Tomorrow’s glass counts just as much.',
      'Small misses are normal. What matters is the next small win.',
      'One off day does not undo a good week.'
    ],
    plan: [
      'A month that did not go to plan is still a month of data. Reset and go again.',
      'Look at what you learned, then choose one goal for next month.',
      'The review is the win. Now pick one thing to change.'
    ],
    recipe: [
      'Not every recipe fits. Swap it for one you will enjoy.',
      'Taste is part of the plan. Find the meals you love and repeat them.'
    ],
    general: [
      'Missed today? Come back tomorrow. That is the whole plan.'
    ]
  };
  var CELEBRATE = {
    workout: [
      'Session done. Strong work!', 'Another one in the books.', 'Your future self says thanks.',
      'That is discipline showing up.', 'Sweat counts. You did it.', 'Consistency looks good on you.',
      'One more step towards your goal.', 'Brilliant. Keep this energy.'
    ],
    meal: [
      'Prepped. Future you is fed!', 'Plate ready. Nice one.', 'Meal prep, locked in.',
      'Your fridge just got a bit smarter.', 'Cooking ahead, like a pro.', 'That is a healthy week sorted.',
      'Good food, good plan.', 'Lunch and dinner are covered.'
    ],
    habit: [
      'Habit ticked. Keep going!', 'Small win, big habit.', 'Look at you go.',
      'Water, sleep or steps: all count.', 'Tiny habits build big results.', 'Another day, another tick.',
      'Your body is thanking you.', 'Momentum is building.'
    ],
    plan: [
      'Plan kept. Brilliant!', 'Consistency wins.', 'That month is a proper success.',
      'Following through is the hard part, and you did it.', 'Proud of you for keeping the plan.'
    ],
    recipe: [
      'Tried it. Add it to your favourites?', 'New recipe, new flavour.', 'Great choice. Cook it again soon.',
      'Adventurous eater, good for you.', 'Recipe ticked. Enjoy every bite.'
    ],
    grocery: [
      'Bought! One less thing to remember.', 'Shopping list ticked off.', 'Stocked up and ready to cook.',
      'Your kitchen is ready for the week.'
    ],
    general: ['Nice work!', 'Well done. Keep it going.', 'Great job, one step at a time.']
  };
  var COLOURS = ['#ffd54a', '#ffffff', '#ff8a65', '#81c784', '#64b5f6'];

  function pick(list) { return list[Math.floor(Math.random() * list.length)]; }
  function ctxOf(kind, el) {
    if (el.closest('.recipe')) return 'recipe';
    if (kind === 'done' || kind === 'missed') return 'workout';
    if (kind === 'prep' || kind === 'prepmiss') return 'meal';
    if (kind === 'habit' || kind === 'habitmiss') return 'habit';
    if (kind === 'kept' || kind === 'missedplan') return 'plan';
    if (kind === 'skip' || kind === 'tried' || kind === 'recipe') return 'recipe';
    if (kind === 'grocery') return 'grocery';
    return 'general';
  }

  function celebrate(label, ctx) {
    var r = label.getBoundingClientRect();
    var cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if (!reduce) {
      for (var i = 0; i < 16; i++) {
        var c = document.createElement('i');
        c.className = 'confetti';
        var ang = Math.random() * Math.PI * 2, dist = 40 + Math.random() * 70;
        c.style.left = cx + 'px'; c.style.top = cy + 'px';
        c.style.background = pick(COLOURS);
        c.style.setProperty('--dx', (Math.cos(ang) * dist) + 'px');
        c.style.setProperty('--dy', (Math.sin(ang) * dist - 30) + 'px');
        c.style.setProperty('--r', (Math.random() * 540 - 270) + 'deg');
        document.body.appendChild(c);
        setTimeout(function (el) { el.remove(); }, 1900, c);
      }
    }
    var p = document.createElement('div');
    p.className = 'pop'; p.setAttribute('role', 'status');
    p.style.left = cx + 'px'; p.style.top = (cy - 10) + 'px';
    p.textContent = pick(CELEBRATE[ctx] || CELEBRATE.general);
    document.body.appendChild(p);
    setTimeout(function () { p.remove(); }, 3900);
  }

  var SAD_FACE = '<svg class="sad-face" width="56" height="56" viewBox="0 0 64 64" aria-hidden="true">' +
    '<circle cx="32" cy="32" r="28" fill="#fff"/>' +
    '<circle cx="23" cy="27" r="3.4" fill="#c62828"/><circle cx="41" cy="27" r="3.4" fill="#c62828"/>' +
    '<path d="M20 46 Q32 36 44 46" stroke="#c62828" stroke-width="4" fill="none" stroke-linecap="round"/>' +
    '<path d="M18 22 l8 -3 M46 22 l-8 -3" stroke="#c62828" stroke-width="2.4" stroke-linecap="round"/>' +
    '<path d="M44 33 q3 6 0 9 q-3 -3 0 -9z" fill="#64b5f6"/></svg>';

  var toastTimer = null;
  function sad(label, ctx) {
    if (!reduce) {
      var f = document.createElement('div'); f.className = 'miss-flash'; f.setAttribute('aria-hidden', 'true');
      document.body.appendChild(f); setTimeout(function () { f.remove(); }, 1050);
      var host = label.closest('.card, .recipe, tr, li, details') || label;
      host.classList.remove('shake'); void host.offsetWidth; host.classList.add('shake');
    }
    var old = document.querySelector('.sad-toast'); if (old) old.remove();
    clearTimeout(toastTimer);
    var t = document.createElement('div'); t.className = 'sad-toast'; t.setAttribute('role', 'status');
    t.innerHTML = SAD_FACE + '<p></p><button type="button" aria-label="Close message">×</button>';
    t.querySelector('p').textContent = pick(QUOTES[ctx] || QUOTES.general);
    t.querySelector('button').addEventListener('click', function () { t.remove(); });
    document.body.appendChild(t);
    toastTimer = setTimeout(function () { t.remove(); }, 7000);
  }

  document.addEventListener('change', function (e) {
    var el = e.target;
    if (!(el instanceof HTMLInputElement) || el.type !== 'checkbox') return;
    var label = el.closest('label.tk');
    if (!label) return;
    var ctx = ctxOf(el.dataset.kind || '', el);
    if (!el.checked) return;
    if (label.classList.contains('cross')) sad(label, ctx); else celebrate(label, ctx);
  });
})();
"""

PREMIUM_CSS = """
/* iPhone-style frosted glass: soft edition-coloured backdrop and translucent cards (screen only) */
body::before { content: ""; position: fixed; inset: -10%; z-index: -1; pointer-events: none; opacity: .28; filter: blur(70px);
  background: radial-gradient(40% 40% at 12% 10%, var(--main) 0%, transparent 70%),
              radial-gradient(36% 36% at 88% 34%, var(--tint) 0%, transparent 70%),
              radial-gradient(42% 42% at 50% 96%, var(--main) 0%, transparent 70%); }
.card { background: rgba(255,255,255,.62) !important; backdrop-filter: blur(34px) saturate(190%); -webkit-backdrop-filter: blur(34px) saturate(190%);
  border: 1px solid rgba(255,255,255,.72) !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.9), 0 26px 50px -30px rgba(40,20,10,.5) !important; }
@media print { body::before { display: none !important; } .card { background: #fff !important; backdrop-filter: none !important; -webkit-backdrop-filter: none !important; box-shadow: none !important; } }

/* Keep the start button on screen: the cover is a little shorter than the viewport */
.hero { min-height: calc(100vh - 90px) !important; }
/* 4K / UHD displays: scale the whole planner so it fills large screens; print stays at 100% */
@media (min-width: 2200px) { body { zoom: 1.35; } .cover-hero, .hero { min-height: calc(100vh / 1.35 - 70px) !important; } }
@media (min-width: 3000px) { body { zoom: 1.75; } .cover-hero, .hero { min-height: calc(100vh / 1.75 - 70px) !important; } }
@media print { body { zoom: 1 !important; } }

/* ---- premium finish: typography, depth, texture and detail ---- */
@media screen {
  body { background:
      radial-gradient(1200px 600px at 85% -10%, rgba(255,255,255,.55), transparent 60%),
      linear-gradient(180deg, #f8f3ea 0%, #f3ede2 100%); color:#1f1d1b; -webkit-font-smoothing:antialiased; }
  body::before { content:""; position:fixed; inset:0; pointer-events:none; z-index:-1; opacity:.07;
    background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"); }
  ::selection { background: var(--tint); color: var(--ink); }
  html { scrollbar-width: thin; scrollbar-color: var(--main) transparent; }
  ::-webkit-scrollbar { width: 10px; }
  ::-webkit-scrollbar-thumb { background: var(--main); border-radius: 10px; border: 3px solid transparent; background-clip: content-box; }

  /* glass menu */
  .topnav { background: rgba(255,255,255,.72); backdrop-filter: blur(14px) saturate(160%); -webkit-backdrop-filter: blur(14px) saturate(160%);
    border-bottom: 1px solid rgba(0,0,0,.06); box-shadow: 0 10px 30px -12px rgba(0,0,0,.18); padding:10px 18px; }
  .topnav a { font-weight:800; letter-spacing:.01em; }
  .topnav button, .topnav select { border-radius:999px; padding:6px 14px; border-width:1.5px; }
  .topnav button { background: linear-gradient(180deg,#fff,#f6f1e8); }

  /* cover */
  .hero { background:
      radial-gradient(900px 500px at 18% 0%, rgba(255,255,255,.22), transparent 60%),
      radial-gradient(700px 500px at 100% 100%, rgba(0,0,0,.16), transparent 60%),
      var(--main); }
  .hero::after { content:""; position:absolute; inset:0; pointer-events:none; opacity:.14; mix-blend-mode:overlay; z-index:0;
    background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='g'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23g)'/></svg>"); }
  .hero .logo-plate { border-radius:30px; padding:18px 30px 14px; background:linear-gradient(180deg,#ffffff,#fbf8f2);
    box-shadow: 0 1px 0 rgba(255,255,255,.9) inset, 0 30px 60px -20px rgba(0,0,0,.45), 0 0 0 10px rgba(255,255,255,.12); }
  .hero .badge { background:rgba(255,255,255,.96); letter-spacing:.06em; text-transform:uppercase; font-size:.85rem; padding:8px 20px;
    box-shadow:0 8px 22px -8px rgba(0,0,0,.35); }
  .hero .quote { font-size:1.35rem; max-width:34em; margin-left:auto; margin-right:auto; text-shadow:0 2px 14px rgba(0,0,0,.18); }

  /* cards and headings */
  .card { border-radius:26px; padding:34px 32px; border:1px solid rgba(60,40,10,.06);
    background: linear-gradient(180deg,#fffefb 0%,#fbf8f2 100%);
    box-shadow: 0 1px 0 rgba(255,255,255,.9) inset, 0 1px 2px rgba(40,30,10,.05), 0 24px 48px -28px rgba(40,30,10,.28); }
  .card h2 { letter-spacing:-.015em; }
  .card h2::after { content:""; display:block; width:52px; height:4px; border-radius:4px; margin-top:12px;
    background: linear-gradient(90deg, var(--main), transparent); }
  h2 { font-size:2.15rem; }
  h3 { letter-spacing:-.01em; }
  details { border-radius:18px; }
  details.week > summary { border-radius:18px; padding:14px 18px; font-weight:800; }
  details.week > summary:hover { background: var(--tint) !important; }

  /* stats */
  .stat { border-radius:22px; padding:22px 18px 18px; position:relative; overflow:hidden;
    border:1px solid rgba(60,40,10,.06); background:linear-gradient(180deg,#ffffff,#fbf8f2);
    box-shadow: 0 1px 0 rgba(255,255,255,.9) inset, 0 22px 40px -24px rgba(40,30,10,.35); }
  .stat::before { content:""; position:absolute; left:0; right:0; top:0; height:4px; background: linear-gradient(90deg, var(--main), rgba(0,0,0,0)); }
  .stat b { font-size:2.3rem; background: linear-gradient(180deg, var(--main), color-mix(in srgb, var(--main) 70%, #000));
    -webkit-background-clip:text; background-clip:text; color:transparent; font-variant-numeric: tabular-nums; }
  .stat span { text-transform:uppercase; letter-spacing:.08em; font-size:.74rem; }
  .bar { height:10px; border-radius:999px; background:#eee6d6; overflow:hidden; margin-top:10px; box-shadow: inset 0 1px 2px rgba(0,0,0,.08); }
  .bar i { display:block; height:100%; border-radius:999px; background: linear-gradient(90deg, var(--main), color-mix(in srgb, var(--main) 60%, #fff));
    transition: width .6s cubic-bezier(.2,.8,.2,1); }

  /* inputs */
  input.field, textarea.field, select, .notepad { border-radius:14px; border-color:#e2d8c4; background:#fffefb; }
  input.field { padding:11px 14px; }
  .notepad { border-radius:18px; box-shadow: 0 1px 2px rgba(40,30,10,.04) inset; }

  /* buttons and the tick boxes */
  .tk .box { border-radius:9px; border-width:2px; box-shadow: 0 1px 0 rgba(255,255,255,.9) inset, 0 2px 4px rgba(0,0,0,.06); }
  .foot { letter-spacing:.02em; }
  .legend { color:#3a3733; }
  .noprint { }
}
@media screen and (max-width: 640px) {
  .card { padding:24px 20px; border-radius:22px; }
  h2 { font-size:1.75rem; }
  .hero .logo-plate { padding:14px 18px 10px; }
}
"""

COOK_CSS = """
.cook-btn { font:inherit; font-weight:800; font-size:.9rem; border-radius:999px; padding:7px 16px; cursor:pointer;
  border:2px solid var(--main); background:var(--main); color:#fff; transition: transform .14s ease, box-shadow .2s ease, background .2s ease, color .2s ease; }
.cook-btn:hover { transform: translateY(-2px); box-shadow: 0 10px 20px -8px var(--main); background:#fff; color:var(--main); }
.cook-btn:active { transform: scale(.96); }
.cook-btn:focus-visible { outline:3px solid var(--tint); outline-offset:3px; }
.cook-modal { position:fixed; inset:0; z-index:80; display:flex; align-items:center; justify-content:center; padding:20px;
  background: rgba(20,18,16,.55); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px); animation: fadeIn .25s ease-out; }
.cook-modal[hidden] { display:none; }
.cook-dialog { position:relative; width:min(640px, 100%); max-height:86vh; overflow:auto; background:#fffdf8; border-radius:26px;
  padding:30px 30px 26px; box-shadow:0 40px 80px -20px rgba(0,0,0,.45); border-top:8px solid var(--main); animation: rise .35s cubic-bezier(.2,.9,.3,1.1); }
.cook-dialog h2 { font-size:1.75rem; margin:0 40px 6px 0; color:var(--main); }
.cook-dialog .cook-sub { color:#6b6b6b; font-weight:700; margin:0 0 16px; }
.cook-dialog h3 { font-size:1.05rem; margin:18px 0 8px; color:var(--main); }
.cook-dialog ul { margin:0; padding-left:20px; }
.cook-dialog ol { margin:0; padding-left:0; list-style:none; counter-reset:step; }
.cook-dialog ol li { counter-increment:step; position:relative; padding:0 0 12px 46px; line-height:1.55; }
.cook-dialog ol li::before { content:counter(step); position:absolute; left:0; top:0; width:32px; height:32px; border-radius:50%;
  background:var(--main); color:#fff; font-weight:900; display:flex; align-items:center; justify-content:center; }
.cook-dialog .cook-close { position:absolute; top:16px; right:16px; width:38px; height:38px; border-radius:50%; border:2px solid var(--main);
  background:#fff; color:var(--main); font-size:1.3rem; font-weight:900; cursor:pointer; line-height:1; transition: background .18s, color .18s, transform .12s; }
.cook-dialog .cook-close:hover { background:var(--main); color:#fff; transform: rotate(90deg); }
.cook-dialog .cook-close:active { transform: scale(.92); }
.cook-dialog .cook-close:focus-visible { outline:3px solid var(--tint); outline-offset:3px; }
.cook-dialog .cook-foot { margin-top:18px; display:flex; justify-content:flex-end; }
.cook-dialog .cook-done { font:inherit; font-weight:800; padding:11px 22px; border-radius:999px; border:0; background:var(--main); color:#fff; cursor:pointer;
  transition: transform .14s ease, box-shadow .2s ease; box-shadow: 0 8px 18px -8px var(--main); }
.cook-dialog .cook-done:hover { transform: translateY(-2px); box-shadow: 0 14px 26px -10px var(--main); }
.cook-dialog .cook-done:active { transform: scale(.97); }
.cook-dialog .cook-done:focus-visible { outline:3px solid var(--tint); outline-offset:3px; }
@keyframes fadeIn { from { opacity:0; } to { opacity:1; } }
@keyframes rise { from { opacity:0; transform: translateY(24px) scale(.97); } to { opacity:1; transform:none; } }
@media print { .cook-modal, .cook-btn { display:none !important; } }
"""

COOK_JS = r"""
(function(){
  var data = window.COOK_DATA || {};
  var modal = document.getElementById('cook-modal');
  if (!modal) return;
  var dialog = modal.querySelector('.cook-dialog');
  var lastFocus = null;
  function esc(t){ return String(t).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function open(id){
    var r = data[id]; if (!r) return;
    lastFocus = document.activeElement;
    dialog.querySelector('h2').textContent = r.name;
    dialog.querySelector('.cook-sub').textContent = r.summary;
    dialog.querySelector('[data-cook-ing]').innerHTML = r.ing.map(function(x){ return '<li>' + esc(x) + '</li>'; }).join('');
    dialog.querySelector('[data-cook-steps]').innerHTML = r.steps.map(function(x){ return '<li>' + esc(x) + '</li>'; }).join('');
    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    dialog.querySelector('.cook-close').focus();
  }
  function close(){
    modal.hidden = true;
    document.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.addEventListener('click', function(e){
    var btn = e.target.closest('[data-cook]');
    if (btn) { open(btn.getAttribute('data-cook')); return; }
    if (e.target === modal || e.target.closest('.cook-close') || e.target.closest('.cook-done')) close();
  });
  document.addEventListener('keydown', function(e){
    if (!modal.hidden && e.key === 'Escape') close();
    if (!modal.hidden && e.key === 'Tab') {
      var f = dialog.querySelectorAll('button'); if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
})();
"""
