# Publicação do aplicativo — liberar o login do Google para qualquer pessoa

> Documento de manutenção: como o aplicativo OAuth foi publicado no Google
> Cloud para que qualquer pessoa consiga entrar com a conta Google.
> Sem nenhuma informação sensível: sem Client Secret, sem tokens, sem o
> valor do Client ID (ele fica só no `index.html`, configurado como
> `GOOGLE_CLIENT_ID`).

## Por que foi preciso publicar

Quando o login com Google foi criado, o aplicativo OAuth ficou em modo de
**Teste** no Google Cloud. Nesse modo, só as pessoas adicionadas como
**usuários de teste** conseguiam entrar — qualquer outra pessoa via um erro
de acesso. Além disso, em modo de Teste o login expira a cada 7 dias e a
pessoa precisa entrar de novo.

Publicar o aplicativo (mudar de Teste para **Produção**) resolve os dois
problemas: qualquer pessoa com conta Google consegue entrar, e o login não
expira mais a cada 7 dias.

## O que foi definido no Google Cloud (GCP)

Projeto: **My YouTube** (id `my-youtube-516714`), no
[Google Cloud Console](https://console.cloud.google.com/). Caminho:
**APIs e serviços → Tela de consentimento OAuth**.

### 1. Branding (marca do aplicativo)

Na tela de consentimento, seção de branding, foram definidos:

- **Nome do aplicativo:** YouTube Personalizado
- **Logotipo:** a imagem do app (quadrado vermelho com "My" e o play)
- **E-mail de suporte:** flauberjp@gmail.com
- **Página inicial do aplicativo:** https://flauberjp.github.io/youtube-personalizado/
- **Link da política de privacidade:** https://flauberjp.github.io/youtube-personalizado/privacidade.html
- **Link dos termos de serviço:** https://flauberjp.github.io/youtube-personalizado/termos.html

### 2. As páginas de privacidade e termos

O Google exige que os links de privacidade e termos sejam páginas públicas
do próprio site do aplicativo. Por isso foram criadas duas páginas no
repositório, publicadas junto com o app no GitHub Pages:

- `privacidade.html` — diz o que o app acessa (só a lista de inscrições do
  YouTube, permissão `youtube.readonly`, e os dados básicos do perfil),
  que o app não tem servidor próprio, que o token fica só no navegador da
  pessoa e como revogar o acesso.
- `termos.html` — diz que o app é gratuito e oferecido "como está", e que
  não é afiliado, patrocinado ou endossado pelo Google LLC ou pelo
  YouTube.

A página inicial é o próprio app.

### 3. Publicar o aplicativo (Público-alvo → Publicar)

Na seção **Público-alvo** da tela de consentimento, o status de publicação
estava em **Teste**. O botão **Publicar aplicativo** muda o status para
**Produção**. O Google mostra um alerta de que o app usa um escopo sensível
(`youtube.readonly`) e precisa de verificação — publicar mesmo assim é
permitido; a verificação é o passo 2, abaixo.

## O que muda para quem usa o app

- **Nenhuma mudança no código:** o mesmo Client ID (`GOOGLE_CLIENT_ID`
  no `index.html`) serve para todos os usuários. Cada pessoa entra com a
  própria conta Google e vê as **próprias** inscrições.
- **Qualquer pessoa pode entrar:** basta abrir o app, ir na aba Canais e
  tocar em **Conectar com Google**.
- **Login não expira em 7 dias:** em Produção, o acesso dura até a pessoa
  desconectar ou revogar a permissão na conta Google.
- **Aviso de "app não verificado":** até a verificação do Google (passo 2)
  ser concluída, quem entrar pela primeira vez vê uma tela de aviso do
  Google dizendo que o app não foi verificado. É só tocar em "Avançado" e
  "Acessar" para continuar. O aviso não impede o uso.

## Passo 2 (pendente): verificação do Google

Para tirar o aviso de "app não verificado", é preciso pedir a verificação
do aplicativo OAuth ao Google. O Google pede, entre outras coisas, a
política de privacidade (já publicada) e um vídeo demonstrando o fluxo de
login e como o app usa os dados do YouTube. Esse passo ainda não foi feito.

## Status

- **2026-12-04:** branding configurado e páginas de privacidade e termos
  publicadas no GitHub Pages. Publicação do aplicativo no console em
  andamento — atualizar esta linha quando o botão **Publicar aplicativo**
  for confirmado.

## Links

- Configuração original do Google Cloud (projeto, API, escopos, cliente
  OAuth): [`configuracao-google-cloud.md`](configuracao-google-cloud.md)
- App publicado: https://flauberjp.github.io/youtube-personalizado/
