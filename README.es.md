# QR Code Studio

[日本語](README.md) · [English](README.en.md)

Cree etiquetas con códigos QR para presentaciones, documentos e impresión. La aplicación se ejecuta en su equipo Windows.

## Primer inicio en Windows

En un equipo Windows con CPython estándar autorizado 3.12–3.15 para Windows x64 (con venv, pip y Tcl/Tk), [descargue el ZIP](https://github.com/hirasunaryou/QRCodeStudio/releases/latest/download/QRCodeStudio-Windows-BAT.zip), seleccione **Extraer todo** y haga doble clic en **Start.bat**. Mantenga la carpeta App junto a este archivo. Extraiga los archivos en una carpeta con permiso de escritura. El primer inicio instala las dependencias incluidas sin conexión. Seleccione **Español** en la esquina superior derecha.

## Crear una etiqueta

Escriba una URL, un identificador o una nota de varias líneas. Active **Mostrar el contenido debajo del código QR** para imprimir el mismo texto al pie de la etiqueta. Elija la fuente, la alineación y el tamaño (8–512 px). **Espacio hasta el texto** añade espacio debajo del margen blanco del código. **Interlineado** ajusta el espacio adicional entre las líneas del texto.

Pulse **Copiar imagen** y luego **Ctrl + V** en PowerPoint, o guarde la etiqueta como PNG o PDF. En **Ajustes del código QR** puede cambiar el nivel de corrección de errores, la versión y el margen blanco. La versión automática se adapta a la longitud del contenido.

## Imprimir etiquetas desde Excel

Configure el diseño en la ventana principal. En Excel, copie el rango deseado (por ejemplo, A1:A100). Abra **Lote de Excel** y pulse **Pegar celdas**. Cada celda con contenido genera una etiqueta. Seleccione un elemento de la lista para verlo.

- **Guardar PNG numerados en ZIP** crea una imagen por etiqueta.
- **Guardar PDF (un código por página)** crea un PDF con una página por etiqueta.
- **Guardar hojas A4 en PDF** distribuye las etiquetas en la cuadrícula elegida y añade páginas según sea necesario. Una cuadrícula de 3 × 4 admite 12 etiquetas por hoja.

Conserve el margen blanco y escanee una muestra impresa al tamaño definitivo antes de distribuir las etiquetas.
