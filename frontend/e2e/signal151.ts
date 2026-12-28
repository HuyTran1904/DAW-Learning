export function calibration(gain:number){
  const b=Buffer.alloc(44+96000);
  b.write("RIFF");b.writeUInt32LE(b.length-8,4);b.write("WAVEfmt ",8);
  b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);
  b.writeUInt32LE(48000,24);b.writeUInt32LE(96000,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);
  b.write("data",36);b.writeUInt32LE(96000,40);
  for(let i=0;i<48000;i++)b.writeInt16LE(gain*Math.round(4000*Math.sin(i*Math.PI/60)),44+2*i);
  return {name:"test.wav",mimeType:"audio/wav",buffer:b};
}
