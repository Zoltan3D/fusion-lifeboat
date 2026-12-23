# Fusion Lifeboat: la guía completa

[English](GUIDE.md) · [Français](GUIDE.fr.md) · [Deutsch](GUIDE.de.md) · [Italiano](GUIDE.it.md) · **Español** · [Português (Brasil)](GUIDE.pt-BR.md) · [日本語](GUIDE.ja.md)

[Volver a la página principal](../README.es.md)

Lo esencial está en la [página principal](../README.es.md). Aquí está todo lo demás. Las capturas están en inglés; el complemento está en español si Fusion lo está.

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

   <img src="images/panel-selection.png" width="420" alt="Árbol de selección con las versiones por proyecto">

4. **Qué escribir**: *Copia completa* (archivo, STEP, bocetos, PDF de planos, archivos subidos)
   o tu propia elección de formatos.
5. **Iniciar copia**. Pausa, Reanudar y Detener siguen en la parte superior del panel. Los
   botones **S M L XL** agrandan el panel.

Al terminar, la lista de **Problemas** muestra los archivos que no se pudieron guardar, con
**Reintentar** y **Omitir** para cada uno:

<img src="images/panel-problems.png" width="420" alt="Lista de problemas con Reintentar y Omitir">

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

<img src="images/window-backup.png" width="620" alt="La pestaña Copia mientras Fusion trabaja en un diseño grande">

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

<img src="images/window-catalog.png" width="620" alt="La pestaña Catálogo">

Cada copia guarda un ejemplar de la ventana (`.fusion-lifeboat/viewer/`) con
**Fusion Lifeboat Viewer.cmd** en su raíz: haz doble clic para explorar la copia en cualquier
PC con Windows, sin Fusion, sin el complemento ni cuenta de Autodesk, incluso tras mover la
copia a otro disco. Una copia hecha en un Mac recibe en su lugar **Fusion Lifeboat Viewer.command**,
para Mac.

## Herramientas y ayuda

<img src="images/panel-tools-settings.png" width="420" alt="Problemas, Herramientas y Ajustes en el panel">

### ¿Algo salió mal?

**Informar de un problema…** en el panel crea un pequeño zip en `.fusion-lifeboat/reports/` y
abre el formulario de errores en GitHub con las versiones rellenadas. No se envía nada por sí
solo: describes lo que pasó y arrastras el zip a la página. Contiene el final del registro, los
contadores, las cifras de memoria y disco, las versiones y los ajustes, nunca tus diseños ni
los archivos exportados. Con **Ocultar los nombres** (por defecto), los nombres de hubs,
proyectos, carpetas y archivos, la carpeta de destino y tu nombre de usuario de Windows se
sustituyen por códigos.

## Actualizar a mano

El complemento ofrece por sí mismo las nuevas versiones. A mano: sustituye la carpeta `FusionLifeboat`, luego detén y vuelve a ejecutar el complemento (o reinicia Fusion). Tus ajustes y copias se conservan.

Requisitos: Windows 10 u 11, o macOS (beta); un Fusion actual (estándar o Insider); espacio libre suficiente en el disco de la copia. El panel sigue el idioma de Fusion; el menú de arriba lo cambia.

Los detalles técnicos (archivos que escribe, desarrollo) están en la [guía en inglés](GUIDE.md#files-it-writes).
