import {test,expect} from "vitest";
import {renderBuses} from "./audio";
import {prototype} from "./prototype";
import {inspectPcm} from "./pcm10";

test.each([44100,48000])("exported buses share frame zero and gain at %i",async(rate)=>{
 const {target}=await prototype.load();
 const {pcm,stems}=renderBuses({...target,notes:Array(6).fill(target.notes).flat(),fullTails:true},rate);
 const a=stems.get("Kick")!,b=stems.get("Clap")!;
 expect(a.length).toBe(pcm.length);
 expect(b.length).toBe(pcm.length);
 expect(b.slice(0,Math.round(rate*.6)).every(x=>x===0)).toBeTruthy();
 expect(inspectPcm(pcm).peak).toBeCloseTo(.92);
 expect(pcm.every((x,i)=>Math.abs(x-a[i]-b[i])<.000001)).toBeTruthy();
});
