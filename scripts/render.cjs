// Run with Node.js, Playwright and Chrome. Print from index.html directly for a no-build workflow.
const {chromium}=require('playwright');
const path=require('node:path');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
(async()=>{
  const root=path.join(__dirname,'..');
  const output=path.join(root,'preview');
  fs.mkdirSync(output,{recursive:true});
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1600,height:1200},deviceScaleFactor:1});
    await page.goto(pathToFileURL(path.join(root,'index.html')).href,{waitUntil:'load'});
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())));
    await page.evaluate(()=>document.fonts.ready);
    await page.locator('.poster').screenshot({path:path.join(output,'poster.png')});
    await page.emulateMedia({media:'print'});
    const size = await page.locator('.poster').boundingBox();
    if (Math.abs(size.width - 40*96) > 1 || Math.abs(size.height - 30*96) > 1)
      throw new Error('Poster exceeds the 40 × 30 inch print layout: ' + JSON.stringify(size));
    const content = await page.locator('main.columns').boundingBox();
    const bottomGap = size.y + size.height - (content.y + content.height);
    if (bottomGap < 3 * 96 - 0.5)
      throw new Error('Content extends into the three-inch bottom margin');
    console.log('Print canvas', size, 'bottom margin (inches)', bottomGap / 96);
    await page.pdf({path:path.join(output,'poster-40x30.pdf'),preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});
    await page.emulateMedia({media:'screen'});
    await page.setViewportSize({width:390,height:844});
    const mobileOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
    if(mobileOverflow)throw new Error('Horizontal overflow on a phone');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
