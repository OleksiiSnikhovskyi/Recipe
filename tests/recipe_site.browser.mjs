import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import path from 'node:path';
import os from 'node:os';

const root=path.resolve(process.argv[2]);
const evidence=path.resolve(process.argv[3]||'/tmp/recipe-site-qa');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const server=createServer(async(req,res)=>{
  try{
    let pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
    if(!pathname.startsWith('/recipe/'))throw Error('Not found');
    pathname=pathname.slice('/recipe/'.length)||'index.html';
    const filename=path.resolve(root,pathname);
    if(!filename.startsWith(root+path.sep))throw Error('Not found');
    const body=await readFile(filename);
    const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.webp':'image/webp','.svg':'image/svg+xml','.ttf':'font/ttf'};
    res.writeHead(200,{'Content-Type':types[path.extname(filename)]||'application/octet-stream'});res.end(body);
  }catch{res.writeHead(404);res.end('Not found');}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin='http://127.0.0.1:'+server.address().port+'/recipe/';
const profile=await mkdtemp(path.join(os.tmpdir(),'recipe-browser-'));
const browser=spawn('/usr/bin/google-chrome',['--headless=new','--no-sandbox','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
let ws;const pending=new Map();let sequence=0;const errors=[];
try{
  let port;
  for(let attempt=0;attempt<80;attempt++){try{port=(await readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];break;}catch{await delay(150);}}
  assert.ok(port,'Chrome debugger started');
  const targets=await(await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});
  ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id){const handler=pending.get(message.id);pending.delete(message.id);message.error?handler.reject(message.error):handler.resolve(message.result);}else if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);});
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
  const evaluate=async expression=>{const response=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!response.exceptionDetails,JSON.stringify(response.exceptionDetails));return response.result.value;};
  const waitFor=async expression=>{for(let i=0;i<100;i++){if(await evaluate(expression))return;await delay(100);}throw Error('Timeout: '+expression);};
  await send('Runtime.enable');await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:origin});await waitFor('document.querySelectorAll(".card").length===24');
  await evaluate('document.fonts.ready.then(()=>true)');
  assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true,'Desktop has no horizontal overflow');
  assert.equal(await evaluate('Number.parseFloat(getComputedStyle(document.querySelector("#search")).fontSize)>=16'),true,'Search text is readable');
  await waitFor('[...document.images].filter(i=>{const r=i.getBoundingClientRect();return r.top<innerHeight&&r.bottom>0}).every(i=>i.complete)');
  assert.equal(await evaluate('[...document.images].filter(i=>{const r=i.getBoundingClientRect();return r.top<innerHeight&&r.bottom>0}).every(i=>i.naturalWidth>0)'),true,'Visible recipe images loaded');
  const screenshot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await writeFile(evidence+'-desktop.png',Buffer.from(screenshot.data,'base64'));
  await evaluate('document.querySelector(".card-favorite").click()');assert.equal(await evaluate('document.querySelector("#favorite-count").textContent'),'1');
  await evaluate('document.querySelector("#favorites-nav").click()');assert.equal(await evaluate('document.querySelectorAll(".card").length'),1);
  await send('Page.reload');await waitFor('document.querySelectorAll(".card").length===24');assert.equal(await evaluate('document.querySelector("#favorite-count").textContent'),'1','Favorites persist after reload');
  await evaluate('document.querySelector("#search").value="маскарпоне";document.querySelector("#search").dispatchEvent(new Event("input"))');
  assert.ok(await evaluate('document.querySelectorAll(".card").length>0'),'Ingredient search returns recipes');
  await evaluate('document.querySelector("#search").value="zzzzzzzzzz";document.querySelector("#search").dispatchEvent(new Event("input"))');assert.equal(await evaluate('document.querySelector("#empty").hidden'),false);
  await evaluate('document.querySelector("#reset").click();document.querySelector("#load-more").click()');assert.equal(await evaluate('document.querySelectorAll(".card").length'),48,'Load more works');
  await evaluate('document.querySelectorAll(".category")[1].click()');assert.equal(await evaluate('[...document.querySelectorAll(".card-category")].every(c=>c.textContent===document.querySelectorAll(".category")[1].childNodes[0].textContent)'),true,'Category filter works');
  await evaluate('document.querySelectorAll(".category")[0].click();document.querySelector(".card-main").click()');assert.equal(await evaluate('document.querySelector("#recipe-dialog").open'),true);assert.ok(await evaluate('document.querySelectorAll(".ingredient-list li").length>0'));
  assert.equal(await evaluate('Number.parseFloat(getComputedStyle(document.querySelector(".ingredient-list li")).fontSize)>=20'),true,'Ingredient text is large');
  assert.equal(await evaluate('[...document.querySelectorAll(".recipe-actions a")].every(a=>a.protocol==="https:"&&a.rel.includes("noopener"))'),true);
  await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});await waitFor('!document.querySelector("#recipe-dialog").open');
  await evaluate('document.querySelector("#font-toggle").click()');assert.equal(await evaluate('document.documentElement.classList.contains("large-type")'),true);
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  await evaluate('window.scrollTo(0,0)');assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true,'Mobile and large-font layout has no horizontal overflow');
  const mobile=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await writeFile(evidence+'-mobile.png',Buffer.from(mobile.data,'base64'));
  await send('Page.navigate',{url:origin+'#recipe-1031'});await waitFor('document.querySelector("#recipe-dialog")?.open');
  assert.ok(await evaluate('document.querySelector("#recipe-title").textContent.includes("Меренговий")'),'Deep recipe link works under /recipe/');
  assert.equal(errors.length,0,'No browser exceptions');
  const result={passed:true,desktop:true,mobile_390px:true,large_type:true,ingredient_search:true,favorite_persistence:true,category_filter:true,pagination:true,modal_escape:true,deep_link_under_recipe_path:true,console_errors:errors};
  await writeFile(evidence+'.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}finally{ws?.close();browser.kill('SIGTERM');await new Promise(resolve=>server.close(resolve));await delay(300);await rm(profile,{recursive:true,force:true,maxRetries:4,retryDelay:200});}
