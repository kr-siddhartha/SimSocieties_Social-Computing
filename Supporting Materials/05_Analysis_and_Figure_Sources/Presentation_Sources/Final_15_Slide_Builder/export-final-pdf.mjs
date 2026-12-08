import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
async function run() {
  const entry=path.join(process.env.SIM_PDF_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs');
  const {PresentationFile,FileBlob,registerPdfFontFace}=await import(pathToFileURL(entry).href);
  for (const [filename,weight,style] of [
    ['arial.ttf',400,'normal'],['arialbd.ttf',700,'normal'],
    ['ariali.ttf',400,'italic'],['arialbi.ttf',700,'italic']
  ]) {
    const source=new Uint8Array(await fs.readFile(path.join(process.env.SIM_PDF_FONTS,filename)));
    registerPdfFontFace({family:'Arial',source,weight,style});
  }
  const presentation=await PresentationFile.importPptx(await FileBlob.load(process.env.SIM_PDF_INPUT));
  if(presentation.slides.items.length!==15) throw new Error('The PowerPoint does not contain 15 slides.');
  const pdf=await presentation.export({format:'pdf'});
  await fs.writeFile('SimSocieties Final Presentation - 15 Slides.pdf',new Uint8Array(await pdf.arrayBuffer()));
  console.log('Exported all 15 slides.');
}
run().catch(error=>{console.error(error.message);process.exitCode=1;});