# Configuração do login com Google — YouTube Personalizado

> Documento de manutenção. Descreve por que essa configuração existe,
> o que foi feito passo a passo e onde mexer no futuro.
> **Nenhuma informação sensível está neste documento** — não há senhas,
> segredos (client secret) nem tokens aqui. O client secret nunca deve
> ser copiado para lugar nenhum: o app não usa ele.

## Propósito

O app importa os canais do YouTube em que o usuário está inscrito.
A primeira tentativa foi pelo Google Takeout (exportar `subscriptions.csv`),
mas o Takeout não trouxe a lista de inscrições — só arquivos do próprio
canal do usuário. Por isso a importação passou a ser feita com **login
com Google direto no app**:

1. O usuário toca em **Conectar com Google** (aba Canais).
2. Ele autoriza **somente a leitura das inscrições** do YouTube.
3. O app chama a API do YouTube e importa os canais.
4. O botão **Ressincronizar inscrições** busca de novo depois — canais
   novos entram sozinhos. Canais que o usuário deixou de seguir no
   YouTube **não** são removidos automaticamente.
5. A aba **Importar** (Takeout) foi removida — virou dispensável.

Cada pessoa que usa o app loga com o próprio Gmail e vê as próprias
inscrições. Um só client ID serve para todo mundo.

## O projeto no Google Cloud

- **Projeto:** My YouTube
- **ID do projeto:** `my-youtube-516714`
- **Conta:** flauberjp@gmail.com
- **Onde:** [Google Cloud Console](https://console.cloud.google.com/)
  (abrir com a conta acima e escolher o projeto "My YouTube" no topo)

## O que foi ativado/configurado (passo a passo)

### 1. Criar o projeto

No console, no seletor de projeto no topo → **New Project** →
nome **My YouTube** → **Create**.

### 2. Ativar a API do YouTube

Menu **APIs & Services → Library** → buscar **YouTube Data API v3** →
abrir → **Enable**.

- Custo: **gratuito**. Cota padrão: **10.000 unidades/dia**.
- Cada busca de inscrições (`subscriptions.list`) custa **1 unidade**.
- Se a cota estourar, a API só bloqueia até o dia seguinte — não cobra nada.

### 3. Tela de consentimento OAuth

Menu **APIs & Services → OAuth consent screen** (na interface nova:
**Google Auth Platform → Branding**):

- **User Type:** External
- **App name:** YouTube Personalizado
- **User support email:** flauberjp@gmail.com
- **Developer contact information:** flauberjp@gmail.com

### 4. Público (Audience) — quem pode logar

Menu **Google Auth Platform → Audience**:

- O app está em modo **Testing** (teste).
- Em **Test users**, está adicionado **flauberjp@gmail.com**.
- Enquanto estiver em Testing, **só quem estiver nessa lista consegue
  logar** (limite: 100 usuários de teste). Para adicionar outra pessoa,
  basta incluir o e-mail dela aqui.
- Para liberar para qualquer pessoa do mundo, o Google exige a
  **verificação do app** (processo demorado, pede política de
  privacidade, etc.). Não é necessário para uso pessoal.

### 5. Permissão (Data Access / Scopes)

Menu **Google Auth Platform → Data Access** → **Add or remove scopes**:

- Escopo ativado: `https://www.googleapis.com/auth/youtube.readonly`
  (ler as inscrições do YouTube — só leitura, o app não altera nada
  na conta do usuário).
- O login também pede `openid`, `email` e `profile` (só para mostrar
  nome e e-mail de quem conectou).

### 6. Cliente OAuth (de onde sai o client ID)

Menu **Google Auth Platform → Clients** → **Create OAuth client**:

- **Application type:** Web application
- **Name:** YouTube Personalizado
- **Authorized JavaScript origins:** `https://flauberjp.github.io`
  (o endereço do app publicado — sem isso o login é recusado)
- **Authorized redirect URIs:** vazio (não é usado neste fluxo)

Ao criar, o Google mostra o **Client ID** (termina em
`.apps.googleusercontent.com`) e o **Client Secret**.

- O **Client ID** é um identificador público: ele fica embutido no
  código do app, no arquivo `index.html`, na constante
  `GOOGLE_CLIENT_ID`. Não é segredo.
- O **Client Secret NÃO é usado e NÃO deve ser copiado nem guardado
  em lugar nenhum.**

### 7. Colocar o client ID no app

No arquivo `index.html` (na raiz do repositório), colar o Client ID em:

```js
const GOOGLE_CLIENT_ID = "<o Client ID aqui>";
```

Depois republicar o app (o deploy é automático pelo GitHub Pages).
A versão do app sobe junto (selo no canto superior direito).

### 8. Testar

1. Abrir o app instalado e atualizar para a versão mais recente
   (aviso "Nova versão disponível" → **Atualizar agora**).
2. Aba **Canais** → **Conectar com Google** → logar e autorizar.
   A tela mostra um aviso de "app não verificado" — é normal em modo
   de teste, é só continuar.
3. Resultado esperado na primeira vez: **"0 canais novos importados,
   21 já estavam no app"** (os 21 canais já estavam cadastrados).
4. Para testar o ressincronizar: inscrever-se num canal novo no
   YouTube, voltar ao app e tocar em **Ressincronizar inscrições** —
   o canal novo deve aparecer na lista.

## Como funciona no código (resumo)

- Biblioteca **Google Identity Services** (`accounts.google.com/gsi/client`).
- Fluxo por token: o login devolve um token de acesso, guardado **só no
  navegador do usuário** (`localStorage`, chave `ytp_google_token_v1`).
  Nada vai para servidor nenhum — as chamadas vão direto do navegador
  para `googleapis.com`.
- A importação chama `GET youtube/v3/subscriptions?part=snippet&mine=true`
  (paginada, 50 por vez) e adiciona os canais novos pelo mesmo caminho
  dos canais adicionados manualmente.
- Token expira em ~1 hora; o app tenta renovar silenciosamente. Se
  falhar, pede para conectar de novo.
- **Desconectar** apaga o token local e revoga ele no Google.

## Manutenção — onde mexer

| Preciso... | Onde |
|---|---|
| Adicionar alguém para poder logar | Google Auth Platform → Audience → Test users |
| Ver se a API está ativada / cota usada | APIs & Services → Dashboard / Quotas |
| Ver ou recriar o Client ID | Google Auth Platform → Clients |
| Mudar o endereço do app (origem) | Clients → o cliente → Authorized JavaScript origins |
| Trocar o Client ID no app | `index.html` → `GOOGLE_CLIENT_ID` → republicar |
| Desligar o login | Esvaziar `GOOGLE_CLIENT_ID` (o botão passa a mostrar a mensagem de configuração) |

## Links

- App publicado: https://flauberjp.github.io/youtube-personalizado/
- Repositório: https://github.com/flauberjp/youtube-personalizado
- Google Cloud Console: https://console.cloud.google.com/
- Documentação da API: https://developers.google.com/youtube/v3/docs/subscriptions/list
