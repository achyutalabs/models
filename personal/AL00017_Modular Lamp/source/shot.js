const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root='/tmp/render';
const srv=http.createServer((q,res)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){res.writeHead(404);return res.end();}
 res.writeHead(200,{'Content-Type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});res.end(d);});}).listen(8765);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const shots=JSON.parse(process.argv[2]);
 for(const [name,qs,w,h] of shots){const p=await b.newPage({viewport:{width:w,height:h}});
  p.on('console',m=>console.log(name,m.text()));p.on('pageerror',e=>console.log(name,'ERR',e.message));
  await p.goto(`http://localhost:8765/index.html?w=${w}&h=${h}&${qs}`);await p.waitForFunction(()=>document.title==='ready',null,{timeout:240000});
  await p.screenshot({path:`/tmp/render/out_${name}.png`});console.log('saved',name);await p.close();}
 await b.close();srv.close();})();
