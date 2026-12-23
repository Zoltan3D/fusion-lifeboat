# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · **Español** · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

### Todos tus diseños de Autodesk Fusion, guardados en tu propio disco.

Gratuito y de código abierto, para Windows y Mac.

[![Descargar](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Descargar&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![Hacer el inventario, iniciar la copia, explorar los diseños sin Fusion](docs/images/demo-es.gif)

- 📁 **Conserva tus carpetas**: los mismos hubs, proyectos y carpetas, con una carpeta por diseño
- 💾 **Guarda todo lo útil**: archivos de Fusion (`.f3d`/`.f3z`), STEP, bocetos (DXF), planos (PDF)
- 🔁 **Continúa donde se quedó**, aunque Fusion se cierre
- ⚡ **La próxima vez, solo lo nuevo o modificado**
- 🖼️ **Un catálogo con vistas previas** que puedes explorar sin Fusion
- 🔔 **Te avisa de las actualizaciones** y las instala si dices que sí

Habla español, inglés, francés, alemán, italiano, portugués (Brasil) y japonés.

> [!IMPORTANT]
> **Esta página es la única fuente oficial, y Fusion Lifeboat es gratuito.** Las donaciones son opcionales y solo se hacen por mis enlaces de [Ko-fi](https://ko-fi.com/zoltan3d) y [PayPal](https://paypal.me/Zoltan3D). Si alguien te pide dinero en otro sitio, te están estafando.

## Para empezar

1. **Descarga** `FusionLifeboat-x.y.z.zip` de la [última versión](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) y descomprímelo. Es el mismo archivo para Windows y Mac. (No el botón verde *Code*.)
2. **Mueve la carpeta `FusionLifeboat`** a la carpeta de complementos de Fusion:
   - Windows, en la barra de direcciones del Explorador: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac, en el Finder con *Ir > Ir a la carpeta*: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. **En Fusion**, abre *Utilidades > Complementos > Scripts y complementos*, pestaña *Complementos*, selecciona **FusionLifeboat** y haz clic en **Ejecutar**. Marca *Ejecutar al iniciar* para tenerlo siempre.

Después haz clic en el botón **Fusion Lifeboat** en *Utilidades > Complementos*: elige una carpeta, **Hacer inventario**, **Iniciar copia**. Eso es todo.

## Conviene saber antes de empezar

- **Fusion parecerá congelado.** No lo está: abre y exporta tus diseños uno por uno. Una pequeña ventana al lado muestra el progreso. No uses Fusion mientras tanto; tus otros programas, sí.
- **La primera copia es larga**: horas si tienes cientos de diseños. Puedes pausarla, detenerla y continuar más tarde.
- **El Mac está en beta.** Tres usuarios han hecho una copia completa en el suyo, pero yo no tengo Mac. [Cuéntame cómo te va](https://github.com/Zoltan3D/fusion-lifeboat/issues/1), y lee la [guía para Mac](docs/MACOS.md) (en inglés).

> [!CAUTION]
> **Autodesk te enviará correos, y es normal.** Recibes uno por cada diseño que usa otros diseños (piezas vinculadas, utillaje, máquina). El complemento guarda primero todo lo demás, te dice cuántos correos llegarán y pregunta antes de empezar. Bórralos todos al final.

## Preguntas

**¿Se conservan mis carpetas?**<br>
Sí, exactamente como en Fusion: `Mi hub / Dron / Soportes / Soporte de cámara / Soporte de cámara.f3d`.

**¿Puede dañar mis diseños?**<br>
Nunca los modifica: cada diseño se abre, se exporta y se cierra sin guardar.

**¿Se actualiza solo?**<br>
Comprueba al iniciar Fusion, una vez al día como máximo, y te muestra las novedades. Haz clic en *Sí* y reinicia Fusion. Tus ajustes y copias se conservan.

**¿Va lento o está atascado?**<br>
Mira la ventana de Fusion Lifeboat: dice cuándo se guardó el último archivo y cuántos en la última hora. Si nada se mueve durante mucho tiempo, nombra el diseño y te dice qué hacer.

**Fusion se ha cerrado. ¿Empiezo de cero?**<br>
No. Abre Fusion de nuevo: la copia continúa sola al cabo de un minuto.

**¿Cómo devuelvo un diseño a Fusion?**<br>
En el panel de datos, abre un proyecto, haz clic en **Cargar (Upload)** y elige el `.f3d` o el `.f3z`. Es un diseño cada vez: no hay un botón de «restaurar todo».

**¿Por qué tantos correos?**<br>
Esos diseños necesitan un `.f3z`, que solo la nube de Autodesk puede preparar, y te escribe por cada uno. Ocurre la primera vez, y después solo con los que edites. Fusion también abre su propia ventana *Job Status*: puedes cerrarla.

**¿Puedo abrir mi copia en otro software?**<br>
Los archivos STEP sí, casi en cualquier parte, pero sin historial. Los `.f3d` y `.f3z` lo conservan todo y solo se abren en Fusion.

**Mi suscripción ha caducado. ¿Funcionará?**<br>
Solo si Fusion todavía te deja abrir tus diseños, porque el complemento también tiene que abrirlos. Autodesk dice que [conserva tus archivos 365 días](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html) después de que termine una suscripción. Así que no esperes.

Más detalles: **[la guía completa](docs/GUIDE.es.md)**. ¿Algo va mal? *Herramientas > Informar de un problema* en el panel, o [abre una incidencia](https://github.com/Zoltan3D/fusion-lifeboat/issues).

## Por qué lo hice

Soy Zoltan, de [Zoltan3D](https://zoltan3d.fr). Tenía más de 1000 diseños en la nube de Autodesk y ninguna copia en casa. Los complementos de exportación que probé llenaban la memoria de mi PC hasta que Fusion se cerraba, y tenía que empezar de nuevo sin saber qué se había guardado. Así que hice el que necesitaba.

Es gratuito y lo seguirá siendo. Si ha salvado tu trabajo, puedes invitarme a un café en **[Ko-fi](https://ko-fi.com/zoltan3d)** o **[PayPal](https://paypal.me/Zoltan3D)**. Una ⭐ o recomendarlo a otros usuarios de Fusion también ayuda mucho.

## Gracias

A Atran Machining, charlie-x, DangerousBroccoli679, Nali01, b_bentt y a todos los que lo prueban y avisan de problemas: este proyecto mejora gracias a vosotros.

Fusion Lifeboat partió de [fusion-export](https://github.com/nofuturekid/fusion-export), de Thomas Kroll, cuyo historial completo se conserva aquí (ver [NOTICE.md](NOTICE.md)).

---

Licencia: GPL-3.0-or-later, ver [LICENSE](LICENSE), con la cláusula de atribución de [NOTICE.md](NOTICE.md). No está afiliado a Autodesk, ni aprobado ni respaldado por Autodesk. Autodesk y Fusion son marcas de Autodesk, Inc.
