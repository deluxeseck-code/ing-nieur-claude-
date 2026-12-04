// node shot.js page.html out.png width height
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const [page,out,w,h]=process.argv.slice(2);const ROOT=__dirname;
const T={'.html':'text/html','.js':'text/javascript','.json':'application/json','.woff2':'font/woff2'};
const srv=http.createServer((q,s)=>{const p=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(p)||fs.statSync(p).isDirectory()){s.writeHead(404);return s.end();}s.writeHead(200,{'Content-Type':T[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(s);}).listen(0,async()=>{
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:+w,height:+h}});
pg.on('pageerror',e=>console.error('[pageerror]',e.message));pg.on('console',m=>{if(m.type()==='error')console.error('[page]',m.text())});
await pg.goto(`http://localhost:${srv.address().port}/${page}`);await pg.waitForFunction(()=>window.READY,null,{timeout:60000});await pg.waitForTimeout(300);
await pg.screenshot({path:out});await b.close();srv.close();});
