// Archived workflow example: review the prerequisites in docs/script_catalog.md.
// Personal installation/input paths were replaced for this repository.
// This is reference code; it is not a standalone supported entry point.

const fs = require('fs');
const path = require('path');
const sharp = require('sharp');
const folder = path.resolve(__dirname, '../outputs/epr_five_samples');
(async () => {
  const files = fs.readdirSync(folder).filter(name => name.endsWith('.svg'));
  for (const file of files) {
    const result = await sharp(path.join(folder,file),{density:170})
      .png().toFile(path.join(folder,file.replace(/\.svg$/,'.png')));
    console.log(JSON.stringify({file,width:result.width,height:result.height,size:result.size}));
  }
})().catch(error => { console.error(error); process.exit(1); });
