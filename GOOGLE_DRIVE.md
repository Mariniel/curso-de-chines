# Publicar o site e ativar o "Entrar com Google"

Este guia faz duas coisas:

1. coloca o site no ar, de graça, no **GitHub Pages**, em `https://mariniel.github.io/curso-de-chines/`;
2. ativa o botão **Entrar com Google**, que salva o progresso de cada pessoa no **Google Drive dela mesma**.

Tudo aqui é gratuito. Não precisa de cartão de crédito nem de período de teste: o Google Cloud cobra por servidores e máquinas, mas criar um projeto, um "ID do cliente" OAuth e usar a API do Google Drive não custa nada. Cada usuário usa a própria cota do próprio Drive, e o arquivo de progresso tem poucos KB.

> Se você pular a parte 2, o site funciona do mesmo jeito: o botão do Google simplesmente não aparece e o progresso fica salvo só no navegador (com Exportar/Importar para backup).

---

## Parte 1. Ligar o GitHub Pages (2 minutos)

1. Abra o repositório no GitHub e vá em **Settings → Pages** (link direto: <https://github.com/Mariniel/curso-de-chines/settings/pages>).
2. Em **Build and deployment → Source**, escolha **Deploy from a branch**.
3. Em **Branch**, escolha **main** e a pasta **/ (root)**. Clique em **Save**.
4. Espere 1 ou 2 minutos e abra <https://mariniel.github.io/curso-de-chines/>. A página inicial redireciona para o site em `site/`.

---

## Parte 2. Criar o ID do cliente do Google (uns 10 minutos)

Entre em <https://console.cloud.google.com/> com a sua conta Google. Se for a primeira vez, aceite os termos. **Não** é preciso ativar faturamento nem o "teste gratuito"; se aparecer um banner oferecendo isso, ignore.

O console pode estar em português ou em inglês. Abaixo vão os dois nomes.

### 2.1 Criar um projeto

1. No topo da página, clique no seletor de projetos e depois em **Novo projeto** (*New project*).
2. Nome: `Curso de Chines` (ou o que quiser). Clique em **Criar** (*Create*) e espere uns segundos.
3. Confira no seletor do topo que o projeto novo está selecionado.

### 2.2 Ativar a API do Google Drive

1. Abra <https://console.cloud.google.com/apis/library/drive.googleapis.com>.
2. Clique em **Ativar** (*Enable*).

### 2.3 Configurar a tela de consentimento (Google Auth Platform)

É a tela que o usuário vê ao clicar em "Entrar com Google".

1. Abra <https://console.cloud.google.com/auth/overview> e clique em **Primeiros passos** (*Get started*).
2. **Informações do app** (*App information*):
   - Nome do app: `学中文 · Curso de chinês` (é o nome que aparece para o usuário);
   - E-mail para suporte do usuário: o seu.
3. **Público-alvo** (*Audience*): escolha **Externo** (*External*). É isso que permite qualquer pessoa com conta Google entrar.
4. **Dados de contato** (*Contact information*): o seu e-mail.
5. Aceite a política de dados de usuário e clique em **Criar** (*Create*).

### 2.4 Declarar a permissão usada (só a pasta oculta do app)

1. No menu da esquerda, vá em **Acesso a dados** (*Data access*).
2. Clique em **Adicionar ou remover escopos** (*Add or remove scopes*).
3. No campo de escopo manual (*Manually add scopes*), cole:
   ```
   https://www.googleapis.com/auth/drive.appdata
   ```
   Clique em **Adicionar à tabela** (*Add to table*), confira que ele ficou marcado e clique em **Atualizar** (*Update*). Depois clique em **Salvar** (*Save*).

Esse escopo é classificado pelo Google como **não sensível**: ele só dá acesso a uma pasta oculta criada para este app, e não aos arquivos da pessoa. Por isso o app **não precisa passar pela verificação do Google**.

### 2.5 Colocar o app "em produção"

1. No menu da esquerda, vá em **Público-alvo** (*Audience*).
2. Em **Status de publicação** (*Publishing status*), clique em **Publicar app** (*Publish app*) e confirme.

Enquanto o app estiver em **Teste** (*Testing*), só os e-mails cadastrados como "usuários de teste" (até 100) conseguem entrar. Em produção, qualquer pessoa entra.

(Opcional) Em **Branding**, você pode preencher **Página inicial do app** com `https://mariniel.github.io/curso-de-chines/site/` e **Política de privacidade** com `https://mariniel.github.io/curso-de-chines/site/privacidade.html`. Evite enviar um **logotipo**: com logotipo o Google passa a exigir verificação da marca.

### 2.6 Criar o ID do cliente

1. No menu da esquerda, vá em **Clientes** (*Clients*) e clique em **Criar cliente** (*Create client*).
2. Tipo de aplicativo (*Application type*): **Aplicativo da Web** (*Web application*).
3. Nome: `Site GitHub Pages`.
4. Em **Origens JavaScript autorizadas** (*Authorized JavaScript origins*), clique em **Adicionar URI** e coloque exatamente:
   ```
   https://mariniel.github.io
   ```
   (sem barra no fim e sem `/curso-de-chines`; o Google só aceita o domínio.)
   Se quiser testar no seu computador, adicione também `http://localhost:8000`.
5. **Não** precisa preencher "URIs de redirecionamento autorizados".
6. Clique em **Criar** (*Create*). Vai aparecer o **ID do cliente** (*Client ID*), algo como:
   ```
   123456789012-abc123def456.apps.googleusercontent.com
   ```
   Copie esse valor. A **chave secreta do cliente** (*client secret*) **não** é usada e não deve ir para o site.

O ID do cliente não é segredo: ele fica visível no código de qualquer site que usa login do Google. Só funciona nas origens que você autorizou no passo 4.

### 2.7 Colar o ID no site

1. No GitHub, abra o arquivo `site/config.js` e clique no lápis (**Edit**).
2. Cole o ID entre as aspas:
   ```js
   window.CONFIG = {
     googleClientId: '123456789012-abc123def456.apps.googleusercontent.com'
   };
   ```
3. Clique em **Commit changes**. Em 1 ou 2 minutos o GitHub Pages atualiza o site.

Pronto: abra o site, clique em **Entrar com Google** no topo e autorize. A mensagem "☁ Salvo no Google Drive" aparece ao lado do botão.

Mudanças nas origens autorizadas podem levar de 5 minutos a algumas horas para valer. Se aparecer o erro `origin_mismatch`, espere um pouco e confira se a origem está escrita exatamente como no passo 4.

---

## Como a sincronização funciona

- O progresso é sempre salvo primeiro no navegador, então o site continua funcionando sem internet e sem login.
- Com login, o site guarda um arquivo `progresso-chines.json` na pasta oculta do app no Drive da pessoa. Cada mudança é enviada uns 4 segundos depois, e ao voltar para a aba o site busca o que mudou em outro aparelho.
- Se a pessoa estudou em dois aparelhos sem sincronizar, o site junta os dois: mantém os capítulos lidos dos dois lados e, para cada palavra, o registro com mais prática.
- O login do Google dura cerca de 1 hora por aba. Depois disso aparece **Reconectar Google Drive**; um clique resolve, sem perder nada, porque o progresso continua no navegador.
- **Sair** desconecta o Drive mas mantém o progresso no navegador.
- Cada pessoa começa do zero: o site não traz o progresso de ninguém embutido.
