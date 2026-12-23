# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · **Português (Brasil)** · [日本語](README.ja.md)

### Todos os seus designs do Autodesk Fusion, salvos no seu próprio disco.

Gratuito e de código aberto, para Windows e Mac.

[![Baixar](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Baixar&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![Fazer o inventário, iniciar o backup, navegar pelos designs sem o Fusion](docs/images/demo-pt.gif)

- 📁 **Mantém suas pastas**: os mesmos hubs, projetos e pastas, com uma pasta por design
- 💾 **Salva tudo o que é útil**: arquivos do Fusion (`.f3d`/`.f3z`), STEP, esboços (DXF), desenhos (PDF)
- 🔁 **Continua de onde parou**, mesmo se o Fusion travar
- ⚡ **Na próxima vez, só o que é novo ou mudou**
- 🖼️ **Um catálogo com prévias** que você pode ver sem o Fusion
- 🔔 **Avisa quando há atualização** e a instala se você disser sim

Ele fala português (Brasil), inglês, francês, alemão, italiano, espanhol e japonês.

> [!IMPORTANT]
> **Esta página é a única fonte oficial, e o Fusion Lifeboat é gratuito.** As doações são opcionais e passam só pelos meus links do [Ko-fi](https://ko-fi.com/zoltan3d) e do [PayPal](https://paypal.me/Zoltan3D). Se alguém pedir dinheiro em outro lugar, você está sendo enganado.

## Para começar

1. **Baixe** `FusionLifeboat-x.y.z.zip` da [versão mais recente](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) e descompacte. É o mesmo arquivo para Windows e Mac. (Não o botão verde *Code*.)
2. **Mova a pasta `FusionLifeboat`** para a pasta de add-ins do Fusion:
   - Windows, na barra de endereço do Explorador: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac, no Finder com *Ir > Ir para a Pasta*: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. **No Fusion**, abra *Utilitários > Suplementos > Scripts e suplementos*, aba *Suplementos*, selecione **FusionLifeboat** e clique em **Executar**. Marque *Executar na inicialização* para tê-lo sempre.

Depois clique no botão **Fusion Lifeboat** em *Utilitários > Suplementos*: escolha uma pasta, **Fazer inventário**, **Iniciar backup**. É só isso.

## Bom saber antes de começar

- **O Fusion vai parecer travado.** Não está: ele abre e exporta seus designs um por um. Uma pequena janela ao lado mostra o progresso. Não use o Fusion enquanto isso; seus outros programas, sim.
- **O primeiro backup é demorado**: horas se você tem centenas de designs. Você pode pausar, parar e continuar depois.
- **O Mac está em beta.** Três usuários fizeram um backup completo no deles, mas eu não tenho Mac. [Conte como foi](https://github.com/Zoltan3D/fusion-lifeboat/issues/1), e leia o [guia para Mac](docs/MACOS.md) (em inglês).

> [!CAUTION]
> **A Autodesk vai enviar e-mails, e isso é normal.** Você recebe um para cada design que usa outros designs (peças vinculadas, dispositivo, máquina). O add-in salva primeiro todo o resto, informa quantos e-mails vão chegar e pergunta antes de começar. Apague todos no final.

## Perguntas

**Minhas pastas são mantidas?**<br>
Sim, exatamente como no Fusion: `Meu hub / Drone / Suportes / Suporte da câmera / Suporte da câmera.f3d`.

**Ele pode danificar meus designs?**<br>
Ele nunca os altera: cada design é aberto, exportado e fechado sem salvar.

**Ele se atualiza sozinho?**<br>
Ele verifica quando o Fusion inicia, no máximo uma vez por dia, e mostra as novidades. Clique em *Sim* e reinicie o Fusion. Suas configurações e backups são mantidos.

**Está lento ou travou?**<br>
Olhe a janela do Fusion Lifeboat: ela diz quando o último arquivo foi salvo e quantos na última hora. Se nada se mexer por muito tempo, ela indica o design e diz o que fazer.

**O Fusion travou. Começo do zero?**<br>
Não. Abra o Fusion de novo: o backup continua sozinho depois de um minuto.

**Como coloco um design de volta no Fusion?**<br>
No painel de dados, abra um projeto, clique em **Carregar (Upload)** e escolha o `.f3d` ou o `.f3z`. É um design por vez: não há um botão de “restaurar tudo”.

**Por que tantos e-mails?**<br>
Esses designs precisam de um `.f3z`, que só a nuvem da Autodesk consegue preparar, e ela escreve para você sobre cada um. Acontece na primeira vez, e depois só para os que você editar. O Fusion também abre sua própria janela *Job Status*: você pode fechá-la.

**Posso abrir meu backup em outro software?**<br>
Os arquivos STEP sim, quase em qualquer lugar, mas sem o histórico. Os `.f3d` e `.f3z` guardam tudo e só abrem no Fusion.

**Minha assinatura expirou. Vai funcionar?**<br>
Só se o Fusion ainda deixar você abrir seus designs, porque o add-in também precisa abri-los. A Autodesk diz que [guarda seus arquivos por 365 dias](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html) após o fim de uma assinatura. Então não espere.

Mais detalhes: **[o guia completo](docs/GUIDE.pt-BR.md)**. Algo errado? *Ferramentas > Relatar um problema* no painel, ou [abra uma issue](https://github.com/Zoltan3D/fusion-lifeboat/issues).

## Por que eu fiz

Sou Zoltan, da [Zoltan3D](https://zoltan3d.fr). Eu tinha mais de 1.000 designs na nuvem da Autodesk e nenhuma cópia em casa. Os add-ins de exportação que testei enchiam a memória do meu PC até o Fusion travar, e eu tinha que recomeçar sem saber o que tinha sido salvo. Então fiz o que eu precisava.

É gratuito e vai continuar sendo. Se ele salvou seu trabalho, você pode me pagar um café no **[Ko-fi](https://ko-fi.com/zoltan3d)** ou no **[PayPal](https://paypal.me/Zoltan3D)**. Uma ⭐ ou uma indicação a outros usuários do Fusion também ajuda muito.

## Obrigado

A Atran Machining, charlie-x, DangerousBroccoli679, Nali01, b_bentt e a todos que testam e relatam problemas: este projeto melhora graças a vocês.

O Fusion Lifeboat nasceu do [fusion-export](https://github.com/nofuturekid/fusion-export), de Thomas Kroll, cujo histórico completo é mantido aqui (veja [NOTICE.md](NOTICE.md)).

---

Licença: GPL-3.0-or-later, veja [LICENSE](LICENSE), com a cláusula de atribuição em [NOTICE.md](NOTICE.md). Não é afiliado à Autodesk, nem aprovado ou apoiado por ela. Autodesk e Fusion são marcas da Autodesk, Inc.
