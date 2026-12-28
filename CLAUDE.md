# Site da Mentoria Rota 144

- `index.html` é a fonte dos dados: `const C` (concursos, preços, links), `const GR` (amostras) e `const T` (turmas). Edite ali.
- `_ferramentas/concursos.json` guarda o que só as páginas por concurso usam: endereço (slug), salário, prazo de inscrição, calendário 2027 e editais previstos.
- Depois de mudar preço, link, data, amostra ou concurso, rode `python3 _ferramentas/gerar_paginas.py`. Ele refaz `/concursos/*`, o calendário, a 404, o sitemap e os links do rodapé. Sem isso, a página do concurso fica com preço ou data antiga.
- Concurso novo: inclua em `const C` e em `concursos.json` e rode também `python3 _ferramentas/gerar_capas.py` (capa que aparece no WhatsApp).
- Não edite à mão os arquivos dentro de `/concursos/`.
- Links da Hotmart saem com `?sck=site_<concurso>` para a venda aparecer com a origem no relatório.
- O campo `g` do concurso precisa ser um dos nomes da lista `ORD`, senão ele some da lista por cargo.
- Data mudou: atualize também `gratis/calendario-de-provas-2027.pdf`.
- `google1fbfe37a0c1acc75.html` verifica o site no Google Search Console: não apagar.
