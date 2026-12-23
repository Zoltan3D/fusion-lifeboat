# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · **Português (Brasil)** · [日本語](README.ja.md)

**Faça backup de todos os seus designs do Autodesk Fusion no seu próprio disco e mantenha uma
cópia que não depende da sua conta Autodesk.** Arquivo do Fusion (`.f3d`), STEP, DXF dos
esboços, PDF dos desenhos, pré-visualizações e um catálogo que você navega sem o Fusion.

Feito por **[Zoltan3D](https://zoltan3d.fr)**, gratuito e de código aberto (GPL-3.0).
**Não afiliado à Autodesk, nem endossado ou suportado pela Autodesk.** Autodesk e Fusion são
marcas da Autodesk, Inc.

[![Baixar](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Baixar&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Apoiar no Ko-fi](https://img.shields.io/badge/Apoiar-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Doar-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="O painel do Fusion Lifeboat no Fusion: inventário e seleção">
  <img src="docs/images/window-catalog.png" width="470" alt="O catálogo: cada design salvo com sua pré-visualização, navegável sem o Fusion">
</p>

> ♥ **O Fusion Lifeboat é gratuito.** Se ele salvou o seu trabalho, você pode apoiar o
> desenvolvimento no **[Ko-fi](https://ko-fi.com/zoltan3d)** ou no **[PayPal](https://paypal.me/Zoltan3D)**. Obrigado!

> **Status: beta.** Windows, e macOS como **beta muito pouco testado** (veja abaixo). Usado de verdade em uma conta com mais de 1.000
> designs. Leia uma vez [Antes de começar](#antes-de-começar): durante um backup o Fusion parece
> congelado, e isso é normal.

> [!CAUTION]
> **📧 A Autodesk vai enviar e-mails para os designs com designs vinculados. Isso é normal: não é um bug nem
> spam, e é inevitável.**
>
> Designs simples não geram e-mail. Mas, para cada design
> que **usa outros designs** (peças vinculadas, dispositivo, máquina), a Autodesk prepara um `.f3z` na nuvem
> e **envia um e-mail**: cerca de 50 em uma conta de 1.100 arquivos, talvez centenas se você trabalha
> sobretudo com montagens ou mantém versões antigas. O Fusion Lifeboat não pode desativar esses e-mails:
> ele salva primeiro todo o resto, mostra o número e só começa quando você clica em **Obter os arquivos
> .f3z**. Os arquivos chegam sozinhos ao seu backup: deixe os e-mails chegarem e **apague
> todos de uma vez no final** (o Gmail, por exemplo, os agrupa em uma única conversa). Prefere nem vê-los?
> Filtre `from:noreply@autodesk.com "is ready to be downloaded"` (sintaxe do Gmail).
>
> **Só o primeiro backup gera muitos e-mails.** Os seguintes enviam apenas para os designs com designs
> vinculados que você editou desde então.
>
> **O Fusion também abre sua própria janela "Job Status"** enquanto a Autodesk prepara esses arquivos. O
> Fusion Lifeboat também não pode impedir isso. Você pode fechá-la: o backup continua.

> ⚠️ **macOS: beta, muito pouco testado.** Um usuário executou a 0.7.0 em um Fusion de verdade em um Mac: o
> backup parecia funcionar, e os dois problemas de exibição relatados foram corrigidos na 0.8.0. O autor não
> tem Mac, então essas correções ainda não foram confirmadas. Experimente primeiro com poucos designs e
> [conte o que aconteceu](https://github.com/Zoltan3D/fusion-lifeboat/issues/1): procuramos testadores!
> Guia: [docs/MACOS.md](docs/MACOS.md).

As capturas de tela estão em inglês; o add-in fica em português se o Fusion estiver.

## Por que mais um add-in de backup?

Existem outros exportadores para o Fusion, e o Fusion Lifeboat partiu de um deles
([fusion-export](https://github.com/nofuturekid/fusion-export), creditado abaixo). Mas quando
realmente importou, em uma conta com mais de 1.000 designs e 11.000 versões, os que testamos
não deram conta:

- **Alguns estão abandonados** ou sem atualização, e não funcionam com as versões atuais do
  Fusion.
- **Outros tentam exportar tudo de uma vez**: o Fusion abre um design atrás do outro, a memória
  não para de crescer, o PC fica sem memória e o Fusion (às vezes o Windows também) congela ou
  trava. Você recomeça do zero sem saber o que foi salvo.
- **Eles não dizem o que está acontecendo**: o Fusion congela durante a exportação e não dá
  para distinguir um Fusion ocupado de um travado.

O Fusion Lifeboat foi feito exatamente para esse caso: um arquivo de cada vez, em segundo
plano, com um registro que sobrevive a travamentos, proteções de memória e disco, uma janela
que continua mostrando o progresso fora do Fusion e um backup que você navega sem o Fusion nem
conta Autodesk.

## O que ele faz

Seus designs ficam na nuvem da Autodesk. Se a assinatura acabar, a licença mudar ou a conta for
fechada, você pode perder o acesso a anos de trabalho. O Fusion exporta designs um a um; o
Fusion Lifeboat exporta **todos**, na estrutura de pastas que você conhece, e trabalha por
horas sem supervisão:

- **Inventário primeiro**: cada hub, projeto e pasta com o número de designs e versões, antes de
  exportar qualquer coisa. Marque o que quiser; escolha por projeto quantas versões manter.
- **Um arquivo de cada vez**: abrir em segundo plano, exportar, fechar, liberar memória, próximo
  arquivo. O que está feito continua feito; uma nova execução só exporta o que é novo.
- **Sobrevive aos travamentos do Fusion**: um registro sabe o estado de cada arquivo. Depois de
  um travamento o backup continua sozinho; um arquivo que derruba o Fusion duas vezes é posto de
  lado, e se o Fusion travar em um formato, os outros são mantidos.
- **Vigia o seu PC**: pausa quando o Fusion usa memória demais ou um disco enche, e diz o que
  fazer.
- **Acompanhe fora do Fusion**: uma pequena janela continua mostrando o progresso enquanto o
  Fusion está ocupado, e o catálogo mostra seu backup como uma grade de pré-visualizações.

## Instalação

1. Baixe **`FusionLifeboat-x.y.z.zip`** da
   [versão mais recente](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) (não
   pelo botão verde "Code > Download ZIP": ele adiciona um nível de pasta a mais).
   **O mesmo zip serve para Windows e macOS.**
2. Descompacte. Você terá uma pasta chamada **`FusionLifeboat`**.
3. Mova essa pasta para a pasta de add-ins do Fusion. Cole isto na barra de endereço do
   Explorador: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   No Mac (beta muito pouco testado): no Finder, **Ir > Ir para a Pasta...**, cole
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. No Fusion: **Utilitários > Suplementos > Scripts e suplementos**, aba **Suplementos**,
   selecione **FusionLifeboat** e clique em **Executar** (marque *Executar na inicialização*
   para tê-lo sempre).

O botão **Fusion Lifeboat** fica então em **Utilitários > Suplementos** e abre o painel.

**Atualização:** o add-in avisa quando sai uma nova versão e pode instalá-la sozinho. Manualmente:
substitua a pasta `FusionLifeboat`, depois pare e execute o add-in de novo (ou reinicie o
Fusion). Suas configurações e backups são mantidos.

Requisitos: Windows 10 ou 11 (ou macOS, beta muito pouco testado), um Fusion atualizado (padrão ou Insider) e espaço livre suficiente
no disco do backup.

**Idiomas:** inglês, francês, alemão, italiano, espanhol, português (Brasil) e japonês. O painel
e a janela seguem o idioma do Fusion; o menu no topo do painel (também em *Configurações*) o
muda.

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

   <img src="docs/images/panel-selection.png" width="420" alt="Árvore de seleção com versões por projeto">

4. **O que gravar**: *Backup completo* (arquivo, STEP, esboços, PDF dos desenhos, arquivos
   enviados) ou sua própria escolha de formatos.
5. **Iniciar backup**. Pausar, Retomar e Parar ficam no topo do painel. Os botões **S M L XL**
   aumentam o painel.

No fim, a lista de **Problemas** mostra os arquivos que não puderam ser salvos, com **Tentar de
novo** e **Pular** para cada um:

<img src="docs/images/panel-problems.png" width="420" alt="Lista de problemas com Tentar de novo e Pular">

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

<img src="docs/images/window-backup.png" width="620" alt="A aba Backup enquanto o Fusion trabalha em um design grande">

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

<img src="docs/images/window-catalog.png" width="620" alt="A aba Catálogo">

Uma cópia da janela fica em cada backup (`.fusion-lifeboat/viewer/`) com
**Fusion Lifeboat Viewer.cmd** na raiz: clique duas vezes para navegar pelo backup em qualquer
PC com Windows, sem o Fusion, sem o add-in e sem conta Autodesk, mesmo depois de mover o backup
para outro disco. Um backup feito em um Mac recebe **Fusion Lifeboat Viewer.command**, para Macs.

## Ferramentas e ajuda

<img src="docs/images/panel-tools-settings.png" width="420" alt="Problemas, Ferramentas e Configurações no painel">

### Algo deu errado?

**Relatar um problema…** no painel cria um pequeno zip em `.fusion-lifeboat/reports/` e abre o
formulário de bug no GitHub com as versões preenchidas. Nada é enviado sozinho: você descreve o
que aconteceu e arrasta o zip para a página. Ele contém o fim do log, os contadores, os números
de memória e disco, as versões e as configurações, nunca seus designs ou arquivos exportados.
Com **Ocultar os nomes** (padrão), os nomes de hubs, projetos, pastas e arquivos, a pasta de
destino e seu nome de usuário do Windows são substituídos por códigos.

Os detalhes técnicos (arquivos gravados, desenvolvimento) estão no
[README em inglês](README.md#files-it-writes).

## Apoie o projeto

O Fusion Lifeboat é desenvolvido pela **Zoltan3D** ([zoltan3d.fr](https://zoltan3d.fr),
[Facebook](https://www.facebook.com/Zoltan3D/)) e distribuído de graça. Se ele salvou seus
designs, um café ajuda a mantê-lo:

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)** (cartão ou PayPal, avulso ou mensal)
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

Relatar bugs, compartilhar com outros usuários do Fusion e dar uma estrela ao repositório
também ajudam.

## Créditos e licença

O Fusion Lifeboat partiu do [fusion-export](https://github.com/nofuturekid/fusion-export) de
Thomas Kroll (GPL-3.0-or-later), cujo histórico completo é mantido neste repositório. Licença
GPL-3.0-or-later, veja [LICENSE](LICENSE), com a condição adicional de atribuição em
[NOTICE.md](NOTICE.md).
