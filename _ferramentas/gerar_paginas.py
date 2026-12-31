#!/usr/bin/env python3
"""Gera as paginas por concurso, o calendario, a pagina da GMF, o indice, o 404 e o sitemap
a partir dos dados que ja estao no index.html (const C, const GR) e do concursos.json.
Rodar sempre que mudar preco, link, data ou concurso no index.html:
    python3 _ferramentas/gerar_paginas.py
"""
import json, re, os, html, datetime, shutil
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://mentoriarota144.github.io"
HOJE = datetime.date.today()
e = lambda s: html.escape(str(s), quote=True)
idx = open(f"{RAIZ}/index.html", encoding="utf8").read()
dec = json.JSONDecoder()
C = dec.raw_decode(idx[idx.index("const C = ") + 10:])[0]
GR = dec.raw_decode(idx[idx.index("const GR=") + 9:])[0]
X = json.load(open(f"{RAIZ}/_ferramentas/concursos.json", encoding="utf8"))
P = X["paginas"]
CID = {c["id"]: c for c in C}
falta = [c["id"] for c in C if c["id"] not in P]
if falta: raise SystemExit(f"Faltam dados em concursos.json para: {falta}")
num = lambda p: float(str(p).replace(".", "").replace(",", "."))
din = lambda n: f"{n:.2f}".replace(".", ",")
br = lambda d: "/".join(reversed(d.split("-")))
dias = lambda d: (datetime.date.fromisoformat(d) - HOJE).days if d else None
url = lambda i: f"/concursos/{P[i]['slug']}/"
from urllib.parse import quote
wa = lambda t: "https://wa.me/5584994070345?text=" + quote(t)
def pagar(u, orig):
    """Marca a origem da venda na Hotmart (sck). Outros checkouts ficam como estao."""
    if "pay.hotmart.com" not in u: return u
    return u + ("&" if "?" in u else "?") + "sck=" + orig
def por_un(x):
    """Preco por simulado, so em pacotes que tem apenas simulados."""
    if re.search(r"resum|material|\+ res", x["t"] + x["k"], re.I): return ""
    m = re.search(r"(\d+)\s+simulados", x["t"], re.I)
    return f"Sai a R$ {din(num(x['p'])/int(m[1]))} por simulado" if m else ""
parc = lambda p: f'<small class="parc">ou 12x de R$ {din(num(p)*.10341)} no cartão, com acréscimo</small>' if num(p) >= 39 else ""  # mesmo fator dos checkouts
combo = lambda x: bool(re.match(r"(Recomendado|Combo)", x["k"], re.I))
PROVA = {
 "IDECAN": "O João já passou por essa banca: foi aprovado na GCM Macaíba/RN, prova da IDECAN.",
 "IDIB": "O João conhece essa banca por dentro: 2º lugar na GCM Ceará-Mirim/RN, prova da IDIB, com 29,25 de 30 na redação.",
}
CSS = open(f"{RAIZ}/_ferramentas/pagina.css", encoding="utf8").read()
CSS = re.sub(r"\s*\n\s*", "", re.sub(r"/\*.*?\*/", "", CSS, flags=re.S))
WAI = '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.9-4.45 9.9-9.91A9.85 9.85 0 0 0 12.04 2zm0 18.15h-.01a8.23 8.23 0 0 1-4.19-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.21 8.21 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24a8.2 8.2 0 0 1 8.24 8.25c0 4.54-3.7 8.23-8.24 8.23zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.16.25-.64.81-.79.97-.14.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.02-.38.11-.51.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.13-.56-1.35-.77-1.85-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.14-1.18-.06-.1-.22-.16-.47-.28z"/></svg>'
JS = """<script>(function(){var h=new Date(new Date().toDateString());document.querySelectorAll('[data-prova]').forEach(function(x){var n=Math.round((new Date(x.dataset.prova+'T00:00:00')-h)/864e5);x.innerHTML=n>1?'<b>'+n+'</b> dias para a prova':n===1?'<b>1</b> dia para a prova':n===0?'<b>Hoje</b> é a prova':'Prova realizada'});document.querySelectorAll('[data-fim]').forEach(function(x){if(new Date(x.dataset.fim+'T23:59:59')<new Date())x.textContent='encerradas'});var b=document.querySelector('.barra'),o=document.getElementById('ofertas');if(b&&o&&'IntersectionObserver' in window){new IntersectionObserver(function(s){b.classList.toggle('off',s[0].isIntersecting)}).observe(o)}})();</script>"""
def pixel():
    """Copia o bloco do Pixel da Meta do index.html; sem ID, nao carrega nada."""
    m = re.search(r"<script>\s*/\* Pixel da Meta.*?</script>", idx, re.S)
    return m[0] if m and not re.search(r'PIXEL_ID=""', m[0]) else ""
def pagina(cam, titulo, desc, corpo, img="/og.jpg", ld=None, trilha=None, barra="", robots=""):
    ldj = [x for x in (ld or [])]
    if trilha:
        ldj.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(trilha)]})
    tr = "" if not trilha else '<nav class="tri" aria-label="Você está em"><div class="w">' + " <i>/</i> ".join(
        f'<a href="{u}">{e(n)}</a>' if i < len(trilha) - 1 else f"<span>{e(n)}</span>" for i, (n, u) in enumerate(trilha)) + "</div></nav>"
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">{robots}
<link rel="canonical" href="{BASE}{cam}">
<meta property="og:type" content="website"><meta property="og:url" content="{BASE}{cam}"><meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{BASE}{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="pt_BR"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0b1a33">
<link rel="icon" href="/favicon.ico?v=2" sizes="any"><link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png?v=2"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=2">
<link rel="preload" href="/fonts/bebas-neue.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>{"".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in ldj)}</head><body>
<div class="faixa"></div>
<header class="topo"><div class="w"><a class="logo" href="/"><img src="/img/logo-horizontal-branca.png" alt="Mentoria Rota 144" width="178" height="44"></a><a class="menu" href="/concursos/">Concursos</a><a class="menu" href="/#mentoria">Mentoria</a><a class="menu" href="/#gratis">Grátis</a></div></header>
{tr}<main>{corpo}</main>
<footer><div class="w"><p class="lema">Não é fardo, é farda!</p><p><a href="/">Início</a> · <a href="/concursos/">Todos os concursos</a> · <a href="/calendario-concursos-policiais-2027/">Calendário de provas 2027</a> · <a href="/#gratis">Materiais grátis</a> · <a href="/#caiu">Caiu na prova</a></p><p>Mentoria Rota 144 · Material independente, sem vínculo com os órgãos ou com as bancas. Uso exclusivo do comprador (Lei 9.610/98). Instagram <a href="https://www.instagram.com/mentoriarota144/" target="_blank" rel="noopener">@mentoriarota144</a></p></div></footer>
{barra}{JS}{pixel()}</body></html>"""
    arq = RAIZ + cam + ("index.html" if cam.endswith("/") else "")
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    open(arq, "w", encoding="utf8").write(doc)
def outros(cid):
    c = CID[cid]
    perto = lambda o: (o["g"] != c["g"], o["uf"] != c["uf"], dias(o.get("dt")) or 999)
    L = sorted([o for o in C if o["id"] != cid and (dias(o.get("dt")) is None or dias(o["dt"]) >= 0)], key=perto)[:4]
    return "".join(f'<a class="rel" href="{url(o["id"])}"><img src="/{o["lg"]}" alt="" width="40" height="40" loading="lazy"><span><b>{e(P[o["id"]]["h1"])}</b><small>{e(o["b"].strip() or "Pré-edital")}{" · prova " + br(o["dt"]) if o.get("dt") else ""}</small></span></a>' for o in L)
MENT = '<section class="fx"><div class="w"><h2>Quem estuda com a Rota, chega</h2><p class="sub">Alguns dos aprovados que estudaram com a Rota:</p><ul class="apr"><li><b>Isaac Leandro</b>Polícia Penal de Goiás</li><li><b>Alexandre</b>Polícia Civil do Ceará</li><li><b>Nycolle Martins</b>GM de Maxaranguape/RN</li><li><b>Gessica</b>PM do Maranhão e PM do Piauí</li><li><b>Pedro Jefferson</b>Polícia Penal do RN</li><li><b>Ana Rachel</b>Polícia Penal do RN</li><li><b>Hugo Vinicius</b>Polícia Penal do RN</li><li><b>Kennedy Oliveira</b>GCM Sobral/CE</li><li><b>Sterfany Layse</b>GCM Sobral/CE</li></ul><p>{prova} Hoje são 7 aprovações, de 5101º na PMRN (2023) até a farda.</p><p><a class="lk" href="/#caiu">Veja questões de prova que já estavam no nosso material</a></p></div></section>'
for c in C:
    i, p = c["id"], P[c["id"]]; its = c["items"]; cam = url(i)
    banca = c["b"].strip(); bn = "Instituto AOCP" if banca == "AOCP" else banca
    n = dias(c.get("dt"))
    co = [x for x in its if combo(x)] or []
    av = [x for x in its if x not in co]
    top = co[0] if co else its[0]
    mn, mx = min(num(x["p"]) for x in its), max(num(x["p"]) for x in its)
    am = GR.get(i, [])
    if i in ("nd27",): am = am or [["Resumão", next(x["a"] for x in its if x.get("a"))]]
    if p.get("extra"): am = am + [p["extra"]]
    tem = lambda r: any(re.search(r, x["t"] + " " + x.get("d", ""), re.I) for x in its)
    partes = ["simulados inéditos"] + (["resumão"] if tem("resum") else []) + (["revisão de véspera"] if tem("véspera") else [])
    lista = partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " e " + partes[-1]
    lead = f"{lista[0].upper()+lista[1:]} " + (f"no padrão {'da ' if banca!='IDIB' else 'do '}{bn}" if banca else p.get("sembanca", "com o que é comum às carreiras policiais")) + ", com gabarito comentado." + (" Abra a amostra grátis antes de decidir." if am else "")
    lead = lead.replace("da Instituto", "do Instituto").replace("da IGEDUC", "do IGEDUC").replace("da Cebraspe", "do Cebraspe")
    desc = f"{lista[0].upper()+lista[1:]} para {p['h1'].replace(' 2027','')}" + (f", padrão {bn}" if banca else "") + f". A partir de R$ {din(mn)}" + (f". Prova em {br(c['dt'])}." if c.get("dt") else ".") + (" Amostra grátis em PDF." if am else "")
    fatos = [("Cargo", e(p["cargo"]))]
    if banca: fatos.append(("Banca", e(bn)))
    if c.get("dt"): fatos.append(("Prova", "PCPE 07/03/2027 e Polícia Penal PE 21/03/2027" if i == "alfa" else br(c["dt"])))
    cal = next((r for r in X["calendario"] if r[6] == i), None)
    if cal: fatos.append(("Vagas", e(cal[3])))
    if i == "alfa": fatos.append(("Vagas", "1.200 (PCPE) + 700 (Polícia Penal PE)"))
    if p.get("sal"): fatos.append(("Salário inicial", e(p["sal"])))
    if p.get("insc"): fatos.append(("Inscrições", f'<span{" data-fim=" + chr(34) + p["fim"] + chr(34) if p.get("fim") else ""}>{e(p["insc"])}</span>'))
    if p.get("pesos"): fatos.append(("Peso na nota", e(p["pesos"])))
    o = f"site_{i}"
    def cartao(x, dest):
        un = por_un(x)
        amb = f'<a class="b2" href="/{x["a"]}" target="_blank" rel="noopener" data-free>Ver amostra</a>' if x.get("a") else ""
        eco = f'<small class="eco">Você economiza R$ {din(num(x["o"])-num(x["p"]))}</small>' if x.get("o") else ""
        return f'<article class="of{" d" if dest else ""}"><span class="tg">{e(x["k"])}</span><h3>{e(x["t"])}</h3><p>{e(x["d"])}</p><div class="pr">{f"<s>de R$ {x[chr(111)]}</s>" if x.get("o") else ""}<b>R$ {x["p"]}</b>{parc(x["p"])}{eco}{f"<small>{un}</small>" if un else ""}</div><div class="bt"><a class="b1 buy" href="{pagar(x["u"], o)}" target="_blank" rel="noopener" aria-label="Comprar {e(x["t"])}">Comprar</a>{amb}</div></article>'
    ofs = "".join(cartao(x, k == 0) for k, x in enumerate(co))
    avs = "".join(f'<li><span><b>{e(x["t"])}</b><small>{e(x["d"])}</small></span><span class="p">R$ {x["p"]}</span><a class="b2 buy" href="{pagar(x["u"], o)}" target="_blank" rel="noopener" aria-label="Comprar {e(x["t"])}">Comprar</a></li>' for x in av)
    if avs: avs = (f'<details class="avu"{"" if co else " open"}><summary>Comprar avulso, a partir de R$ {din(min(num(x["p"]) for x in av))}</summary><ul>{avs}</ul></details>')
    ams = "".join(f'<a class="am" href="/{a}" target="_blank" rel="noopener" data-free><small>PDF grátis</small><b>{e(t)}</b><span>Abrir amostra</span></a>' for t, a in am)
    nome = p["h1"].replace(" 2027", "")
    faq = [("Como recebo o material?", "Assim que o pagamento é aprovado, o acesso chega no seu e-mail. No Pix e no cartão a aprovação costuma sair na hora; no boleto, depois da compensação. Nos pacotes com calendário, cada simulado é liberado na data marcada."),
           ("As questões são de provas antigas?", f"Não. São questões inéditas, escritas {'no padrão ' + ('do ' if bn in ('Instituto AOCP','IDIB','IGEDUC','Cebraspe') else 'da ') + bn if banca else 'sobre o núcleo comum das carreiras policiais'}, com gabarito comentado."),
           ("Posso imprimir?", "Pode. O PDF é liberado para impressão e leva os seus dados, porque é de uso exclusivo do comprador.")]
    if len(co) > 0 and av: faq.append(("Vale mais o pacote ou o avulso?", f"Para testar o seu nível, um avulso resolve. Para treinar até a prova, o pacote sai mais barato que a soma dos itens" + (f": de R$ {top['o']} por R$ {top['p']}." if top.get("o") else ".")))
    if p.get("turma"): faq.append((f"Tem mentoria para {nome.split(':')[0]}?", "Tem. A mentoria inclui plano para o edital, metas diárias, simulados e acompanhamento direto no WhatsApp até a prova. Os planos começam em 10x de R$ 96,00 no cartão ou R$ 855 à vista no Pix (3 meses)."))
    fq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)
    conta = f'<p class="ct" data-prova="{c["dt"]}">Prova em {br(c["dt"])}</p>' if c.get("dt") else ""
    msg = f"Olá! Vim pela página {nome} do site e quero saber mais."
    corpo = f"""<section class="hero"><div class="w"><img class="br" src="/{c['lg']}" alt="Brasão: {e(c['n'])}" width="96" height="96"><div><h1>Simulados e materiais para <em>{e(p['h1'])}</em></h1>{conta}<p class="ld">{e(lead)}</p><div class="bt"><a class="b1" href="#ofertas">Ver preços</a>{f'<a class="b2" href="#amostras">Abrir amostra grátis</a>' if am else ''}</div></div></div></section>
<section><div class="w"><h2>O concurso em resumo</h2><dl class="ft">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in fatos)}</dl><p class="nt">Dados conferidos em {X['conferido']}. Datas mudam: confirme sempre no edital oficial.</p></div></section>
<section id="ofertas" class="fx"><div class="w"><h2>Escolha o seu material</h2><div class="gr">{ofs}</div>{avs}<p class="nt">Pagamento por Pix, cartão ou boleto em ambiente seguro.</p></div></section>
{f'<section id="amostras"><div class="w"><h2>Veja antes de comprar</h2><p class="sub">Abre na hora, sem cadastro.</p><div class="gam">{ams}</div></div></section>' if am else ''}
{MENT.replace('{prova}', PROVA.get(banca, 'Quem monta o material é o João Victor, que presta concurso policial até hoje.'))}
<section><div class="w"><div class="zap"><div><h2>{'Quer alguém cobrando você até a prova?' if p.get('turma') else 'Ficou com dúvida?'}</h2><p>{'Na mentoria você recebe o plano montado para este edital, as metas de cada dia e acompanhamento direto com o João. Planos a partir de 10x de R$ 96,00.' if p.get('turma') else 'Fale direto com a gente e tire a dúvida antes de comprar.'}</p></div><a class="b1 esc" href="{wa(msg if not p.get('turma') else f'Olá! Vim pela página {nome} do site e quero saber da mentoria.')}" target="_blank" rel="noopener">{WAI}Falar no WhatsApp</a></div></div></section>
<section><div class="w"><h2>Dúvidas rápidas</h2><div class="fq">{fq}</div></div></section>
<section><div class="w"><h2>Outros concursos</h2><div class="rels">{outros(i)}</div></div></section>"""
    barra = f'<div class="barra"><span><small>{e(top["t"])}</small><b>R$ {top["p"]}</b></span><a class="b1 buy" href="{pagar(top["u"], o)}" target="_blank" rel="noopener">Comprar</a><a class="zp" href="{wa(msg)}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">{WAI}</a></div>'
    og = f"/img/og/{p['slug']}.jpg"
    if not os.path.exists(RAIZ + og): og = "/og.jpg"
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": p["titulo"], "description": desc, "image": BASE + og, "brand": {"@type": "Brand", "name": "Mentoria Rota 144"}, "category": "Material para concurso público", "url": BASE + cam,
           "offers": {"@type": "AggregateOffer", "priceCurrency": "BRL", "lowPrice": f"{mn:.2f}", "highPrice": f"{mx:.2f}", "offerCount": len(its), "availability": "https://schema.org/InStock", "url": BASE + cam}}]
    pagina(cam, p["titulo"] + " | Rota 144", desc, corpo, og, ld, [("Início", "/"), ("Concursos", "/concursos/"), (nome, cam)], barra)
# indice
ativos = sorted(C, key=lambda c: (dias(c.get("dt")) if c.get("dt") else 9999))
cards = lambda L: "".join(f'<a class="rel" href="{url(o["id"])}"><img src="/{o["lg"]}" alt="" width="40" height="40" loading="lazy"><span><b>{e(P[o["id"]]["h1"])}</b><small>{e(o["b"].strip() or "Pré-edital")}{" · prova " + br(o["dt"]) if o.get("dt") else ""} · a partir de R$ {din(min(num(x["p"]) for x in o["items"]))}</small></span></a>' for o in L)
grupos = [(g, (lambda c, g=g: c["g"] == g or (g == "Polícia Civil" and c["id"] == "alfa"))) for g in ("Guarda Municipal", "Polícia Militar", "Polícia Civil", "Polícia Penal", "Bombeiro Militar", "Agente de Trânsito", "Perícia")] + [("Antes do edital", lambda c: c["id"] == "nd27")]
grupos = [(t, f) for t, f in grupos if any(f(c) for c in C)]
gmf = '<a class="rel" href="/concursos/gmf-guarda-municipal-fortaleza/"><img src="/img/gmf.webp" alt="" width="40" height="40" loading="lazy"><span><b>GMF: Guarda Municipal de Fortaleza</b><small>Previsto para 2027 · raio-X grátis</small></span></a>'
corpo = '<section class="hero"><div class="w"><div><h1>Qual é o <em>seu concurso?</em></h1><p class="ld">Simulados inéditos no padrão da banca, resumões e revisões de véspera. Toque no seu concurso para ver preço, amostra grátis e data da prova.</p></div></div></section>' + "".join(f'<section><div class="w"><h2>{t}</h2><div class="rels">{cards([c for c in ativos if f(c)])}{gmf if t.startswith("Antes") else ""}</div></div></section>' for t, f in grupos)
pagina("/concursos/", "Simulados para concursos policiais | Rota 144", "Escolha o seu concurso: simulados inéditos, resumões e revisões de véspera para concursos policiais. Amostra grátis em PDF.", corpo, trilha=[("Início", "/"), ("Concursos", "/concursos/")])
# calendario
lin = "".join(f'<tr><td data-l="Prova"><b>{br(d)}</b></td><td data-l="Concurso">{f"<a href={chr(34)}{url(i)}{chr(34)}>{e(nm)}</a>" if i else e(nm)}</td><td data-l="Banca">{e(b)}</td><td data-l="Vagas">{e(v)}</td><td data-l="Salário inicial">{e(s)}</td><td data-l="Inscrições">{f"<span data-fim={chr(34)}{P[i][chr(102)+chr(105)+chr(109)]}{chr(34)}>{e(ins)}</span>" if i and P[i].get("fim") else e(ins)}</td></tr>' for d, nm, b, v, s, ins, i in X["calendario"] if dias(d) >= 0)
prev = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span><small>{e(r)}</small></li>" for a, b, r in X["previstos"])
corpo = f"""<section class="hero"><div class="w"><div><h1>Calendário de concursos policiais <em>2027</em></h1><p class="ld">As provas já marcadas para o primeiro semestre e os editais que estão no radar, com banca, vagas, salário inicial e prazo de inscrição.</p><div class="bt"><a class="b1" href="/gratis/calendario-de-provas-2027.pdf?v=20261227b" target="_blank" rel="noopener" data-lead data-free>Baixar em PDF, grátis</a></div></div></div></section>
<section><div class="w"><h2>Provas já marcadas</h2><table class="cal"><thead><tr><th>Prova</th><th>Concurso</th><th>Banca</th><th>Vagas</th><th>Salário inicial</th><th>Inscrições</th></tr></thead><tbody>{lin}</tbody></table><p class="nt">Conferido em {X['conferido']}. CR é cadastro de reserva. Datas mudam: confirme sempre no edital oficial e no site da banca.</p></div></section>
<section class="fx"><div class="w"><h2>Editais previstos</h2><ul class="prev">{prev}</ul><p class="nt">Situação levantada em 15/12/2026.</p></div></section>
<section><div class="w"><h2>Como escolher o seu alvo</h2><p>Tenha um concurso principal e um secundário com matérias parecidas. Português, Constitucional, Administrativo, Penal e legislação especial caem em quase todos.</p><p>Do edital até a prova costuma haver de 60 a 90 dias. Sem base, é pouco tempo. Quem começa antes do edital chega na prova já revisando.</p><div class="bt"><a class="b1" href="/concursos/">Ver materiais por concurso</a><a class="b2" href="{url('nd27')}">Estudar antes do edital</a></div></div></section>"""
pagina("/calendario-concursos-policiais-2027/", "Calendário de concursos policiais 2027: datas das provas | Rota 144", "Datas das provas de concursos policiais em 2027, com banca, vagas, salário inicial e prazo de inscrição de cada um.", corpo, trilha=[("Início", "/"), ("Calendário 2027", "/calendario-concursos-policiais-2027/")])
# GMF
cg = "/concursos/gmf-guarda-municipal-fortaleza/"
corpo = f"""<section class="hero"><div class="w"><img class="br" src="/img/gmf.webp" alt="Brasão da Guarda Municipal de Fortaleza" width="96" height="96"><div><h1>Concurso <em>Guarda Municipal de Fortaleza</em>: comece antes do edital</h1><p class="ld">A comissão do concurso já está formada e a prefeitura citou 2027. A turma da Rota 144 para a GMF está aberta, com material 100% próprio.</p><div class="bt"><a class="b1" href="/gratis/raio-x-gmf-fortaleza.pdf" target="_blank" rel="noopener" data-lead data-free>Baixar o raio-X grátis</a><a class="b2" href="{wa('Olá! Vim pela página da GMF no site e quero saber da turma.')}" target="_blank" rel="noopener">Falar da turma</a></div></div></div></section>
<section><div class="w"><h2>O que já se sabe</h2><dl class="ft"><div><dt>Situação</dt><dd>Comissão formada, sem edital publicado</dd></div><div><dt>Banca</dt><dd>A definir (a última foi a IDECAN)</dd></div><div><dt>Último edital</dt><dd>1.000 vagas, nível médio</dd></div><div><dt>Salário no último edital</dt><dd>R$ 3.152,78</dd></div></dl><p class="nt">Situação levantada em 15/12/2026. Acompanhe os canais oficiais da Prefeitura de Fortaleza.</p></div></section>
<section class="fx"><div class="w"><h2>Como foi a última prova</h2><p>Foram 80 questões com 4 alternativas, em 4 horas: 40 de conhecimentos comuns com peso 1 e 40 de conhecimentos específicos com peso 1,5. Ou seja, 60 dos 100 pontos estavam nos específicos.</p><p>O raio-X grátis mostra matéria por matéria o que priorizar e traz um mini simulado de 12 questões com gabarito comentado.</p></div></section>
{MENT.replace('{prova}', PROVA['IDECAN'])}
<section><div class="w"><div class="zap"><div><h2>Turma GMF aberta</h2><p>Plano para o edital, metas diárias, PDF próprio, videoaulas, simulados e acompanhamento direto no WhatsApp.</p></div><a class="b1 esc" href="{wa('Olá! Vim pela página da GMF no site e quero saber da turma.')}" target="_blank" rel="noopener">{WAI}Falar no WhatsApp</a></div></div></section>
<section><div class="w"><h2>Outras Guardas Municipais</h2><div class="rels">{cards([c for c in ativos if c['g']=='Guarda Municipal'])}</div></div></section>"""
pagina(cg, "Concurso Guarda Municipal de Fortaleza (GMF) 2027 | Rota 144", "Concurso GMF Fortaleza: situação do edital, como foi a última prova e raio-X grátis em PDF com mini simulado comentado. Turma aberta na Mentoria Rota 144.", corpo, "/img/og/gmf-guarda-municipal-fortaleza.jpg", None, [("Início", "/"), ("Concursos", "/concursos/"), ("GMF Fortaleza", cg)])
# 404
pagina("/404.html", "Página não encontrada | Rota 144", "Essa página mudou de lugar. Encontre aqui o seu concurso.", f'<section class="hero"><div class="w"><div><h1>Essa página <em>saiu da rota</em></h1><p class="ld">O link mudou ou a prova já passou. Escolha o seu concurso aqui embaixo ou volte para o início.</p><div class="bt"><a class="b1" href="/">Ir para o início</a></div></div></div></section><section><div class="w"><div class="rels">{cards(ativos)}</div></div></section>', robots='<meta name="robots" content="noindex">')
# links e atributos no index.html
sl = json.dumps({**{i: P[i]["slug"] for i in P if i in CID}}, ensure_ascii=False)
novo = re.sub(r"const SLUG=\{.*?\};", lambda m: f"const SLUG={sl};", idx, count=1)
rod = "<!--PAGINAS-->" + " · ".join(f'<a href="{url(c["id"])}">{e(P[c["id"]]["h1"])}</a>' for c in ativos) + f' · <a href="{cg}">GMF Fortaleza</a> · <a href="/calendario-concursos-policiais-2027/">Calendário de provas 2027</a><!--/PAGINAS-->'
novo = re.sub(r"<!--PAGINAS-->.*?<!--/PAGINAS-->", lambda m: rod, novo, count=1, flags=re.S)
if novo != idx: open(f"{RAIZ}/index.html", "w", encoding="utf8").write(novo)
# remove paginas de concursos que sairam da loja (o 404 orienta quem chegar)
vivos = {P[c["id"]]["slug"] for c in C} | {"gmf-guarda-municipal-fortaleza"}
for d in os.listdir(f"{RAIZ}/concursos"):
    if os.path.isdir(f"{RAIZ}/concursos/{d}") and d not in vivos: shutil.rmtree(f"{RAIZ}/concursos/{d}"); print("removida:", d)
us = ["/", "/concursos/", "/calendario-concursos-policiais-2027/", cg] + [url(c["id"]) for c in ativos] + ["/como-funciona-a-mentoria-rota144.pdf"]
open(f"{RAIZ}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{HOJE}</lastmod></url>\n" for u in us) + "</urlset>\n")
print(len(C), "concursos;", len(us), "enderecos no sitemap")
