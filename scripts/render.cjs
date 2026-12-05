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
    const page=await browser.newPage({viewport:{width:1600,height:1140},deviceScaleFactor:1});
    await page.goto(pathToFileURL(path.join(root,'index.html')).href,{waitUntil:'load'});
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())));
    await page.evaluate(()=>document.fonts.ready);
    await page.locator('.poster').screenshot({path:path.join(output,'poster.png')});
    const geometry=()=>Object.fromEntries(['header','.body-grid','.setup','.setup .small','.maps figcaption','.paper .small','footer','.poster'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return [s,[r.y,r.height,r.bottom].map(Math.round)]}));
    console.log('Screen geometry',await page.evaluate(geometry));
    await page.emulateMedia({media:'print'});
    console.log('Print geometry',await page.evaluate(geometry));
    await page.pdf({path:path.join(output,'poster-A0.pdf'),preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});
    await page.emulateMedia({media:'screen'});
    await page.setViewportSize({width:390,height:844});
    const mobileOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
    if(mobileOverflow)throw new Error('Horizontal overflow on a phone');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
