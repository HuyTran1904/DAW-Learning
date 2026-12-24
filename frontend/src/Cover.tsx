const pads = ["#67eeff", "#598aff", "#a375ff", "#ff9a6a"];
// Decorative MIDI controller. Its LEDs don't represent recorded events.
export function Cover({
  active = false,
  position = 0,
}: {
  active?: boolean;
  position?: number;
} = {}) {
  const pulse = active ? Math.floor(position * 8) % 8 : -1;
  return (
    <svg
      className={"cover" + (active ? " coverLive" : "")}
      aria-hidden="true"
      viewBox="0 0 460 245"
    >
      <defs>
        {Object.entries({
          chassis: ["#718cc2", "#314261", "#151d31", "#423469"],
          key: ["#7887ac", "#d8eeff", "#f5f5ff", "#ada7e7"],
          knob: ["#a9bbe2", "#46537a", "#20283c", "#12182d"],
          rim: ["#55fcff", "#789afa", "#996bff", "#f68eff"],
        }).map(([id, colors]) => (
          <linearGradient id={id} key={id} x2={id === "key" ? 0 : 0.9} y2="1">
            {colors.map((color, i) => (
              <stop key={color} offset={i / 3} stopColor={color} />
            ))}
          </linearGradient>
        ))}
        <filter id="bloom" x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation="5" />
        </filter>
      </defs>
      <g fill="none" stroke="url(#rim)">
        {Array.from({ length: 14 }, (_, i) => (
          <path
            key={i}
            opacity={0.65 - i * 0.04}
            d={`M-50 ${110 + i * 5} Q 31 ${17 + i * 2} 85 114 T 250 110 S 360 ${-45 + i * 9} 510 ${80 + i * 5}`}
          />
        ))}
      </g>
      {Array.from({ length: 45 }, (_, i) => (
        <circle
          key={i}
          cx={(i * 73) % 453}
          cy={(i * i * 7) % 229}
          r={i % 4 === 0 ? 1.55 : 0.8}
          fill={pads[i % 3]}
        />
      ))}
      <g transform="matrix(1 -.18 .26 .82 46 78)">
        <rect
          y="17"
          width="328"
          height="180"
          rx="16"
          fill="url(#rim)"
          filter="url(#bloom)"
          opacity=".66"
        />
        <rect y="12" width="328" height="180" rx="14" fill="#090f20" />
        <rect
          width="328"
          height="180"
          rx="14"
          fill="url(#chassis)"
          stroke="url(#rim)"
          strokeWidth="2"
        />
        <rect x="9" y="9" width="310" height="162" rx="9" fill="#101728" />
        <rect
          x="19"
          y="19"
          width="91"
          height="53"
          rx="5"
          fill="#14293f"
          stroke="#445d82"
        />
        {Array.from({ length: 27 }, (_, i) => {
          const waveShift = active ? position * Math.PI * 6 : 0;
          const h = 3 + Math.sin(i * 0.43 + waveShift) ** 2 * (active ? 36 : 32);
          return (
            <path
              key={i}
              d={`M${25 + i * 3} ${45 - h / 2} v${h}`}
              stroke={pads[Math.floor(i / 10)]}
              strokeWidth={active ? "2.2" : "1.8"}
            />
          );
        })}
        {Array.from({ length: 8 }, (_, i) => (
          <g
            key={i}
            transform={`translate(${130 + (i % 4) * 27} ${31 + Math.floor(i / 4) * 32})`}
          >
            <circle
              r="11"
              fill="#060d19"
              stroke={pads[i % 3]}
              strokeDasharray="27 45"
            />
            <circle cy="-3" r="10" fill="url(#knob)" />
            <path
              d="M0 -11v6"
              stroke="white"
              strokeWidth="2"
              transform={`rotate(${i * 69 - 40})`}
            />
          </g>
        ))}
        {Array.from({ length: 8 }, (_, i) => (
          <g
            key={i}
            transform={`translate(${228 + (i % 4) * 21} ${21 + Math.floor(i / 4) * 29})`}
            fill={
              pulse === i
                ? "#ffffff"
                : pads[(i + Math.floor(i / 4)) % 4]
            }
          >
            <rect width="17" height="22" rx="4" filter="url(#bloom)" />
            <rect width="17" height="22" rx="4" stroke="#ffffff88" />
          </g>
        ))}
        {Array.from({ length: 21 }, (_, i) => (
          <rect
            key={i}
            x={17 + 14 * i}
            y="85"
            width="13"
            height="78"
            rx="2"
            fill="url(#key)"
          />
        ))}
        {Array.from(
          { length: 21 },
          (_, i) =>
            ![2, 6].includes(i % 7) && (
              <rect
                key={i}
                x={26 + 14 * i}
                y="85"
                width="9"
                height="49"
                rx="2"
                fill="#121b31"
                stroke="#434963"
              />
            ),
        )}
      </g>
    </svg>
  );
}
