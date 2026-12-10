// Optional Windows acceptance check: run the app, then node tests/browser_audio_smoke.cjs.
const {spawn} = require('node:child_process');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const {setTimeout: delay} = require('node:timers/promises');

async function until(read, timeout = 20000) {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    const value = await read();
    if (value) return value;
    await delay(150);
  }
  throw new Error('Timed out waiting for browser state');
}

async function main() {
  const portNumber=Number(process.env.COACH_PORT || 8501);
  if(!Number.isInteger(portNumber) || portNumber<1 || portNumber>65535)throw Error('Invalid port');
  const appUrl='http://127.0.0.1:'+portNumber;
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'coach-browser-'));
  const profile = path.join(dir, 'profile');
  const sample = path.join(dir, 'smoke-tone.wav');
  const wav = Buffer.alloc(44 + 16000 * 2);
  wav.write('RIFF'); wav.writeUInt32LE(wav.length-8,4); wav.write('WAVEfmt ',8);
  wav.writeUInt32LE(16,16); wav.writeUInt16LE(1,20); wav.writeUInt16LE(1,22);
  wav.writeUInt32LE(16000,24); wav.writeUInt32LE(32000,28); wav.writeUInt16LE(2,32);
  wav.writeUInt16LE(16,34); wav.write('data',36); wav.writeUInt32LE(32000,40);
  for(let i=0;i<16000;i++) wav.writeInt16LE(Math.round(6000*Math.sin(2*Math.PI*440*i/16000)),44+2*i);
  await fs.writeFile(sample,wav);
  const edge = process.env.COACH_EDGE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
  const proc = spawn(edge,['--headless','--disable-gpu','--mute-audio','--no-first-run',
    '--disable-extensions','--autoplay-policy=no-user-gesture-required','--remote-debugging-port=0',
    '--user-data-dir='+profile,appUrl],{stdio:'ignore',windowsHide:true});
  let ws, send;
  try {
    const port = await until(async()=> {
      try { return (await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0].trim(); }
      catch { return null; }
    });
    const tab = await until(async()=> (await (await fetch('http://127.0.0.1:'+port+'/json/list')).json())
      .find(t=>t.type==='page' && t.url.startsWith(appUrl+'/')));
    ws = new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise((ok,fail)=>{ws.onopen=ok;ws.onerror=fail});
    let id=0;
    const waiting=new Map();
    ws.onmessage=({data})=>{
      const msg=JSON.parse(data);
      if(waiting.has(msg.id)){waiting.get(msg.id)(msg);waiting.delete(msg.id);}
    };
    send=async(method,params={})=>{
      const key=++id;
      const promise=new Promise(resolve=>waiting.set(key,resolve));
      ws.send(JSON.stringify({id:key,method,params}));
      const result=await promise;
      if(result.error)throw Error(result.error.message);
      return result.result;
    };
    const evaluate=async(expression)=>(await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true})).result.value;
    async function upload(index) {
      const element=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelectorAll('input[type=file]')["+index+"]"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:element,files:[sample]});
    }
    await upload(0);
    await until(()=>evaluate("document.querySelector('audio')?.readyState>=2"));
    await evaluate("document.querySelector('audio').play().then(()=>true)");
    await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
    console.log('Upload and browser playback passed.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='So sánh tham chiếu').click()");
    await until(()=>evaluate("document.querySelectorAll('input[type=file]').length===2"));
    await upload(0);
    await until(()=>evaluate("document.body.innerText.includes('smoke-tone.wav')"));
    await upload(1);
    await until(()=>evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B đồng bộ'))?.textContent"));
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B đồng bộ')).click()");
    const iframe = "Array.from(document.querySelectorAll('iframe')).find(f=>f.getAttribute('srcdoc')?.includes('createBufferSource'))?.contentDocument";
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
    await evaluate(iframe+".querySelector('#play').click()");
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent==='Dừng'"));
    await evaluate(iframe+".querySelector('#b').click()");
    await until(()=>evaluate(iframe+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
    console.log('Dual-buffer A/B playback and switching passed.');
  } catch (error) {
    if (send) {
      const state=await send('Runtime.evaluate',{expression:"JSON.stringify({text:document.body.innerText.slice(-1800),frames:[...document.querySelectorAll('iframe')].map(f=>[f.title,f.contentDocument?.body?.innerText?.slice(-250)])})",returnByValue:true});
      console.error(state.result.value);
    }
    throw error;
  } finally {
    if(ws?.readyState===WebSocket.OPEN){ws.send(JSON.stringify({id:999999,method:'Browser.close'}));ws.close();}
    else proc.kill();
    for(let i=0;i<20 && proc.exitCode===null;i++) await delay(100);
    const target=path.resolve(dir);
    if(path.dirname(target)===path.resolve(os.tmpdir()) && path.basename(target).startsWith('coach-browser-'))
      await fs.rm(target,{recursive:true,force:true,maxRetries:10,retryDelay:200});
  }
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
