const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/reel.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>{render(6.7);document.getElementById('subs').innerHTML='<span class="box" style="font-size:64px">Cambia la ayuda, no el reto</span>';});
await p.screenshot({path:'/tmp/mr/out/DC-REEL-MR-MATE-001.jpg',type:'jpeg',quality:88});await b.close();})();
