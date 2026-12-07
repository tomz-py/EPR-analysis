// Archived workflow example: review the prerequisites in docs/script_catalog.md.
// Personal installation/input paths were replaced for this repository.
// This is reference code; it is not a standalone supported entry point.

const path = require('path');
const fs = require('fs');
const sharp = require('sharp');
const out = path.resolve(__dirname, '../outputs');
(async () => {
  for (const name of ['epr_spectra', 'epr_raw_comparison', 'epr_corrected_spectrum']) {
    const svgPath = path.join(out, `${name}.svg`);
    const svg = fs.readFileSync(svgPath, 'utf8')
      .replaceAll('font-family: Helvetica-Bold;', 'font-family: Arial, sans-serif; font-weight: 700;')
      .replaceAll('font-family: Helvetica;', 'font-family: Arial, sans-serif;');
    fs.writeFileSync(svgPath, svg, 'utf8');
    const result = await sharp(path.join(out, `${name}.svg`), { density: 190 })
      .png().toFile(path.join(out, `${name}.png`));
    console.log(JSON.stringify({name, ...result}));
  }
})().catch(error => { console.error(error); process.exit(1); });
