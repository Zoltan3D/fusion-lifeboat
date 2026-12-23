# Fusion Lifeboat: o guia completo

[English](GUIDE.md) · [Français](GUIDE.fr.md) · [Deutsch](GUIDE.de.md) · [Italiano](GUIDE.it.md) · [Español](GUIDE.es.md) · **Português (Brasil)** · [日本語](GUIDE.ja.md)

[Voltar à página principal](../README.pt-BR.md)

O essencial está na [página principal](../README.pt-BR.md). Aqui está todo o resto. As capturas estão em inglês; o add-in fica em português se o Fusion estiver.

## Antes de começar

- **O Fusion vai parecer congelado** por segundos ou minutos enquanto abre e exporta um design
  grande: a janela e o painel param de se mexer, o Windows pode dizer "Não está respondendo".
  Ele está trabalhando. A **janela do Fusion Lifeboat** (fora do Fusion) continua mostrando o
  que ele faz e se ainda usa o processador.
- **Não trabalhe no Fusion durante um backup**; seus outros programas continuam utilizáveis.
- **A memória do Fusion cresce** a cada design aberto e só um reinício a libera. O backup para
  entre dois arquivos e pede para reiniciar o Fusion quando ela fica alta demais, e depois
  continua sozinho.
- Seus designs na nuvem **nunca são alterados**: cada design é fechado sem salvar.

## Uso

1. **Pasta de destino**: para onde vai o backup (um disco local com bastante espaço).
2. **Fazer inventário**: lista cada hub, projeto e pasta com o número de designs, desenhos e
   versões. Nada é aberto nem baixado.
3. **Marque** o que salvar (na primeira vez, tudo está marcado). Escolha quantas versões manter para todos os projetos (*só a mais
   recente*, *últimas N*, *todas*) e mude por projeto na árvore.

   <img src="images/panel-selection.png" width="420" alt="Árvore de seleção com versões por projeto">

4. **O que gravar**: *Backup completo* (arquivo, STEP, esboços, PDF dos desenhos, arquivos
   enviados) ou sua própria escolha de formatos.
5. **Iniciar backup**. Pausar, Retomar e Parar ficam no topo do painel. Os botões **S M L XL**
   aumentam o painel.

No fim, a lista de **Problemas** mostra os arquivos que não puderam ser salvos, com **Tentar de
novo** e **Pular** para cada um:

<img src="images/panel-problems.png" width="420" alt="Lista de problemas com Tentar de novo e Pular">

- **Falha**: o Fusion relatou um erro (geralmente um design danificado). *Tente de novo* mais
  tarde, ou abra-o no Fusion para verificar.
- **Quarentena**: o Fusion travou duas vezes ao abri-lo; ele foi posto de lado para o backup
  continuar.
- **Parcial**: o Fusion parou (ou você o fechou) enquanto gravava um formato, por exemplo um
  STEP que nunca termina. Os formatos já gravados são mantidos.
- **Pular**: nunca mais exportar; *Desfazer pular* o traz de volta.

### Se o Fusion travar ou congelar

Abra o Fusion de novo: cerca de 20 segundos depois o painel abre com uma contagem regressiva de
60 s e o backup continua (**Não retomar** cancela). Se um design ocupar o Fusion por muito tempo
(a janela avisa após 10 minutos) e a memória não parar de crescer, fechar o Fusion no
Gerenciador de Tarefas é seguro: o que foi gravado é mantido e o backup segue para o próximo
arquivo.

## O que você recebe

Cada design e cada desenho ganha sua própria pasta, na mesma estrutura do painel de dados:

```
<destino>/<hub>/<projeto>/<pastas>/
    Bracket/
        Bracket.f3d             (ou Bracket.f3z com referências externas)
        Bracket.step
        Sketches/               um DXF por esboço
        Versions/v11/           versões anteriores, se você as mantiver: Bracket v11.f3d, ...
    Desenho de montagem/
        Desenho de montagem.pdf
    manual.pdf                  arquivos enviados, como estão
```

| Formato | O que você recebe |
|---|---|
| Arquivo do Fusion | `Nome.f3d`, ou `Nome.f3z` para designs com referências externas: o design completo com linha do tempo, esboços e parâmetros |
| STEP | `Nome.step`: os corpos, para outros programas CAD |
| DXF dos esboços | `Sketches/<esboço>.dxf`: cada esboço de cada componente |
| PDF dos desenhos | `Desenho.pdf`: todas as folhas em um arquivo |
| DWG dos desenhos | `Desenho.dwg` (usa uma API em pré-visualização do Fusion) |
| Arquivos enviados | DXF, STEP, imagens e outros arquivos enviados ao Fusion, baixados como estão |

Um `.f3d`/`.f3z` guarda tudo, mas só abre no Fusion (qualquer licença, inclusive a pessoal
gratuita). Um STEP abre em qualquer lugar, mas não tem histórico. Mantenha os dois.

**Abrir um `.f3z`:** não com *Abrir do meu computador*. No painel de dados do Fusion, abra um projeto,
clique em **Carregar (Upload)** e escolha o `.f3z`: o design e os que ele usa aparecem ali. A
Autodesk prepara esses arquivos na nuvem: eles demoram mais, e você recebe um e-mail para cada um
(ignore).

## Fora do Fusion: a janela do Fusion Lifeboat

### Aba Backup

Enquanto exporta um design grande, o Fusion congela, painel incluído. A **janela do Fusion
Lifeboat** abre ao lado do Fusion quando o backup começa (ou com **Monitor**): ela roda fora do
Fusion e a aba *Backup* continua mostrando o arquivo atual, há quanto tempo, se o Fusion ainda
usa o processador e o progresso. Ela só lê.

<img src="images/window-backup.png" width="620" alt="A aba Backup enquanto o Fusion trabalha em um design grande">

O canto inferior direito da janela é uma alça grande: arraste para redimensionar.

### Pré-visualizações e aba Catálogo (também sem o Fusion)

A pasta de cada design recebe `preview.png`, a imagem que o Fusion mostra no painel de dados, e
o Explorador do Windows a exibe como ícone da pasta (`folder.ico` + `desktop.ini`, ocultos; um
`desktop.ini` criado por você nunca é tocado). Para designs salvos antes das pré-visualizações,
**Ferramentas > Reparar pré-visualizações ausentes** baixa só as imagens: nenhum design é
aberto, nada é exportado de novo. Requer o Fusion de novembro de 2025 ou mais recente.

A aba *Catálogo* da mesma janela (botão **Catálogo**) mostra o backup como uma grade de
pré-visualizações com árvore de pastas, busca e ordenação por nome ou data; clique duplo abre a
pasta de um design, botão direito abre o `.f3d` (no Fusion, se instalado) ou o arquivo STEP. Ele
relê a pasta do backup a cada vez, então designs adicionados depois ou copiados à mão também
aparecem.

<img src="images/window-catalog.png" width="620" alt="A aba Catálogo">

Uma cópia da janela fica em cada backup (`.fusion-lifeboat/viewer/`) com
**Fusion Lifeboat Viewer.cmd** na raiz: clique duas vezes para navegar pelo backup em qualquer
PC com Windows, sem o Fusion, sem o add-in e sem conta Autodesk, mesmo depois de mover o backup
para outro disco. Um backup feito em um Mac recebe **Fusion Lifeboat Viewer.command**, para Macs.

## Ferramentas e ajuda

<img src="images/panel-tools-settings.png" width="420" alt="Problemas, Ferramentas e Configurações no painel">

### Algo deu errado?

**Relatar um problema…** no painel cria um pequeno zip em `.fusion-lifeboat/reports/` e abre o
formulário de bug no GitHub com as versões preenchidas. Nada é enviado sozinho: você descreve o
que aconteceu e arrasta o zip para a página. Ele contém o fim do log, os contadores, os números
de memória e disco, as versões e as configurações, nunca seus designs ou arquivos exportados.
Com **Ocultar os nomes** (padrão), os nomes de hubs, projetos, pastas e arquivos, a pasta de
destino e seu nome de usuário do Windows são substituídos por códigos.

## Atualizar manualmente

O add-in oferece as novas versões sozinho. Manualmente: substitua a pasta `FusionLifeboat`, depois pare e execute o add-in de novo (ou reinicie o Fusion). Suas configurações e backups são mantidos.

Requisitos: Windows 10 ou 11, ou macOS (beta); um Fusion atual (padrão ou Insider); espaço livre suficiente no disco do backup. O painel segue o idioma do Fusion; o menu no topo permite mudá-lo.

Os detalhes técnicos (arquivos gravados, desenvolvimento) estão no [guia em inglês](GUIDE.md#files-it-writes).
