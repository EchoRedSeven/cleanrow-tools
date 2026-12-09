#!/usr/bin/env python3
"""Build a one-page demo site for a local business from a JSON spec.
Usage: python3 build_demo.py spec.json out_dir
Only facts from the business's public listing go in the spec. No reviews are
invented, no photos are copied: visuals are CSS/SVG only. Every demo carries a
"sample design" banner and noindex so it is never mistaken for the real site.
"""
import json, sys, os, html, urllib.parse

THEMES = {
  "trades":  dict(a="#c2410c", b="#1c1917", soft="#fff7ed", font="'Segoe UI',system-ui,sans-serif", icon="M3 21h18M6 21V10l6-5 6 5v11M10 21v-6h4v6"),
  "food":    dict(a="#b91c1c", b="#27150f", soft="#fef2f2", font="Georgia,'Times New Roman',serif", icon="M7 3v8a2 2 0 0 0 4 0V3M9 11v10M17 3c-2 2-2 6 0 8v10"),
  "beauty":  dict(a="#9d4edd", b="#2a1638", soft="#f8f0ff", font="'Palatino Linotype',Palatino,Georgia,serif", icon="M6 3l6 9 6-9M12 12v9M8 21h8"),
  "auto":    dict(a="#2563eb", b="#0f172a", soft="#eff6ff", font="'Segoe UI',system-ui,sans-serif", icon="M5 17h14l-1.5-6h-11zM7 17v2M17 17v2M8 11l1.5-4h5L16 11"),
  "outdoor": dict(a="#15803d", b="#14231a", soft="#f0fdf4", font="'Segoe UI',system-ui,sans-serif", icon="M12 3l7 12H5zM12 15v6"),
  "pro":     dict(a="#0f766e", b="#112321", soft="#f0fdfa", font="'Segoe UI',system-ui,sans-serif", icon="M4 7h16v12H4zM9 7V5h6v2"),
}

ART = {
 "truck": '<svg viewBox="0 0 400 300" aria-hidden="true"><ellipse cx="200" cy="248" rx="170" ry="14" fill="#000" opacity=".25"/><rect x="40" y="95" width="230" height="135" rx="14" fill="#fff"/><path d="M270 135 h55 l35 45 v50 h-90z" fill="#fff"/><path d="M282 145 h38 l25 33 h-63z" fill="#93c5fd"/><rect x="62" y="115" width="150" height="60" rx="6" fill="#1f2937"/><path d="M55 115 h170 l-12 -28 h-146z" fill="#f59e0b"/><g fill="#fde68a"><circle cx="90" cy="145" r="10"/><circle cx="130" cy="150" r="8"/><circle cx="170" cy="143" r="11"/></g><rect x="40" y="185" width="230" height="10" fill="#b91c1c"/><circle cx="100" cy="232" r="24" fill="#1f2937" stroke="#fff" stroke-width="7"/><circle cx="300" cy="232" r="24" fill="#1f2937" stroke="#fff" stroke-width="7"/></svg>',
 "outdoor": '<svg viewBox="0 0 400 300" aria-hidden="true"><circle cx="300" cy="80" r="44" fill="#fde68a"/><path d="M0 210 Q100 150 200 200 T400 180 V300 H0Z" fill="#22c55e" opacity=".55"/><path d="M0 240 Q120 190 240 235 T400 220 V300 H0Z" fill="#16a34a"/><rect x="70" y="150" width="90" height="70" fill="#fff" opacity=".92"/><path d="M60 155 L115 115 L170 155Z" fill="#fef3c7"/><rect x="104" y="180" width="22" height="40" fill="#15803d"/><g fill="#14532d"><path d="M250 235 l12-60 12 60z"/><path d="M285 240 l15-80 15 80z"/><path d="M330 236 l10-50 10 50z"/></g></svg>',
 "food": '<svg viewBox="0 0 400 300" aria-hidden="true"><ellipse cx="200" cy="250" rx="150" ry="22" fill="#000" opacity=".18"/><path d="M110 130 h130 v70 a45 45 0 0 1-45 45 h-40 a45 45 0 0 1-45-45z" fill="#fff"/><path d="M240 150 h20 a25 25 0 0 1 0 50 h-22" fill="none" stroke="#fff" stroke-width="12"/><path d="M140 110 q-10-20 5-40 M175 110 q-10-25 5-50 M210 110 q-10-20 5-40" stroke="#fecaca" stroke-width="7" fill="none" stroke-linecap="round"/><ellipse cx="315" cy="230" rx="55" ry="26" fill="#f59e0b"/><path d="M280 222 q35-22 70 0" stroke="#b45309" stroke-width="5" fill="none"/></svg>',
 "beauty": '<svg viewBox="0 0 400 300" aria-hidden="true"><circle cx="200" cy="150" r="110" fill="#fff" opacity=".12"/><circle cx="160" cy="205" r="26" fill="none" stroke="#fff" stroke-width="10"/><circle cx="240" cy="205" r="26" fill="none" stroke="#fff" stroke-width="10"/><path d="M175 185 L265 60 M225 185 L135 60" stroke="#fff" stroke-width="12" stroke-linecap="round"/><rect x="290" y="70" width="22" height="160" rx="6" fill="#e9d5ff"/><g stroke="#2a1638" stroke-width="4">' + "".join(f'<path d="M290 {85+i*14} h12"/>' for i in range(10)) + '</g></svg>',
 "auto": '<svg viewBox="0 0 400 300" aria-hidden="true"><ellipse cx="200" cy="245" rx="160" ry="16" fill="#000" opacity=".25"/><path d="M60 210 v-35 q0-15 15-18 l50-10 35-40 h95 l45 45 q35 5 40 25 v33z" fill="#fff"/><path d="M168 117 h70 l35 38 h-130z" fill="#93c5fd"/><circle cx="120" cy="215" r="30" fill="#0f172a" stroke="#fff" stroke-width="8"/><circle cx="290" cy="215" r="30" fill="#0f172a" stroke="#fff" stroke-width="8"/><rect x="320" y="172" width="18" height="10" rx="3" fill="#fde68a"/></svg>',
 "trades": '<svg viewBox="0 0 400 300" aria-hidden="true"><path d="M90 250 V140 L200 60 L310 140 V250Z" fill="#fff" opacity=".95"/><rect x="175" y="180" width="50" height="70" fill="#c2410c"/><rect x="115" y="150" width="40" height="35" fill="#fed7aa"/><rect x="245" y="150" width="40" height="35" fill="#fed7aa"/><path d="M300 60 l40 40 -15 15 -40-40z M285 75 l-60 60" stroke="#fdba74" stroke-width="12" stroke-linecap="round"/></svg>',
 "pro": '<svg viewBox="0 0 400 300" aria-hidden="true"><rect x="90" y="70" width="220" height="160" rx="16" fill="#fff"/><rect x="115" y="100" width="120" height="14" rx="7" fill="#99f6e4"/><rect x="115" y="130" width="170" height="10" rx="5" fill="#e2e8f0"/><rect x="115" y="150" width="150" height="10" rx="5" fill="#e2e8f0"/><rect x="115" y="185" width="80" height="26" rx="8" fill="#0f766e"/></svg>',
}

e = lambda s: html.escape(str(s), quote=True)

def build(spec):
    t = THEMES[spec.get("theme", "pro")]
    name, town = spec["name"], spec.get("town", "")
    phone = spec.get("phone", ""); tel = "".join(c for c in phone if c.isdigit())
    addr = spec.get("address", "")
    q = urllib.parse.quote_plus(f"{name} {addr}".strip())
    services = "".join(f'<div class="svc"><h3>{e(s["title"])}</h3><p>{e(s.get("text",""))}</p></div>' for s in spec.get("services", []))
    hours = "".join(f"<tr><td>{e(d)}</td><td>{e(h)}</td></tr>" for d, h in spec.get("hours", []))
    why = "".join(f"<li>{e(w)}</li>" for w in spec.get("why", []))
    areas = e(spec.get("service_area", ""))
    call = f'<a class="btn" href="tel:{tel}">Call {e(phone)}</a>' if tel else ""
    be = spec.get("book_email","")
    if be:
        call = (call or "") + f'<a class="btn" href="mailto:{e(be)}?subject=Booking%20inquiry">Book us for your event</a>'
    dirs = f'<a class="btn ghost" href="https://www.google.com/maps/search/?api=1&query={q}">Get directions</a>' if addr else ""
    if spec.get("example"):
        banner = f'Example design by <a href="../../">Lakeside Sites</a>. {e(name)} is a made-up business and the phone number is fictional.'
    else:
        banner = f'Sample design made by <a href="/">Lakeside Sites</a> for {e(name)}. Not the official website, and not affiliated with the business. <a href="mailto:lakesidesites@proton.me">Questions?</a>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{e(name)} | {e(spec.get("tagline",""))} (sample design)</title>
<style>
:root{{--a:{t['a']};--b:{t['b']};--soft:{t['soft']}}}
*{{box-sizing:border-box}}body{{margin:0;font-family:{t['font']};color:#1f2328;line-height:1.6;background:#fff}}
.demo{{background:#111;color:#fff;font:13px/1.4 system-ui,sans-serif;text-align:center;padding:8px 12px}}
.demo a{{color:#9ee}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #eee;z-index:5}}
.in{{max-width:1040px;margin:0 auto;padding:0 20px}}
header .in{{display:flex;align-items:center;justify-content:space-between;height:64px}}
.logo{{display:flex;gap:10px;align-items:center;font-weight:700;font-size:1.15rem;color:var(--b);text-decoration:none}}
.logo svg{{width:30px;height:30px;stroke:var(--a);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
nav a{{margin-left:18px;color:#444;text-decoration:none;font-size:.95rem}}
@media(max-width:640px){{nav{{display:none}}}}
.hero{{background:linear-gradient(135deg,var(--b),color-mix(in srgb,var(--b) 70%,var(--a)));color:#fff;padding:84px 0 76px;position:relative;overflow:hidden}}
.hero:after{{z-index:0;content:"";position:absolute;right:-120px;top:-120px;width:420px;height:420px;border-radius:50%;background:var(--a);opacity:.25}}
.herogrid{{display:grid;grid-template-columns:1.3fr 1fr;gap:30px;align-items:center;position:relative;z-index:1}}.art svg{{width:100%;height:auto;display:block}}@media(max-width:760px){{.herogrid{{grid-template-columns:1fr}}.art{{max-width:300px}}}}
.hero h1{{font-size:clamp(2rem,5vw,3.2rem);line-height:1.1;margin:0 0 14px;max-width:720px}}
.hero p{{font-size:1.15rem;max-width:620px;opacity:.92;margin:0 0 26px}}
.btn{{display:inline-block;background:var(--a);color:#fff;padding:13px 22px;border-radius:8px;text-decoration:none;font-weight:600;margin:0 10px 10px 0;font-family:system-ui,sans-serif}}
.btn.ghost{{background:transparent;border:2px solid rgba(255,255,255,.7)}}
section{{padding:64px 0}}h2{{font-size:1.9rem;margin:0 0 8px;color:var(--b)}}.sub{{color:#5b636b;margin:0 0 30px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px}}
.svc{{background:var(--soft);border-radius:12px;padding:22px;border-top:4px solid var(--a)}}.svc h3{{margin:0 0 6px;color:var(--b)}}.svc p{{margin:0;color:#444}}
.alt{{background:#fafafa}}
.two{{display:grid;grid-template-columns:1.2fr 1fr;gap:40px}}@media(max-width:760px){{.two{{grid-template-columns:1fr}}}}
ul.why{{padding:0;list-style:none}}ul.why li{{padding:8px 0 8px 30px;position:relative}}
ul.why li:before{{content:"✓";position:absolute;left:0;color:var(--a);font-weight:700}}
table{{border-collapse:collapse;width:100%}}td{{padding:8px 0;border-bottom:1px solid #eee}}td:last-child{{text-align:right}}
.map{{width:100%;height:300px;border:0;border-radius:12px;margin-top:16px}}
.cta{{background:var(--a);color:#fff;text-align:center}}.cta h2{{color:#fff}}.cta .btn{{background:#fff;color:var(--a)}}
footer{{background:var(--b);color:#cfd3d6;padding:28px 0;font-size:.9rem}}
</style></head><body>
<div class="demo">{banner}</div>
<header><div class="in"><a class="logo" href="#"><svg viewBox="0 0 24 24"><path d="{t['icon']}"/></svg>{e(name)}</a>
<nav><a href="#services">Services</a><a href="#about">About</a><a href="#visit">Hours &amp; location</a></nav></div></header>
<div class="hero"><div class="in herogrid"><div><h1>{e(spec.get("headline", name))}</h1><p>{e(spec.get("intro",""))}</p>{call}{dirs}</div><div class="art">{ART.get(spec.get("art",spec.get("theme","pro")),ART["pro"])}</div></div></div>
<section id="services"><div class="in"><h2>{e(spec.get("services_title","What we do"))}</h2><p class="sub">{e(spec.get("services_sub",""))}</p><div class="grid">{services}</div></div></section>
<section id="about" class="alt"><div class="in two"><div><h2>About {e(name)}</h2><p>{e(spec.get("about",""))}</p></div>
<div><h2 style="font-size:1.3rem">Why folks choose us</h2><ul class="why">{why}</ul></div></div></section>
<section id="visit"><div class="in two"><div><h2>Hours &amp; location</h2><p class="sub">{e(addr)}{(' · Serving ' + areas) if areas else ''}</p><table>{hours}</table></div>
<div>{('<iframe class="map" loading="lazy" src="https://maps.google.com/maps?q=' + q + '&output=embed"></iframe>') if addr else ''}</div></div></section>
<section class="cta"><div class="in"><h2>{e(spec.get("cta","Ready when you are"))}</h2><p>{e(spec.get("cta_sub",""))}</p>{call}</div></section>
<footer><div class="in">© {e(name)}{(' · ' + e(town)) if town else ''} · {e(phone)}</div></footer>
</body></html>"""

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w").write(build(spec))
    print("wrote", out)
