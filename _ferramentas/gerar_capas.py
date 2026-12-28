#!/usr/bin/env python3
"""Capas 1200x630 de compartilhamento (WhatsApp, Instagram, Google), uma por concurso. Precisa de playwright + Chrome."""
import json, os, base64, io, html
from PIL import Image
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
h=open(f"{R}/index.html",encoding="utf8").read()
C=json.JSONDecoder().raw_decode(h[h.index("const C = ")+10:])[0]
P=json.load(open(f"{R}/_ferramentas/concursos.json",encoding="utf8"))["paginas"]
uri=lambda f,m:f"data:{m};base64,"+base64.b64encode(open(f"{R}/{f}","rb").read()).decode()
GR=json.JSONDecoder().raw_decode(h[h.index("const GR=")+9:])[0]
def sub(c):
    v=["Simulados inéditos"]+(["resumão"] if any("resum" in (x["t"]+x["d"]).lower() for x in c["items"]) else [])+(["amostra grátis"] if c["id"] in GR or any(x.get("a") for x in c["items"]) else [])
    return v[0]+" com gabarito comentado" if len(v)==1 else ", ".join(v[:-1])+" e "+v[-1]
L=[(P[c["id"]]["slug"],P[c["id"]]["h1"],c["b"].strip().replace("AOCP","Instituto AOCP"),c.get("dt"),c["lg"],sub(c)) for c in C]
L.append(("gmf-guarda-municipal-fortaleza","Guarda Municipal de Fortaleza","Previsto para 2027",None,"img/gmf.webp","Raio-X grátis e turma aberta"))
os.makedirs(f"{R}/img/og",exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get("CHROME","/usr/bin/google-chrome")); g=b.new_page(viewport={"width":1200,"height":630})
    for slug,n,ba,dt,lg,sub in L:
        d=("Prova "+"/".join(reversed(dt.split("-")))) if dt else ""
        g.set_content(f"""<style>@font-face{{font-family:B;src:url({uri('fonts/bebas-neue.woff2','font/woff2')})}}@font-face{{font-family:I;src:url({uri('fonts/inter.woff2','font/woff2')});font-weight:100 900}}
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:#0b1a33;color:#fff;font-family:I;display:grid;grid-template-columns:280px 1fr;align-items:center;padding:0 70px 0 60px;gap:50px;position:relative}}
i{{position:absolute;inset:0 0 auto;height:22px;background:repeating-linear-gradient(-45deg,#ffc400 0 26px,#0b1a33 26px 52px)}}
.b{{width:250px;height:250px;justify-self:center;object-fit:contain}}h1{{font:400 92px/.98 B;margin:0 0 18px;text-wrap:balance}}p{{font-size:32px;font-weight:600;margin:0;color:#dbe4f4}}
.m{{display:inline-block;background:#ffc400;color:#0b1a33;font-weight:800;font-size:30px;padding:8px 18px;border-radius:6px;margin-bottom:24px}}.l{{position:absolute;right:60px;bottom:38px;height:52px}}</style>
<i></i><img class=b src="{uri(lg,'image/webp' if lg.endswith('webp') else 'image/png')}"><div>{f'<span class=m>{html.escape(" · ".join(x for x in (ba,d) if x))}</span>' if ba or d else ''}<h1>{html.escape(n)}</h1><p>{sub}</p></div><img class=l src="{uri('img/logo-horizontal-branca.png','image/png')}">""")
        g.wait_for_timeout(150)
        Image.open(io.BytesIO(g.screenshot())).convert("RGB").save(f"{R}/img/og/{slug}.jpg",quality=82,optimize=True,progressive=True)
    b.close()
print(len(L),"capas")
