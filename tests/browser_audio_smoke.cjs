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

async function writeTone(file, frequency, opposite=false, pulseDelay=null) {
  const rate = 16000;
  const stride = opposite ? 4 : 2;
  const wav = Buffer.alloc(44 + rate * stride);
  wav.write('RIFF'); wav.writeUInt32LE(wav.length-8,4); wav.write('WAVEfmt ',8);
  wav.writeUInt32LE(16,16); wav.writeUInt16LE(1,20); wav.writeUInt16LE(stride/2,22);
  wav.writeUInt32LE(rate,24); wav.writeUInt32LE(rate*stride,28); wav.writeUInt16LE(stride,32);
  wav.writeUInt16LE(16,34); wav.write('data',36); wav.writeUInt32LE(rate*stride,40);
  for (let i=0; i<rate; i++) {
    const active=pulseDelay===null || (i+rate-pulseDelay)%(rate/4)<rate*.04;
    const value=active?Math.round(6000*Math.sin(2*Math.PI*frequency*i/rate)):0;
    wav.writeInt16LE(value,44+stride*i);
    if(opposite)wav.writeInt16LE(-value,46+stride*i);
  }
  await fs.writeFile(file,wav);
}

// Install a passive Web Audio meter alongside the connections to the actual
// destination. Both stems feed the same meter, including the player's gains.
function installMeter(root=document) {
  const frame = Array.from(root.querySelectorAll('iframe'))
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
  window.toneLevel = hz => {
    if (!meter) return -200;
    const bins = new Float32Array(meter.frequencyBinCount);
    meter.getFloatFrequencyData(bins);
    return bins[Math.round(hz*meter.fftSize/meter.context.sampleRate)];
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
  const zoom=process.env.COACH_ZOOM==="1";
  if(zoom){
    await fs.mkdir(path.join(profile,"Default"),{recursive:true});
    const prefs={partition:{default_zoom_level:{x:Math.log(2)/Math.log(1.2)}}};
    await fs.writeFile(path.join(profile,"Default","Preferences"),JSON.stringify(prefs));
  }
  const proc = spawn(browser,[...(zoom?["--window-size=1440,900","--force-device-scale-factor=1"]:[]),'--headless' ,'--disable-gpu','--mute-audio','--no-first-run',
    '--disable-extensions','--autoplay-policy=no-user-gesture-required','--remote-debugging-port=0',
    '--user-data-dir='+profile,appUrl],{stdio:'ignore',windowsHide:true});
  let launchError;
  proc.on('error', error => { launchError = error; });
  let ws, send;
  const failedMedia = [];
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
      if(msg.method==="Network.responseReceived"){
        const {status,url}=msg.params.response;
        if(status>=400 && /\/media\/[^/]+\.wav(?:\?|$)/i.test(url)){
          failedMedia.push(status);
          console.error("WAV response failed", status, new URL(url).pathname);
        }
      }
      if(waiting.has(msg.id)){waiting.get(msg.id)(msg);waiting.delete(msg.id);}
    };
    send=async(method,params={})=>{
      const key=++id;
      let timer;
      const promise=new Promise((resolve,reject)=>{
        timer=setTimeout(()=>reject(Error('Timed out waiting for '+method)),10000);
        waiting.set(key,resolve);
      });
      ws.send(JSON.stringify({id:key,method,params}));
      let result;
      try { result=await promise; }
      finally { clearTimeout(timer); waiting.delete(key); }
      if(result.error)throw Error(result.error.message);
      return result.result;
    };
    await send("Network.enable",{maxTotalBufferSize:1048576,maxResourceBufferSize:65536});
    async function evaluate(expression) {
      const reply = await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if (reply.exceptionDetails) throw Error(reply.exceptionDetails.exception?.description || reply.exceptionDetails.text);
      return reply.result.value;
    }
    // The health endpoint can respond before the first Streamlit client renders.
    const ready = () => evaluate("Boolean(document.querySelector('[data-testid=stSidebar] label'))");
    try {
      await until(ready, 30000);
    } catch (error) {
      if (await evaluate("Boolean(document.body?.innerText.trim() || document.querySelector('[data-testid=stException]'))"))
        throw error;
      console.warn("Empty Streamlit client on initial load, reloading once");
      await send("Page.reload", {ignoreCache:true});
      await until(async()=>{
        try { return await ready(); }
        catch (err) {
          if (!/context.*destroyed|Cannot find context/i.test(err.message)) throw err;
          return false;
        }
      }, 45000);
    }
    async function idle(){
      await until(()=>evaluate("document.querySelector('[data-testid=stApp]')?.getAttribute('data-test-script-state')==='notRunning'"));
    }
    async function upload(index, file) {
      const element=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelectorAll('input[type=file]')["+index+"]"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:element,files:[file]});
    }
    const navTo = name => until(()=>evaluate(`(()=>{
      const target=Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()===${JSON.stringify(name)});
      if(!target)return false;
      target.click();
      return true;
    })()`));
    async function fillNoteField(label,text){
      const field="document.querySelector('[aria-label="+JSON.stringify(label)+"]')";
      await until(()=>evaluate("Boolean("+field+")"));
      await evaluate(field+".focus()");
      await send('Input.insertText',{text});
      for(const type of ['keyDown','keyUp'])
        await send('Input.dispatchKeyEvent',{type,key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    }
    async function checkPocket(){
      await navTo('Chấm bài sản xuất');
      const skillInput="document.querySelector('.st-key-grading_skill input')";
      await until(()=>evaluate("Boolean("+skillInput+")"));
      await evaluate(skillInput+".focus()");
      await send('Input.insertText',{text:'Nghe vị trí bè'});
      await until(()=>evaluate("document.body.innerText.includes('Nghe vị trí bè so với phách')"));
      for(const type of ['keyDown','keyUp'])
        await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
      await until(()=>evaluate("document.querySelector('.st-key-goal_pocket') && document.body.innerText.includes('Tải bản A để nghe')"));
      await idle();
      const pulses=[path.join(dir,'pulse-a.wav'),path.join(dir,'pulse-b.wav')];
      await writeTone(pulses[0],440,false,480);
      await writeTone(pulses[1],440,false,160);
      await upload(0,pulses[0]);
      await fillNoteField('BPM','240');
      await until(()=>evaluate("document.body.innerText.includes('Cần thời gian của một phách')"));
      await fillNoteField('Vị trí một phách đã biết (s)','0');
      await until(()=>evaluate("document.body.innerText.includes('Cần stem của bè chơi theo phách đen')"));
      await upload(1,pulses[0]);
      const tick = async label=>{
        const el="Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes("+JSON.stringify(label)+"))";
        await until(()=>evaluate("Boolean("+el+"?.querySelector('input:not(:disabled)'))"));
        await evaluate(el+".click()");
      };
      await until(()=>evaluate("document.body.innerText.includes('Cần xác nhận căn lưới và cùng vùng xuất')"));
      await tick('Các stem xuất cùng vùng Playlist');
      await until(()=>evaluate("document.body.innerText.includes('Ba phách tại mốc nghe')"));
      await until(()=>evaluate("Boolean(document.querySelector('.st-key-grade_b input[type=file]:not(:disabled)')) && document.body.innerText.includes('Gõ phách cùng câu điệp khúc')"));
      await upload(2,pulses[1]);
      await tick('A và B cùng mốc bắt đầu');
      await tick('Đo lại stem B tại mốc A');
      await until(()=>evaluate("document.body.innerText.includes('Nạp đủ stem B để đo lại đoạn A')"));
      await upload(3,pulses[1]);
      await tick('Các stem B cùng vùng xuất');
      const pulseFrame="document.querySelector('.st-key-pulse-revision iframe')?.contentDocument";
      await until(()=>evaluate("document.body.innerText.includes('A +30 ms · B +10 ms') && Boolean("+pulseFrame+"?.querySelector('#play'))"));
      await evaluate(pulseFrame+".querySelector('#play').click()");
      await until(()=>evaluate(pulseFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(pulseFrame+".querySelector('#b').click()");
      await until(()=>evaluate(pulseFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(pulseFrame+".querySelector('#play').click()");
      console.log('Pocket recheck played two stems against one grid at +30 and +10 ms.');
    }
    if(process.env.COACH_QUESTIONS){
      await send("Emulation.setDeviceMetricsOverride",{width:1440,height:900,deviceScaleFactor:1,mobile:false});
      const cases=JSON.parse(process.env.COACH_QUESTIONS);
      const textPresent=text=>evaluate("document.body.innerText.includes("+JSON.stringify(text)+")");
      const click=async label=>{
        const button="Array.from(document.querySelectorAll('button')).find(e=>e.offsetWidth>0 && e.innerText.trim()==="+JSON.stringify(label)+")";
        await until(()=>evaluate("Boolean("+button+"?.offsetWidth) && !"+button+".disabled"));
        await evaluate(button+".click()");
      };
      for(const [query,lesson,term,page] of cases){
        await until(()=>evaluate("Boolean(document.querySelector('.st-key-quick-question input'))"));
        await idle();
        const input="document.querySelector('.st-key-quick-question input')";
        await until(()=>evaluate(input+"?.disabled===false"));
        await evaluate(input+".select()");
        await until(()=>evaluate("document.activeElement==="+input));
        console.log("Submitting", query);
        await send("Input.insertText",{text:query});
        await until(()=>evaluate(input+"?.value==="+JSON.stringify(query)));
        await click("Tìm cách xử lý");
        await until(()=>evaluate("document.querySelector('.st-key-goal-question input')?.value==="+JSON.stringify(query)));
        await until(()=>textPresent("Chưa giải quyết được"));
        await idle();
        await until(()=>textPresent(term));
        const expected="https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/"+page+".htm";
        await until(()=>evaluate("Array.from(document.querySelectorAll('a[href]')).some(link=>link.href==="+JSON.stringify(expected)+")"));
        if(lesson){
          await until(()=>textPresent('· '+lesson));
          await click('Xem bài và nghe mẫu A/B');
          await until(()=>textPresent('Thử ngay'));
          await idle();
          await until(()=>evaluate("Boolean(document.querySelector('.st-key-selected_skill'))"));
        }else{
          if(await textPresent("Chọn bài để áp dụng"))throw Error("Unnecessary lesson");
          await click("Chưa giải quyết được");
          await idle();
        }
        console.log("Verified "+query);
        const sidebar="document.querySelector('[data-testid=stSidebar]')";
        if(await evaluate(sidebar+".getAttribute('aria-expanded')==='false'")){
          await evaluate("document.querySelector('[data-testid=stExpandSidebarButton]').click()");
        }
        await click("Phòng học");
      }
      await until(()=>textPresent("Tìm cách xử lý"));
      return;
    }
    if(process.env.COACH_LONG==='1'){
      if(zoom){
        await until(()=>evaluate("Boolean(document.querySelector('h1'))"));
        const sizes=await evaluate("({outer:outerWidth,inner:innerWidth,dpr:devicePixelRatio,pinch:visualViewport.scale})");
        // Compare against the content bitmap. outerWidth includes native window borders.
        const png=Buffer.from((await send("Page.captureScreenshot",{format:"png"})).data,"base64");
        const pixels=png.readUInt32BE(16);
        console.log("Edge zoom measurements",sizes,"content pixels",pixels);
        if(Math.abs(sizes.dpr-2)>.01 || Math.abs(sizes.inner*2-pixels)>2 || sizes.pinch!==1)
          throw Error("Browser did not apply 200% zoom");
        await keyboardSample();
      }
      const has = text => evaluate("document.body.innerText.includes("+JSON.stringify(text)+")");
      const click = label => evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.trim()==="+JSON.stringify(label)+").click()");
      await navTo("Audio Analyzer");
      await until(()=>evaluate("Boolean(document.querySelector('.st-key-analyzer-drop input[type=file]'))"));
      for(const [seconds,rate,size] of [[120,44100,2],[300,48000,3]]){
        const stride=size*2, wav=Buffer.alloc(44+rate*seconds*stride);
        (await fs.readFile(sample)).copy(wav,0,0,44);
        wav.writeUInt32LE(wav.length-8,4); wav.writeUInt16LE(2,22);
        wav.writeUInt32LE(rate,24); wav.writeUInt32LE(rate*stride,28); wav.writeUInt16LE(stride,32);
        wav.writeUInt16LE(size*8,34); wav.writeUInt32LE(wav.length-44,40);
        for(let i=0;i<rate/10;i++){
          wav.writeIntLE(Math.round(2**(size*8-2)*Math.sin(i*2*Math.PI*440/rate)),44+i*stride,size);
        }
        wav.writeIntLE(-3*2**(size*8-3),wav.length-size,size);
        const song=path.join(dir,'song-'+seconds+'.wav');
        await fs.writeFile(song,wav);
        await upload(0,song);
        if(seconds===120){
          await until(()=>has("Toàn bài · 0–120.000"),90000);
          await until(()=>evaluate("Array.from(document.querySelectorAll('audio')).some(a=>a.duration===120)"),30000);
          console.log("120s PCM16 stereo measured and playable.");
        }
      }
      await until(()=>has("Nghe đoạn cuối"),60000);
      await idle();
      const readyClip="Array.from(document.querySelectorAll('audio')).find(a=>a.duration===10 && a.readyState>=2 && a.currentSrc)";
      const beforeTail=await until(()=>evaluate(readyClip+"?.currentSrc"),30000);
      if(zoom){
        const guide="document.activeElement?.innerText?.trim()==='Cách chọn và lưu đoạn'";
        await tabTo(guide);
        await pressKey("Enter");
        const modal="document.querySelector('[role=dialog]')";
        await until(()=>evaluate(modal+"?.innerText.includes('nạp lại WAV')"),10000);
        await pressKey("Escape");
        await until(()=>evaluate("!"+modal+" && "+guide),5000);
        console.log("Escape closed the dialog and returned focus to its trigger.");
        await tabTo("document.activeElement?.getAttribute('aria-label')==='Bắt đầu trên bản gốc (giây)'");
        await pressKey("a",2);
        await send("Input.insertText",{text:"290"});
        await pressKey("Enter");
      }else await click("Nghe đoạn cuối");
      await until(()=>has("290.000–300.000"),30000);
      await until(()=>has("299.999979"),30000);
      await idle();
      // A rerun can replace the audio tag between a readiness check and playback.
      const {peak}=await until(()=>evaluate(`(async()=>{
        const a=${readyClip};
        if(!a || a.currentSrc===${JSON.stringify(beforeTail)})return null;
        const ctx=new AudioContext({sampleRate:48000});
        const pcm=await ctx.decodeAudioData(await (await fetch(a.src)).arrayBuffer());
        const tail=pcm.getChannelData(1).at(-1);
        a.currentTime=9.75;
        await a.play();
        await ctx.close();
        return {peak:tail};
      })()`),30000);
      if(Math.abs(peak+.75)>1e-5) throw Error("Incorrect pulse "+peak);
      await until(()=>evaluate("Array.from(document.querySelectorAll('audio')).some(a=>a.duration===10 && a.ended)"));
      if(zoom){
        for(const [name,text] of [["Tên dự án","Long test"],["Phiên bản","Tail"]]){
          await tabTo("document.activeElement?.getAttribute('aria-label')==="+JSON.stringify(name));
          await send("Input.insertText",{text});
        }
        await tabTo("document.activeElement?.innerText?.trim()==='Lưu kết quả'");
        await pressKey("Enter");
      }else{
        await fillNoteField('Tên dự án','Long test');
        await fillNoteField('Phiên bản','Tail');
        await click('Lưu kết quả');
      }
      await until(()=>has("Đã lưu Long test · Tail"));
      console.log("300s PCM24 stereo, last ten seconds played to end, final sample verified and saved.");
      return;
    }
    if(process.env.COACH_ONLY_WEEKLY==='1'){
      const button=label=>"Array.from(document.querySelectorAll('button')).find(b=>b.innerText.trim()==="+JSON.stringify(label)+")";
      async function click(label){
        await idle();
        await until(()=>evaluate("(()=>{const b="+button(label)+";if(!b?.offsetWidth||b.disabled)return false;b.click();return true;})()"));
      }
      const contains=label=>until(()=>evaluate("document.body?.innerText.includes("+JSON.stringify(label)+")"));
      await contains('Tổng kết tuần');
      await navTo('Tổng kết tuần');
      await contains('Lưu chỉ tiêu tuần');
      async function enterNumber(label,value){
        const field="Array.from(document.querySelectorAll('[data-testid=stNumberInput]')).find(n=>n.textContent.includes("+JSON.stringify(label)+"))?.querySelector('input')";
        await until(()=>evaluate("Boolean("+field+")"));
        await evaluate(field+".focus();"+field+".select()");
        await send('Input.insertText',{text:value});
        for(const type of ['keyDown','keyUp'])
          await send('Input.dispatchKeyEvent',{type,key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
      }
      await enterNumber('Phút Production','90');
      await enterNumber('Ngày thực học','3');
      await enterNumber('Ngày luyện tai','1');
      await click('Lưu chỉ tiêu tuần');
      await contains('Đã lưu chỉ tiêu tuần');
      await contains('Phút Production · 0/90');
      await enterNumber('Số phút Production thực học trong ngày','25');
      await click('Lưu nhật ký ngày');
      await contains('Phút Production · 25/90');
      await contains('Ngày thực học · 1/3');
      await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:dir});
      await click('Tải CSV chỉ tiêu tuần');
      await until(async()=>{
        const name=(await fs.readdir(dir)).find(n=>n.startsWith('chi-tieu-') && n.endsWith('.csv'));
        if(!name)return false;
        const csv=await fs.readFile(path.join(dir,name),'utf8');
        return csv.includes('Phút Production,90,25,65') && csv.includes('Ngày thực học,3,1,2');
      });
      await click('Điều chỉnh quỹ ngày');
      await contains('Xếp lịch ôn theo quỹ 7 ngày');
      await navTo('Xếp lịch ôn theo quỹ 7 ngày');
      await contains('Đối chiếu quỹ dự kiến với chỉ tiêu tuần');
      await contains('Dự kiến 15/290 phút');
      await enterNumber('· Production','35');
      await contains('Dự kiến 15/280 phút');
      await click('Tải phân bổ 7 ngày CSV');
      await click('Tải lịch cá nhân (.ics)');
      await until(async()=>{
        const files=await fs.readdir(dir);
        const csv=files.find(n=>n.startsWith('Lich-7-ngay-') && n.endsWith('.csv'));
        const ics=files.find(n=>n.startsWith('Lich-hoc-') && n.endsWith('.ics'));
        if(!csv || !ics)return false;
        const rows=await fs.readFile(path.join(dir,csv),'utf8');
        const calendar=(await fs.readFile(path.join(dir,ics),'utf8')).replaceAll('\r\n ','');
        return rows.includes(',35,10,') && rows.includes('Phút 11–15/15') &&
          calendar.includes('Phút 1–10/15') && calendar.includes('Phút 11–15/15') &&
          calendar.split('BEGIN:VEVENT').length===3;
      });
      await navTo('Chỉ xếp trong thời gian còn lại từ hôm nay');
      await contains('Dự kiến 15/305 phút');
      console.log('Split 10+5 minute lesson, CSV, ICS and full-budget preview passed.');
      await navTo('Tổng quan');
      await contains('Checklist hoàn tất');
      await contains('Phút Production · 25/90');
      console.log('Weekly targets, journal, CSV, draft schedule and dashboard passed.');
      await navTo('Gia sư sản xuất nhạc');
      await contains('Luyện theo lịch hôm nay');
      await navTo('Luyện theo lịch hôm nay');
      await contains('Quỹ Production còn 20 phút');
      await contains('Chỉ tiêu ngày luyện tai còn thiếu');
      async function checkAudio(){
        await until(()=>evaluate("document.querySelector('audio')?.readyState>=2"));
        await evaluate("document.querySelector('audio').play().then(()=>true)");
        await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
        await evaluate("document.querySelector('audio').pause()");
      }
      await checkAudio();
      await evaluate("Array.from(document.querySelectorAll('summary')).find(s=>s.textContent.includes('Ghi nhanh buổi vừa học')).click()");
      const lessonField="Array.from(document.querySelectorAll('[data-testid=stSelectbox]')).find(s=>s.textContent.includes('Bài vừa học'))?.querySelector('input')";
      await until(()=>evaluate("Boolean("+lessonField+")"));
      await evaluate(lessonField+".focus()");
      await send('Input.insertText',{text:'Phách và nhịp 4/4'});
      await until(()=>evaluate("Array.from(document.querySelectorAll('[role=option]')).some(e=>e.textContent.includes('Phách và nhịp 4/4'))"));
      for(const type of ['keyDown','keyUp'])
        await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
      await enterNumber('Số phút vừa học thêm','5');
      await click('Cộng vào nhật ký hôm nay');
      await contains('Đã cộng 5 phút');
      await contains('Quỹ Production còn 15 phút');
      await contains('Tiếp tục từ phút 6 trong 10 phút');
      await checkAudio();
      await evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.startsWith('Ôn tai ·')).click()");
      await contains('Câu 1 · Mức 1');
      await contains('Bạn nghe thấy gì?');
      await checkAudio();
      await evaluate("document.querySelector('form input[type=radio], [data-testid=stForm] input[type=radio]').click()");
      await click('Kiểm tra');
      await contains('Câu 2 · Mức');
      await until(()=>evaluate("document.querySelectorAll('audio').length>=2 && Array.from(document.querySelectorAll('audio')).every(a=>a.readyState>=2)"));
      await navTo('Tổng quan');
      await contains('Ngày luyện tai · 1/1');
      await contains('Phút Production · 30/90');
      await navTo('Lịch học ngày');
      await contains('Xếp lịch ôn theo quỹ 7 ngày');
      await navTo('Xếp lịch ôn theo quỹ 7 ngày');
      await contains('đã tính 5/15 phút · còn 10 phút');
      console.log('Mentor quick log, remaining minutes and one listening day passed.');
      await navTo('Dữ liệu và quyền riêng tư');
      await until(()=>evaluate("Array.from(document.querySelectorAll('summary')).some(e=>e.textContent.includes('Nghiệm thu buổi đầu'))"));
      await evaluate("Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Nghiệm thu buổi đầu')).click()");
      await click('Tải phiếu CSV trống');
      await click('Tải phiếu theo dõi 48 giờ');
      const baseFile=path.join(dir,'buoi-dau.csv'), followFile=path.join(dir,'sau-48h.csv');
      await until(async()=>{
        try {
          return (await fs.readFile(baseFile,'utf8')).includes('ly_do_dung') &&
                 (await fs.readFile(followFile,'utf8')).includes('xuat_lai');
        } catch { return false; }
      });
      await fs.appendFile(baseFile,'private1,mau,1,14,0,2,0,1,,,,15,\r\nprivate2,mau,0,5,0,1,0,0,,,private-note,,tiep_tuc\r\n');
      await fs.appendFile(followFile,'PRIVATE1,1,0,1,1\r\n');
      await upload(0,baseFile);
      await contains('Các bước cần trợ giúp');
      await upload(1,followFile);
      await contains('Tự thực hiện sau 48 giờ');
      await click('Tải báo cáo buổi đầu JSON');
      await until(async()=>{
        try{
          const raw=await fs.readFile(path.join(dir,'buoi-dau.json'),'utf8');
          const report=JSON.parse(raw);
          return !raw.toLowerCase().includes('private') && report.branches[0]['Hoàn thành (%)']===50 &&
            report.branches[0]['Chưa có kết quả 48h']===1 &&
            report.help_by_stage[1]['Phiên cần giúp']===2 && report.help_by_stage[1]['Tổng lượt giúp']===3 &&
            report.follow_up.map(r=>r['Tự làm']).join(',')==='0,1,1';
        }catch{return false;}
      });
      console.log('First-session observer CSVs, follow-up and aggregate-only JSON passed.');
      await evaluate("Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('60 câu độc lập')).click()");
      await until(()=>evaluate("Boolean(document.querySelector('.st-key-enable-holdout input'))"));
      await evaluate("document.querySelector('.st-key-enable-holdout input').click()");
      await contains('Tải CSV trống');
      await click('Tải CSV trống');
      const csvFile=path.join(dir,'nhan-gia-su.csv');
      await until(async()=>{
        try{return (await fs.readFile(csvFile,'utf8')).includes('split,family,source_id,section');}
        catch{return false;}
      });
      const rows=['pattern 1,pattern,,dev,old,,'];
      for(let i=2;i<=41;i++)rows.push('pattern '+i+',pattern,,test,new,manual,'+(i===41?'mixer':'playlist'));
      for(let i=0;i<10;i++)rows.push('ko co tieng '+i+',clarify,,test,silent,,','privatezzz'+i+',outside,,test,unknown,,');
      await fs.appendFile(csvFile,rows.join('\r\n'));
      const digest=require('node:crypto').createHash('sha256').update(await fs.readFile(csvFile)).digest('hex');
      await fillNoteField('SHA-256 đã khóa',digest);
      await idle();
      const labels=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-holdout-labels input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:labels,files:[csvFile]});
      await contains('Đối chiếu nguồn ở dòng 42');
      await click('Tải báo cáo không kèm câu hỏi');
      await until(async()=>{
        try{
          const raw=await fs.readFile(path.join(dir,'ket-qua-gia-su.json'),'utf8');
          const report=JSON.parse(raw);
          return !raw.includes('privatezzz') && report.sha256===digest && report.manual_audit==='pending' &&
            report.counts.action.join(',')==='40,40' && report.counts.source_top3.join(',')==='39,40' &&
            report.source_failed_lines.join(',')==='42';
        }catch{return false;}
      });
      console.log('Synthetic locked CSV, intentional source miss and private-text exclusion passed.');
      return;
    }
    if(process.env.COACH_ONLY_POCKET==='1'){
      await until(()=>evaluate("document.body?.innerText.includes('Chấm bài sản xuất')"));
      await checkPocket();
      return;
    }
    async function tabTo(condition){
      for(let count=0;count<90;count++){
        if(await evaluate(condition))return;
        await pressKey("Tab");
      }
      throw Error("Unreachable by keyboard: "+condition);
    }
    async function pressKey(key, modifiers=0){
      const code={Enter:13,Tab:9,Escape:27,a:65}[key];
      for (const type of ["keyDown","keyUp"])
        await send("Input.dispatchKeyEvent",{type,key,code:key==="a"?"KeyA":key,modifiers,windowsVirtualKeyCode:code,
          ...(key==="Enter" && type==="keyDown" ? {text:"\r",unmodifiedText:"\r"} : {})});
    }
    async function keyboardSample(){
      const frame="Array.from(document.querySelectorAll('iframe')).find(f=>f.getAttribute('srcdoc')?.includes('createBufferSource'))?.contentDocument";
      if(!zoom)await send("Emulation.setDeviceMetricsOverride",{width:720,height:450,deviceScaleFactor:2,mobile:false});
      await delay(600);
      await until(()=>evaluate("Boolean("+frame+"?.querySelector('#play'))"));
      if(!await evaluate("typeof window.measuredPeakHz==='function'"))await evaluate("("+installMeter.toString()+")()");
      if(zoom)await tabTo("document.activeElement?.tagName==='IFRAME' && "+frame+"?.activeElement?.id==='play'");
      else await evaluate(frame+".querySelector('#play').focus()");
      const focus = id=>until(()=>evaluate(frame+"?.activeElement?.id==="+JSON.stringify(id)));
      await focus("play");
      await pressKey("Enter");
      await until(()=>evaluate(frame+".querySelector('#play').textContent==='Dừng'"),5000);
      await until(()=>evaluate("window.measuredPeakHz()>0"));
      await pressKey("Tab");
      await focus("a");
      await pressKey("Tab");
      await focus("b");
      await pressKey("Enter");
      await until(()=>evaluate(frame+".querySelector('#b').getAttribute('aria-pressed')==='true'"));
      await pressKey("Tab",8);
      await focus("a");
      await pressKey("Enter");
      await until(()=>evaluate(frame+".querySelector('#a').getAttribute('aria-pressed')==='true'"));
      await pressKey("Tab",8);
      await focus("play");
      await pressKey("Enter");
      await until(()=>evaluate("window.measuredPeakHz()===0"));
      if(!await evaluate("document.documentElement.scrollWidth<=innerWidth+1"))throw Error("Overflow at 720 CSS pixels");
      console.log("Keyboard Tab, Shift+Tab, Enter, A/B, output and stop passed.",zoom?"Browser zoom 200%":"720x450 CSS pixels at scale factor 2");
      if(!zoom)await send("Emulation.clearDeviceMetricsOverride");
    }
    if(process.env.COACH_CAPTURE){
      const baseline = process.env.COACH_CAPTURE==='before';
      const screens = {'Phòng học':'home','Audio Analyzer':'analyzer','Giáo trình của tôi':'course'};
      if(baseline)Object.assign(screens,{'Cây kỹ năng':'lesson','Luyện tai':'ear','Lịch sử dự án':'history'});
      for(const pageName of Object.keys(screens)){
        await until(()=>evaluate("Array.from(document.querySelectorAll('label')).some(e=>e.textContent.trim()==="+JSON.stringify(pageName)+")"));
        await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==="+JSON.stringify(pageName)+").click()");
        await until(()=>evaluate("document.querySelector('h1')?.textContent.includes("+JSON.stringify(pageName)+")"));
      for(const [width,height] of [[1440,900],[1366,768],[768,1024],[390,844]]){
        await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
        await delay(700);
        if(process.env.COACH_CAPTURE==='after'){
          const gap=await evaluate(`(()=>{
            const hero=document.querySelector('[class*="st-key-hero-"]');
            const h=hero?.querySelector('h1'), sub=hero?.querySelector('[data-testid=stCaptionContainer] p');
            return h && sub ? sub.getBoundingClientRect().top-h.getBoundingClientRect().bottom : null;
          })()`);
          if(gap!==null && gap<0)throw Error("Header overlap "+width+" "+gap);
          const bounds=await evaluate('[document.documentElement.scrollWidth,window.innerWidth]');
          if(bounds[0]>bounds[1]+1)throw Error("Overflow "+pageName+" "+bounds);
          if(pageName==='Audio Analyzer'){
            const layout=await evaluate("Array.from(document.querySelectorAll('[data-testid=stSidebar] h3')).map(el=>el.innerText)");
            if(layout.length!==5)throw Error("Missing group headings: "+layout);
            if(width===390 || width===768){
              const toggle="document.querySelector('[data-testid=stExpandSidebarButton]')";
              if(!await evaluate("document.querySelector('[data-testid=stSidebar]')?.getAttribute('aria-expanded')==='true'")){
                await until(()=>evaluate("Boolean("+toggle+"?.offsetWidth)"));
                await evaluate(toggle+".click()");
              }
              await until(()=>evaluate("document.querySelector('[data-testid=stSidebar]')?.getAttribute('aria-expanded')==='true'"));
              await delay(350);
              await send("Input.dispatchMouseEvent",{type:"mouseMoved",x:108,y:65});
              const close="document.querySelector('[data-testid=stSidebarCollapseButton] button')";
              await until(()=>evaluate("Boolean("+close+"?.offsetWidth)"));
              await evaluate(close+".click()");
              await until(()=>evaluate("document.querySelector('[data-testid=stSidebar]')?.getAttribute('aria-expanded')==='false'"));
            }
          }
          if(width===390 && pageName==='Phòng học'){
            const player="Array.from(document.querySelectorAll('iframe')).find(f=>f.getAttribute('srcdoc')?.includes('createBufferSource'))?.contentDocument";
            await until(()=>evaluate("Boolean("+player+"?.querySelector('#play'))"));
            await evaluate("("+installMeter.toString()+")()");
            await evaluate(player+".querySelector('#play').click()");
            await until(()=>evaluate("window.measuredPeakHz()>0"));
            await evaluate(player+".querySelector('#b').click()");
            await until(()=>evaluate(player+".querySelector('#b').getAttribute('aria-pressed')==='true' && window.measuredPeakHz()>0"));
            await evaluate(player+".querySelector('#play').click()");
            await until(()=>evaluate("window.measuredPeakHz()===0"));
            console.log('Starter output A/B and stop passed at 390 px.');
          }
        }
        const shot=await send('Page.captureScreenshot' ,{format:'png'});
        await fs.mkdir('.local-grading',{recursive:true});
        const screen=screens[pageName];
        if(baseline)console.log(screen,width,await evaluate(`(()=>{
          const frames=Array.from(document.querySelectorAll("iframe"));
          const frame=frames.find(f=>f.getAttribute("srcdoc")?.includes("createBufferSource"));
          const play=frame?.contentDocument?.querySelector("#play");
          const main=document.querySelector('[data-testid="stMain"]');
          const saves=Array.from(main.querySelectorAll("button")).filter(b=>/^Lưu/.test(b.innerText)).map(b=>[b.innerText,b.getBoundingClientRect().top]);
          return {height:main.scrollHeight,playY:play?frame.getBoundingClientRect().top+play.getBoundingClientRect().top:null,saves}
        })()`));
        await fs.writeFile(path.join('.local-grading',process.env.COACH_CAPTURE+'-'+screen+'-'+width+'.png'),Buffer.from(shot.data,'base64'));
      }
      await send('Emulation.clearDeviceMetricsOverride');
      if(pageName==='Phòng học' && process.env.COACH_CAPTURE==='after')await keyboardSample();
      }
      if(['before','after'].includes(process.env.COACH_CAPTURE))return;
      await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Audio Analyzer').click()");
    }
    const iframe = "Array.from(document.querySelectorAll('iframe')).find(f=>f.getAttribute('srcdoc')?.includes('createBufferSource'))?.contentDocument";
    if(process.env.COACH_ONLY_REFERENCE==='1'){
      await until(()=>evaluate("document.body?.innerText.includes('So sánh tham chiếu')"));
      await navTo('So sánh tham chiếu');
      await until(()=>evaluate("document.querySelectorAll('input[type=file]').length===2"));
      const pcm=await fs.readFile(reference);
      pcm.fill(0,44,44+16000); // first half of B is silent
      await fs.writeFile(reference,pcm);
      await upload(0,sample);
      await until(()=>evaluate("document.body.innerText.includes('smoke-tone.wav')"));
      await upload(1,reference);
      await until(()=>evaluate("document.body.innerText.includes('Chọn hai đoạn cùng độ dài')"));
      await navTo('Chọn hai đoạn cùng độ dài');
      for(const name of ['Độ dài chung (s)','Mốc gốc B (s)']){
        const field="document.querySelector('input[aria-label="+JSON.stringify(name)+"]')";
        await until(()=>evaluate("Boolean("+field+")"));
        await evaluate(field+".focus();"+field+".select()");
        await send('Input.insertText',{text:'0.5'});
        for(const type of ['keyDown','keyUp'])
          await send('Input.dispatchKeyEvent',{type,key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
        await until(()=>evaluate("document.body.innerText.includes("+
          JSON.stringify(name.startsWith('Độ')?'A 0.000–0.500 s':'B 0.500–1.000 s')+")"));
      }
      await navTo('Tìm và nghe mốc khác biệt');
      await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
      await evaluate("("+installMeter.toString()+")()");
      await evaluate(iframe+".querySelector('#play').click()");
      await until(()=>evaluate("Math.abs(window.measuredPeakHz()-440)<20"));
      await evaluate(iframe+".querySelector('#b').click()");
      await until(()=>evaluate("Math.abs(window.measuredPeakHz()-880)<20"));
      await evaluate(iframe+".querySelector('#play').click()");
      await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:dir});
      await evaluate("Array.from(document.querySelectorAll('button')).find(el=>el.innerText.includes('Tải CSV tất cả mốc đo')).click()");
      await until(async()=>{
        try {
          const csv=await fs.readFile(path.join(dir,'moc-tham-chieu.csv'),'utf8');
          return csv.split('\n')[1].startsWith('0.0,0.5,0.5,1.0,');
        } catch { return false; }
      });
      console.log('Reference cues passed: 440 Hz then 880 Hz after silent lead, both CSV offsets verified.');
      const expected=[];
      await navTo('Luyện nghe ABX tại mốc này');
      const bridge="document.querySelector('iframe[title*=abx_player]')?.contentDocument";
      const control=id=>bridge+"?.querySelector('iframe')?.contentDocument?.querySelector('#"+id+"')";
      await until(()=>evaluate(control('guess-a')+"?.disabled"));
      await evaluate("("+installMeter.toString()+")("+bridge+")");
      for(let trial=0;trial<8;trial++){
        await evaluate(control('play')+".click()");
        await until(()=>evaluate("Math.abs(window.measuredPeakHz()-440)<20"));
        await until(()=>evaluate(control('progress')+".textContent.endsWith('phát B, X')"));
        await evaluate(control('b')+".click()");
        await until(()=>evaluate("Math.abs(window.measuredPeakHz()-880)<20"));
        await until(()=>evaluate(control('progress')+".textContent.endsWith('phát X')"));
        if(!await evaluate(control('guess-a')+".disabled")) throw Error('ABX accepted before X');
        await evaluate(control('x')+".click()");
        await until(()=>evaluate("!"+control('guess-a')+".disabled"));
        const hz=await evaluate("window.measuredPeakHz()");
        if(Math.min(Math.abs(hz-440),Math.abs(hz-880))>=20)throw Error('Unexpected X frequency '+hz);
        const actual=hz<660?'A':'B';
        const guess=trial%2===0?actual:(actual==='A'?'B':'A');
        expected.push([trial+1,actual,guess,1-trial%2,0,0.5,0.5,''].join(','));
        await evaluate(control('guess-'+guess.toLowerCase())+".click()");
      }
      await until(()=>evaluate(control('progress')+".textContent.includes('Đúng 4/8')"));
      await evaluate(control('save')+".click()");
      await until(async()=>{
        try{
          const rows=(await fs.readFile(path.join(dir,'abx.csv'),'utf8')).trim().split('\n');
          return rows.length===9 && expected.every((prefix,i)=>rows[i+1].startsWith(prefix));
        }catch{return false;}
      });
      if(process.env.COACH_TEST_ABX_HISTORY==='1'){
        await evaluate(control('store')+".click()");
        await until(()=>evaluate("document.body.innerText.includes('Đã lưu phiên ABX')"));
      }
      await evaluate(control('again')+".click()");
      await until(()=>evaluate(control('progress')+".textContent.includes('Lượt 1/8') && "+control('save')+".hidden"));
      console.log('Eight ABX trials passed with measured X, 4/8 score, CSV and restart.');
      if(process.env.COACH_TEST_ABX_HISTORY==='1'){
        const clickButton=label=>evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes("+JSON.stringify(label)+")).click()");
        await clickButton('Mở lịch sử ABX');
        await until(()=>evaluate("document.body.innerText.includes('Đúng 4/8 lượt trong 1 phiên')"));
        await evaluate("Array.from(document.querySelectorAll('summary')).find(s=>s.textContent.includes('Nhập CSV kết quả ABX')).click()");
        await upload(0,path.join(dir,'abx.csv'));
        await until(()=>evaluate("document.body.innerText.includes('Nhập phiên vào thư viện')"));
        await clickButton('Nhập phiên vào thư viện');
        await until(()=>evaluate("document.body.innerText.includes('Phiên đã có trong thư viện')"));
        await clickButton('Luyện thêm · Tương phản động');
        await until(()=>evaluate("document.body.innerText.includes('Mỗi đoạn có bốn nốt mạnh, nhẹ xen kẽ')"));
        await navTo('Lặp A/B tại cùng vị trí');
        await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
        await evaluate(iframe+".querySelector('#play').click()");
        await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent==='Dừng'"));
        await evaluate(iframe+".querySelector('#play').click()");
        console.log('ABX save, history, duplicate CSV and follow-up lesson passed.');
      }
      return;
    }
    // Listen on the three learning pages before testing uploaded audio.
    for (const [page, panel] of [
      ['Buổi học đầu tiên', 'WAV thực hành và trợ giúp'],
      ['Luyện tai', null],
      ['Cây kỹ năng', 'Nghe mẫu và kiểm tra kiến thức'],
    ]) {
      const label = "Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()===" + JSON.stringify(page) + ")";
      await until(() => evaluate("Boolean(" + label + ")"));
      await evaluate(label + ".click()");
      if (panel) {
        const summary = "Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes(" + JSON.stringify(panel) + "))";
        await until(() => evaluate("Boolean(" + summary + ")"));
        await evaluate(summary + ".click()");
      } else {
        await until(() => evaluate("document.body.innerText.includes('Bạn nghe thấy gì?')"));
      }
      await until(() => evaluate("document.querySelector('audio')?.readyState>=2"));
      await evaluate("document.querySelector('audio').play().then(()=>true)");
      await until(() => evaluate("document.querySelector('audio')?.currentTime>0.1"));
      if(!await evaluate("document.querySelector('audio').currentSrc.startsWith('data:audio/wav;base64,')"))
        throw Error("Short lesson preview depends on temporary media storage: "+page);
      console.log(page + ' played local lesson audio.');
      if (page === 'Cây kỹ năng') {
        await until(()=>evaluate("document.body.innerText.includes('Thử ngay') && document.body.innerText.includes('Lỗi thường gặp')"));
      }
      if (page === 'Buổi học đầu tiên') {
        await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:dir});
        await evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes('Tải dự án mẫu ZIP')).click()");
        await until(async()=>{
          try {
            const zip=await fs.readFile(path.join(dir,'Buoi-01.zip'));
            return zip.readUInt32LE(0)===0x04034b50 && zip.includes('Buoi-01.mid') && zip.includes('Tracks/Keys.wav');
          } catch { return false; }
        });
        console.log('Starter project ZIP downloaded with MIDI and audio.');
      }
      if (page === 'Luyện tai') {
        await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Lặp A/B tại cùng vị trí')).click()");
        await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
        await evaluate("("+installMeter.toString()+")()");
        await evaluate(iframe+".querySelector('#play').click()");
        await until(()=>evaluate("window.measuredPeakHz()>0"));
        await evaluate(iframe+".querySelector('#b').click()");
        await until(()=>evaluate(iframe+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
        await evaluate(iframe+".querySelector('#play').click()");
        await until(()=>evaluate("window.measuredPeakHz()===0"));
        console.log('Ear training A/B loop played, switched and stopped.');
        await clickText('Cao độ');
        await send('Input.insertText', {text:'Chia phách'});
        await until(()=>evaluate("document.body.innerText.includes('Chia phách')"));
        for (const type of ['keyDown','keyUp'])
          await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
        await until(()=>evaluate("document.body.innerText.includes('Chia đôi')"));
        const subdivision = "Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Chia đôi')";
        await until(()=>evaluate("Boolean("+subdivision+"?.querySelector('input:not(:disabled)'))"));
        await idle();
        await evaluate(subdivision+".click()");
        await until(()=>evaluate("Boolean("+subdivision+"?.querySelector('input:checked'))"));
        await until(()=>evaluate("Array.from(document.querySelectorAll('button')).some(e=>e.innerText.trim()==='Kiểm tra' && !e.disabled)"));
        await evaluate("Array.from(document.querySelectorAll('button')).find(e=>e.innerText.trim()==='Kiểm tra').click()");
        await until(()=>evaluate("document.body.innerText.includes('tiếng cao mỗi phách')"));
        console.log('Subdivision exercise submitted and reviewed.');
        await clickText('Chia phách');
        await send('Input.insertText',{text:'Mono và stereo'});
        await until(()=>evaluate("document.body.innerText.includes('Mono và stereo')"));
        for(const type of ['keyDown','keyUp'])
          await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
        await until(()=>evaluate("document.body.innerText.includes('A là mono')"));
        await idle();
        await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='A là mono').click()");
        await until(()=>evaluate("Array.from(document.querySelectorAll('button')).some(e=>e.innerText.trim()==='Kiểm tra' && !e.disabled)"));
        await evaluate("Array.from(document.querySelectorAll('button')).find(e=>e.innerText.trim()==='Kiểm tra').click()");
        await until(()=>evaluate("document.body.innerText.includes('Nghe cả hai đoạn sau khi cộng mono')"));
        await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe cả hai đoạn sau khi cộng mono')).click()");
        const folded = "document.querySelector('.st-key-ear-fold-down iframe')?.contentDocument";
        await until(()=>evaluate(folded+"?.querySelector('#a')?.textContent==='A mono'"));
        await evaluate(folded+".querySelector('#play').click()");
        await until(()=>evaluate(folded+"?.querySelector('#play')?.textContent==='Dừng'"));
        await evaluate(folded+".querySelector('#b').click()");
        await until(()=>evaluate(folded+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
        await evaluate(folded+".querySelector('#play').click()");
        console.log('Reviewed the stereo exercise in mono after answering.');
        await clickText('Mono và stereo');
        await send('Input.insertText', {text:'Hát theo nốt mẫu'});
        await until(()=>evaluate("document.body.innerText.includes('Hát theo nốt mẫu')"));
        for (const type of ['keyDown','keyUp'])
          await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
        await upload(0,sample);
        await until(()=>evaluate("document.body.innerText.includes('Đích 220.0 Hz')"));
        const detail = "Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Soi từng mốc'))";
        await until(()=>evaluate("Boolean("+detail+")"));
        await evaluate(detail+".click()");
        const trace = "Array.from(document.querySelectorAll('button')).find(e=>e.innerText.includes('Tải số đo từng mốc CSV'))";
        await until(()=>evaluate("Boolean("+trace+")"));
        await evaluate(trace+".click()");
        await until(async()=>{
          try {
            const csv=await fs.readFile(path.join(dir,'moc-luyen-tai.csv'),'utf8');
            return csv.includes('target_hz,error_cent') && csv.includes(',220.0,');
          } catch {return false;}
        });
        await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('So bản thu với mẫu chuẩn')).click()");
        const compare = "document.querySelector('.st-key-imitation-compare iframe')?.contentDocument";
        await until(()=>evaluate(compare+"?.querySelector('#play')?.textContent"));
        await evaluate(compare+".querySelector('#play').click()");
        await until(()=>evaluate(compare+"?.querySelector('#play')?.textContent==='Dừng'"));
        await evaluate(compare+".querySelector('#b').click()");
        await until(()=>evaluate(compare+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
        await evaluate(compare+".querySelector('#play').click()");
        await evaluate("Array.from(document.querySelectorAll('button')).find(e=>e.innerText.includes('Lưu số đo')).click()");
        await until(()=>evaluate("document.body.innerText.includes('Lượt 2') && document.body.innerText.includes('Cần ôn')"));
        await idle();
        await until(()=>evaluate("document.querySelectorAll('audio').length>=2 && Array.from(document.querySelectorAll('audio')).every(a=>a.readyState>=2 && a.currentSrc.startsWith('data:audio/wav;base64,'))"));
        console.log('Pitch response measured, saved and reviewed.');
      }
    }
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Gia sư sản xuất nhạc').click()");
    const mentorBox = "document.querySelector('input[aria-label=\"Bạn muốn luyện điều gì?\"]')";
    await until(() => evaluate("Boolean(" + mentorBox + ")"));
    await evaluate(mentorBox + ".focus()");
    await send('Input.insertText', {text:'Fruity Balance'});
    await send('Input.dispatchKeyEvent', {type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await send('Input.dispatchKeyEvent', {type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await until(() => evaluate("Array.from(document.querySelectorAll('a')).some(a=>a.href.includes('Fruity%20Balance.htm') && a.innerText.includes('Parameters'))"));
    console.log('Offline mentor found the cited Fruity Balance section.');
    await evaluate(mentorBox + ".select()");
    await send('Input.insertText',{text:'sample licensing'});
    for (const type of ['keyDown','keyUp'])
      await send('Input.dispatchKeyEvent',{type,key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await until(()=>evaluate("document.body.innerText.includes('Giáo trình cục bộ') && document.body.innerText.includes('sample_terms')"));
    await evaluate("Array.from(document.querySelectorAll('button')).find(e=>e.innerText.includes('Xem bài và nghe mẫu A/B')).click()");
    await until(()=>evaluate("document.body.innerText.includes('Tải bộ bàn giao mẫu') && document.body.innerText.includes('Tìm đúng điều kiện')"));
    console.log('English question opened the local sample terms lesson and delivery kit.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Audio Analyzer').click()");
    if(process.env.COACH_TEST_EXPORTS==='1'){
      await until(()=>evaluate("document.body.innerText.includes('Chưa có bản xuất phù hợp')"));
      const rendered=path.join(process.env.COACH_EXPORT_DIR, path.basename(dir)+'.wav');
      await fs.copyFile(sample,rendered,fs.constants.COPYFILE_EXCL);
      const button = name => "Array.from(document.querySelectorAll('button')).find(b=>b.innerText.trim()==="+JSON.stringify(name)+")";
      await until(()=>evaluate("Boolean("+button('Mở')+")"));
      await evaluate(button('Mở')+".click()");
      await until(()=>evaluate("document.querySelector('audio')?.readyState>=2 && document.body.innerText.includes('Đang nghe bản xuất')"));
      await evaluate(button('Đóng bản xuất')+".click()");
      await until(()=>evaluate("document.querySelector('input[type=file]')!=null && !document.querySelector('audio')"));
      console.log('New DAW export detected, opened and closed.');
    }
    await upload(0,sample);
    await until(()=>evaluate("document.querySelector('audio')?.readyState>=2"));
    await until(()=>evaluate("document.body.innerText.includes('Gợi ý cần nghe lại') && document.body.innerText.includes('Fruity Balance')"));
    await evaluate("document.querySelector('audio').play().then(()=>true)");
    await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
    console.log('Upload and browser playback passed.');
    // One second at 120 BPM, 480 ticks/beat, MIDI 57 (220 Hz).
    const midi = path.join(dir, 'reference.mid');
    await fs.writeFile(midi, Buffer.from('4d546864000000060000000101e04d54726b0000000d00903960874080390000ff2f00', 'hex'));
    const labPanel = "Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Phòng phân tích nâng cao'))";
    await until(()=>evaluate("Boolean("+labPanel+")"));
    await evaluate(labPanel+".click()");
    async function clickText(label) {
      const element = "Array.from(document.querySelectorAll('div,span,li')).find(e=>e.childElementCount===0 && e.textContent.trim()==="+JSON.stringify(label)+" && e.offsetWidth>0)";
      await until(()=>evaluate("Boolean("+element+")"),5000);
      await evaluate(element+".scrollIntoView({block:'center',behavior:'instant'})");
      await delay(300);
      const box=await evaluate(element+".getBoundingClientRect().toJSON()");
      const x=box.x+box.width/2, y=box.y+box.height/2;
      await send('Input.dispatchMouseEvent',{type:'mouseMoved',x,y});
      await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
      await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',buttons:0,clickCount:1});
    }
    await clickText('Chọn chế độ');
    await clickText('Cao độ đơn âm');
    const midiChoice = "Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='MIDI')";
    await until(()=>evaluate("Boolean("+midiChoice+")"));
    await idle();
    if (!await evaluate(midiChoice+".offsetWidth>0"))throw Error("Pitch controls collapsed on rerun");
    await evaluate(midiChoice+".click()");
    await until(()=>evaluate("document.body.innerText.includes('Giai điệu MIDI (.mid hoặc .midi)') && document.querySelectorAll('input[type=file]').length===2"));
    await idle();
    await upload(1,midi);
    await until(()=>evaluate("document.body.innerText.includes('1/1 nốt')"));
    const playMidi = "Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B với giai điệu MIDI'))";
    await until(()=>evaluate("Boolean("+playMidi+")"));
    await evaluate(playMidi+".click()");
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent"));
    await evaluate("("+installMeter.toString()+")()");
    await evaluate(iframe+".querySelector('#play').click()");
    await until(()=>evaluate("Math.abs(window.measuredPeakHz()-440)<20"));
    await evaluate(iframe+".querySelector('#b').click()");
    await until(()=>evaluate("Math.abs(window.measuredPeakHz()-220)<20"));
    await evaluate(iframe+".querySelector('#play').click()");
    await until(()=>evaluate("window.measuredPeakHz()===0"));
    console.log('MIDI upload and loop passed: 440 Hz take to 220 Hz MIDI guide.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='So sánh tham chiếu').click()");
    await until(()=>evaluate("document.querySelector('h1')?.textContent.includes('So sánh tham chiếu')"));
    await until(()=>evaluate("document.querySelectorAll('input[type=file]').length===2"));
    await upload(0,sample);
    await until(()=>evaluate("document.body.innerText.includes('smoke-tone.wav')"));
    await upload(1,reference);
    await until(()=>evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B đồng bộ'))?.textContent"));
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Nghe A/B đồng bộ')).click()");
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
    await evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes('Tải WAV mẫu A/B')).click()");
    await until(async()=>{
      try {
        const kit=await fs.readFile(path.join(dir,'Thuc-hanh-arrangement.zip'));
        return kit.includes('A.wav') && kit.includes('B.wav') && kit.includes('Huong-dan.txt');
      } catch { return false; }
    });
    console.log('Grading practice kit downloaded.');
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
    await until(()=>evaluate("document.body.innerText.includes('RMS chorus so với verse') && document.body.innerText.includes('mỗi bên mốc vào chorus')"));
    console.log('Assigned verse and chorus at 390px and checked the transition preview.');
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
    await clickText('Pop ballad · Verse và chorus');
    await send('Input.insertText',{text:'Giai điệu và MIDI'});
    await until(()=>evaluate("document.body.innerText.includes('Giai điệu và MIDI')"));
    for(const type of ['keyDown','keyUp'])
      await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    await until(()=>evaluate("document.body.innerText.includes('Tải MIDI để đối chiếu') && document.querySelectorAll('audio').length===2"));
    if(await evaluate("document.body.innerText.includes('độ lệch trung vị lớn nhất')"))throw Error('Melody result revealed before review');
    console.log('Melody review loaded two WAVs and the MIDI reference.');
    await clickText('Ballad · Giai điệu và MIDI');
    await send('Input.insertText',{text:'Kiểm tra đỉnh bản master'});
    await until(()=>evaluate("document.body.innerText.includes('Kiểm tra đỉnh bản master')"));
    for(const type of ['keyDown','keyUp'])
      await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    await until(()=>evaluate("document.body.innerText.includes('So đỉnh mẫu và đỉnh nội suy') && document.querySelectorAll('audio').length===1 && document.querySelector('audio')?.readyState>=2"));
    console.log('Master review loaded without stems.');
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.trim()==='Chấm bài sản xuất').click()");
    await clickText('Nghe chuyển tiếp verse → chorus');
    await send('Input.insertText',{text:'Nghe độ hụt'});
    await until(()=>evaluate("document.body.innerText.includes('Nghe độ hụt')"));
    for(const type of ['keyDown','keyUp'])
      await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    const reversed=path.join(dir,'opposite.wav');
    await writeTone(reversed,440,true);
    await upload(0,reversed);
    await until(()=>evaluate("document.body.innerText.includes('im lặng khi cộng mono') && "+iframe+"?.querySelector('#b')?.textContent==='Mono'"));
    await evaluate(iframe+".querySelector('#play').click()");
    await until(()=>evaluate(iframe+"?.querySelector('#play')?.textContent==='Dừng'"));
    await evaluate(iframe+".querySelector('#b').click()");
    await until(()=>evaluate(iframe+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
    await evaluate(iframe+".querySelector('#play').click()");
    console.log('Stereo fold-down reported cancellation and switched to Mono.');
    await clickText('Nghe độ hụt khi chuyển stereo sang mono');
    await send('Input.insertText',{text:'Chọn âm cho bè chính'});
    await until(()=>evaluate("document.body.innerText.includes('Chọn âm cho bè chính')"));
    for(const type of ['keyDown','keyUp'])
      await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    await until(()=>evaluate("document.body.innerText.includes('Nhạc cụ cần chọn âm')"));
    const patchBox = "Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Các stem xuất cùng vùng Playlist'))";
    await until(()=>evaluate("!!("+patchBox+")"));
    await evaluate("window.initialPatchBox="+patchBox+";true");
    await upload(1,reversed);
    await until(()=>evaluate("!window.initialPatchBox.isConnected && !!("+patchBox+")"));
    await evaluate("Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes('Các stem xuất cùng vùng Playlist')).click()");
    await until(()=>evaluate("document.body.innerText.includes('dải 2–4 kHz chiếm') && document.body.innerText.includes('Nghe riêng nhạc cụ A')"));
    await until(()=>evaluate("document.body.innerText.includes('Nghe A/B theo thể loại') && document.body.innerText.includes('Đo trực tiếp trên tín hiệu')"));
    console.log('Patch spectrum, isolated excerpt and genre prompts loaded.');
    const studioSearch = "document.querySelector('input[aria-label=\"Tìm trong Studio\"]')";
    await evaluate(studioSearch+".focus()");
    await send('Input.insertText',{text:'duong di tin hieu'});
    for(const type of ['keyDown','keyUp'])
      await send('Input.dispatchKeyEvent',{type,key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    const openStudioResult = "Array.from(document.querySelectorAll('button')).find(b=>b.textContent.includes('Mở kết quả'))";
    await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Đường đi tín hiệu')"));
    console.log('Found studio lesson by title.');
    await evaluate(openStudioResult+".click()");
    await until(()=>evaluate("document.body.innerText.includes('Lần theo tín hiệu từ đầu vào qua track') && "+studioSearch+".value===''"));
    console.log('Global search opened the signal flow lesson without accents.');
    if(process.env.COACH_TEST_EXPORTS==='1'){

      async function pressButton(name){
        await idle();
        await until(()=>evaluate(
          "(()=>{const button=Array.from(document.querySelectorAll('button')).find(b=>b.innerText.trim()==="+
          JSON.stringify(name)+" && !b.disabled); if(!button)return false; button.click(); return true;})()"));
      }
      await navTo('Audio Analyzer');
      await upload(0,sample);
      await until(()=>evaluate("document.body.innerText.includes('Lưu phiên bản')"));
      await fillNoteField('Tên dự án','Demo notes');
      await fillNoteField('Phiên bản','Take 1');
      await pressButton('Lưu kết quả');
      await until(()=>evaluate("document.body.innerText.includes('Đã lưu Demo notes')"));
      await navTo('Lịch sử dự án');
      await fillNoteField('Ghi chú phiên bản','Nghe lại đầu nốt');
      await pressButton('Lưu ghi chú');
      await until(()=>evaluate("document.body.innerText.includes('Đã cập nhật ghi chú')"));
      const notePanel = "Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Nghe từ mốc đã lưu'))";
      await until(()=>evaluate("Boolean("+notePanel+")"));
      await evaluate(notePanel+".click()");
      await upload(0,sample);
      await until(()=>evaluate("document.querySelector('audio')?.readyState>=2"));
      await evaluate("document.querySelector('audio').play().then(()=>true)");
      await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
      console.log('Version note saved and verified excerpt played.');
      await navTo('Duyệt nhận xét');
      await fillNoteField('Mã người duyệt','observer-demo');
      await until(()=>evaluate("document.body.innerText.includes('Lưu phiếu nghe')"));
      async function selectReviewOption(text){
        await evaluate("document.querySelector('[data-testid=stForm] input[role=combobox]').focus()");
        await send('Input.insertText',{text});
        await until(()=>evaluate("document.body.innerText.includes("+JSON.stringify(text)+")"));
        for(const type of ['keyDown','keyUp'])
          await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
      }
      await selectReviewOption('Cần sửa');
      await fillNoteField('Bằng chứng nghe được','Hai đoạn khác mức');
      await fillNoteField('Giới hạn của nhận xét','Cần nghe cùng lời');
      await fillNoteField('Cách kiểm tra lại trong FL Studio','So lại khi cân mức');
      await pressButton('Lưu phiếu nghe');
      await until(()=>evaluate("document.body.innerText.includes('Kết quả người học thực hiện')"));
      await selectReviewOption('Đồng ý');
      await fillNoteField('Vì sao bạn chọn kết luận này?','Có mốc nghe');
      await navTo('Làm được khi có trợ giúp');
      await fillNoteField('Điều quan sát được trong FL Studio','Mẫu giả lập cần chỉ Mixer');
      await pressButton('Lưu đối chiếu');
      await until(()=>evaluate("document.body.innerText.includes('người hoàn tất')"));
      await navTo('Báo cáo pilot');
      await until(()=>evaluate("document.body.innerText.includes('Bao gồm ca tổng hợp')"));
      await navTo('Bao gồm ca tổng hợp');
      await until(()=>evaluate("document.body.innerText.includes('Tải báo cáo tổng hợp JSON')"));
      console.log('Synthetic FL Studio observation saved and pilot summary opened.');
      await navTo('Portfolio');
      await until(()=>evaluate("document.body.innerText.includes('Tạo dự án mới')"));
      await navTo('Tạo dự án mới');
      await fillNoteField('Tên dự án mới','Đêm xuân');
      await until(()=>evaluate("document.body.innerText.includes('Lưu hồ sơ')"));
      await fillNoteField('Mục tiêu luyện tập','Nghe lại bè chính');
      await pressButton('Lưu hồ sơ');
      await until(()=>evaluate("document.body.innerText.includes('Đã lưu hồ sơ Đêm xuân')"));
      await navTo('Tổng quan');
      await until(()=>evaluate("!document.body.innerText.includes('Tạo dự án mới')"));
      await fillNoteField('Tìm trong Studio','dem xuan');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Đêm xuân')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.querySelector('textarea[aria-label=\"Mục tiêu luyện tập\"]')?.value==='Nghe lại bè chính'"));
      console.log('Search opened the correct portfolio profile before its first export.');
      const deliveryPanel = "Array.from(document.querySelectorAll('summary')).find(e=>e.innerText.includes('Lập và kiểm tra phiếu bàn giao'))";
      await until(()=>evaluate("Boolean("+deliveryPanel+")"));
      await evaluate(deliveryPanel+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Bản xuất cần kiểm tra')"));
      await upload(0,sample);
      await until(()=>evaluate("document.body.innerText.includes('Lập phiếu mới')"));
      await navTo('Lập phiếu mới');
      for (const [field,value] of [['Phiên bản giao','v2'],['Credit và vai trò','An'],['Mã nguồn và phạm vi sử dụng','REC-01'],['Người duyệt và trạng thái','Chờ duyệt']]) {
        await fillNoteField(field,value);
        await until(()=>evaluate("document.querySelector('[aria-label="+JSON.stringify(field)+"]')?.value==="+JSON.stringify(value)));
      }
      await until(()=>evaluate("document.body.innerText.includes('Tải phiếu bàn giao JSON')"));
      await pressButton('Tải phiếu bàn giao JSON');
      const deliveryFile=path.join(dir,'delivery.json');
      await until(async()=>{try{return JSON.parse(await fs.readFile(deliveryFile,'utf8')).version==='v2';}catch{return false;}});
      await navTo('Đối chiếu JSON');
      await until(()=>evaluate("document.body.innerText.includes('Phiếu bàn giao JSON')"));
      await upload(1,deliveryFile);
      await until(()=>evaluate("document.body.innerText.includes('Tệp khớp mã SHA-256')"));
      console.log('Exported and verified a local Portfolio delivery sheet.');
      await navTo('Dữ liệu và quyền riêng tư');
      await until(()=>evaluate("document.body.innerText.includes('Tạo bản sao SQLite')"));
      await pressButton('Tạo bản sao SQLite');
      await until(()=>evaluate("document.body.innerText.includes('Đã kiểm tra bản sao SQLite') && document.body.innerText.includes('Ghi chú theo thời gian (1)')"));
      await pressButton('Tải bản sao');
      await until(async()=>{
        try {
          const data=await fs.readFile(path.join(dir,'practice.sqlite3'));
          return data.subarray(0,15).toString()==='SQLite format 3';
        } catch {return false;}
      });
      console.log('Verified SQLite snapshot showed one timestamped note and downloaded.');
      await navTo('Buổi học đầu tiên');
      await until(()=>evaluate("document.body.innerText.includes('Kỹ năng đích')"));
      await clickText('Chưa chọn');
      await send('Input.insertText',{text:'Hợp âm ba trên piano'});
      await until(()=>evaluate("document.body.innerText.includes('Hợp âm ba trên piano')"));
      for(const type of ['keyDown','keyUp'])
        await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
      await pressButton('Lưu hồ sơ');
      await until(()=>evaluate("document.body.innerText.includes('Hoàn tất checklist 0/2 bài')"));
      await navTo('Tổng quan');
      await until(()=>evaluate("document.body.innerText.includes('Mở bài Phách và nhịp 4/4')"));
      await pressButton('Mở bài trong lộ trình');
      await until(()=>evaluate("document.body.innerText.includes('Khám phá kỹ năng') && document.body.innerText.includes('Thử ngay')"));
      console.log('Piano target opened its rhythm prerequisite from the dashboard.');
      await navTo('Gia sư sản xuất nhạc');
      await until(()=>evaluate("document.body.innerText.includes('Luyện theo lịch hôm nay')"));
      await navTo('Luyện theo lịch hôm nay');
      await until(()=>evaluate("document.body.innerText.includes('Phách và nhịp 4/4 · 10 phút') && document.querySelector('audio')?.readyState>=2"));
      await evaluate("document.querySelector('audio').play().then(()=>true)");
      await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
      await pressButton('Mở bài và ghi minh chứng');
      await until(()=>evaluate("document.body.innerText.includes('Khám phá kỹ năng') && document.body.innerText.includes('Thử ngay')"));
      console.log('Daily mentor played the scheduled rhythm sample and opened the lesson.');
      await navTo('Bài tập và tiến độ');
      await until(()=>evaluate("document.body.innerText.includes('Hồ sơ học tập')"));
      await navTo('Hồ sơ học tập');
      await until(()=>evaluate("document.body.innerText.includes('Tiến độ tích lũy theo lĩnh vực') && document.body.innerText.includes('Hát và gõ lại')"));
      await pressButton('Tải hồ sơ tiến độ JSON');
      const progressReport = await until(async()=>{
        try {return JSON.parse(await fs.readFile(path.join(dir,'tien-do.json'),'utf8'));}
        catch {return false;}
      });
      if(progressReport.areas.length!==8 || !progressReport.imitation.length || !progressReport.listening.length ||
          !progressReport.ear_days.some(r=>r.topic==='Hát theo nốt mẫu' && r.days===1 && r.first_pass===0))
        throw Error('Missing learner evidence in exported report');
      console.log('Learner report downloaded with eight areas and separate listening and performance attempts.');
      await navTo('Duyệt nhận xét');
      await until(()=>evaluate("document.body.innerText.includes('Đánh giá truy xuất nguồn')"));
      await navTo('Đánh giá truy xuất nguồn');
      await until(()=>evaluate("document.body.innerText.includes('Tải mẫu câu hỏi CSV') && document.querySelectorAll('input[type=file]').length===2"));
      await upload(1,path.resolve('tests/retrieval_queries.csv'));
      await until(()=>evaluate("document.body.innerText.includes('Tải kết quả truy xuất JSON')"));
      await pressButton('Tải kết quả truy xuất JSON');
      const retrieval = await until(async()=>{
        try {return JSON.parse(await fs.readFile(path.join(dir,'retrieval.json'),'utf8'));}
        catch {return false;}
      });
      if(retrieval.known!==24 || retrieval.top1!==24 || retrieval.correctly_empty!==4)
        throw Error('Retrieval report does not match the regression fixture');
      console.log('Retrieved all 24 source sections and abstained on four unrelated queries.');
      await fillNoteField('Tìm trong Studio','dorian');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Điệu thức Dorian')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      const lessonPanel = "Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Nghe mẫu và kiểm tra kiến thức'))";
      async function openLessonPreview(){
        // A previous lesson's expander can survive until the last render delta.
        await idle();
        await until(()=>evaluate("(()=>{const panel="+lessonPanel+";if(!panel?.offsetWidth)return false;"+
          "if(!panel.closest('details').open){panel.click();return false;}"+
          "return Boolean(panel.closest('details').querySelector('audio')?.offsetWidth);})()"));
      }
      await until(()=>evaluate("Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('Tải MIDI khớp với WAV') && document.querySelector('audio')?.readyState>=2"));
      await evaluate("document.querySelector('audio').play().then(()=>true)");
      await until(()=>evaluate("document.querySelector('audio')?.currentTime>0.1"));
      console.log('Opened Dorian lesson and played the local A/B example.');
      await fillNoteField('Tìm trong Studio','cat va dao thu tu sample');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Cắt và đảo thứ tự sample')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Chia một câu theo phách') && Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('A có bốn lát')"));
      await idle();
      await pressButton('Tải MIDI khớp với WAV');
      await until(async()=>{
        try {
          const file=await fs.readFile(path.join(dir,'sample_chop-AB.mid'));
          return file.toString('ascii',0,4)==='MThd' && file.includes(Buffer.from('sample_chop'));
        } catch { return false; }
      });
      console.log('Downloaded the sample chopping lesson MIDI.');
      await navTo('Đối chiếu MIDI theo từng phách');
      const keysInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('[class*=st-key-keys-file-] input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:keysInput,files:[path.join(dir,'sample_chop-AB.mid')]});
      const keyboardFrame="document.querySelector('.st-key-keys-comparison iframe')?.contentDocument";
      await until(()=>evaluate("document.body.innerText.includes('Khớp nốt ở 4/4 phách') && Boolean("+keyboardFrame+"?.querySelector('#play'))"));
      await evaluate(keyboardFrame+".querySelector('#play').click()");
      await until(()=>evaluate(keyboardFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(keyboardFrame+".querySelector('#b').click()");
      await until(()=>evaluate(keyboardFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(keyboardFrame+".querySelector('#play').click()");
      console.log('Imported lesson MIDI, matched four beats and switched to the submitted performance.');
      await pressButton('Tải MIDI thử velocity và pedal');
      const touchFile=path.join(dir,'sample_chop-A-pedal.mid');
      await until(async()=>{try{return (await fs.readFile(touchFile)).includes(Buffer.from('Piano'));}catch{return false;}});
      const touchInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('[class*=st-key-keys-file-] input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:touchInput,files:[touchFile]});
      await until(()=>evaluate("document.body.innerText.includes('Kênh 1 · Piano')"));
      await navTo('Xem độ dài nốt, velocity và pedal');
      await until(()=>evaluate("document.body.innerText.includes('Tải bảng nốt MIDI CSV')"));
      await pressButton('Tải bảng nốt MIDI CSV');
      await until(async()=>{try{return (await fs.readFile(path.join(dir,'not-piano.csv'),'utf8')).includes(',250.0,1,125.0,');}catch{return false;}});
      await navTo('Pedal');
      const touchFrame="document.querySelector('.st-key-keys-touch iframe')?.contentDocument";
      await until(()=>evaluate(touchFrame+"?.querySelector('#b')?.textContent==='Theo CC64'"));
      await evaluate(touchFrame+".querySelector('#play').click()");
      await until(()=>evaluate(touchFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(touchFrame+".querySelector('#b').click()");
      await until(()=>evaluate(touchFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(touchFrame+".querySelector('#play').click()");
      console.log('Verified MIDI holds, CC64 sustain CSV and synchronized pedal playback.');
      await fillNoteField('Tìm trong Studio','cc64');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Pedal ngân và thời điểm nhả CC64')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Phân biệt thời điểm nhả phím') && Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('Hai bản nhả phím sau 250 ms')"));
      await pressButton('Tải MIDI khớp với WAV');
      const lessonPedal=path.join(dir,'piano_pedal-AB.mid');
      await until(async()=>{try{return (await fs.readFile(lessonPedal)).includes(Buffer.from('piano_pedal'));}catch{return false;}});
      await navTo('Đối chiếu MIDI theo từng phách');
      await until(()=>evaluate("document.body.innerText.includes('Mẫu muốn chơi')"));
      await navTo('B');
      await until(()=>evaluate("document.body.innerText.includes('Ngân thêm 125 ms')"));
      console.log('Opened the CC64 lesson and checked its second bar.');
      await fillNoteField('Tìm trong Studio','giam am xi tren vocal');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Giảm âm xì trên vocal')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Giảm phần xì') && Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('B giảm tiếng xì tổng hợp') && document.querySelector('audio')?.readyState>=2"));
      await evaluate("document.querySelector('audio').play().then(()=>true)");
      await until(()=>evaluate("document.querySelector('audio')?.currentTime>2.4"));
      console.log('Played both segments of the vocal de-essing lesson.');
      await fillNoteField('Tìm trong Studio','do rong stereo');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Độ rộng stereo và kiểm tra mono')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Tách phần âm chung') && Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('Gộp mono để nghe thử') && document.querySelector('audio')?.readyState>=2"));
      await evaluate("window.stereoDemo=document.querySelector('audio').currentSrc;true");
      await evaluate("Array.from(document.querySelectorAll('label')).find(el=>el.innerText.includes('Gộp mono để nghe thử')).click()");
      await until(()=>evaluate("document.body.innerText.includes('Đang nghe trung bình hai kênh') && document.querySelector('audio')?.readyState>=2 && document.querySelector('audio').currentSrc!==window.stereoDemo" ));
      await evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes('Tải WAV để thử')).click()");
      await until(async()=>{
        try {
          const wav=await fs.readFile(path.join(dir,'stereo_width-AB.wav'));
          return wav.toString('ascii',0,4)==='RIFF' && wav.readUInt16LE(22)===2;
        } catch { return false; }
      });
      console.log('Switched to mono preview and downloaded the original stereo WAV.');
      await fillNoteField('Tìm trong Studio','true peak va dinh');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('True peak và đỉnh giữa các mẫu')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Nhận ra trường hợp sample peak') && Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('Đo riêng từng đoạn A/B') && document.body.innerText.includes('Đỉnh nội suy 4× (dBFS)')"));
      for (const label of ['A','B']) {
        await evaluate("Array.from(document.querySelectorAll('button')).find(b=>b.innerText.includes('Tải riêng WAV "+label+"')).click()");
        await until(async()=>{
          try {
            const wav=await fs.readFile(path.join(dir,'intersample_peak-'+label+'.wav'));
            return wav.toString('ascii',0,4)==='RIFF' && wav.readUInt32LE(40)===64000
              && (label==='A' ? wav.readInt16LE(44+32000)===0 : wav.readInt16LE(44+32000)>2000);
          } catch { return false; }
        });
      }
      console.log('Verified the mastering meter and downloaded both separate two-second WAVs.');
      const resourcePanel = "Array.from(document.querySelectorAll('summary')).find(e=>e.innerText.includes('Tài liệu thực hành và tiêu chí hoàn thành'))";
      await until(()=>evaluate("Boolean("+resourcePanel+")"));
      await evaluate(resourcePanel+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Tải sổ thực hành theo lộ trình')"));
      await pressButton('Tải sổ thực hành theo lộ trình');
      await until(async()=>{
        try {
          const workbook=await fs.readFile(path.join(dir,'Lo-trinh-intersample_peak.md'),'utf8');
          return workbook.includes('BS.1770-5') && workbook.indexOf('crest_factor ·')>=0 &&
            workbook.indexOf('crest_factor ·')<workbook.indexOf('intersample_peak ·');
        } catch { return false; }
      });
      console.log('Downloaded a prerequisite-ordered mastering workbook.');
      // Read files from our known, seekable ZIP writer and feed both takes back to the app.
      async function readPracticeFiles(archive, prefix, files=['A.mid','B.mid']){
        const practiceArchive=await fs.readFile(path.join(dir,archive));
        for(let pos=0;practiceArchive.readUInt32LE(pos)===0x04034b50;){
          const size=practiceArchive.readUInt32LE(pos+18);
          const endName=pos+30+practiceArchive.readUInt16LE(pos+26);
          const name=practiceArchive.toString('utf8',pos+30,endName);
          const start=endName+practiceArchive.readUInt16LE(pos+28);
          if(files.includes(name)){
            const data=require('node:zlib').inflateRawSync(practiceArchive.subarray(start,start+size));
            await fs.writeFile(path.join(dir,prefix+name),data);
          }
          pos=start+size;
        }
      }
      await fillNoteField('Tìm trong Studio','vong ii v i');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Hòa thanh chức năng và hợp âm mở rộng')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Mở phòng hòa âm ii–V–I')"));
      await navTo('Mở phòng hòa âm ii–V–I');
      await until(()=>evaluate("document.body.innerText.includes('35 bán âm ở A và 11 bán âm ở B')"));
      const cadenceLoop="document.querySelector('.st-key-cadence-loop iframe')?.contentDocument";
      await until(()=>evaluate("Boolean("+cadenceLoop+"?.querySelector('#play'))"));
      await evaluate("window.basicCadence="+cadenceLoop+";true");
      await navTo('Thêm bậc chín');
      await until(()=>evaluate("document.body.innerText.includes('Dm9 → G9 → Cadd9')"));
      await until(()=>evaluate(cadenceLoop+"!==window.basicCadence && Boolean("+cadenceLoop+"?.querySelector('#play'))"));
      await evaluate("delete window.basicCadence");
      await pressButton('Tải vòng ii–V–I cho DAW');
      await until(async()=>{try{await readPracticeFiles('Cadence.zip','test-');return true;}catch{return false;}});
      const cadenceInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-cadence-upload input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:cadenceInput,files:[path.join(dir,'test-B.mid')]});
      await until(()=>evaluate("document.body.innerText.includes('3/3 ô trùng số nốt MIDI với mẫu B')"));
      const cadFrame="document.querySelector('.st-key-cadence-compare iframe')?.contentDocument";
      await until(()=>evaluate("Boolean("+cadFrame+"?.querySelector('#play'))"));
      await evaluate(cadFrame+".querySelector('#play').click()");
      await until(()=>evaluate(cadFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(cadFrame+".querySelector('#b').click()");
      await until(()=>evaluate(cadFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(cadFrame+".querySelector('#play').click()");
      console.log('Compared the ninth-chord MIDI with the three-bar target and switched playback.');
      await fillNoteField('Tìm trong Studio','ban synth');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Chọn âm, tổng hợp và layering')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Mở bàn synth và phối lớp')"));
      const synthReady = async field => {
        const selector=JSON.stringify('.st-key-synth-'+field+' input');
        await until(()=>evaluate("document.querySelector("+selector+")?.disabled===false"));
      };
      await synthReady('open');
      await navTo('Mở bàn synth và phối lớp');
      await until(()=>evaluate("document.body.innerText.includes('20 nốt · mốc nửa câu 4.000 s')"));
      const synthFrame="document.querySelector('.st-key-synth-loop iframe')?.contentDocument";
      await until(()=>evaluate("Boolean("+synthFrame+"?.querySelector('#play'))"));
      await evaluate("window.demoSynthDoc="+synthFrame+";true");
      await synthReady('midi');
      const synthMidi=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-synth-midi input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:synthMidi,files:[path.join(dir,'test-B.mid')]});
      await until(()=>evaluate("document.body.innerText.includes('15 nốt · mốc nửa câu 3.450 s')"));
      // The text updates before Streamlit replaces the previous player's document.
      await until(()=>evaluate(synthFrame+"!==window.demoSynthDoc && Boolean("+synthFrame+"?.querySelector('#play'))"));
      await evaluate("delete window.demoSynthDoc");
      await evaluate(synthFrame+".querySelector('#play').click()");
      await until(()=>evaluate(synthFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(synthFrame+".querySelector('#b').click()");
      await until(()=>evaluate(synthFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(synthFrame+".querySelector('#play').click()");
      await synthReady('export');
      await navTo('Chuẩn bị gói synth cho DAW');
      await pressButton('Tải hai bản và các lớp WAV');
      await pressButton('Tải âm sắc JSON');
      await until(async()=>{
        try {
          const zip=await fs.readFile(path.join(dir,'Synth-AB.zip'));
          const patch=JSON.parse(await fs.readFile(path.join(dir,'synth.json'),'utf8'));
          return zip.includes('A/Main.wav') && zip.includes('B/Layer.wav') && patch.B.layer==='Nửa sau';
        } catch {return false;}
      });
      await pressButton('Trả B về A');
      await until(()=>evaluate("document.querySelector('.st-key-synth-layer input:checked')?.closest('label').textContent.includes('Tắt')"));
      await synthReady('load');
      const synthInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-synth-load input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:synthInput,files:[path.join(dir,'synth.json')]});
      await pressButton('Khôi phục âm sắc A/B');
      await until(()=>evaluate("document.querySelector('.st-key-synth-layer input:checked')?.closest('label').textContent.includes('Nửa sau')"));
      console.log('Played cadence MIDI through both synth patches, downloaded stems and restored the layer settings.');
      await until(()=>evaluate("document.querySelector('.st-key-synth-isolate input')?.disabled===false"));
      await navTo('Tách một nốt và xem đường bao');
      await until(()=>evaluate("document.body.innerText.includes('nhả ở 2100.00 ms')"));
      await until(()=>evaluate("document.querySelector('.st-key-synth-try-hold input')?.disabled===false"));
      await navTo('Thử đổi thời gian giữ phím');
      await until(()=>evaluate("document.body.innerText.includes('nhả ở 1000.00 ms')"));
      await pressButton('Tải WAV nốt B · giữ 1000.00 ms');
      await until(async()=>{
        try {
          const note=await fs.readFile(path.join(dir,'Synth-B-38.wav'));
          return note.toString('ascii',0,4)==='RIFF' && note.readUInt32LE(24)===44100 &&
            note.readUInt16LE(34)===24 && note.readUInt32LE(40)===3*(44100+7056+1764+1);
        } catch {return false;}
      });
      console.log('Isolated D2 and checked the WAV duration after a one-second hold.');
      await fillNoteField('Tìm trong Studio','ghep cau vocal');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Thu và ghép câu vocal')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Mở bàn ghép hai take vocal')"));
      await navTo('Mở bàn ghép hai take vocal');
      await until(()=>evaluate("document.body.innerText.includes('mốc 1.460 s')"));
      await navTo('Nghe cùng nhạc nền');
      await until(()=>evaluate("document.body.innerText.includes('Mức nhạc nền (dB)')"));
      const compFrame="document.querySelector('.st-key-comp-loop iframe')?.contentDocument";
      await until(()=>evaluate("Boolean("+compFrame+"?.querySelector('#play'))"));
      await evaluate(compFrame+".querySelector('#play').click()");
      await until(()=>evaluate(compFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(compFrame+".querySelector('#b').click()");
      await until(()=>evaluate(compFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(compFrame+".querySelector('#play').click()");
      await navTo('Tệp trên máy');
      for(const [take,hz] of [['a',220],['b',330]]){
        const filename=path.join(dir,'take-'+take+'.wav');
        await writeTone(filename,hz);
        const input=await until(async()=> (await send('Runtime.evaluate',{
          expression:"document.querySelector('.st-key-comp-"+take+" input[type=file]')"})).result.objectId);
        await send('DOM.setFileInputFiles',{objectId:input,files:[filename]});
      }
      await until(()=>evaluate("document.body.innerText.includes('mốc 0.210 s')"));
      await pressButton('Tải gói ghép vocal');
      await pressButton('Tải mốc JSON');
      await until(async()=>{
        try {
          const zip=await fs.readFile(path.join(dir,'Vocal-Comp.zip'));
          const edit=JSON.parse(await fs.readFile(path.join(dir,'comp.json'),'utf8'));
          return zip.includes('Comp.wav') && zip.includes('markers.csv') && edit.cuts[1].ms===710;
        } catch {return false;}
      });
      const editInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-comp-reload input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:editInput,files:[path.join(dir,'comp.json')]});
      await pressButton('Áp dụng mốc đã lưu');
      await until(()=>evaluate("document.body.innerText.includes('mốc 0.210 s')"));
      await readPracticeFiles('Vocal-Comp.zip','',['Comp.wav']);
      const checkInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-comp-check input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:checkInput,files:[path.join(dir,'Comp.wav')]});
      await until(()=>evaluate("document.body.innerText.includes('Tất cả mẫu âm trùng Comp.wav')"));
      await pressButton('Tải CSV đối chiếu vocal');
      await until(async()=>{
        try {
          const csv=await fs.readFile(path.join(dir,'Vocal-check.csv'),'utf8');
          return csv.includes('all,16000,0,16000,,,,0.0,0.0') && csv.includes('1,16000,1760,4960');
        } catch {return false;}
      });
      console.log('Joined two WAVs, reloaded the cuts and verified the exported PCM24 against the comparison CSV.');
      await fillNoteField('Tìm trong Studio','lap trinh groove');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Lập trình groove trống và bass')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Mở bộ tạo nhịp 16 bước')"));
      await navTo('Mở bộ tạo nhịp 16 bước');
      const beatFrame="document.querySelector('.st-key-beat-loop iframe')?.contentDocument";
      await until(()=>evaluate("document.body.innerText.includes('12 đầu nốt được dời') && Boolean("+beatFrame+"?.querySelector('#play'))"));
      await evaluate(beatFrame+".querySelector('#play').click()");
      await until(()=>evaluate(beatFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(beatFrame+".querySelector('#b').click()");
      await until(()=>evaluate(beatFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(beatFrame+".querySelector('#play').click()");
      const stepButton = "Array.from(document.querySelectorAll('.st-key-beat-0-Bass button')).find(b=>b.innerText.trim()==='1')";
      await until(()=>evaluate("Boolean("+stepButton+")"));
      await evaluate(stepButton+".click()");
      await until(()=>evaluate("document.body.innerText.includes('11 đầu nốt được dời')"));
      await evaluate("Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes('Xem mốc từng tiếng')).click()");
      await pressButton('Tải bộ nhịp A/B');
      await pressButton('Tải nhịp JSON');
      await until(async()=>{
        try {
          const zip=await fs.readFile(path.join(dir,'Groove-AB.zip'));
          const config=JSON.parse(await fs.readFile(path.join(dir,'beat.json'),'utf8'));
          return zip.includes('A/Beat.mid') && zip.includes('B/Bass.wav') && !config.steps[3].includes(1);
        } catch {return false;}
      });
      await pressButton('Về nhịp mẫu');
      await until(()=>evaluate("document.body.innerText.includes('12 đầu nốt được dời')"));
      const beatInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('.st-key-beat-reload input[type=file]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:beatInput,files:[path.join(dir,'beat.json')]});
      await pressButton('Áp dụng nhịp đã tải');
      await until(()=>evaluate("document.body.innerText.includes('11 đầu nốt được dời')"));
      // Restoring the pattern changes the checkbox widget key during the rerun.
      await idle();
      console.log('Edited and restored the 16-step groove and verified the exported stem kit.');
      await navTo('Thử dịch một nốt trong tám ô nhịp');
      await until(()=>evaluate("document.body.innerText.includes('Bass ô 5, bước 7') && Boolean(document.querySelector('.st-key-beat-eight-bars iframe')?.contentDocument?.querySelector('#play'))"));
      await pressButton('Tải bài tám ô WAV và MIDI');
      await until(async()=>{
        try {
          const zip=await fs.readFile(path.join(dir,'Groove-8.zip'));
          return ['A.mid','B.mid','A.wav','B.wav'].every(name=>zip.includes(name));
        } catch { return false; }
      });
      console.log('Verified the eight-bar exercise preview and WAV/MIDI package.');
      await readPracticeFiles('Groove-8.zip','');
      await navTo('Đối chiếu MIDI từ DAW');
      for(const [field,file] of [['first','A.mid'],['second','B.mid']]){
        const input=await until(async()=> (await send('Runtime.evaluate',{
          expression:"document.querySelector('.st-key-groove-"+field+" input[type=file]')"})).result.objectId);
        await send('DOM.setFileInputFiles',{objectId:input,files:[path.join(dir,file)]});
      }
      await until(()=>evaluate("document.body.innerText.includes('1 vị trí mẫu đổi thời điểm') && document.body.innerText.includes('200 mốc chung')"));
      const comparisonFrame="document.querySelector('.st-key-groove-audition iframe')?.contentDocument";
      await until(()=>evaluate("Boolean("+comparisonFrame+"?.querySelector('#play'))"));
      await evaluate(comparisonFrame+".querySelector('#play').click()");
      await until(()=>evaluate(comparisonFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(comparisonFrame+".querySelector('#b').click()");
      await until(()=>evaluate(comparisonFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(comparisonFrame+".querySelector('#play').click()");
      await pressButton('Tải CSV · Lần 1');
      await until(async()=>{
        try {
          const rows=await fs.readFile(path.join(dir,'Groove-1.csv'),'utf8');
          return rows.includes('Bass,33,5,7,') && rows.includes(',-30.0,');
        } catch {return false;}
      });
      console.log('Compared both MIDI takes, switched timing playback and verified the changed bass note in CSV.');
      await navTo('Lần 1 và lần 2');
      await until(()=>evaluate("document.body.innerText.includes('Vòng lặp phát trực tiếp hai lần chơi') && document.body.innerText.includes('Bass · ô 5, bước 7')"));
      await navTo('Tập lại ô này với phần đệm');
      await until(()=>evaluate("document.body.innerText.includes('Ô 5 · Bass · 120 BPM')"));
      await navTo('75%');
      await until(()=>evaluate("document.body.innerText.includes('Ô 5 · Bass · 90 BPM')"));
      await pressButton('Tải phần đệm và bè mẫu');
      await until(async()=>{
        try {
          const zip=await fs.readFile(path.join(dir,'Groove-Tap.zip'));
          return ['Mau.wav','Tap.wav','Be-mau.wav','Click.wav','Dem.wav'].every(name=>zip.includes(name));
        } catch {return false;}
      });
      console.log('Selected the revised bar and downloaded the 75% practice kit.');
      await fillNoteField('Tìm trong Studio','sidechain giua kick');
      await until(()=>evaluate(openStudioResult+"?.disabled===false && document.body.innerText.includes('Sidechain giữa kick và bass')"));
      await idle();
      await evaluate(openStudioResult+".click()");
      await until(()=>evaluate("document.body.innerText.includes('Dùng kick điều khiển mức bass') && Boolean("+lessonPanel+")"));
      await openLessonPreview();
      await until(()=>evaluate("document.body.innerText.includes('Luyện tai · Nhận biết sidechain')"));
      await pressButton('Luyện tai · Nhận biết sidechain');
      await until(()=>evaluate("document.body.innerText.includes('A giảm bass theo click') && document.body.innerText.includes('Kiểm tra')"));
      await navTo('A giảm bass theo click');
      await pressButton('Kiểm tra');
      await until(()=>evaluate("document.body.innerText.includes('hồi trong 250 ms') && document.body.innerText.includes('Câu 2 · Mức')"));
      await pressButton('Mở bài Sidechain giữa kick và bass');
      await until(()=>evaluate("document.body.innerText.includes('Dùng kick điều khiển mức bass')"));
      console.log('Submitted a sidechain trial and returned to the linked lesson.');
      await navTo('Audio Analyzer');
      await upload(0,reference);
      await until(()=>evaluate("document.body.innerText.includes('Lưu phiên bản')"));
      await fillNoteField('Tên dự án','Demo notes');
      await fillNoteField('Phiên bản','Take 2');
      await pressButton('Lưu kết quả');
      await until(()=>evaluate("document.body.innerText.includes('Đã lưu Demo notes · Take 2')"));
      await navTo('Lịch sử dự án');
      const openPanel = async label=>{
        const panel = "Array.from(document.querySelectorAll('summary')).find(e=>e.textContent.includes("+JSON.stringify(label)+"))";
        await until(()=>evaluate("Boolean("+panel+")"));
        await evaluate("if (!"+panel+".closest('details').open) "+panel+".click()");
      };
      await openPanel('Diễn biến qua các phiên bản');
      await until(()=>evaluate("document.body.innerText.includes('Tải số đo và mốc nghe JSON')"));
      await pressButton('Tải số đo và mốc nghe JSON');
      await until(async()=>{
        try {
          const log=JSON.parse(await fs.readFile(path.join(dir,'moc-nghe.json'),'utf8'));
          return log.versions.length===2 && log.versions[1].points.some(p=>p.skill==='crest_factor');
        } catch {return false;}
      });
      await openPanel('Nghe A/B theo mốc thay đổi');
      await navTo('Căn hai bản bị lệch thời điểm bắt đầu');
      await until(()=>evaluate("document.body.innerText.includes('Bản A · Take 1')"));
      await upload(0,sample);
      await upload(1,reference);
      const offsetField = `document.querySelector('[aria-label="Độ lệch B so với A (ms)"]')`;
      await until(()=>evaluate("Boolean("+offsetField+")"));
      await evaluate(offsetField+".select()");
      await fillNoteField('Độ lệch B so với A (ms)','250');
      await until(()=>evaluate(offsetField+".value==='250' && document.body.innerText.includes('Áp dụng độ lệch +250 ms')"));
      await navTo('Áp dụng độ lệch +250 ms để nghe thử');
      await until(()=>evaluate("document.body.innerText.includes('A 0.000 s và B 0.250 s')"));
      const versionsFrame = "document.querySelector('.st-key-verified-versions iframe')?.contentDocument";
      await until(()=>evaluate("document.body.innerText.includes('Đã xác minh đúng hai bản xuất') && Boolean("+versionsFrame+"?.querySelector('#play'))"));
      await evaluate(versionsFrame+".querySelector('#play').click()");
      await until(()=>evaluate(versionsFrame+"?.querySelector('#play')?.textContent==='Dừng'"));
      await evaluate(versionsFrame+".querySelector('#b').click()");
      await until(()=>evaluate(versionsFrame+"?.querySelector('#b')?.getAttribute('aria-pressed')==='true'"));
      await evaluate(versionsFrame+".querySelector('#play').click()");
      await fillNoteField('Ghi lại điều nghe được trên B','Nghe thấy nốt cao hơn');
      await pressButton('Lưu mốc nghe trên B');
      await until(()=>evaluate("document.body.innerText.includes('Đã cập nhật ghi chú')"));
      console.log('Timeline downloaded, both exports verified, loop switched and cue saved on B.');
      await navTo('Lịch học ngày');
      await openPanel('Lịch ôn 7 ngày');
      await until(()=>evaluate("document.body.innerText.includes('Tải lịch ôn CSV')"));
      await pressButton('Tải lịch ôn CSV');
      await until(async()=>{
        const name=(await fs.readdir(dir)).find(n=>n.startsWith('On-tap-') && n.endsWith('.csv'));
        if(!name)return false;
        const table=await fs.readFile(path.join(dir,name),'utf8');
        return table.includes('Nhận biết sidechain') && table.includes('Luyện tai');
      });
      console.log('Downloaded the review calendar with the scheduled listening trial.');
      await navTo('Dữ liệu và quyền riêng tư');
      await openPanel('Kiểm tra Ollama trên máy');
      await until(()=>evaluate("document.body.innerText.includes('Kiểm tra kết nối và danh sách mô hình')"));
      await pressButton('Kiểm tra kết nối và danh sách mô hình');
      await until(()=>evaluate("['Đã kết nối Ollama','Mô hình muốn thử','Không đọc được danh sách Ollama'].some(s=>document.body.innerText.includes(s))"));
      console.log('Ollama discovery completed without inference.');
      await openPanel('Đánh giá câu hỏi Analyzer');
      await upload(1,path.resolve('tests/analyzer_queries.csv'));
      await until(()=>evaluate("document.body.innerText.includes('Bộ lọc offline · đúng 3/3')"));
      if(process.env.COACH_TEST_MODEL==='qwen2.5:0.5b'){
        await until(()=>evaluate("document.body.innerText.includes('qwen2.5:0.5b') && document.body.innerText.includes('Thử hai câu hỏi bằng dữ liệu tổng hợp')"));
        await pressButton('Thử hai câu hỏi bằng dữ liệu tổng hợp');
        await until(()=>evaluate("document.body.innerText.includes('Đạt cả hai phép thử với qwen2.5:0.5b')"),100000);
        console.log('Live Ollama test passed with two synthetic requests.');
        await pressButton('Thử riêng Ollama với câu hỏi CSV');
        await until(()=>evaluate("document.body.innerText.includes('Ollama · qwen2.5:0.5b · đúng')"),100000);
        console.log('Compared offline routing and local model on a separate CSV.');
      }
      await navTo('Luyện tai');
      await until(()=>evaluate("document.body.innerText.includes('Chọn bài nghe')"));
      const pickEar = "document.querySelector('.st-key-ear_topic input')";
      await until(()=>evaluate("Boolean("+pickEar+")"));
      await evaluate(pickEar+".focus()");
      await send('Input.insertText',{text:'Ôn xen kẽ 5 câu'});
      await until(()=>evaluate("document.body.innerText.includes('Ôn xen kẽ 5 câu')"));
      for(const type of ['keyDown','keyUp'])
        await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
      for(let i=1;i<=5;i++){
        await until(()=>evaluate(`(()=>{
          const app = document.querySelector('[data-testid=stApp]');
          const heading = Array.from(document.querySelectorAll('h3'))
            .find(node => node.textContent.includes('Câu ${i}/5 ·'));
          const option = document.querySelector('[data-testid=stForm] [role=radiogroup] label');
          if (app?.getAttribute('data-test-script-state') !== 'notRunning' || !heading || !option)
            return false;
          option.click();
          return true;
        })()`));
        const ready = name => until(()=>evaluate("Array.from(document.querySelectorAll('button')).some(b=>b.innerText.trim()==="+JSON.stringify(name)+" && !b.disabled)"));
        await ready('Kiểm tra');
        await pressButton('Kiểm tra');
        const advance = i<5?'Câu tiếp theo':'Xem kết quả lượt ôn';
        await ready(advance);
        await pressButton(advance);
      }
      await until(()=>evaluate("document.body.innerText.includes('Kết quả lượt ôn · đúng')"));
      console.log('Completed five interleaved ear training trials and viewed the summary.');
      await navTo('Phân tích stem');
      await until(()=>evaluate("document.body.innerText.includes('Chọn 2–9 stem')"));
      const stemFiles = [path.join(dir,'kick.wav'),path.join(dir,'bass.wav')];
      await writeTone(stemFiles[0],100);
      await writeTone(stemFiles[1],200);
      const stemInput=await until(async()=> (await send('Runtime.evaluate',{
        expression:"document.querySelector('input[type=file][multiple]')"})).result.objectId);
      await send('DOM.setFileInputFiles',{objectId:stemInput,files:stemFiles});
      await until(()=>evaluate("document.body.innerText.includes('Các stem cùng mốc bắt đầu trên Playlist')"));
      await navTo('Các stem cùng mốc bắt đầu trên Playlist');
      const stemFrame="document.querySelector('.st-key-stem-pair-loop iframe')?.contentDocument";
      await until(()=>evaluate(stemFrame+"?.querySelector('#mix')?.textContent"));
      await evaluate("("+installMeter.toString()+")()");
      await evaluate(stemFrame+".querySelector('#play').click()");
      await until(()=>evaluate("Math.abs(window.measuredPeakHz()-100)<15"));
      await evaluate(stemFrame+".querySelector('#b').click()");
      await until(()=>evaluate("Math.abs(window.measuredPeakHz()-200)<15"));
      await evaluate(stemFrame+".querySelector('#mix').click()");
      await until(()=>evaluate("window.toneLevel(100)>-35 && window.toneLevel(200)>-35"));
      const beforeTrim=await evaluate("window.toneLevel(200)");
      await evaluate(stemFrame+".querySelector('#trim').click()");
      await until(()=>evaluate("Math.abs(window.toneLevel(200)-("+beforeTrim+")+3)<.25 && window.toneLevel(100)>-35"));
      await evaluate(stemFrame+".querySelector('#play').click()");
      await until(()=>evaluate("window.measuredPeakHz()===0"));
      console.log('Stem loop switched solos, summed both tones and reduced B by 3 dB.');
      await checkPocket();
    }
  } catch (error) {
    if (send && ws?.readyState === WebSocket.OPEN) {
      const state=await send('Runtime.evaluate',{expression:"JSON.stringify({sidebar:document.querySelector('section[data-testid=stSidebar]')?.innerText?.slice(0,240),text:document.body.innerText.slice(-1800),frames:[...document.querySelectorAll('iframe')].map(f=>[f.title,f.contentDocument?.body?.innerText?.slice(-250)])})",returnByValue:true});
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
  if(failedMedia.length)throw Error("WAV requests failed: "+failedMedia.join(", "));
}
process.exitCode = 1;
main().then(() => { process.exitCode = 0; }).catch(e=>{console.error(e.stack);});
