import { renderBuses } from "./audio";
import { arrange } from "./arrange10";

self.onmessage = ({ data }: { data: { style: string; bars: number } }) => {
  const start = performance.now();
  const plan = arrange(data.style, data.bars);
  const { stems } = renderBuses(plan.score, 48000, plan);
  const items = Array.from(stems);
  self.postMessage(
    { items, ms: performance.now() - start },
    { transfer: items.map(([, s]) => s.buffer) },
  );
};
