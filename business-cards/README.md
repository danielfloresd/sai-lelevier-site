# Business cards

Four designs, 9 × 5 cm with 3 mm bleed (in two-sided PDFs, page 1 = front, page 2 = back). The QR code points to https://www.sailelevier.com.

- `tarjeta-la-perla.pdf`: artwork front ("La Perla"), dark back with contacts and QR.
- `tarjeta-minimal.pdf`: typographic dark front, cream back with QR, quote and contacts.
- `tarjeta-blanco-negro.pdf`: one side only, black ink on white (cheapest to print), name, contacts and QR.
- `business-card-bw-en.pdf`: English version of the black and white card (Artist · Academy · Gallery, Phone).
- `business-card-bw-en-a4.pdf`: A4 sheet with 10 English B&W cards and crop marks, for a home or office printer (print at 100%).
- `*-frente.png` / `*-reverso.png`: previews of the trimmed cards.

To regenerate, put `make-cards.js` in a folder with `perla-print.jpg` (the La Perla image from the site's Wix Media),
run `npm i qrcode@1.5.4 @fontsource/italiana@5.1.0 @fontsource/dm-sans@5.1.0 @fontsource/cormorant-garamond@5.1.0 playwright`,
then `node make-cards.js <output-folder>`.
