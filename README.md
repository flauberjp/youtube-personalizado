# YouTube Personalizado — versão standalone (PWA)

Feed cronológico do YouTube só com os canais inscritos, sem algoritmo. Versão
estática, sem build e sem servidor: só HTML, CSS e JavaScript. Pode ser
hospedada no GitHub Pages e instalada como PWA no telefone.

Esta é a versão corrigida da versão gerada por outra IA: os 21 canais vêm
com os IDs corretos (verificados um por um) e o feed é ordenado por data de
publicação em todos os canais juntos, do mais recente para o mais antigo.

## Correção 2026-12-04 — a sincronização nunca apaga o feed

Um teste ao vivo no site publicado mostrou o feed vazio depois de
sincronizar. A causa: o app dependia de proxies CORS e, quando todos
falhavam, a sincronização reconstruía a lista do zero e gravava o resultado
vazio por cima do cache bom — apagando os 315 vídeos que já estavam lá,
sem mostrar erro nenhum na tela. Corrigido:

- **O botão "Atualizar" não limpa mais o feed.** Os vídeos antigos ficam
  visíveis durante a sincronização e os novos são fundidos a eles.
- **O cache só é substituído/gravado com vídeos de verdade.** Se a
  sincronização terminar com 0 vídeos, a lista antiga e a hora da última
  sincronização são mantidas.
- **Erro visível:** se algum canal falhar, aparece um aviso na tela com
  quantos canais falharam e seus nomes, e o texto "Mostrando os vídeos de
  HH:MM — toque em Atualizar para tentar de novo." A barra de progresso
  mostra "X/21 canais lidos • N falharam • M vídeos carregados".
- **Proxies mortos removidos** (ver a tabela de testes abaixo). Só o
  `api.allorigins.win` devolveu o RSS de verdade nos testes — e ele é
  instável — por isso a proteção do cache é o que realmente protege o
  usuário quando o proxy cai.
- Service worker com cache `yt-personalizado-v2`, para os telefones
  baixarem o código corrigido em vez de servir a versão antiga em cache.

## O que o app faz

- **Feed só dos inscritos, sem algoritmo:** os vídeos vêm dos feeds RSS
  públicos dos canais (`youtube.com/feeds/videos.xml`), ordenados por data
  de publicação, do mais recente para o mais antigo — não agrupados por
  canal nem pela ordem em que cada canal terminou de carregar.
- **21 canais já cadastrados:** TED, Java, BMFVR, Cas and Chary XR, Fatos
  Desconhecidos, Roberto Coviello, ThrillSeeker, Google DeepMind, Lurucas VR,
  Dinheiro Descomplicado, Meta Developers, The Tech Chap, Qualquer Estrada,
  Fireship, Nova Acrópole Brasil, InfoWorld, Boston Dynamics, Porta dos
  Fundos, Kim Kataguiri, Hugh Hou e Google Cloud. Não inclui Grude4J
  Community — nenhum canal de YouTube foi encontrado para essa comunidade.
- **Busca e filtro:** filtrar o feed por texto e por canal.
- **Player fixo:** continua tocando enquanto você rola o feed. Tem
  mini-player (thumb, título e canal), expandir/recolher, anterior,
  play/pausa e próximo.
- **Fila dinâmica:** botão **+ Fila** em cada vídeo, **+ Enfileirar visíveis**
  para jogar todos os vídeos filtrados para a fila de uma vez, reordenar,
  remover, limpar e avanço automático para o próximo quando um vídeo termina.
  A fila fica na aba **Fila**, com contadores nas abas Feed / Canais / Fila.
- **Embed privacy-enhanced:** reprodução via `youtube-nocookie.com`, sem
  cookies de rastreamento. Um anúncio servido pelo YouTube ainda pode
  aparecer ocasionalmente no embed sem login; apenas o **YouTube Premium**
  no próprio YouTube garante zero anúncios.
- **Erro de embed bloqueado:** quando o canal bloqueia a reprodução
  incorporada, aparece um aviso com **Assistir no YouTube** e o app pula
  sozinho para o próximo da fila em ~6 segundos.
- **Importar inscrições:** aba **Importar** com o passo a passo do Google
  Takeout — aceita `subscriptions.csv` e `subscription_manager.xml` (OPML).
  Também dá para adicionar canais um por um na aba **Canais**, colando
  `@handle`, URL ou ID `UC...`, e restaurar os 21 canais padrão.
- **Datas relativas:** "há 2 h", "há 3 d" em cada vídeo.
- **Mini player flutuante (dentro do app):** o botão ⤢ no player solta o
  player como uma janelinha flutuante; arraste pelo próprio botão ⤢ para
  mover para qualquer ponto da tela — a posição fica salva no navegador.
- **Tela de bloqueio:** controles de play/pausa, anterior e próximo via
  Media Session API, com título e canal do vídeo atual.

## Como rodar localmente

Não precisa instalar nada nem rodar build. O service worker só funciona em
`http://`/`https://`, não em `file://`, então sirva a pasta com um servidor
local simples:

```bash
cd youtube-personalizado-standalone
python3 -m http.server 8000
```

Depois abra `http://localhost:8000/` no navegador.

## Instalar como PWA

### Android (Chrome)

1. Abra o site (por exemplo, no GitHub Pages) no Chrome.
2. Toque no menu **⋮** e depois em **Instalar app** ou
   **Adicionar à tela inicial**. O botão **Instalar App** no topo do app
   também aparece quando o navegador oferece a instalação.
3. Confirme. O app abre em tela cheia, como um aplicativo instalado.

### iPhone / iPad (Safari)

1. Abra o site no Safari.
2. Toque em **Compartilhar** e depois em **Adicionar à Tela de Início**.

O ícone é um SVG embutido (sem imagens PNG), então a prévia do ícone pode
ficar genérica em alguns sistemas.

## Sincronização (24 h)

- Na primeira abertura, o app busca os RSS dos 21 canais (4 por vez) e
  mostra uma barra de progresso "X/21 canais · N vídeos carregados".
- Depois, só sincroniza de novo quando passam **24 horas** desde a última
  sincronização — ou quando você toca em **Atualizar**. Com o app aberto,
  ele checa a cada 30 minutos se já passaram 24 h.
- Ao contrário da versão do Muse, **não há atualização no servidor com o
  app fechado**: a sincronização só acontece com a página aberta.
- O feed fica guardado no navegador (localStorage, no máximo 600 vídeos),
  então a abertura seguinte mostra o feed anterior na hora, antes mesmo de
  terminar a nova sincronização. **Uma sincronização falhada nunca apaga
  esse cache** (ver "Correção 2026-12-04" acima): se nenhum canal
  responder, os vídeos antigos continuam na tela e aparece um aviso.

## Limitações que você precisa saber

- **CORS / proxies — testados ao vivo em 2026-12-04** com o RSS do TED
  (`youtube.com/feeds/videos.xml?channel_id=UCAuUUnT6oDeKwE6v1NGQxug`).
  A leitura direta devolve HTTP 200, mas **sem** `Access-Control-Allow-Origin`,
  então o navegador bloqueia por CORS. O app tenta, nesta ordem: direto,
  `api.allorigins.win/raw?url=`, `api.allorigins.win/get?url=` (resposta
  JSON, o XML vem dentro de `contents`), com 9 s por tentativa. Resultados:

  | Proxy | Resultado do teste | Usado? |
  |---|---|---|
  | direto (sem proxy) | HTTP 200, 35 KB, sem header CORS | tentado 1º, falha rápido no navegador |
  | `api.allorigins.win/raw` | funcionou na checagem do navegador; timeout (15 s) 2× nesta VM | sim (instável) |
  | `api.allorigins.win/get` | HTTP 200 uma vez (36 KB em 3,3 s), timeout na repetição | sim (instável) |
  | `corsproxy.io` | 403 — exige API key ("keyless_legacy_url") | **removido** |
  | `api.codetabs.com` | timeout (15 s), 522 na checagem do navegador | **removido** |
  | `api.cors.lol` | 429 Rate limit exceeded | não usado |
  | `corsproxy.com` | 401 Forbidden | não usado |
  | `cors.eu.org` | 403 | não usado |
  | `proxy.cors.sh` | bloqueado sem API key | não usado |
  | `proxy.corsfix.com` | 400, exige Origin de navegador | não usado |
  | `corsproxy.org` | 200, mas devolve a própria página inicial, não o RSS | não usado |

  Conclusão honesta: **só o allorigins devolveu o RSS de verdade, e ele é
  instável** (funciona, depois dá timeout). Por isso a sincronização pode
  falhar mesmo com tudo certo no app — mas, desde a correção de 2026-12-04,
  a falha só mostra um aviso e mantém o feed antigo, em vez de apagar
  tudo. Isso é menos confiável que a versão do Muse, que busca no
  servidor. O service worker nunca intercepta YouTube, Google Video ou
  os proxies.
- **Só neste navegador:** canais, vídeos, fila e última sincronização
  ficam só no `localStorage` deste navegador (`ytp_channels_v2`,
  `ytp_videos_v2`, `ytp_queue_v2`, `ytp_last_sync_v2`). Não há conta nem
  sincronização entre celular e computador — limpar os dados do navegador
  apaga tudo (os 21 canais padrão voltam sozinhos na próxima abertura).
- **Tela desligada:** a fila tenta avançar sozinha e os controles ficam
  na tela de bloqueio (Media Session). Mas reprodução **garantida** com a
  tela desligada é recurso do **YouTube Premium no app oficial do
  YouTube** — no embed, o player pode pausar quando a tela apaga; nesse
  caso, toque em play na tela de bloqueio para retomar. Isso está escrito
  no próprio player, para não prometer o que não depende do app.
- **Mini player sobre outros apps:** o mini player flutuante funciona
  **dentro do app**. Picture-in-Picture do sistema, por cima da tela
  principal e de outros aplicativos, não está disponível para embeds web
  — essa é uma limitação do navegador/YouTube, não do app.
- **Anúncios:** ver o aviso no topo do app — o embed `youtube-nocookie`
  reduz rastreamento, mas não garante zero anúncios.

## Arquivos

- `index.html` — o app inteiro (HTML + CSS + JavaScript, Tailwind via CDN,
  API de iframe do YouTube).
- `manifest.webmanifest` — manifesto PWA (nome, cores, ícones SVG).
- `sw.js` — service worker: network-first para HTML/manifesto (para a
  atualização do GitHub Pages aparecer na hora) e cache do shell do app;
  nunca intercepta YouTube, Google Video ou proxies.
- `README.md` — este arquivo.
- `.gitignore` — só ignora lixo de sistema/editores; não há build nem
  dependências para ignorar.

Todos os arquivos são texto UTF-8, sem binários, para poderem ser
publicados via API do GitHub (snapshot) e hospedados no GitHub Pages.
