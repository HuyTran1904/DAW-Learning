// Only the validated CSV fields leave this local frame, on explicit save.
{
  const metadata = ABX_METADATA;
  const settings = ABX_CONTEXT;
  const count = 8;
  const answers = [];
  const heard = new Set();
  let target, timer, download, report;
  status.insertAdjacentHTML('afterend', `
    <p id="progress" role="status"></p>
    <button id="guess-a" disabled>X là A</button>
    <button id="guess-b" disabled>X là B</button>
    <button id="again" hidden>Thử lại</button>
    <button id="store" hidden>Lưu vào Luyện tai</button>
    <a id="save" style="color:#9cf4df" download="abx.csv" hidden>Tải CSV kết quả</a>
    <div id="review"></div>
    <style>button:disabled{opacity:.65;cursor:default}p{margin:.6rem 0}</style>`);
  const progress = document.querySelector('#progress');
  const guesses = [document.querySelector('#guess-a'), document.querySelector('#guess-b')];
  const again = document.querySelector('#again');
  const save = document.querySelector('#save');
  const review = document.querySelector('#review');
  const store = document.querySelector('#store');
  store.onclick=()=>{
    if(settings && report && answers.length===count){
      parent.postMessage({type:'abx.save',report}, window.origin);
    }
  };

  function update(){
    const missing = ['A','B','X'].filter((_,i)=>!heard.has(i));
    guesses.forEach(b=>b.disabled=missing.length>0);
    progress.textContent = 'Lượt '+(answers.length+1)+'/'+count+' · '+
      (missing.length ? 'Cần phát '+missing.join(', ') : 'Chọn bản giống X.');
  }

  listen = ()=>{
    clearTimeout(timer);
    if(!nodes.length || answers.length===count) return;
    const source = nodes[0];
    timer = setTimeout(()=>{
      if(nodes[0]!==source || context.state!=='running') return;
      heard.add(selected);
      update();
    },350);
  };

  function next(){
    target = crypto.getRandomValues(new Uint8Array(1))[0] & 1;
    modes[2] = modes[target];
    heard.clear();
    choose(0);
    update();
  }

  function finish(){
    const score = answers.filter(([truth,guess])=>truth===guess).length;
    progress.textContent = 'Đúng '+score+'/'+count+' lượt · Đoán ngẫu nhiên trung bình đúng 4/8.';
    review.textContent = 'X / bạn chọn · '+answers.map(([truth,guess],i)=>
      (i+1)+'. '+'AB'[truth]+'/'+'AB'[guess]).join(' · ');
    const id = Array.from(crypto.getRandomValues(new Uint8Array(16)),n=>n.toString(16).padStart(2,'0')).join('');
    const extra = settings ? [id,settings[0],Number(settings[1])] : [];
    const csv = ['trial,X,choice,correct,A_start_s,B_start_s,duration_s,A_gain_dB,B_gain_dB'+
      (settings?',session,metric,matched':''),
      ...answers.map(([truth,guess],i)=>[i+1,'AB'[truth],'AB'[guess],Number(truth===guess),...metadata,...extra].join(','))];
    report = csv.join('\r\n');
    download = URL.createObjectURL(new Blob([report],{type:'text/csv;charset=utf-8'}));
    store.hidden = !settings;
    save.href = download;
    again.hidden = save.hidden = false;
    guesses.forEach(b=>b.hidden=true);
    choose(0);
    buttons[2].disabled = true;
    again.focus();
  }

  guesses.forEach((button,index)=>button.onclick=()=>{
    if(heard.size!==3 || answers.length===count) return;
    if(nodes.length) play.click();
    clearTimeout(timer);
    answers.push([target,index]);
    if(answers.length===count) finish();
    else {next();play.focus();}
  });

  again.onclick=()=>{
    if(nodes.length) play.click();
    URL.revokeObjectURL(download);
    save.removeAttribute('href');
    again.hidden = save.hidden = store.hidden = true;
    report = null;
    guesses.forEach(b=>b.hidden=false);
    buttons[2].disabled = false;
    review.textContent = '';
    answers.length = 0;
    next();
    play.focus();
  };
  next();
}
