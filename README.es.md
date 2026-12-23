# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · **Español** · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

**Guarda todos tus diseños de Autodesk Fusion en tu propio disco y conserva una copia que no
dependa de tu cuenta de Autodesk.** Archivo de Fusion (`.f3d`), STEP, DXF de bocetos, PDF de
planos, vistas previas y un catálogo que puedes consultar sin Fusion.

Creado por **[Zoltan3D](https://zoltan3d.fr)**, gratuito y de código abierto (GPL-3.0).
**No afiliado a Autodesk, ni avalado ni respaldado por Autodesk.** Autodesk y Fusion son
marcas de Autodesk, Inc.

[![Descargar](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Descargar&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Apoyar en Ko-fi](https://img.shields.io/badge/Apoyar-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Donar-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="El panel de Fusion Lifeboat en Fusion: inventario y selección">
  <img src="docs/images/window-catalog.png" width="470" alt="El catálogo: cada diseño guardado con su vista previa, consultable sin Fusion">
</p>

> ♥ **Fusion Lifeboat es gratuito.** Si ha salvado tu trabajo, puedes apoyar su desarrollo en
> **[Ko-fi](https://ko-fi.com/zoltan3d)** o **[PayPal](https://paypal.me/Zoltan3D)**. ¡Gracias!

> **Estado: beta.** Windows, y macOS como **beta muy poco probada** (ver más abajo). Usado de verdad en una cuenta con más de 1.000
> diseños. Lee una vez [Antes de empezar](#antes-de-empezar): durante una copia Fusion parece
> congelado, y es normal.

> [!CAUTION]
> **📧 Autodesk te enviará correos por los diseños con diseños vinculados. Es normal: no es un error ni spam,
> y es inevitable.**
>
> Los diseños simples no envían ningún correo. Pero por cada diseño
> que **usa otros diseños** (piezas vinculadas, utillaje, máquina), Autodesk prepara un `.f3z` en su nube y
> **te envía un correo**: unos 50 en una cuenta de 1100 archivos, quizá cientos si trabajas sobre todo con
> ensamblajes o conservas versiones antiguas. Fusion Lifeboat no puede desactivar estos correos: guarda
> primero todo lo demás, muestra el número y solo empieza cuando pulsas **Obtener los archivos .f3z**.
> Los archivos llegan solos a tu copia: deja que lleguen los correos y **bórralos todos de una vez al
> final** (Gmail, por ejemplo, los agrupa en una sola conversación). ¿Prefieres no verlos? Filtra
> `from:noreply@autodesk.com "is ready to be downloaded"` (sintaxis de Gmail).
>
> **Solo la primera copia genera muchos correos.** Las siguientes solo envían uno por cada diseño con diseños
> vinculados que hayas editado desde entonces.
>
> **Fusion también abre su propia ventana "Job Status"** mientras Autodesk prepara estos archivos. Fusion
> Lifeboat tampoco puede evitarlo. Puedes cerrarla: la copia continúa.

> ⚠️ **macOS: beta, muy poco probada.** Un usuario ha ejecutado la 0.7.0 en un Fusion real en un Mac: la copia
> parecía funcionar, y los dos problemas de visualización señalados están corregidos en la 0.8.0. El autor no
> tiene Mac, así que estas correcciones aún no están confirmadas. Pruébala primero con pocos diseños y
> [cuéntanos qué pasa](https://github.com/Zoltan3D/fusion-lifeboat/issues/1): ¡buscamos probadores!
> Guía: [docs/MACOS.md](docs/MACOS.md).

Las capturas están en inglés; el complemento está en español si Fusion lo está.

## ¿Por qué otro complemento de copias?

Existen otros exportadores para Fusion, y Fusion Lifeboat partió de uno de ellos
([fusion-export](https://github.com/nofuturekid/fusion-export), citado más abajo). Pero cuando
de verdad importaba, en una cuenta con más de 1.000 diseños y 11.000 versiones, los que
probamos no hicieron el trabajo:

- **Algunos están abandonados** o ya no se actualizan, y fallan con las versiones actuales de
  Fusion.
- **Otros intentan exportarlo todo de una vez**: Fusion abre un diseño tras otro, su memoria no
  deja de crecer, el PC se queda sin memoria y Fusion (a veces también Windows) se congela o se
  cierra. Vuelves a empezar de cero sin saber qué se guardó.
- **No te dicen qué está pasando**: Fusion se congela mientras exporta y no se distingue un
  Fusion ocupado de uno colgado.

Fusion Lifeboat se creó exactamente para ese caso: un archivo cada vez, en segundo plano, con un
registro que sobrevive a los cierres inesperados, protecciones de memoria y disco, una ventana
que sigue mostrando el progreso fuera de Fusion y una copia que puedes consultar sin Fusion ni
cuenta de Autodesk.

## Qué hace

Tus diseños viven en la nube de Autodesk. Si tu suscripción termina, tu licencia cambia o tu
cuenta se cierra, puedes perder el acceso a años de trabajo. Fusion sabe exportar los diseños
uno a uno; Fusion Lifeboat los exporta **todos**, en la estructura de carpetas que conoces, y
trabaja durante horas sin vigilancia:

- **Primero el inventario**: cada hub, proyecto y carpeta con su número de diseños y versiones,
  antes de exportar nada. Marca lo que quieras; elige por proyecto cuántas versiones conservar.
- **Un archivo cada vez**: abrir en segundo plano, exportar, cerrar, liberar memoria, siguiente
  archivo. Lo hecho queda hecho; una nueva pasada solo exporta lo nuevo.
- **Sobrevive a los cierres de Fusion**: un registro conoce el estado de cada archivo. Tras un
  cierre la copia se reanuda sola; un archivo que hace caer Fusion dos veces se aparta, y si
  Fusion se bloquea en un formato, los demás se conservan.
- **Vigila tu PC**: se pone en pausa cuando Fusion usa demasiada memoria o un disco se llena, y
  te dice qué hacer.
- **Síguelo desde fuera de Fusion**: una pequeña ventana sigue mostrando el progreso mientras
  Fusion está ocupado, y su catálogo muestra tu copia como una cuadrícula de vistas previas.

## Instalación

1. Descarga **`FusionLifeboat-x.y.z.zip`** de la
   [última versión](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) (no con el
   botón verde "Code > Download ZIP": añade un nivel de carpeta de más).
   **El mismo zip sirve para Windows y macOS.**
2. Descomprímelo. Obtienes una carpeta llamada **`FusionLifeboat`**.
3. Mueve esa carpeta a la carpeta de complementos de Fusion. Pega esto en la barra de
   direcciones del Explorador: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   En Mac (beta muy poco probada): en el Finder, **Ir > Ir a la carpeta...**, pega
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. En Fusion: **Utilidades > Complementos > Scripts y complementos**, pestaña
   **Complementos**, selecciona **FusionLifeboat** y haz clic en **Ejecutar** (marca *Ejecutar
   al iniciar* para tenerlo siempre).

El botón **Fusion Lifeboat** está entonces en **Utilidades > Complementos** y abre el panel.

**Actualización:** el complemento avisa cuando sale una nueva versión y puede instalarla él
mismo. A mano: sustituye la carpeta `FusionLifeboat`, luego detén y vuelve a ejecutar el
complemento (o reinicia Fusion). Tus ajustes y copias se conservan.

Requisitos: Windows 10 u 11 (o macOS, beta muy poco probada), un Fusion actualizado (estándar o Insider) y suficiente espacio
libre en el disco de la copia.

**Idiomas:** inglés, francés, alemán, italiano, español, portugués (Brasil) y japonés. El panel y la ventana siguen el idioma
de Fusion; el menú de la parte superior del panel (también en *Ajustes*) lo cambia.

## Antes de empezar

- **Fusion parecerá congelado** durante segundos o minutos mientras abre y exporta un diseño
  grande: su ventana y el panel dejan de moverse, Windows puede indicar "No responde". Está
  trabajando. La **ventana de Fusion Lifeboat** (fuera de Fusion) sigue mostrando qué hace y si
  todavía usa el procesador.
- **No trabajes en Fusion durante una copia**; tus otros programas siguen siendo utilizables.
- **La memoria de Fusion crece** con cada diseño que abre y solo un reinicio la libera. La copia
  se detiene entre dos archivos y te pide reiniciar Fusion cuando es demasiado alta, y luego
  continúa sola.
- Tus diseños en la nube **nunca se modifican**: cada diseño se cierra sin guardar.

## Uso

1. **Carpeta de destino**: adónde va la copia (un disco local con mucho espacio).
2. **Hacer inventario**: enumera cada hub, proyecto y carpeta con su número de diseños, planos y
   versiones. No se abre ni se descarga nada.
3. **Marca** lo que quieras guardar (la primera vez, todo está marcado). Elige cuántas versiones conservar para todos los proyectos
   (*solo la última*, *últimas N*, *todas*) y cámbialo por proyecto en el árbol.

   <img src="docs/images/panel-selection.png" width="420" alt="Árbol de selección con las versiones por proyecto">

4. **Qué escribir**: *Copia completa* (archivo, STEP, bocetos, PDF de planos, archivos subidos)
   o tu propia elección de formatos.
5. **Iniciar copia**. Pausa, Reanudar y Detener siguen en la parte superior del panel. Los
   botones **S M L XL** agrandan el panel.

Al terminar, la lista de **Problemas** muestra los archivos que no se pudieron guardar, con
**Reintentar** y **Omitir** para cada uno:

<img src="docs/images/panel-problems.png" width="420" alt="Lista de problemas con Reintentar y Omitir">

- **Fallido**: Fusion informó de un error (a menudo un diseño dañado). *Reinténtalo* más tarde,
  o ábrelo en Fusion para revisarlo.
- **En cuarentena**: Fusion se cerró dos veces al abrirlo; se apartó para que la copia pudiera
  continuar.
- **Parcial**: Fusion se detuvo (o lo cerraste) mientras escribía un formato, por ejemplo un
  STEP que no termina nunca. Los formatos ya escritos se conservan.
- **Omitir**: no exportarlo nunca más; *Deshacer omisión* lo recupera.

### Si Fusion se cierra o se bloquea

Vuelve a abrir Fusion: unos 20 segundos después el panel se abre con una cuenta atrás de 60 s y
luego la copia continúa (**No reanudar** la cancela). Si un diseño mantiene ocupado a Fusion
mucho tiempo (la ventana lo indica a los 10 minutos) y su memoria no deja de crecer, cerrar
Fusion en el Administrador de tareas es seguro: lo escrito se conserva y la copia sigue con el
siguiente archivo.

## Qué obtienes

Cada diseño y cada plano tiene su propia carpeta, en la misma estructura que el panel de datos:

```
<destino>/<hub>/<proyecto>/<carpetas>/
    Bracket/
        Bracket.f3d             (o Bracket.f3z con referencias externas)
        Bracket.step
        Sketches/               un DXF por boceto
        Versions/v11/           versiones anteriores, si las conservas: Bracket v11.f3d, ...
    Plano de conjunto/
        Plano de conjunto.pdf
    manual.pdf                  archivos subidos, tal cual
```

| Formato | Qué obtienes |
|---|---|
| Archivo de Fusion | `Nombre.f3d`, o `Nombre.f3z` para diseños con referencias externas: el diseño completo con línea de tiempo, bocetos y parámetros |
| STEP | `Nombre.step`: los cuerpos, para otros programas CAD |
| DXF de bocetos | `Sketches/<boceto>.dxf`: cada boceto de cada componente |
| PDF de planos | `Plano.pdf`: todas las hojas en un archivo |
| DWG de planos | `Plano.dwg` (usa una API en vista previa de Fusion) |
| Archivos subidos | DXF, STEP, imágenes y otros archivos subidos a Fusion, descargados tal cual |

Un `.f3d`/`.f3z` lo conserva todo pero solo se abre en Fusion (cualquier licencia, incluida la
personal gratuita). Un STEP se abre en todas partes pero no tiene historial. Conserva ambos.

**Abrir un `.f3z`:** no con *Abrir desde mi ordenador*. En el panel de datos de Fusion, abre un
proyecto, haz clic en **Cargar (Upload)** y elige el `.f3z`: aparecen el diseño y los que usa.
Autodesk prepara estos archivos en su nube: tardan más y recibes un correo por cada uno
(ignóralo).

## Fuera de Fusion: la ventana de Fusion Lifeboat

### Pestaña Copia

Mientras Fusion exporta un diseño grande se congela, panel incluido. La **ventana de Fusion
Lifeboat** se abre junto a Fusion al iniciar la copia (o con **Monitor**): funciona fuera de
Fusion y su pestaña *Copia* sigue mostrando el archivo actual, desde cuándo, si Fusion todavía
usa el procesador y el progreso. Solo lee.

<img src="docs/images/window-backup.png" width="620" alt="La pestaña Copia mientras Fusion trabaja en un diseño grande">

La esquina inferior derecha de la ventana es un tirador grande: arrástralo para cambiar el
tamaño.

### Vistas previas y pestaña Catálogo (también sin Fusion)

La carpeta de cada diseño recibe `preview.png`, la imagen que Fusion muestra en su panel de
datos, y el Explorador de Windows la muestra como icono de la carpeta (`folder.ico` +
`desktop.ini`, ocultos; un `desktop.ini` creado por ti nunca se toca). Para los diseños
guardados antes de las vistas previas, **Herramientas > Reparar vistas previas que faltan** solo
descarga las imágenes: no se abre ningún diseño, no se vuelve a exportar nada. Requiere Fusion
de noviembre de 2025 o posterior.

La pestaña *Catálogo* de la misma ventana (botón **Catálogo**) muestra la copia como una
cuadrícula de vistas previas con árbol de carpetas, búsqueda y orden por nombre o fecha; el
doble clic abre la carpeta de un diseño y el clic derecho abre el `.f3d` (en Fusion si está
instalado) o el archivo STEP. Vuelve a leer la carpeta de la copia cada vez, así que también
aparecen los diseños añadidos después o copiados a mano.

<img src="docs/images/window-catalog.png" width="620" alt="La pestaña Catálogo">

Cada copia guarda un ejemplar de la ventana (`.fusion-lifeboat/viewer/`) con
**Fusion Lifeboat Viewer.cmd** en su raíz: haz doble clic para explorar la copia en cualquier
PC con Windows, sin Fusion, sin el complemento ni cuenta de Autodesk, incluso tras mover la
copia a otro disco. Una copia hecha en un Mac recibe en su lugar **Fusion Lifeboat Viewer.command**,
para Mac.

## Herramientas y ayuda

<img src="docs/images/panel-tools-settings.png" width="420" alt="Problemas, Herramientas y Ajustes en el panel">

### ¿Algo salió mal?

**Informar de un problema…** en el panel crea un pequeño zip en `.fusion-lifeboat/reports/` y
abre el formulario de errores en GitHub con las versiones rellenadas. No se envía nada por sí
solo: describes lo que pasó y arrastras el zip a la página. Contiene el final del registro, los
contadores, las cifras de memoria y disco, las versiones y los ajustes, nunca tus diseños ni
los archivos exportados. Con **Ocultar los nombres** (por defecto), los nombres de hubs,
proyectos, carpetas y archivos, la carpeta de destino y tu nombre de usuario de Windows se
sustituyen por códigos.

Los detalles técnicos (archivos que escribe, desarrollo) están en el
[README en inglés](README.md#files-it-writes).

## Apoya el proyecto

Fusion Lifeboat lo desarrolla **Zoltan3D** ([zoltan3d.fr](https://zoltan3d.fr),
[Facebook](https://www.facebook.com/Zoltan3D/)) y se distribuye gratis. Si ha salvado tus
diseños, un café ayuda a mantenerlo:

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)** (tarjeta o PayPal, puntual o mensual)
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

Informar de errores, compartirlo con otros usuarios de Fusion y dar una estrella al repositorio
también ayuda.

## Créditos y licencia

Fusion Lifeboat partió de [fusion-export](https://github.com/nofuturekid/fusion-export) de
Thomas Kroll (GPL-3.0-or-later), cuyo historial completo se conserva en este repositorio.
Licencia GPL-3.0-or-later, consulta [LICENSE](LICENSE), con la condición adicional de
atribución de [NOTICE.md](NOTICE.md).
