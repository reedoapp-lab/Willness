"""Member-app pages: sign-in, dashboard and bundle chooser.

Plain HTML/CSS/JS strings with no build step. Placeholders (__CSS__, __TILT__ ...) are
replaced at render time so CSS braces never need escaping.
"""

FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800"
         "&family=Nunito:wght@400;600;800;900&display=swap")

BASE_CSS = """
:root{--ink:#0d0b18;--glass:rgba(255,255,255,.08);--line:rgba(255,255,255,.16);--txt:#f7f4ee;--mute:#b9b4c7;
  --gold:#ffc94a;--r:28px;--shadow:0 30px 60px -28px rgba(0,0,0,.65)}
*{box-sizing:border-box}
html{font-size:16px} @media (min-width:2200px){html{font-size:22px}} @media (min-width:3200px){html{font-size:28px}}
html.has-cursor, html.has-cursor *{cursor:none !important}
html.has-cursor input, html.has-cursor select, html.has-cursor textarea{cursor:text !important}
body{margin:0;min-height:100vh;font-family:Nunito,'Segoe UI',system-ui,sans-serif;color:var(--txt);background:var(--ink);
  overflow-x:hidden;-webkit-font-smoothing:antialiased}
h1,h2,h3{font-family:Fraunces,Georgia,serif;letter-spacing:-.01em;margin:0}
a{color:inherit}
/* aurora background */
.aurora{position:fixed;inset:-20%;z-index:-2;pointer-events:none;filter:blur(70px) saturate(1.2);opacity:.85}
.aurora i{position:absolute;border-radius:50%;animation:drift 22s ease-in-out infinite alternate;mix-blend-mode:screen}
.aurora i:nth-child(1){width:52vmax;height:52vmax;left:-8%;top:-12%;background:radial-gradient(circle,#ff9a3c 0%,transparent 65%)}
.aurora i:nth-child(2){width:46vmax;height:46vmax;right:-10%;top:4%;background:radial-gradient(circle,#2fbf7a 0%,transparent 66%);animation-duration:27s}
.aurora i:nth-child(3){width:50vmax;height:50vmax;left:22%;bottom:-24%;background:radial-gradient(circle,#e53935 0%,transparent 66%);animation-duration:31s}
.aurora i:nth-child(4){width:30vmax;height:30vmax;right:18%;bottom:8%;background:radial-gradient(circle,#ffc94a 0%,transparent 70%);animation-duration:19s;opacity:.55}
@keyframes drift{0%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(6vw,-4vh,0) scale(1.12)}100%{transform:translate3d(-4vw,5vh,0) scale(.95)}}
.grain{position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.07;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}
/* header */
.top{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:clamp(16px,2.4vw,30px) clamp(18px,4vw,64px)}
.top .brand{padding:8px 18px 8px 8px;border-radius:999px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);
  backdrop-filter:blur(30px) saturate(180%);-webkit-backdrop-filter:blur(30px) saturate(180%);box-shadow:inset 0 1px 0 rgba(255,255,255,.4)}
.brand{display:flex;align-items:center;gap:14px}
.brand img{height:clamp(54px,6vw,86px);background:#fff;border-radius:20px;padding:8px 14px;box-shadow:0 14px 30px -12px rgba(255,201,74,.6)}
.brand .tag{font-weight:800;color:var(--mute);font-size:.9rem;letter-spacing:.14em;text-transform:uppercase}
main{padding:0 clamp(18px,4vw,64px) 64px;max-width:1500px;margin:0 auto}
/* glass tilt cards */
.card{position:relative;background:linear-gradient(150deg,rgba(255,255,255,.26) 0%,rgba(255,255,255,.08) 45%,rgba(255,255,255,.14) 100%);
  border:1px solid rgba(255,255,255,.30);border-radius:var(--r);padding:clamp(22px,2.2vw,34px);
  backdrop-filter:blur(40px) saturate(190%) brightness(1.06);-webkit-backdrop-filter:blur(40px) saturate(190%) brightness(1.06);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.5),inset 0 -1px 0 rgba(255,255,255,.08),0 30px 60px -28px rgba(0,0,0,.6);
  overflow:hidden;transform-style:preserve-3d}
.tilt{transform:perspective(1100px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg)) translateY(var(--lift,0px));
  transition:transform .4s cubic-bezier(.2,.8,.2,1),box-shadow .4s,border-color .4s}
.tilt:hover{--lift:-10px;box-shadow:0 46px 80px -30px rgba(0,0,0,.8),0 0 0 1px rgba(255,255,255,.22);border-color:rgba(255,255,255,.4)}
.shine{position:absolute;inset:0;pointer-events:none;border-radius:inherit;opacity:0;transition:opacity .4s;
  background:radial-gradient(640px circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.22),transparent 45%)}
.tilt:hover .shine{opacity:1}
.card>*{position:relative}
.card>.shine,.card>.big{position:absolute}
.rise{opacity:0;transform:translateY(26px);animation:rise .9s cubic-bezier(.2,.8,.2,1) forwards;animation-delay:var(--d,0s)}
@keyframes rise{to{opacity:1;transform:none}}
/* type + controls */
.eyebrow{font-weight:900;letter-spacing:.18em;text-transform:uppercase;font-size:.78rem;color:var(--gold)}
.lead{color:var(--mute);font-size:1.05rem;line-height:1.55;margin:10px 0 0}
label{display:block;font-weight:800;margin:16px 0 6px;font-size:.95rem}
input,select{width:100%;padding:14px 16px;border-radius:16px;border:1px solid rgba(255,255,255,.30);background:rgba(255,255,255,.10);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.25);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
  color:var(--txt);font:inherit;font-size:1rem;outline:none;transition:border-color .25s,box-shadow .25s,background .25s}
select option{color:#111}
input::placeholder{color:#8f8aa3}
input:focus,select:focus{border-color:var(--gold);box-shadow:0 0 0 4px rgba(255,201,74,.22);background:rgba(10,8,20,.7)}
.btn{position:relative;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;gap:10px;margin-top:18px;
  padding:15px 26px;border-radius:999px;border:0;font:inherit;font-weight:900;font-size:1rem;text-decoration:none;cursor:pointer;
  background:linear-gradient(180deg,#ffffff,#e9e6f2);color:#14111f;box-shadow:inset 0 1px 0 #fff,0 14px 30px -12px rgba(0,0,0,.6);transition:transform .25s cubic-bezier(.2,.8,.2,1),box-shadow .25s,background .25s,color .25s}
.btn::after{content:"";position:absolute;top:0;left:-75%;width:50%;height:100%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent);transition:left .7s ease}
.btn:hover{transform:translateY(-3px) scale(1.03);box-shadow:0 22px 40px -14px rgba(0,0,0,.7)}
.btn:hover::after{left:125%}
.btn:active{transform:scale(.96)}
.btn:focus-visible{outline:3px solid var(--gold);outline-offset:4px}
.btn.ghost{background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.55);box-shadow:inset 0 1px 0 rgba(255,255,255,.4);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px)}
.btn.ghost:hover{background:#fff;color:#14111f}
.btn.gold{background:linear-gradient(135deg,#ffe08a,#ffb62e);color:#2b1700}
.btn.dark{background:#14111f;color:#fff}
.msg{margin-top:14px;font-weight:800;min-height:1.4em}
.msg.err{color:#ff8a80}.msg.ok{color:#8ff5b7}
.muted{color:var(--mute)}
.reveal-msg{animation:rise .5s both}
@media (prefers-reduced-motion:reduce){
  .aurora i,.rise{animation:none !important;opacity:1 !important;transform:none !important}
  .tilt,.btn,.shine{transition:none !important}
}
/* custom cursor (desktop only) */
#cur-dot,#cur-ring{position:fixed;left:0;top:0;pointer-events:none;z-index:9999;border-radius:50%;display:none;transform:translate(-50%,-50%)}
html.has-cursor #cur-dot,html.has-cursor #cur-ring{display:block}
#cur-dot{width:10px;height:10px;background:var(--gold);box-shadow:0 0 18px 4px rgba(255,201,74,.55)}
#cur-ring{width:44px;height:44px;border:2px solid rgba(255,255,255,.8);transition:width .25s,height .25s,border-color .25s,background .25s}
#cur-ring.hot{width:78px;height:78px;border-color:var(--gold);background:rgba(255,201,74,.12)}
@media (max-width:820px){.hide-sm{display:none}}
"""

CURSOR_JS = """
(function(){
  if(!matchMedia('(pointer:fine)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.documentElement.classList.add('has-cursor');
  var dot=document.createElement('div'); dot.id='cur-dot';
  var ring=document.createElement('div'); ring.id='cur-ring';
  document.body.appendChild(dot); document.body.appendChild(ring);
  var x=-100,y=-100,rx=-100,ry=-100;
  addEventListener('pointermove',function(e){x=e.clientX;y=e.clientY;dot.style.left=x+'px';dot.style.top=y+'px';},{passive:true});
  (function loop(){rx+=(x-rx)*.2;ry+=(y-ry)*.2;ring.style.left=rx+'px';ring.style.top=ry+'px';requestAnimationFrame(loop);})();
  document.addEventListener('pointerover',function(e){
    ring.classList.toggle('hot', !!(e.target.closest && e.target.closest('a,button,.tilt,select,input[type=submit]')));
  });
})();
"""

TILT_JS = """
document.querySelectorAll('.tilt').forEach(function(el){
  el.addEventListener('pointermove',function(e){
    var r=el.getBoundingClientRect(), px=(e.clientX-r.left)/r.width, py=(e.clientY-r.top)/r.height;
    el.style.setProperty('--rx',((py-.5)*-10).toFixed(2)+'deg');
    el.style.setProperty('--ry',((px-.5)*12).toFixed(2)+'deg');
    el.style.setProperty('--mx',(px*100).toFixed(1)+'%');
    el.style.setProperty('--my',(py*100).toFixed(1)+'%');
  });
  el.addEventListener('pointerleave',function(){el.style.setProperty('--rx','0deg');el.style.setProperty('--ry','0deg');});
});
"""

AURORA = '<div class="aurora" aria-hidden="true"><i></i><i></i><i></i><i></i></div><div class="grain" aria-hidden="true"></div>'


def _page(title, body, extra_css="", scripts=""):
    return ("""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<link rel="icon" href="/static/willness-logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="__FONTS__">
<style>__CSS____EXTRA__</style></head><body>__AURORA____BODY__
<script>__CURSOR__</script><script>__TILTJS____SCRIPTS__</script></body></html>"""
            .replace("__TITLE__", title).replace("__FONTS__", FONTS)
            .replace("__CSS__", BASE_CSS).replace("__EXTRA__", extra_css)
            .replace("__AURORA__", AURORA).replace("__BODY__", body)
            .replace("__CURSOR__", CURSOR_JS).replace("__TILTJS__", TILT_JS)
            .replace("__SCRIPTS__", scripts))


LANDING_BODY = """
<header class="top">
  <div class="brand"><img src="/static/willness-logo.png" alt="Willness 2027">
    <div><div class="tag">Fit Planner 2027</div><div class="muted">Member area</div></div></div>
</header>
<main>
  <section class="rise" style="--d:.05s;max-width:820px;margin:clamp(12px,3vw,40px) 0 clamp(26px,4vw,48px)">
    <div class="eyebrow">Your year, planned in one place</div>
    <h1 style="font-size:clamp(2.6rem,6.2vw,5.4rem);line-height:1.02;margin-top:12px">Train. Prep. <span style="color:var(--gold)">Tick it off.</span></h1>
    <p class="lead" style="font-size:clamp(1.05rem,1.6vw,1.3rem);max-width:680px">Sign in to open your planners, save every tick and note to your account, and pick up where you left off on any device.</p>
  </section>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:clamp(18px,2.4vw,32px)">
    <section class="card tilt rise" style="--d:.15s">
      <div class="shine"></div>
      <div class="eyebrow">Welcome back</div>
      <h2 style="font-size:2.1rem;margin-top:8px">Sign in</h2>
      <form id="login">
        <label for="l-email">Email</label><input id="l-email" name="email" type="email" required autocomplete="email">
        <label for="l-pass">Password</label><input id="l-pass" name="password" type="password" required autocomplete="current-password">
        <button class="btn" type="submit">Sign in &rarr;</button>
      </form>
      <div class="msg" id="msg-login" role="status" aria-live="polite"></div>
      <details class="forgot">
        <summary>Forgot password?</summary>
        <p class="lead" style="margin-top:10px">Enter the email you signed up with. We will send a reset link to it.</p>
        <form id="forgot">
          <label for="f-email">Email</label><input id="f-email" name="email" type="email" required autocomplete="email">
          <button class="btn ghost" type="submit">Send reset link</button>
        </form>
        <div class="msg" id="msg-forgot" role="status" aria-live="polite"></div>
      </details>
    </section>
    <section class="card tilt rise" style="--d:.25s">
      <div class="shine"></div>
      <div class="eyebrow">New here?</div>
      <h2 style="font-size:2.1rem;margin-top:8px">Create account</h2>
      <p class="lead" style="margin-top:8px">Then paste the licence key from your Gumroad or Etsy receipt to unlock your edition.</p>
      <form id="register">
        <label for="r-email">Email</label><input id="r-email" name="email" type="email" required autocomplete="email">
        <label for="r-pass">Password (at least 8 characters)</label><input id="r-pass" name="password" type="password" minlength="8" required autocomplete="new-password">
        <button class="btn gold" type="submit">Create account &rarr;</button>
      </form>
      <div class="msg" id="msg-register" role="status" aria-live="polite"></div>
    </section>
  </div>
  <div class="rise" style="--d:.4s;display:flex;gap:12px;flex-wrap:wrap;margin-top:28px">
    <span class="card" style="padding:12px 18px;border-radius:999px">Print &amp; pen</span>
    <span class="card" style="padding:12px 18px;border-radius:999px">Browser tracking</span>
    <span class="card" style="padding:12px 18px;border-radius:999px">Saved to your account</span>
  </div>
</main>
"""

LANDING_JS = """
async function post(url, body){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 const j=await r.json().catch(()=>({})); return {ok:r.ok,data:j};}
function bind(id,url,target){document.getElementById(id).addEventListener('submit',async e=>{e.preventDefault();
 const f=new FormData(e.target);const res=await post(url,Object.fromEntries(f));
 const m=document.getElementById(target);
 if(res.ok){location.href='/app';} else {m.className='msg err reveal-msg';m.textContent=res.data.error||'Something went wrong.';}});}
bind('login','/api/login','msg-login'); bind('register','/api/register','msg-register');
document.getElementById('forgot').addEventListener('submit',async e=>{e.preventDefault();
 const res=await post('/api/password/forgot',Object.fromEntries(new FormData(e.target)));
 const m=document.getElementById('msg-forgot');
 m.className=res.ok?'msg ok reveal-msg':'msg err reveal-msg';
 m.textContent=res.ok?res.data.message:(res.data.error||'Something went wrong.');});
"""


def landing_html():
    return _page("Willness · Member area", LANDING_BODY, scripts=LANDING_JS)


APP_EXTRA = """
.hero{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;margin:clamp(8px,2vw,24px) 0 clamp(24px,3vw,40px)}
.hero h1{font-size:clamp(2.4rem,5vw,4.6rem);line-height:1.02}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:clamp(18px,2.2vw,30px)}
.ed{min-height:340px;display:flex;flex-direction:column;justify-content:space-between;color:#fff;border:0}
.ed .tag{font-weight:900;letter-spacing:.16em;text-transform:uppercase;font-size:.75rem;opacity:.9}
.ed h2{font-size:clamp(1.8rem,2.6vw,2.4rem);line-height:1.08;margin-top:10px}
.ed p{opacity:.92;line-height:1.5;margin:12px 0 0}
a.card,a.card *{text-decoration:none !important}
.ed .big{position:absolute;right:-18px;top:-22px;font-size:clamp(7rem,12vw,11rem);opacity:.12;font-family:Fraunces,serif;font-weight:900;pointer-events:none}
.ed .acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}
.v-green{background:linear-gradient(150deg,#3fbf7f 0%,#1c6b46 55%,#0b3524 100%)}
.v-orange{background:linear-gradient(150deg,#ffa23a 0%,#e8771e 50%,#7a2e05 100%)}
.v-red{background:linear-gradient(150deg,#ff5a4f 0%,#c62828 50%,#4a0808 100%)}
.v-gold{background:linear-gradient(150deg,#ffe08a 0%,#ffb62e 40%,#2b2b2b 100%)}
.ed.v-gold{color:#1d1300}
.ed.v-gold .btn.ghost{color:#1d1300;border-color:#1d1300}
.ed.v-gold .btn.ghost:hover{background:#1d1300;color:#ffe08a}
.split{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,1fr);gap:clamp(18px,2.2vw,30px);align-items:stretch}
@media (max-width:900px){.split{grid-template-columns:1fr}}
.qrwrap{display:flex;flex-direction:column;align-items:center;gap:14px;text-align:center}
.qrplate{background:#fff;border-radius:24px;padding:14px;box-shadow:0 20px 40px -18px rgba(255,201,74,.55);transition:transform .4s}
.qrplate img{display:block;width:min(260px,70vw);height:auto;border-radius:12px}
.empty{padding:clamp(24px,3vw,40px);text-align:center}
.empty h2{font-size:2rem}
.logout{background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.45);box-shadow:inset 0 1px 0 rgba(255,255,255,.4);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);border-radius:999px;padding:12px 20px;font:inherit;font-weight:900;cursor:pointer;transition:transform .2s,background .2s,color .2s}
.logout:hover{background:#fff;color:#14111f;transform:translateY(-2px)}
.logout:active{transform:scale(.96)}
.logout:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
.who{font-weight:800;color:var(--mute);margin-right:12px}
.pw-form{display:grid;grid-template-columns:1fr 1fr auto;gap:0 18px;align-items:end}
.pw-form label{margin-top:16px}
.pw-btn{padding-bottom:2px}
.pw-btn .btn{margin-top:0}
@media (max-width:820px){.pw-form{grid-template-columns:1fr}.pw-btn .btn{margin-top:14px;width:100%}}
@media (max-width:600px){.top{justify-content:space-between}.who{margin-right:0;word-break:break-all}}
.forgot{margin-top:16px;border-top:1px solid var(--line);padding-top:12px}
.forgot summary{cursor:pointer;font-weight:900;color:var(--gold);list-style:none}
.forgot summary::-webkit-details-marker{display:none}
.forgot[open] form{margin-top:6px}
"""

APP_BODY = """
<header class="top">
  <div class="brand"><img src="/static/willness-logo.png" alt="Willness 2027">
    <div><div class="tag">Fit Planner 2027</div><div class="muted">My planners</div></div></div>
  <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px"><span class="who" id="who"></span>
    <button class="logout" type="button" onclick="logout()">Sign out</button></div>
</header>
<main>
  <section class="hero rise" style="--d:.05s">
    <div><div class="eyebrow">Your journey</div><h1 style="margin-top:10px">Your planners</h1>
      <p class="lead">Open an edition to tick workouts, prep meals and write notes. Everything saves to your account.</p></div>
  </section>
  <div class="grid" id="list"><div class="card empty rise" style="--d:.1s"><p class="muted">Loading your planners…</p></div></div>
  <div class="split" style="margin-top:clamp(18px,2.2vw,30px)">
    <section class="card tilt rise" style="--d:.2s">
      <div class="shine"></div>
      <div>
        <div class="eyebrow">Add a purchase</div>
        <h2 style="font-size:2rem;margin-top:8px">Unlock an edition</h2>
        <p class="lead">Paste the licence key from your Gumroad receipt and choose the edition you bought.</p>
        <form id="activate">
          <label for="a-ed">Edition</label>
          <select id="a-ed" name="edition">
            <option value="vegetarian">Vegetarian (green)</option><option value="vegan">Vegan (orange)</option>
            <option value="meat">Meat lovers (red)</option><option value="bundle">All-in-One Bundle</option>
          </select>
          <label for="a-key">Licence key</label><input id="a-key" name="license_key" placeholder="XXXX-XXXX-XXXX" required>
          <button class="btn" type="submit">Unlock &rarr;</button>
        </form>
        <div class="msg" id="act-msg" role="status" aria-live="polite"></div>
      </div>
    </section>
    <section class="card tilt rise" style="--d:.3s">
      <div class="shine"></div>
      <div class="qrwrap">
        <div class="eyebrow">Share with a friend</div>
        <div class="qrplate"><img src="/static/share-qr.png" alt="QR code for the Willness app" width="260" height="260"></div>
        <p class="lead">Scan this code on any phone to open the Willness app.</p>
        <button class="btn ghost" type="button" id="copy-link">Copy app link</button>
        <div class="msg" id="copy-msg" role="status" aria-live="polite"></div>
      </div>
    </section>
  </div>
  <section class="card tilt rise" style="--d:.35s;margin-top:clamp(18px,2.2vw,30px)">
    <div class="shine"></div>
    <div class="eyebrow">Account</div>
    <h2 style="font-size:2rem;margin-top:8px">Change password</h2>
    <p class="lead">Enter your current password, then choose a new one (at least 8 characters).</p>
    <form id="password" class="pw-form">
      <div><label for="p-cur">Current password</label><input id="p-cur" name="current_password" type="password" required autocomplete="current-password"></div>
      <div><label for="p-new">New password</label><input id="p-new" name="new_password" type="password" minlength="8" required autocomplete="new-password"></div>
      <div class="pw-btn"><button class="btn" type="submit">Update password &rarr;</button></div>
    </form>
    <div class="msg" id="pw-msg" role="status" aria-live="polite"></div>
  </section>
</main>
"""

APP_JS = """
const EDITIONS={vegetarian:{t:'Vegetarian Edition',d:'Eggs, dairy, legumes and tofu. Workouts, meal prep and tick-and-track.',c:'v-green',n:'G'},
 vegan:{t:'Vegan Edition',d:'Plant-based meals built on pulses, grains and greens.',c:'v-orange',n:'V'},
 meat:{t:'Meat Lovers Edition',d:'High-protein chicken, beef, fish and eggs, season by season.',c:'v-red',n:'M'},
 bundle:{t:'All-in-One Bundle',d:'All three editions in one place. Switch diets any time.',c:'v-gold',n:'★'}};
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
async function load(){
 const me=await (await fetch('/api/me')).json();
 document.getElementById('who').textContent=me.email;
 const list=document.getElementById('list');
 if(!me.editions.length){
   list.innerHTML='<div class="card empty tilt rise" style="--d:.1s;grid-column:1/-1"><div class="shine"></div><div class="eyebrow">Nothing unlocked yet</div><h2 style="margin-top:10px">Add your first edition</h2><p class="lead" style="margin:12px auto 0;max-width:520px">Paste your licence key below. It takes a few seconds.</p></div>';
   return;}
 list.innerHTML=me.editions.map(function(k,i){const e=EDITIONS[k];if(!e)return '';
   const acts=k==='bundle'
     ?'<a class="btn dark" href="/planner/bundle">Open planners</a><a class="btn ghost" href="/download/bundle">Download ZIP</a>'
     :'<a class="btn dark" href="/planner/'+k+'">Open planner</a><a class="btn ghost" href="/download/'+k+'">Download PDF</a>';
   return '<section class="card tilt ed '+e.c+' rise" style="--d:'+(0.1+i*0.08).toFixed(2)+'s">'+
     '<div class="shine"></div><div class="big" aria-hidden="true">'+esc(e.n)+'</div>'+
     '<div><div class="tag">Unlocked</div><h2>'+esc(e.t)+'</h2><p>'+esc(e.d)+'</p></div>'+
     '<div class="acts">'+acts+'</div></section>';}).join('');
 TILT_INIT();
}
var TILT_INIT=function(){ document.querySelectorAll('.tilt').forEach(function(el){ if(el._t) return; el._t=1;
  el.addEventListener('pointermove',function(ev){var r=el.getBoundingClientRect(),px=(ev.clientX-r.left)/r.width,py=(ev.clientY-r.top)/r.height;
    el.style.setProperty('--rx',((py-.5)*-10).toFixed(2)+'deg');el.style.setProperty('--ry',((px-.5)*12).toFixed(2)+'deg');
    el.style.setProperty('--mx',(px*100).toFixed(1)+'%');el.style.setProperty('--my',(py*100).toFixed(1)+'%');});
  el.addEventListener('pointerleave',function(){el.style.setProperty('--rx','0deg');el.style.setProperty('--ry','0deg');});});};
document.getElementById('activate').addEventListener('submit',async function(e){e.preventDefault();
 const body=Object.fromEntries(new FormData(e.target));
 const r=await fetch('/api/activate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 const j=await r.json().catch(()=>({}));const m=document.getElementById('act-msg');
 if(r.ok){m.className='msg ok reveal-msg';m.textContent='Unlocked. Your planner is ready.';e.target.reset();load();}
 else{m.className='msg err reveal-msg';m.textContent=j.error||'Could not unlock.';}});
document.getElementById('copy-link').addEventListener('click',async function(){
 const m=document.getElementById('copy-msg');
 try{await navigator.clipboard.writeText(location.origin+'/');m.className='msg ok reveal-msg';m.textContent='Link copied.';}
 catch(err){m.className='msg err reveal-msg';m.textContent=location.origin+'/';}});
document.getElementById('password').addEventListener('submit',async function(e){e.preventDefault();
 const r=await fetch('/api/password/change',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});
 const j=await r.json().catch(()=>({}));const m=document.getElementById('pw-msg');
 if(r.ok){m.className='msg ok reveal-msg';m.textContent='Password updated.';e.target.reset();}
 else{m.className='msg err reveal-msg';m.textContent=j.error||'Could not update password.';}});
async function logout(){await fetch('/api/logout',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});location.href='/';}
load();
"""


RESET_BODY = """
<header class="top"><div class="brand"><img src="/static/willness-logo.png" alt="Willness 2027">
  <div><div class="tag">Fit Planner 2027</div><div class="muted">Reset password</div></div></div></header>
<main><div style="max-width:560px;margin:clamp(12px,3vw,40px) auto">
  <section class="card tilt rise" style="--d:.05s">
    <div class="shine"></div>
    <div class="eyebrow">Almost there</div>
    <h2 style="font-size:2.2rem;margin-top:8px">Choose a new password</h2>
    <p class="lead">This link works once and expires after 30 minutes.</p>
    <form id="reset">
      <label for="n-pass">New password (at least 8 characters)</label><input id="n-pass" name="new_password" type="password" minlength="8" required autocomplete="new-password">
      <label for="n-conf">Confirm new password</label><input id="n-conf" type="password" minlength="8" required autocomplete="new-password">
      <button class="btn gold" type="submit">Save new password &rarr;</button>
    </form>
    <div class="msg" id="reset-msg" role="status" aria-live="polite"></div>
    <p class="lead" style="margin-top:18px"><a href="/" style="color:var(--gold);font-weight:800">Back to sign in</a></p>
  </section>
</div></main>
"""

RESET_JS = """
document.getElementById('reset').addEventListener('submit',async function(e){e.preventDefault();
 const m=document.getElementById('reset-msg');
 const pass=document.getElementById('n-pass').value, conf=document.getElementById('n-conf').value;
 if(pass!==conf){m.className='msg err reveal-msg';m.textContent='The two passwords do not match.';return;}
 const token=new URLSearchParams(location.search).get('token')||'';
 const r=await fetch('/api/password/reset',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token:token,new_password:pass})});
 const j=await r.json().catch(()=>({}));
 if(r.ok){m.className='msg ok reveal-msg';m.innerHTML='Password saved. <a href="/" style="color:#8ff5b7">Sign in now</a>.';e.target.reset();}
 else{m.className='msg err reveal-msg';m.textContent=j.error||'Could not reset password.';}});
"""


def reset_html():
    return _page("Reset password · Willness", RESET_BODY, extra_css=APP_EXTRA, scripts=RESET_JS)


def app_html():
    return _page("My planners · Willness", APP_BODY, extra_css=APP_EXTRA, scripts=APP_JS)


def bundle_html(editions, planner_editions):
    """editions: EDITIONS map; planner_editions: keys the bundle unlocks."""
    theme = {"vegetarian": "v-green", "vegan": "v-orange", "meat": "v-red"}
    cards = []
    for i, e in enumerate(planner_editions):
        cards.append(
            f'<a class="card tilt ed {theme.get(e, "v-gold")} rise" style="--d:{0.1 + i * 0.1:.1f}s" href="/planner/{e}">'
            '<div class="shine"></div>'
            f'<div class="big" aria-hidden="true">{i + 1}</div>'
            f'<div><div class="tag">Planner {i + 1} of 3</div><h2>{editions[e]["title"]}</h2></div>'
            '<div class="acts"><span class="btn dark">Open planner &rarr;</span></div></a>')
    body = (
        '<header class="top"><div class="brand"><img src="/static/willness-logo.png" alt="Willness 2027">'
        '<div><div class="tag">Fit Planner 2027</div><div class="muted">All-in-One Bundle</div></div></div>'
        '<a class="btn ghost" href="/app" style="margin-top:0">&larr; My planners</a></header>'
        '<main><section class="rise" style="--d:.05s;margin:clamp(8px,2vw,24px) 0 clamp(24px,3vw,40px)">'
        '<div class="eyebrow">Your bundle</div><h1 style="font-size:clamp(2.4rem,5vw,4.6rem);margin-top:10px">Pick a planner</h1>'
        '<p class="lead">Each planner keeps its own ticks, crosses and notes. Your progress saves to your account.</p></section>'
        f'<div class="grid">{"".join(cards)}</div>'
        '<div class="rise" style="--d:.45s;margin-top:28px"><a class="btn gold" href="/download/bundle">Download all three PDFs (ZIP)</a></div>'
        '</main>')
    return _page("All-in-One Bundle · Willness", body, extra_css=APP_EXTRA, scripts="")
