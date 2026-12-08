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
    dirs = f'<a class="btn ghost" href="https://www.google.com/maps/search/?api=1&query={q}">Get directions</a>' if addr else ""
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
.hero:after{{content:"";position:absolute;right:-120px;top:-120px;width:420px;height:420px;border-radius:50%;background:var(--a);opacity:.25}}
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
<div class="demo">Sample design made by Cleanrow Studio for {e(name)}. Not the official website, and not affiliated with the business. <a href="mailto:claudekorb@gmail.com">Questions?</a></div>
<header><div class="in"><a class="logo" href="#"><svg viewBox="0 0 24 24"><path d="{t['icon']}"/></svg>{e(name)}</a>
<nav><a href="#services">Services</a><a href="#about">About</a><a href="#visit">Hours &amp; location</a></nav></div></header>
<div class="hero"><div class="in"><h1>{e(spec.get("headline", name))}</h1><p>{e(spec.get("intro",""))}</p>{call}{dirs}</div></div>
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
