// Run the app locally, then use Node 22+ to run this script. See docs/TESTING.md.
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

async function writeTone(file, frequency) {
  const rate = 16000;
  const wav = Buffer.alloc(44 + rate * 2);
  wav.write('RIFF'); wav.writeUInt32LE(wav.length-8,4); wav.write('WAVEfmt ',8);
  wav.writeUInt32LE(16,16); wav.writeUInt16LE(1,20); wav.writeUInt16LE(1,22);
  wav.writeUInt32LE(rate,24); wav.writeUInt32LE(rate*2,28); wav.writeUInt16LE(2,32);
  wav.writeUInt16LE(16,34); wav.write('data',36); wav.writeUInt32LE(rate*2,40);
  for (let i=0; i<rate; i++) {
    wav.writeInt16LE(Math.round(6000*Math.sin(2*Math.PI*frequency*i/rate)),44+2*i);
  }
  await fs.writeFile(file,wav);
}

// Install a passive Web Audio meter alongside the connections to the actual
// destination. Both stems feed the same meter, including the player's gains.
function installMeter() {
  const frame = Array.from(document.querySelectorAll('iframe'))
    .find(f => f.getAttribute('srcdoc')?.includes('createBufferSource')).contentWindow;
  const original = frame.AudioNode.prototype.connect;
  let meter;
  frame.AudioNode.prototype.connect = function(destination, ...ports) {
    const output = original.call(this, destination, ...ports);
    if (destination === this.context.destination) {
      if (!meter) {
        meter = this.context.createAnalyser();
        meter.fftSize = 4096;
        meter.smoothingTimeConstant = 0;
      }
      original.call(this, meter);
    }
    return output;
  };
  window.measuredPeakHz = () => {
    if (!meter) return 0;
    const bins = new Float32Array(meter.frequencyBinCount);
    meter.getFloatFrequencyData(bins);
    let peak = 0;
    for (let i=1; i<bins.length; i++) if (bins[i] > bins[peak]) peak = i;
    return bins[peak] > -60 ? peak*meter.context.sampleRate/meter.fftSize : 0;
  };
}

async function main() {
  const portNumber=Number(process.env.COACH_PORT || 8501);
  if(!Number.isInteger(portNumber) || portNumber<1 || portNumber>65535)throw Error('Invalid port');
  const appUrl='http://127.0.0.1:'+portNumber;
  await until(async () => {
    try {
      const health = await fetch(appUrl+'/_stcore/health', {signal: AbortSignal.timeout(1500)});
      return health.ok && (await health.text()).trim() === 'ok';
    } catch { return false; }
  });
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'coach-browser-'));
  const profile = path.join(dir, 'profile');
  const sample = path.join(dir, 'smoke-tone.wav');
  const reference = path.join(dir, 'smoke-reference.wav');
  await writeTone(sample,440);
  await writeTone(reference,880);
  const defaults = {
    win32: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    darwin: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    linux: 'chromium',
  };
  const browser = process.env.COACH_BROWSER || process.env.COACH_EDGE || defaults[process.platform];
  const proc = spawn(browser,['--headless','--disable-gpu','--mute-audio','--no-first-run',
    '--disable-extensions','--autoplay-policy=no-user-gesture-required','--remote-debugging-port=0',
    '--user-data-dir='+profile,appUrl],{stdio:'ignore',windowsHide:true});
  let launchError;
  proc.on('error', error => { launchError = error; });
  let ws, send;
  try {
    const port = await until(async()=> {
      if (launchError) throw launchError;
      if (proc.exitCode !== null || proc.signalCode) throw Error('Browser exited before startup: '+browser);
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
    async function evaluate(expression) {
      const reply = await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if (reply.exceptionDetails) throw Error(reply.exceptionDetails.exception?.description || reply.exceptionDetails.text);
      return reply.result.value;
    }
    async function upload(index, file) {
      const element=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelectorAll('input[type=file]')["+index+"]"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:element,files:[file]});
    }
    if(process.env.COACH_CAPTURE){
      for(const pageName of ['Audio Analyzer','Giáo trình của tôi']){
        await until(()=>evaluate("Array.from(document.querySelectorAll('label')).some(e=>e.textContent.trim()==="+JSON.stringify(pageName)+")"));
        await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==="+JSON.stringify(pageName)+").click()");
        await until(()=>evaluate("document.querySelector('h1')?.textContent.includes("+JSON.stringify(pageName)+")"));
      for(const width of [1440,390]){
        await send('Emulation.setDeviceMetricsOverride',{width,height:960,deviceScaleFactor:1,mobile:false});
        await delay(700);
        const shot=await send('Page.captureScreenshot',{format:'png'});
        await fs.mkdir('.local-grading',{recursive:true});
        const screen=pageName==='Audio Analyzer'?'analyzer':'course';
        await fs.writeFile(path.join('.local-grading',process.env.COACH_CAPTURE+'-'+screen+'-'+width+'.png'),Buffer.from(shot.data,'base64'));
      }
      await send('Emulation.clearDeviceMetricsOverride');
      }
      if(process.env.COACH_CAPTURE.endsWith('before'))return;
      await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Audio Analyzer').click()");
    }
    await upload(0,sample);
    await until(()=>evaluate("document.querySelector('audio')?.readyState>=2"));
    await until(()=>evaluate("document.body.innerText.includes('Gợi ý cần nghe lại') && document.body.innerText.includes('Fruity Balance')"));
    await evaluate("document.querySelector('audio').play().then(()=>true)");
    await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
    console.log('Upload and browser playback passed.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='So sánh tham chiếu').click()");
    await until(()=>evaluate("document.querySelectorAll('input[type=file]').length===2"));
    await upload(0,sample);
    await until(()=>evaluate("document.body.innerText.includes('smoke-tone.wav')"));
    await upload(1,reference);
    await until(()=>evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B đồng bộ'))?.textContent"));
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B đồng bộ')).click()");
    const iframe = "Array.from(document.querySelectorAll('iframe')).find(f=>f.getAttribute('srcdoc')?.includes('createBufferSource'))?.contentDocument";
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
    await evaluate("("+installMeter.toString()+")()");
    await evaluate(iframe+".querySelector('#play').click()");
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent==='Dừng'"));
    await until(()=>evaluate("Math.abs(window.measuredPeakHz()-440)<20"));
    await evaluate(iframe+".querySelector('#b').click()");
    await until(()=>evaluate(iframe+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
    await until(()=>evaluate("Math.abs(window.measuredPeakHz()-880)<20"));
    await evaluate(iframe+".querySelector('#a').click()");
    await until(()=>evaluate("Math.abs(window.measuredPeakHz()-440)<20"));
    await evaluate(iframe+".querySelector('#play').click()");
    await until(()=>evaluate("window.measuredPeakHz()===0"));
    console.log('A/B output passed: 440 Hz → 880 Hz → 440 Hz → silence.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Chấm bài sản xuất').click()");
    await until(()=>evaluate("document.body.innerText.includes('Tải bản A để nghe')"));
    await evaluate("Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Tra cứu tài liệu trên máy')).click()");
    const searchBox="document.querySelector('input[aria-label=\"Tìm nguyên tắc hoặc thao tác\"]')";
    await until(()=>evaluate("Boolean("+searchBox+")"));
    await evaluate(searchBox+".focus()");
    await send('Input.insertText',{text:'diep khuc'});
    await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await until(()=>evaluate("document.body.innerText.includes('Vocal rhythm and pitch')"));
    console.log('Unaccented Vietnamese search found the target section.');
    await evaluate("Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Tra cứu tài liệu trên máy')).click()");
    await upload(0,sample);
    await until(()=>evaluate("document.body.innerText.includes('Chưa đủ dữ liệu để đánh giá') && document.body.innerText.includes('Ưu tiên nghe lại')"));
    await upload(1,reference);
    await until(()=>evaluate("document.body.innerText.includes('A và B cùng mốc bắt đầu')"));
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('A và B cùng mốc bắt đầu')).click()");
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
    await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
    await send('Page.bringToFront');
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.isConnected"));
    await evaluate(iframe+".querySelector('#play').focus()");
    await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await until(()=>evaluate(iframe+"?.activeElement?.id==='a'"));
    if(!await evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"))throw Error('Horizontal overflow');
    for(const [label,value] of [['Dự án','Smoke project'],['Bài gốc','Smoke work'],['Tên lượt so sánh','Smoke A/B']]){
      const field="Array.from(document.querySelectorAll('input')).find(e=>e.getAttribute('aria-label')==="+JSON.stringify(label)+")";
      await until(()=>evaluate("Boolean("+field+")"));
      await evaluate(field+".focus()");
      await send('Input.insertText',{text:value});
      await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
      await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
      await until(()=>evaluate(field+".value==="+JSON.stringify(value)));
    }
    await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:dir});
    const download="Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes('Xuất ca đánh giá JSONL'))";
    await until(()=>evaluate("Boolean("+download+")"));
    await evaluate(download+".click()");
    const review=await until(async()=>{
      try{return JSON.parse(await fs.readFile(path.join(dir,'ca-cham.jsonl'),'utf8'));}
      catch{return null;}
    });
    if(review.project!=='Smoke project' || !review.revision?.sha256 || !review.grade.sources.length)throw Error('Invalid downloaded case');
    console.log('Grading passed on desktop and at 390px, including Tab navigation and JSONL download.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Tôi đã đánh dấu verse')).click()");
    const canvas = "document.querySelector('canvas.marks, .vega-embed canvas, .vega-embed svg.marks')";
    await until(()=>evaluate("document.body.innerText.includes('Chorus bắt đầu')"));
    await until(()=>evaluate(canvas+"?.width>0"));
    async function markSection(start, end, section) {
      await evaluate(canvas+".scrollIntoView({block:'center',behavior:'instant'})");
      await delay(450);
      const box=await evaluate(canvas+".getBoundingClientRect().toJSON()");
      const y=box.y+box.height*.32;
      await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:box.x+box.width*start,y});
      await send('Input.dispatchMouseEvent',{type:'mousePressed',x:box.x+box.width*start,y,button:'left',buttons:1,clickCount:1});
      for(let i=1;i<=8;i++){
        await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:box.x+box.width*(start+(end-start)*i/8),y,button:'left',buttons:1});
        await delay(30);
      }
      await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:box.x+box.width*end,y,button:'left',clickCount:1});
      const assign="Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes('Gán cho "+section+"'))";
      await delay(600);
      await until(()=>evaluate("Boolean("+assign+")"),4000);
      await evaluate(assign+".click()");
    }
    await markSection(.25,.45,'verse');
    await until(()=>evaluate("Number(document.querySelector('input[aria-label=\"Verse kết thúc (s)\"]')?.value)>0"));
    await markSection(.62,.82,'chorus');
    await until(()=>evaluate("document.body.innerText.includes('Verse có RMS')"));
    console.log('Assigned verse and chorus by dragging the waveform at 390px.');
    await send('Emulation.clearDeviceMetricsOverride');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Duyệt nhận xét').click()");
    await until(()=>evaluate("document.body.innerText.includes('Mã người duyệt') && document.querySelector('audio')?.readyState>=2"));
    await evaluate("document.querySelector('input[aria-label=\"Mã người duyệt\"]').focus()");
    await send('Input.insertText',{text:'browser-fixture'});
    await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await until(()=>evaluate("document.body.innerText.includes('Lưu phiếu nghe')"));
    if(await evaluate("document.body.innerText.includes('Đối chiếu với gia sư')"))throw Error('Grade shown before independent note');
    await evaluate("document.querySelector('audio').play().then(()=>true)");
    await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
    console.log('Independent review opened and played synthetic audio before revealing the grade.');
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
