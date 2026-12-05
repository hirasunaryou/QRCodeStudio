# QR Code Studio

[日本語](README.md) · [Español](README.es.md)

Create QR labels for slides, documents and printing. The app runs locally on Windows.

## Start on Windows

On a Windows PC with approved standard Windows x64 CPython 3.12–3.15 (with venv, pip and Tcl/Tk), [download the ZIP](https://github.com/hirasunaryou/QRCodeStudio/releases/latest/download/QRCodeStudio-Windows-BAT.zip), choose **Extract All**, then double-click **Start.bat**. Keep the App folder beside it. Extract to a writable folder. First launch installs the bundled wheels offline. Select **English** in the top-right menu.

## Create a label

Enter a URL, an ID or a multiline note. Enable **Show the content below the QR code** to print that same text underneath. Choose a font, alignment and size (8–512 px). **Caption gap** adds space below the QR margin. **Line spacing** controls the extra space between caption lines.

Choose **Copy image** and press **Ctrl + V** in PowerPoint, or save the label as PNG or PDF. Under **QR code settings**, select the error correction level, version and quiet zone. Auto selects a version that fits the text.

## Print labels from Excel

Set the style in the main window. In Excel, copy the range (for example, A1:A100). Open **Excel batch** and click **Paste cells**. Each nonblank cell becomes one label. Select a list item to preview it.

- **Save numbered PNGs as ZIP** creates one image per label.
- **Save PDF (one per page)** creates a PDF with a separate page for each label.
- **Save A4 sheet PDF** places labels in the selected grid, adding pages as needed. A 3 × 4 grid fits 12 labels per sheet.

Keep the white margin and test a printed sample with a phone at the intended size.
