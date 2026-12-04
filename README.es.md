# QR Code Studio

[日本語](README.md) · [English](README.en.md)

Cree etiquetas con códigos QR para presentaciones, documentos e impresión. La aplicación se ejecuta en su equipo Windows.

## Primer inicio en Windows

[Descargue el ZIP para Windows](https://github.com/hirasunaryou/QRCodeStudio/releases/latest/download/QRCodeStudio-Windows-x64.zip), seleccione **Extraer todo** y haga doble clic en **QRCodeStudio.exe**. El paquete para Windows x64 incluye Python y sus dependencias. Seleccione **Español** en la esquina superior derecha.

### Ejecutar desde el código fuente

1. Instale Python 3.12 o posterior con pip y Tcl/Tk.
2. Descargue el ZIP del repositorio, seleccione **Extraer todo** y haga doble clic en **Start.bat** dentro de la carpeta extraída. El primer inicio requiere conexión a Internet para instalar las dependencias.
3. Seleccione **Español** en el menú de la esquina superior derecha. La aplicación recordará su elección.

## Crear una etiqueta

Escriba una URL, un identificador o una nota de varias líneas. Active **Mostrar el contenido debajo del código QR** para imprimir el mismo texto al pie de la etiqueta. Elija la fuente, la alineación y el tamaño (8–512 px). **Espacio hasta el texto** añade espacio debajo del margen blanco del código. **Interlineado** ajusta el espacio adicional entre las líneas del texto.

Pulse **Copiar imagen** y luego **Ctrl + V** en PowerPoint, o guarde la etiqueta como PNG o PDF. En **Ajustes del código QR** puede cambiar el nivel de corrección de errores, la versión y el margen blanco. La versión automática se adapta a la longitud del contenido.

## Imprimir etiquetas desde Excel

Configure el diseño en la ventana principal. En Excel, copie el rango deseado (por ejemplo, A1:A100). Abra **Lote de Excel** y pulse **Pegar celdas**. Cada celda con contenido genera una etiqueta. Seleccione un elemento de la lista para verlo.

- **Guardar PNG numerados en ZIP** crea una imagen por etiqueta.
- **Guardar PDF (un código por página)** crea un PDF con una página por etiqueta.
- **Guardar hojas A4 en PDF** distribuye las etiquetas en la cuadrícula elegida y añade páginas según sea necesario. Una cuadrícula de 3 × 4 admite 12 etiquetas por hoja.

Conserve el margen blanco y escanee una muestra impresa al tamaño definitivo antes de distribuir las etiquetas.
