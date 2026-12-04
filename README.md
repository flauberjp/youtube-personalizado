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

## Correção 2026-12-04 (2) — rss2json como rota primária + snapshot embutido

Depois da correção anterior, o telefone do usuário continuou mostrando
"não foi possível trazer nada do YouTube". Teste ao vivo na hora
(2026-12-04, RSS do TED): `api.allorigins.win/raw` deu HTTP 500 e
`api.allorigins.win/get` deu timeout (15 s, 0 bytes) — o allorigins estava
fora do ar — enquanto o RSS direto devolvia HTTP 200 com 35.035 bytes.
Ou seja: depender só do allorigins deixa o app sem vídeos sempre que ele
cai. Corrigido:

- **Nova rota primária: `api.rss2json.com`.** Testado ao vivo com TED,
  Java e Fireship: 0,6–2,4 s, HTTP 200, CORS liberado (o header reflete o
  `Origin` do site) e JSON com os vídeos. Limites honestos: o serviço
  gratuito devolve no máximo **10 vídeos por canal** (o RSS direto traz
  15) e tem limite de **120 requisições** (`x-ratelimit-limit`) — 21 canais
  por sincronização cabem, mas se der 429 o app cai para o allorigins.
  Se o rss2json falhar num canal, o app tenta o allorigins (`/get` e
  depois `/raw`) antes de desistir daquele canal.
- **Snapshot embutido (`feed-snapshot.json`).** O feed NUNCA mais fica
  vazio: o arquivo traz os vídeos dos 21 canais gerados com os RSS
  diretos (curl, sem CORS no servidor). Na primeira abertura sem cache,
  o app carrega o snapshot e mostra "Feed de 04/12/2026 — toque em
  Atualizar para buscar os vídeos mais recentes", e depois tenta o sync
  ao vivo por cima dele. Quando o sync ao vivo funciona, os vídeos novos
  são fundidos e a nota do snapshot some. O snapshot nunca faz o
  `LAST_SYNC` avançar — ele não é uma sincronização.
- **Snapshot atual:** gerado em 2026-12-04, **315 vídeos** (15 de cada um
  dos 21 canais), o mais recente de 2026-12-04T13:00:32Z (Porta dos
  Fundos). Para regenerar: `python3 generate-snapshot.py` na pasta do
  app (precisa de `curl` e Python 3; o script está em
  `generate-snapshot.py` e só reescreve `feed-snapshot.json`).
- Service worker com cache `yt-personalizado-v3`, para os telefones
  baixarem o código novo (o snapshot entra no cache do app).

## Login com Google e importação de inscrições (2026-12-04)

> Documento completo de manutenção (projeto, passos, onde mexer):
> [`documentos/configuracao-google-cloud.md`](documentos/configuracao-google-cloud.md)
>
> Publicação do app (liberar o login para qualquer pessoa):
> [`documentos/publicacao-do-aplicativo.md`](documentos/publicacao-do-aplicativo.md)

O Google Takeout não funcionou bem para trazer as inscrições (as
exportações vieram sem o `subscriptions.csv`), então a aba **Importar**
foi removida e substituída por login direto: na aba **Canais**, seção
**Conta Google**, o botão **Conectar com Google** abre o login do Google
dentro do app e pede permissão só para **ler as inscrições do YouTube**
(escopo `youtube.readonly`). O app chama a API do YouTube
(`subscriptions.list`, `mine=true`, paginado) direto do navegador e
importa todos os canais de uma vez. O botão **Ressincronizar inscrições**
refaz a busca depois — quando o usuário se inscrever num canal novo no
YouTube, ele entra sozinho no app na próxima ressincronização.

- **Sem servidor:** não há backend. O token de acesso fica guardado só
  no navegador do usuário (`localStorage`, chave `ytp_google_token_v1`)
  e só é enviado para `googleapis.com`. O botão **Desconectar** apaga o
  token local e revoga o acesso no Google.
- **A ressincronização só adiciona canais.** Canais que o usuário deixou
  de seguir no YouTube continuam no app — ele remove manualmente na aba
  Canais, se quiser.
- **O token expira em 1 hora.** O app tenta renovar silenciosamente
  enquanto a sessão do Google estiver ativa; se não conseguir, pede para
  conectar de novo.
- **Cota da API:** cada página de inscrições custa 1 unidade de cota
  (`subscriptions.list`); a cota padrão é 10.000 unidades/dia — folgada
  para uso pessoal.

### Criar o client ID (falta fazer — sem ele o botão não funciona)

O botão mostra uma mensagem de configuração até `GOOGLE_CLIENT_ID`
(no topo do script principal de `index.html`) receber o ID. Passos
gratuitos, ~10 min, na conta do usuário):

1. Acesse [console.cloud.google.com](https://console.cloud.google.com/)
   e crie um projeto (ex.: "YouTube Personalizado").
2. No menu **APIs e serviços > Biblioteca**, ative a
   **YouTube Data API v3**.
3. Em **APIs e serviços > Tela de consentimento OAuth**: tipo de usuário
   **Externo**, preencha o nome do app e o e-mail. Em **Usuários de
   teste**, adicione o próprio e-mail do usuário
   (flauberjp@gmail.com). App pessoal não precisa de verificação do
   Google — a tela de login vai mostrar um aviso de "app não verificado",
   é só continuar.
4. Em **APIs e serviços > Credenciais > Criar credenciais > ID do
   cliente OAuth**, tipo **Aplicativo da Web**. Em **Origens JavaScript
   autorizadas** adicione `https://flauberjp.github.io`. Não precisa de
   URI de redirecionamento (o app usa o fluxo por token do Google
   Identity Services, sem segredo). Copie o **ID do cliente** gerado.
5. Em `index.html`, cole o ID em `GOOGLE_CLIENT_ID` e publique de novo
   (service worker com cache `yt-personalizado-v12`).

### Como testar (depois do client ID)

1. Abra o app, aba **Canais**, toque em **Conectar com Google** e
   autorize o acesso somente de leitura às inscrições.
2. O app deve mostrar "X canais novos importados, Y já estavam no app"
   — os 21 canais atuais já estão lá, então o esperado é "0 novos, 21
   já estavam" (ou mais, se a conta tiver outros canais).
3. Inscreva-se num canal novo no YouTube, volte ao app e toque em
   **Ressincronizar inscrições** — o canal novo deve aparecer na lista.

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
- **Importar inscrições com login do Google:** na aba **Canais**, seção
  **Conta Google** — botão **Conectar com Google** importa todas as suas
  inscrições do YouTube de uma só vez (só leitura, sem servidor) e o botão
  **Ressincronizar inscrições** busca os canais novos depois. A
  ressincronização só adiciona canais; nada é removido sozinho. A aba
  **Importar** do Google Takeout foi removida. Também dá para adicionar
  canais um por um na aba **Canais**, colando `@handle`, URL ou ID `UC...`,
  e restaurar os 21 canais padrão.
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
2. Logo abaixo do topo do app há sempre uma caixa **"Instalar no
   telefone"** — ela nunca fica escondida. Toque em **Instalar app**
   nela (o botão só fica ativo quando o navegador oferece a
   instalação; se ele estiver desativado, use o passo manual abaixo).
   O botão **Instalar App** no topo do app também aparece quando o
   navegador oferece a instalação.
3. Se o botão estiver desativado, instale manualmente: toque no menu
   **⋮** e depois em **Instalar app** ou **Adicionar à tela inicial**.
4. Confirme. O app abre em tela cheia, como um aplicativo instalado.

A caixa pode ser minimizada com o botão **−** no canto superior
direito dela — ela vira uma barrinha ("Instalar no telefone" + **+**),
sem sumir por completo, e o estado fica salvo no navegador. Quando o
app já está instalado, a caixa some sozinha.

No canto superior direito da tela há um selo triangular vermelho com a
versão do app (por exemplo, **V7**), sempre visível acima de tudo, sem
bloquear nenhum toque — ele serve só para confirmar qual versão está
rodando no telefone.

## Atualização do app instalado

Não precisa reinstalar nada para receber uma versão nova: o app procura
atualização sozinho ao abrir e toda vez que volta para o primeiro plano
(por exemplo, ao trocar de app e voltar). Quando encontra uma versão
mais nova, aparece um aviso na parte de baixo da tela — **"Nova versão
disponível"** — com o botão **Atualizar agora**; tocando nele, o app
aplica a versão nova e recarrega sozinho. Se o aviso não aparecer, o
selo **V7** no canto superior direito confirma qual versão está rodando.
Se ele ainda mostrar a versão antiga depois de voltar ao app, feche o
app por completo (tire dos apps recentes) e abra de novo.

O ícone do app traz a palavra **"My"** em branco e negrito um pouco acima
do triângulo de play, para diferenciar o app do YouTube original.

### iPhone / iPad (Safari)

1. Abra o site no Safari.
2. Toque em **Compartilhar** e depois em **Adicionar à Tela de Início**.

Os ícones agora são arquivos reais (`icon.svg`, `icon-192.png` e
`icon-512.png`, quadrado vermelho com triângulo de play branco), como no
Alongamento a Cada Hora — assim o Chrome oferece a instalação de verdade
do PWA ("Instalar app"), com o ícone vermelho na tela inicial, em vez de
só "Adicionar à tela inicial" (atalho do navegador).

## Sincronização (24 h)

- Na primeira abertura, o app busca os RSS dos 21 canais (4 por vez) e
  mostra uma barra de progresso "X/21 canais · N vídeos carregados".
  Se não há nada em cache, ele primeiro carrega o snapshot embutido
  (`feed-snapshot.json`, 315 vídeos de 2026-12-04) para o feed nunca
  ficar vazio, e depois tenta o sync ao vivo por cima dele.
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

- **CORS / rotas de sync — testadas ao vivo em 2026-12-04 (2)** com o
  RSS do TED (`youtube.com/feeds/videos.xml?channel_id=UCAuUUnT6oDeKwE6v1NGQxug`),
  do Java e do Fireship. A leitura direta devolve HTTP 200, mas **sem**
  `Access-Control-Allow-Origin`, então o navegador bloqueia por CORS.
  O app tenta, por canal e nesta ordem: `api.rss2json.com/v1/api.json`
  (primária), `api.allorigins.win/get?url=` e `api.allorigins.win/raw?url=`
  (fallbacks), com 9 s por tentativa. Resultados:

  | Rota | Resultado do teste | Usado? |
  |---|---|---|
  | `api.rss2json.com` | TED 0,6 s / Java 2,4 s / Fireship 0,6 s, HTTP 200, CORS liberado, 10 vídeos por canal, IDs 10/10 | **sim — primária** |
  | `api.allorigins.win/get` | funcionou 1× (3 s); timeout 12 s nas repetições, em Java e Fireship | sim (fallback, instável) |
  | `api.allorigins.win/raw` | HTTP 500 e timeout 12 s em 2026-12-04 | sim (fallback, fora do ar) |
  | direto (sem proxy) | HTTP 200, 35 KB, sem header CORS | tentado, falha no navegador |
  | Piped (`pipedapi.kavin.rocks`, `adminforge.de`, `leptons.xyz`, `r4fo.com`, `smnz.de`, `drgns.space`) | timeout / 410 Gone / 502 / vazio | não usado |
  | Invidious (`invidious.io`, `yewtu.be`, `inv.nadeko.net`, `iv.datura.network`, `vid.puffyan.us`, `invidious.nerdvpn.de`, `invidious.fdn.fr`) | 404 / 403 / "Endpoint disabled" / 502 / vazio | não usado |
  | `corsproxy.io` | 403 — exige API key ("keyless_legacy_url") | **removido** |
  | `api.codetabs.com` | timeout (15 s), 522 na checagem do navegador | **removido** |
  | `api.cors.lol` | 429 Rate limit exceeded | não usado |

  Conclusão honesta: **o rss2json é hoje a única rota rápida e
  confiável**, mas ele devolve só 10 vídeos por canal e tem limite de
  120 requisições. Se ele e o allorigins caírem ao mesmo tempo, o sync
  falha — mas, desde as correções de 2026-12-04, a falha só mostra um
  aviso e mantém o feed (agora com o snapshot embutido como piso: o feed
  nunca fica vazio na primeira abertura). Isso continua menos confiável
  que a versão do Muse, que busca no servidor. O service worker nunca
  intercepta YouTube, Google Video ou os proxies.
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
- `feed-snapshot.json` — snapshot do feed (315 vídeos, 21 canais,
  gerado em 2026-12-04 com os RSS diretos); o app carrega ele quando não
  há cache, para o feed nunca ficar vazio.
- `generate-snapshot.py` — regenera `feed-snapshot.json` (`python3
  generate-snapshot.py`).
- `manifest.webmanifest` — manifesto PWA (nome, cores, ícones SVG).
- `sw.js` — service worker: network-first para HTML/manifesto (para a
  atualização do GitHub Pages aparecer na hora) e cache do shell do app;
  nunca intercepta YouTube, Google Video ou proxies.
- `README.md` — este arquivo.
- `.gitignore` — só ignora lixo de sistema/editores; não há build nem
  dependências para ignorar.

Todos os arquivos são texto UTF-8, sem binários, para poderem ser
publicados via API do GitHub (snapshot) e hospedados no GitHub Pages.
