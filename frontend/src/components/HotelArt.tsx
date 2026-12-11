// Procedural, license-free hotel illustrations (no third-party photos are used).
import type { ReactElement } from "react";
type Props = { style: string; seed: number; className?: string; label?: string };

const PALETTES: Record<string, [string, string, string]> = {
  skyline: ["#0e2a47", "#2f6f9f", "#f2c38b"],
  mountain: ["#163a5c", "#6aa7c9", "#f6e7cf"],
  garden: ["#1f4d3d", "#7cc0a0", "#f8e3b5"],
  sea: ["#0b3a5a", "#2bb5a8", "#fbe4c4"],
  heritage: ["#3b2a4d", "#d39a5c", "#f8dfb8"],
  city: ["#22314a", "#8aa2c2", "#efd9bd"],
  lake: ["#123d52", "#5fb3c7", "#f3e8d8"],
  forest: ["#173b2f", "#4e9a7a", "#f1e4cc"],
};

function rand(seed: number) {
  let s = seed * 9301 + 49297;
  return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
}

export default function HotelArt({ style, seed, className, label }: Props) {
  const [deep, mid, warm] = PALETTES[style] ?? PALETTES.city;
  const r = rand(seed + 7);
  const id = `g${style}${seed}`;
  const windows: ReactElement[] = [];
  const bx = 120 + Math.floor(r() * 60);
  const floors = 5 + Math.floor(r() * 4);
  for (let f = 0; f < floors; f++) {
    for (let c = 0; c < 6; c++) {
      const lit = r() > 0.45;
      windows.push(
        <rect key={`${f}-${c}`} x={bx + 14 + c * 26} y={300 - 30 - f * 26} width={14} height={14} rx={2}
          fill={lit ? warm : "#ffffff"} opacity={lit ? 0.95 : 0.25} />,
      );
    }
  }
  const towerH = floors * 26 + 30;
  return (
    <svg className={className} viewBox="0 0 400 300" role="img" aria-label={label ?? "Hotel illustration"} preserveAspectRatio="xMidYMid slice">
      <defs>
        <linearGradient id={`${id}sky`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={deep} />
          <stop offset="0.65" stopColor={mid} />
          <stop offset="1" stopColor={warm} />
        </linearGradient>
      </defs>
      <rect width="400" height="300" fill={`url(#${id}sky)`} />
      <circle cx={60 + r() * 280} cy={50 + r() * 30} r={18 + r() * 10} fill={warm} opacity="0.9" />
      {style === "mountain" && <path d="M0 220 L80 120 L140 190 L210 90 L300 200 L350 150 L400 210 L400 300 L0 300Z" fill="#ffffff" opacity="0.35" />}
      {style === "mountain" && <path d="M190 110 L210 90 L232 118 L220 112 L210 120Z" fill="#fff" />}
      {style === "sea" && <path d="M0 240 Q50 228 100 240 T200 240 T300 240 T400 240 V300 H0Z" fill="#2bb5a8" opacity="0.7" />}
      {style === "lake" && <ellipse cx="200" cy="270" rx="260" ry="34" fill="#7fd0de" opacity="0.6" />}
      {(style === "forest" || style === "lake") && Array.from({ length: 9 }).map((_, i) => (
        <path key={i} d={`M${i * 48 - 10} 260 l22 -${60 + (i % 3) * 18} l22 ${60 + (i % 3) * 18}Z`} fill="#173b2f" opacity="0.75" />
      ))}
      {style === "heritage" && <g fill="#5fb3c7" opacity="0.9"><ellipse cx="320" cy="150" rx="38" ry="30" /><rect x="282" y="150" width="76" height="110" fill={warm} opacity="0.9" /></g>}
      {style === "skyline" && <g fill="#ffffff" opacity="0.25"><rect x="20" y="140" width="40" height="160" /><rect x="70" y="110" width="30" height="190" /><rect x="320" y="120" width="34" height="180" /><circle cx="355" cy="95" r="16" fill={warm} opacity="1" /><rect x="352" y="110" width="6" height="190" /></g>}
      {style === "garden" && Array.from({ length: 7 }).map((_, i) => <circle key={i} cx={30 + i * 60} cy={262} r={26} fill="#2e7d5b" opacity="0.7" />)}
      {style === "city" && <g fill="#ffffff" opacity="0.22"><rect x="10" y="150" width="60" height="150" /><rect x="300" y="130" width="70" height="170" /></g>}
      <rect x={bx} y={300 - towerH} width={170} height={towerH} rx={6} fill={deep} opacity="0.92" />
      <rect x={bx} y={300 - towerH} width={170} height={10} fill={warm} opacity="0.7" />
      {windows}
      <rect x={bx + 70} y={270} width={30} height={30} fill={warm} />
      <rect width="400" height="300" fill="url(#none)" />
    </svg>
  );
}
