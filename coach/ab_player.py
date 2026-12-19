"""Browser-local, synchronized A/B loop backed by two bounded PCM previews."""
import base64
from html import escape
from io import BytesIO
from pathlib import Path
import json

import numpy as np
import soundfile as sf

from .audio import Report


def lesson_audio_uri(wav: bytes) -> str | bytes:
    """Keep short generated demos playable while Streamlit retires the old page."""
    if len(wav) > 512 * 1024:
        return wav
    return "data:audio/wav;base64," + base64.b64encode(wav).decode("ascii")


def loop_html(a: Report, b: Report, start: float, gains: tuple[float, float],
              end: float | None = None, *, abx_offsets: tuple[float, float] | None = None,
              abx_context: tuple[str, bool] | None = None) -> str:
    common_end = min(len(r.samples)/r.rate for r in (a,b))
    if end is not None:
        if not start < end <= common_end or end-start > 8.000001:
            raise ValueError("Chọn vùng nghe tối đa 8 giây nằm trong cả hai bản.")
        common_end = end
    length = min(8., common_end-start)
    if start < 0 or length <= 0:
        raise ValueError("Mốc nghe phải nằm trong cả hai tệp.")
    sources = []
    for report, gain in zip((a,b), gains):
        first = min(len(report.samples)-1,round(start*report.rate))
        count = max(1, round((start+length)*report.rate)-first)
        buf = BytesIO()
        sf.write(buf, report.samples[first:first+count]*10**(gain/20), report.rate, format="WAV", subtype="FLOAT")
        sources.append(buf.getvalue())
    if abx_offsets is None:
        return wav_loop_html(sources[0], sources[1])
    metadata = [round(t+start, 6) for t in abx_offsets] + [round(length, 6), *gains]
    return wav_loop_html(sources[0], sources[1], abx_metadata=metadata, abx_context=abx_context)


def wav_loop_html(a: bytes, b: bytes, labels: tuple[str, str] = ("A", "B"), *,
                  stem_mix: bool = False, waveform: bool = False, abx_metadata: list[float] | None = None,
                  abx_context: tuple[str, bool] | None = None) -> str:
    """Play two already bounded local WAV clips on the same Web Audio clock."""
    sources = [base64.b64encode(data).decode("ascii") for data in (a, b)]
    extra = ('<button id="mix" aria-pressed="false">A + B</button>'
             '<button id="trim" aria-pressed="false">A + B giảm 3 dB ở B</button>') if stem_mix else ""
    setup = ""
    if abx_metadata is not None:
        if stem_mix:
            raise ValueError("ABX cần hai nguồn phát riêng.")
        extra = '<button id="x" aria-pressed="false">X</button>'
        setup = Path(__file__).with_name("assets").joinpath("abx.js").read_text(encoding="utf-8")
        setup = setup.replace("ABX_METADATA", json.dumps([float(v) for v in abx_metadata], allow_nan=False))
        setup = setup.replace("ABX_CONTEXT", json.dumps(abx_context).replace("<", "\\u003c"))
    visual = ""
    if waveform:
        # One shared envelope keeps the answer hidden when switching takes.
        traces = []
        for clip in (a, b):
            audio, _ = sf.read(BytesIO(clip), dtype="float32", always_2d=True)
            edges = np.linspace(0, len(audio), 257, dtype=int)[:-1]
            traces.append(np.maximum.reduceat(np.abs(audio).max(axis=1), edges))
        peaks = np.maximum(*traces).round(4).tolist()
        visual = f'<canvas id="wave" aria-hidden="true" data-peaks="{json.dumps(peaks)}"></canvas>'
    return f"""
    {visual}<button id="play">Phát vòng lặp</button><button id="a" aria-pressed="true">{escape(labels[0])}</button>
    <button id="b" aria-pressed="false">{escape(labels[1])}</button>{extra}<span id="state" role="status"></span>
    """ + """
    <script>
    const clips = DATA;
    const nodes = [], gains = [];
    let context, buffers, selected=0;
    const play=document.querySelector('#play'), status=document.querySelector('#state');
    const modes = [[1,0],[0,1],[1,1],[1,Math.pow(10,-3/20)]];
    const buttons = Array.from(document.querySelectorAll('button[aria-pressed]'));
    let listen = () => {};
    const wave=document.querySelector('#wave');
    const peaks=wave ? JSON.parse(wave.dataset.peaks) : [];
    let started=0, animation=0;
    function draw(){
      if(!wave)return;
      const width=wave.clientWidth;
      const ctx=wave.getContext('2d');
      if(wave.width!==width*2 || wave.height!==112){wave.width=width*2;wave.height=112;}
      ctx.setTransform(2,0,0,2,0,0);ctx.clearRect(0,0,width,56);
      const pos=nodes.length ? Math.max(0,context.currentTime-started)%buffers[0].duration/buffers[0].duration : 0;
      const count=Math.floor(width/5);
      for(let i=0;i<count;i++){
        let peak=0;
        for(let j=Math.floor(i*peaks.length/count);j<(i+1)*peaks.length/count;j++)peak=Math.max(peak,peaks[j]);
        const h=Math.min(52,6+peak*93);
        ctx.fillStyle = i/count<pos ? '#ffbd85' : '#bda5ff';
        ctx.fillRect(5*i,28-h/2,3,h);
      }
      if(nodes.length && !matchMedia('(prefers-reduced-motion: reduce)').matches)
        animation=requestAnimationFrame(draw);
    }
    if(wave)new ResizeObserver(()=>{cancelAnimationFrame(animation);draw()}).observe(wave);
    ABX_SETUP
    function choose(index){
      selected=index;
      buttons.forEach((button,i)=>button.setAttribute('aria-pressed',i===index));
      gains.forEach((node,i)=>{
        const now=context.currentTime;
        if(buttons[2]?.id==='x'){
          node.gain.cancelScheduledValues(now);
          node.gain.setTargetAtTime(0,now,.003);
          node.gain.setTargetAtTime(modes[index][i],now+.025,.003);
        }else node.gain.setTargetAtTime(modes[index][i],now,.008);
      });
      listen();
    }
    buttons.forEach((button,i)=>button.onclick=()=>choose(i));
    play.onclick=async()=>{
      if(nodes.length){nodes.splice(0).forEach(n=>{n.stop();n.disconnect()});gains.splice(0).forEach(g=>g.disconnect());
        play.removeAttribute('data-playing');play.textContent='Phát vòng lặp';cancelAnimationFrame(animation);draw();return;}
      if(play.getAttribute('aria-busy')==='true')return;
      play.setAttribute('aria-busy','true');
      try{
        context ??= new AudioContext(); await context.resume();
        buffers ??= await Promise.all(clips.map(s=>context.decodeAudioData(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer)));
        const when=context.currentTime+.08, length=Math.min(...buffers.map(b=>b.duration));
        buffers.forEach((buf,i)=>{const n=context.createBufferSource(),g=context.createGain();
          n.buffer=buf;n.loop=true;n.loopEnd=length;g.gain.value=modes[selected][i];
          n.connect(g).connect(context.destination);nodes.push(n);gains.push(g);n.start(when);});
        started=when;draw();play.setAttribute('data-playing','');play.textContent='Dừng';listen();
      }catch(e){status.textContent='Không phát được đoạn lặp trong trình duyệt này.';}
      finally{play.removeAttribute('aria-busy');}
    };
    </script>
    <style>PLAYER_STYLE</style>""".replace("PLAYER_STYLE", Path(__file__).with_name("assets").joinpath("player.css").read_text(encoding="utf-8")).replace("DATA", json.dumps(sources)).replace("ABX_SETUP", setup)
