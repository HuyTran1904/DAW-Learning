"""Offline vector cover for the lesson. All shapes are decorative."""
from base64 import b64encode
from functools import lru_cache


@lru_cache(maxsize=1)
def cover() -> str:
    # A small two-octave keyboard in front of a record at sunset.
    grooves = "".join(f'<circle r="{i}" fill="none" stroke="#b59af5" stroke-opacity="{.1 if i % 4 else .24}" stroke-width=".8"/>' for i in range(51, 127, 3))
    white = "".join(f'<rect x="{i*23}" width="22" height="84" rx="2" fill="url(#key)"/>' for i in range(15))
    black = "".join(f'<rect x="{i*23-7}" width="14" height="54" rx="2" fill="#291738"/><rect x="{i*23-6}" width="12" height="49" rx="2" fill="url(#black)"/>' for i in (1,2,4,5,6,8,9,11,12,13))
    pads = "".join(f'<rect x="{18+22*i}" y="19" rx="4" width="17" height="18" fill="{color}" stroke="#ffffff" stroke-opacity=".38"/>' for i,color in enumerate(("#ffad66","#ff9a75","#ff799a","#fc8fb7","#d6b2ff","#b69aff","#a5abff","#a2e4ed")))
    dials = "".join(f'<g transform="translate({x},26)"><circle r="10" cy="3" fill="#27183e"/><circle r="9" stroke="#ad8fdb" fill="url(#knob)"/><path d="M0 -8V-3" stroke="white" stroke-width="2" transform="rotate({a})"/></g>' for x,a in [(275,-32),(307,30),(339,70)])
    stars = "".join(f'<path transform="translate({x} {y}) scale({s})" d="M0 -10 Q1 -1 8 0 Q1 1 0 10 Q-1 1 -8 0 Q-1 -1 0 -10" fill="#ffeace"/>' for x,y,s in [(81,126,1),(160,58,.5),(468,54,1.4),(534,218,.75),(91,260,.55),(204,108,1.1),(502,107,.5)])
    lines = "".join(f'<path d="M-30 {210+i*8} C108 {290+i*6} 134 {60+i*7} 289 {128+i*8} S500 {274+i*9} 650 {115+i*5}" fill="none" stroke="#ebb1ff" stroke-opacity=".27" stroke-width="1"/>' for i in range(11))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 320">
    <defs>
      <linearGradient id="sun" x2="0" y2="1"><stop stop-color="#ffe599"/><stop offset=".6" stop-color="#ff8f82"/><stop offset="1" stop-color="#df6ec8"/></linearGradient>
      <linearGradient id="shell" x1=".1" x2=".95" y2=".4"><stop stop-color="#b795ff"/><stop offset=".25" stop-color="#8b65d7"/><stop offset="1" stop-color="#372161"/></linearGradient>
      <linearGradient id="panel" x2=".25" y2="1"><stop stop-color="#7657aa"/><stop offset=".5" stop-color="#402e68"/><stop offset="1" stop-color="#251d47"/></linearGradient>
      <linearGradient id="key" x2="0" y2="1"><stop stop-color="#9584bf"/><stop offset=".27" stop-color="#ffe9ec"/><stop offset="1" stop-color="#fff9df"/></linearGradient>
      <linearGradient id="black" x2="0" y2="1"><stop stop-color="#100c23"/><stop offset=".9" stop-color="#342648"/><stop offset="1" stop-color="#563e6e"/></linearGradient>
      <linearGradient id="knob" x2=".75" y2="1"><stop stop-color="#af9fda"/><stop offset=".5" stop-color="#44335f"/><stop offset="1" stop-color="#161226"/></linearGradient>
      <linearGradient id="label" x2="1" y2="1"><stop stop-color="#ffdb8e"/><stop offset="1" stop-color="#ff7396"/></linearGradient>
      <linearGradient id="shine" x2="1" y2=".35"><stop stop-color="#7758a7"/><stop offset=".26" stop-color="#211735"/><stop offset=".49" stop-color="#110f24"/><stop offset=".78" stop-color="#3b295c"/><stop offset="1" stop-color="#130e27"/></linearGradient>
    </defs>
    {lines}
    <circle cx="260" cy="146" r="119" fill="url(#sun)"/>
    <g transform="translate(358 158) rotate(-14)">
      <circle r="132" fill="#191126" stroke="#e6b8ff" stroke-width="2"/>
      <circle r="128" fill="url(#shine)"/>{grooves}
      <path fill="#d0b1f2" opacity=".11" d="M0 0 L-100 -78 A127 127 0 0 1 -37 -121 Z M0 0 L100 78 A127 127 0 0 1 37 121Z"/>
      <circle r="47" fill="url(#label)"/><circle r="39" fill="none" stroke="#ffecc0"/>
      <circle r="13" fill="#f78b7c"/><circle r="5" fill="#171126"/>
    </g>
    <g transform="matrix(.91 -.205 .42 .84 102 168)">
      <rect width="374" height="151" y="14" rx="15" fill="#25173d"/>
      <rect width="374" height="151" y="8" rx="15" fill="url(#shell)" stroke="#d0a4f1"/>
      <rect width="374" height="151" rx="15" fill="url(#panel)" stroke="#ffd5ed" stroke-width="2"/>
      <rect x="12" y="49" width="350" height="92" rx="4" fill="#21172b"/>
      <g transform="translate(15 51)">{white}{black}</g>
      {pads}{dials}
      <rect x="206" y="14" width="43" height="23" rx="4" fill="#19112e"/>
      <path stroke="#8affdc" stroke-width="2" fill="none" d="M210 26h5l3-6 4 12 4-15 4 13 3-7 3 3h9"/>
    </g>{stars}</svg>"""
    return "data:image/svg+xml;base64," + b64encode(svg.encode()).decode("ascii")
