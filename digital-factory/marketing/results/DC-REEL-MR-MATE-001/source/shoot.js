const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,mode,...ts]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/reel.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
if(mode==='stills'){for(const t of ts){await p.evaluate(t=>render(+t),t);await p.screenshot({path:`/tmp/mr/stills/t${(+t).toFixed(2)}.jpg`,type:'jpeg',quality:80});}}
else{fs.mkdirSync('/tmp/mr/frames',{recursive:true});const N=Math.round(31.6*30);for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:`/tmp/mr/frames/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}}
await b.close();})();
