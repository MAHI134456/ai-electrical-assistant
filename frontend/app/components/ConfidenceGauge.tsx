"use client";

import { useEffect, useState } from "react";

export default function ConfidenceGauge({ value }: { value: number }) {
  const [angle, setAngle] = useState(-90);

  useEffect(() => {
    const clamped = Math.max(0, Math.min(100, value));
    const target = -90 + (clamped / 100) * 180;
    const t = setTimeout(() => setAngle(target), 80);
    return () => clearTimeout(t);
  }, [value]);

  const tone = value >= 70 ? "#4CAF6D" : value >= 40 ? "#F2B705" : "#E4572E";

  return (
    <div className="flex flex-col items-center">
      <svg viewBox="0 0 200 120" className="w-48 h-auto">
        <path
          d="M 15 100 A 85 85 0 0 1 76 20"
          fill="none"
          stroke="#E4572E"
          strokeWidth="10"
          strokeLinecap="round"
          opacity="0.85"
        />
        <path
          d="M 76 20 A 85 85 0 0 1 124 20"
          fill="none"
          stroke="#F2B705"
          strokeWidth="10"
          opacity="0.85"
        />
        <path
          d="M 124 20 A 85 85 0 0 1 185 100"
          fill="none"
          stroke="#4CAF6D"
          strokeWidth="10"
          strokeLinecap="round"
          opacity="0.85"
        />
        {[0, 25, 50, 75, 100].map((tick) => {
          const a = -90 + (tick / 100) * 180;
          const rad = (a * Math.PI) / 180;
          const x1 = 100 + 70 * Math.sin(rad);
          const y1 = 100 - 70 * Math.cos(rad);
          const x2 = 100 + 80 * Math.sin(rad);
          const y2 = 100 - 80 * Math.cos(rad);
          return (
            <line
              key={tick}
              x1={x1}
              y1={y1}
              x2={x2}
              y2={y2}
              stroke="var(--color-gauge-tick)"
              strokeWidth="2"
            />
          );
        })}
        <g style={{ transform: `rotate(${angle}deg)`, transformOrigin: "100px 100px", transition: "transform 900ms cubic-bezier(0.22,1,0.36,1)" }}>
          <line x1="100" y1="100" x2="100" y2="30" stroke={tone} strokeWidth="3" strokeLinecap="round" />
        </g>
        <circle cx="100" cy="100" r="6" fill={tone} />
      </svg>
      <div className="-mt-2 rounded border border-panel-border bg-badge px-4 py-1.5">
        <span className="font-mono text-2xl font-semibold tracking-tight" style={{ color: tone }}>
          {value}%
        </span>
      </div>
      <span className="mt-1 font-mono text-[10px] uppercase tracking-[0.2em] text-ink-muted">
        Confidence
      </span>
    </div>
  );
}
