const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{
 const [,,html,mode,out,fps0]=process.argv; const fps=+fps0||30;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:(+process.env.SCALE||2)});
 p.on('pageerror',e=>console.error('PAGEERR',e.message));
 await p.goto('file://'+html);
 await p.evaluate(async()=>{await document.fonts.load('40px Title');await document.fonts.load('700 40px Cap');});
 const el=await p.$('#v');
 if(mode==='preview'){
   const ts=process.argv.slice(6).map(Number);
   for(const t of ts){await p.evaluate(t=>render(t),t);await el.screenshot({path:`${out}/p_${t.toFixed(1)}.png`});}
 } else {
   const N=Math.ceil((+process.env.DUR||92.0)*fps);
   const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','png','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
   for(let i=Math.round((+process.env.START||0)*fps);i<N;i++){await p.evaluate(t=>render(t),i/fps);const buf=await el.screenshot({type:'png'});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300==0)console.log('frame',i,'/',N);}
   ff.stdin.end();await new Promise(r=>ff.on('close',r));
 }
 await b.close();
})();
