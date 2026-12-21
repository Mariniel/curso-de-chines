# 星石 · Curso de chinês com leitura graduada

Um curso de chinês **simplificado** para quem fala português, feito para estudantes de nível intermediário (mais ou menos a metade do Duolingo). Ele junta duas coisas:

1. **Uma história em capítulos** (*星石, A Pedra Estelar*), uma fantasia de cultivo no estilo dos romances chineses de artes marciais. Cada capítulo tem de 400 a 1.500 caracteres, pinyin linha a linha, tradução das palavras novas e revisão de palavras de capítulos anteriores.
2. **Um site offline** para estudar o vocabulário, com exercícios de pares, leitura com áudio e um gráfico de progresso.

**Use online:** <https://mariniel.github.io/curso-de-chines/>. Ou baixe e abra o arquivo no navegador: funciona offline, sem conta, servidor nem instalação.

## O que tem aqui

```
textos/            Capítulos da história em Markdown (texto01.md, texto02.md, ...)
textos/roteiro.md  Roteiro da história (cerca de 664 capítulos, todo o HSK 3.0)
site/index.html    O site de estudo (abra este arquivo no navegador)
site/config.js     ID do cliente do Google para o "Entrar com Google" (veja GOOGLE_DRIVE.md)
site/words.js      Vocabulário e textos usados pelo site (gerado pelo build.py)
vocab_base.tsv     Vocabulário de partida (o que um aluno no meio do Duolingo já conhece)
vocab_textoNN.tsv  Palavras novas de cada capítulo
build.py           Gera site/words.js a partir dos .tsv e dos capítulos
traduzir.py        Coloca a tradução em português abaixo do pinyin de cada frase
traducoes/         Traduções de cada capítulo (uma linha por frase)
check.py           Confere cada capítulo (caracteres fora do vocabulário, palavras novas não usadas, revisão)
tracker.py         Mostra as próximas palavras novas e as que precisam de revisão (python tracker.py 27)
plano/             Vocabulário do HSK 3.0 e a distribuição das palavras pelos capítulos
```

Até agora: **660 capítulos** e **10997 palavras** (base + palavras novas dos capítulos). A meta é cobrir todo o vocabulário do HSK 3.0 (10.969 palavras) com cerca de 16 palavras novas por capítulo.

## Como usar

Abra <https://mariniel.github.io/curso-de-chines/> e pule para o passo 2. Para usar offline, baixe o repositório:

### 1. Baixar (opcional)

- **Sem Git:** clique no botão verde **Code** no topo desta página e escolha **Download ZIP**. Descompacte a pasta onde quiser.
- **Com Git:**
  ```
  git clone https://github.com/Mariniel/curso-de-chines.git
  ```

### 2. Abrir o site

Dê dois cliques em `site/index.html`. Ele abre no navegador e funciona totalmente offline.

O site tem cinco abas. A primeira, **Início**, apresenta o curso, mostra o seu resumo e o próximo capítulo, e avisa que o áudio fica melhor no Microsoft Edge. As outras são:

- **Praticar:** exercício de pares no estilo "matching" do Duolingo (caractere ↔ significado, caractere ↔ pinyin), **sem contagem regressiva**. Dá para escolher o grupo de palavras e quantos pares (15, 25 ou 40), mostrar pinyin e ligar ou desligar o som. Atalhos de teclado: 1–5 na coluna da esquerda, 6–9 e 0 na da direita. Uma palavra conta como **dominada** quando você acerta o par 3 vezes seguidas, quando você a marca manualmente ou quando ela aparece em 10 capítulos que você marcou como lidos.
- **Textos:** os capítulos da história com pinyin, tradução em português (botão **Tradução: ligada/desligada**) e áudio. O botão **▶ Tocar áudio** lê o texto em voz alta e destaca a frase atual. Abaixo de cada texto fica a lista de palavras novas, com uma caixa **Praticar** para escolher quais entram no exercício, e o botão **Marquei como lido**.
- **Progresso:** gráfico com a quantidade de palavras e caracteres a que você foi exposto e quantos domina, ao longo do tempo.
- **Palavras:** a lista de todo o vocabulário. Clique em uma palavra para ouvir a pronúncia.

### 3. Áudio

O site toca **áudio natural gravado** (voz neural *Xiaoxiao* do Azure, em MP3), então a voz é a mesma em qualquer navegador, no computador ou no celular. Os arquivos ficam em `site/audio/`: um MP3 contínuo por capítulo (`audio/t/textoNN.mp3`, com os tempos de cada frase em `textoNN.json`, para o site destacar a frase que está tocando) e uma por palavra do vocabulário (`audio/w/<palavra>.mp3`). O seletor **Voz** mostra "Xiaoxiao natural (gravada)" como padrão, e o controle de velocidade também vale para as gravações.

Se faltar a gravação de algum capítulo ou palavra, o site usa a voz sintetizada do navegador para aquele trecho. Você também pode escolher uma voz do navegador no seletor; as melhores estão no **Microsoft Edge** (vozes "Natural" / "Online"), seguido do Chrome.

Para gravar capítulos novos, rode `python gerar_audio.py textoNN` com a variável `AZURE_SPEECH_KEY` definida (veja o começo do script). A chave nunca vai para o repositório.

### 4. Salvar o seu progresso

O progresso fica guardado **no navegador** (localStorage). Isso significa que:

- ele continua lá quando você fecha e reabre o site no mesmo navegador;
- ele **não** passa sozinho para outro navegador ou computador, e some se você limpar os dados do navegador.

Para levar o progresso entre aparelhos automaticamente, clique em **Entrar com Google** no topo do site: o progresso passa a ser salvo também no **seu** Google Drive, numa pasta oculta que só o site acessa. Cada pessoa usa a própria conta e começa do zero. (O botão só aparece se o site tiver um ID de cliente do Google configurado em `site/config.js`; veja [GOOGLE_DRIVE.md](GOOGLE_DRIVE.md).)

Use **Exportar progresso** para baixar um arquivo `.json` como backup e **Importar progresso** para carregá-lo em outro navegador ou computador. Arquivos `progresso*.json` são ignorados pelo Git, então o seu progresso pessoal não vai parar no repositório.

### 5. Ler os capítulos fora do site

Os capítulos em `textos/` são Markdown comum. Dá para lê-los aqui mesmo no GitHub, em qualquer editor de texto ou em apps como Obsidian. Cada capítulo traz:

- o texto em caracteres com o pinyin logo abaixo de cada linha;
- palavras novas em **negrito**;
- um glossário (生词) com caractere, pinyin e significado.

Dica: leia primeiro só a linha em caracteres e olhe o pinyin apenas quando travar.

## Adicionar capítulos ou palavras (opcional)

Se quiser escrever seus próprios capítulos ou ajustar o vocabulário, você vai precisar do [Python 3](https://www.python.org/downloads/) (nenhuma biblioteca extra).

1. Crie `textos/textoNN.md` seguindo o formato dos capítulos existentes. Escreva `<!--GLOSS-->` logo abaixo do título `## 生词` para o glossário ser preenchido automaticamente.
2. Crie `vocab_textoNN.tsv` com as palavras novas, separadas por tabulação, com o cabeçalho `hanzi	pinyin	significado	origem`.
3. Rode a conferência, que também preenche o glossário:
   ```
   python check.py
   ```
4. Gere o vocabulário do site:
   ```
   python build.py
   ```
5. Recarregue `site/index.html` no navegador.

No macOS e no Linux, use `python3` no lugar de `python`. Para trocar o vocabulário de partida para o seu nível, edite `vocab_base.tsv` e rode `python build.py`.

## Licença

Material de estudo pessoal, compartilhado para quem quiser estudar junto. Sinta-se à vontade para usar e adaptar.
