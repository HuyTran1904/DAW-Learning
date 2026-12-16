"""Browser-local, synchronized A/B loop backed by two bounded PCM previews."""
import base64
from io import BytesIO
from pathlib import Path
import json

import soundfile as sf

from .audio import Report


def loop_html(a: Report, b: Report, start: float, gains: tuple[float, float],
              end: float | None = None) -> str:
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
        sources.append(base64.b64encode(buf.getvalue()).decode("ascii"))
    return """
    <button id="play">Phát vòng lặp</button><button id="a" aria-pressed="true">A</button>
    <button id="b" aria-pressed="false">B</button><span id="state" role="status"></span>
    <script>
    const clips = DATA;
    const nodes = [], gains = [];
    let context, buffers, selected=0;
    const play=document.querySelector('#play'), status=document.querySelector('#state');
    function choose(index){
      selected=index;
      ['a','b'].forEach((id,i)=>{
        document.getElementById(id).setAttribute('aria-pressed',i===index);
        if(gains[i]) gains[i].gain.setTargetAtTime(i===index?1:0,context.currentTime,.008);
      });
    }
    document.querySelector('#a').onclick=()=>choose(0);
    document.querySelector('#b').onclick=()=>choose(1);
    play.onclick=async()=>{
      if(nodes.length){nodes.splice(0).forEach(n=>{n.stop();n.disconnect()});gains.splice(0).forEach(g=>g.disconnect());
        play.textContent='Phát vòng lặp';return;}
      play.disabled=true;
      try{
        context ??= new AudioContext(); await context.resume();
        buffers ??= await Promise.all(clips.map(s=>context.decodeAudioData(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer)));
        const when=context.currentTime+.08, length=Math.min(...buffers.map(b=>b.duration));
        buffers.forEach((buf,i)=>{const n=context.createBufferSource(),g=context.createGain();
          n.buffer=buf;n.loop=true;n.loopEnd=length;g.gain.value=i===selected?1:0;
          n.connect(g).connect(context.destination);nodes.push(n);gains.push(g);n.start(when);});
        play.textContent='Dừng';
      }catch(e){status.textContent='Không phát được đoạn lặp trong trình duyệt này.';}
      finally{play.disabled=false;}
    };
    </script>
    <style>PLAYER_STYLE</style>""".replace("PLAYER_STYLE", Path(__file__).with_name("assets").joinpath("player.css").read_text(encoding="utf-8")).replace("DATA", json.dumps(sources))
