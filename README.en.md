# QR Code Studio

[日本語](README.md) · [Español](README.es.md)

Create QR labels for slides, documents and printing. The app runs locally on Windows.

## Start on Windows

[Download the Windows ZIP](https://github.com/hirasunaryou/QRCodeStudio/releases/latest/download/QRCodeStudio-Windows-x64.zip), choose **Extract All**, then double-click **QRCodeStudio.exe**. The Windows x64 package includes Python and its dependencies. Select **English** at the top right.

### Run from source

1. Install Python 3.12 or later with pip and Tcl/Tk.
2. Download the repository ZIP, choose **Extract All**, then double-click **Start.bat** in the extracted folder. The first start needs Internet access to install the dependencies.
3. Select **English** in the top-right menu. The app remembers your choice.

## Create a label

Enter a URL, an ID or a multiline note. Enable **Show the content below the QR code** to print that same text underneath. Choose a font, alignment and size (8–512 px). **Caption gap** adds space below the QR margin. **Line spacing** controls the extra space between caption lines.

Choose **Copy image** and press **Ctrl + V** in PowerPoint, or save the label as PNG or PDF. Under **QR code settings**, select the error correction level, version and quiet zone. Auto selects a version that fits the text.

## Print labels from Excel

Set the style in the main window. In Excel, copy the range (for example, A1:A100). Open **Excel batch** and click **Paste cells**. Each nonblank cell becomes one label. Select a list item to preview it.

- **Save numbered PNGs as ZIP** creates one image per label.
- **Save PDF (one per page)** creates a PDF with a separate page for each label.
- **Save A4 sheet PDF** places labels in the selected grid, adding pages as needed. A 3 × 4 grid fits 12 labels per sheet.

Keep the white margin and test a printed sample with a phone at the intended size.
