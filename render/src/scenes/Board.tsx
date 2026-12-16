import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "../docu/Grain";
import { PAPER, PAPER_INK, PAPER_MUTE } from "../docu/Paper";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { photoSource, str } from "./coerce";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const MAX_NODES = 4;
export const CARD_W = 300;
export const PHOTO_SIZE = 268;
export const NOTE_W = 340;
export const STRING = "#b0221b";
export const STRING_W = 3.5;
export const SAG = 40;
export const DRIFT = 0.04;
const SAFE_HALF = Math.min(layout.safeCenterX - layout.safeLeft, layout.width - layout.safeRight - layout.safeCenterX);
export const VIEW = { x: layout.safeCenterX, y: 830, w: Math.floor((2 * SAFE_HALF) / (1 + DRIFT)), h: 980 };
const DRAW_FRAMES = 14;

export type BoardNode = { label: string; photo: string | null; person: boolean; position?: string };

const PORTRAIT_TOP = "50% 25%";

const quad = (value: unknown, count: number): number[] | null =>
  Array.isArray(value) && value.length === count && value.every((v) => typeof v === "number" && Number.isFinite(v)) ? (value as number[]) : null;

export const portraitPosition = (face: unknown, size: unknown): string => {
  const f = quad(face, 4);
  const s = quad(size, 2);
  if (!f || !s || s[0] <= 0 || s[1] <= 0) return PORTRAIT_TOP;
  const short = Math.min(s[0], s[1]);
  const along = (center: number, length: number): number => {
    const scaled = length / short;
    if (scaled <= 1) return 50;
    return Math.min(100, Math.max(0, ((center * scaled - 0.5) / (scaled - 1)) * 100));
  };
  return `${along(f[0] + f[2] / 2, s[0]).toFixed(1)}% ${along(f[1] + f[3] / 2, s[1]).toFixed(1)}%`;
};
export type Spot = { x: number; y: number; tilt: number };

export const boardNodes = (value: unknown): BoardNode[] =>
  (Array.isArray(value) ? value : [])
    .filter((n): n is Record<string, unknown> => !!n && typeof n === "object")
    .map((n) => ({ label: str(n.label).slice(0, 24), photo: photoSource(n.photo), person: n.person === true, position: portraitPosition(n.face, n.photo_size) }))
    .filter((n) => n.label !== "")
    .slice(0, MAX_NODES);

const LAYOUTS: Record<number, [number, number, number][]> = {
  1: [[0, 0, -2]],
  2: [
    [-250, -230, -4],
    [250, 230, 3],
  ],
  3: [
    [-260, -330, -4],
    [270, 0, 3],
    [-230, 340, -2],
  ],
  4: [
    [-270, -420, -4],
    [280, -170, 3],
    [-260, 170, 2],
    [280, 430, -3],
  ],
};

export const boardSpots = (count: number): Spot[] =>
  (LAYOUTS[Math.max(1, Math.min(MAX_NODES, count))] ?? LAYOUTS[1]).map(([x, y, tilt]) => ({ x, y, tilt }));

export const MONO_EM = 0.6;
export const NOTE_INNER = NOTE_W - 56;

const monoLines = (text: string, size: number, width: number): string[] => {
  const room = Math.max(1, Math.floor(width / (MONO_EM * size)));
  const lines: string[] = [];
  let current = "";
  for (const word of text.split(" ").filter((w) => w.length > 0)) {
    const candidate = current ? `${current} ${word}` : word;
    if (candidate.length <= room) {
      current = candidate;
      continue;
    }
    if (current) lines.push(current);
    let rest = word;
    while (rest.length > room) {
      lines.push(`${rest.slice(0, room - 1)}-`);
      rest = rest.slice(room - 1);
    }
    current = rest;
  }
  if (current) lines.push(current);
  return lines;
};

export const nodeFit = (label: string, width: number, max = 38, min = 22): { size: number; lines: string[] } => {
  for (let size = max; size > min; size--) {
    const lines = monoLines(label, size, width);
    if (lines.length <= 2 && !lines.some((l) => l.endsWith("-") && !label.includes(l))) return { size, lines };
  }
  return { size: min, lines: monoLines(label, min, width) };
};

export const cardWidth = (node: BoardNode | undefined): number => (!node || node.photo || node.person ? CARD_W : NOTE_W);

export const cardHeight = (node: BoardNode): number => (node.photo || node.person ? PHOTO_SIZE + 120 : 170);

export const pinOf = (spot: { x: number; y: number }, node: BoardNode): { x: number; y: number } => ({ x: spot.x, y: spot.y - cardHeight(node) / 2 + 22 });

export const stringPath = (a: { x: number; y: number }, b: { x: number; y: number }): string => {
  const mx = (a.x + b.x) / 2;
  const my = (a.y + b.y) / 2 + SAG;
  return `M ${a.x} ${a.y} Q ${mx} ${my} ${b.x} ${b.y}`;
};

export const tagSpot = (a: { x: number; y: number }, b: { x: number; y: number }): { x: number; y: number } => ({
  x: (a.x + b.x) / 2,
  y: (a.y + b.y) / 2 + SAG / 2,
});

export type Camera = { x: number; y: number; scale: number };

export const fitAll = (spots: Spot[], nodes: BoardNode[]): Camera => {
  const xs = spots.flatMap((s, i) => [s.x - cardWidth(nodes[i]) / 2 - 30, s.x + cardWidth(nodes[i]) / 2 + 30]);
  const ys = spots.flatMap((s, i) => [s.y - cardHeight(nodes[i]) / 2 - 40, s.y + cardHeight(nodes[i]) / 2 + 30]);
  const w = Math.max(...xs) - Math.min(...xs);
  const h = Math.max(...ys) - Math.min(...ys);
  return { x: (Math.max(...xs) + Math.min(...xs)) / 2, y: (Math.max(...ys) + Math.min(...ys)) / 2, scale: Math.min(1, VIEW.w / w, VIEW.h / h) };
};

export const cameraAt = (frame: number, duration: number, spots: Spot[], nodes: BoardNode[]): Camera => {
  const wide = fitAll(spots, nodes);
  const t = Math.min(1, Math.max(0, frame / Math.max(1, duration)));
  return { ...wide, scale: wide.scale * (1 + DRIFT * t) };
};

const CORK_NOISE =
  "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='c'><feTurbulence type='fractalNoise' baseFrequency='.6' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .1  0 0 0 0 .08  0 0 0 0 .06  0 0 0 .6 0'/></filter><rect width='320' height='320' filter='url(%23c)'/></svg>\")";

export const Cork: React.FC = () => (
  <AbsoluteFill style={{ background: "#2b2622", backgroundImage: CORK_NOISE }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 25%, rgba(8,7,6,.78) 85%)" }} />
  </AbsoluteFill>
);

const SCRAPS: [number, number, number, number, number][] = [
  [-520, -700, 260, 180, -6],
  [460, -640, 220, 280, 5],
  [-560, 620, 240, 300, 4],
  [520, 720, 280, 190, -5],
  [40, -820, 200, 140, 2],
  [-40, 860, 220, 150, -3],
];

const Scrap: React.FC<{ x: number; y: number; w: number; h: number; tilt: number }> = ({ x, y, w, h, tilt }) => (
  <div
    style={{
      position: "absolute",
      left: x - w / 2,
      top: y - h / 2,
      width: w,
      height: h,
      transform: `rotate(${tilt}deg)`,
      background: PAPER,
      opacity: 0.22,
      padding: 22,
      boxSizing: "border-box",
      display: "flex",
      flexDirection: "column",
      gap: 14,
    }}
  >
    {[90, 70, 84, 55].map((wd, i) => (
      <div key={i} style={{ width: `${wd}%`, height: 8, background: PAPER_INK, opacity: 0.6 }} />
    ))}
  </div>
);

const Pin: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <div
    style={{
      position: "absolute",
      left: x - 13,
      top: y - 13,
      width: 26,
      height: 26,
      borderRadius: 13,
      background: "radial-gradient(circle at 35% 30%, #e8786a 0%, #b52a1f 50%, #5c140e 100%)",
      boxShadow: "3px 7px 8px rgba(0,0,0,.65)",
    }}
  />
);

const Silhouette: React.FC = () => (
  <svg viewBox="0 0 100 100" width="100%" height="100%" style={{ display: "block", background: "#23262b" }} aria-hidden="true">
    <circle cx="50" cy="38" r="17" fill="#3a3e45" />
    <path d="M18 100 C20 72, 34 62, 50 62 C66 62, 80 72, 82 100 Z" fill="#3a3e45" />
    <text x="50" y="47" textAnchor="middle" fontFamily="Unbounded, sans-serif" fontWeight="700" fontSize="24" fill="#c9533f">?</text>
  </svg>
);

const Polaroid: React.FC<{ node: BoardNode }> = ({ node }) => {
  const fit = nodeFit(node.label, CARD_W - 32);
  return (
    <div style={{ width: CARD_W, boxSizing: "border-box", padding: "16px 16px 14px", background: PAPER, boxShadow: "6px 16px 26px rgba(0,0,0,.65)" }}>
      <div style={{ width: PHOTO_SIZE, height: PHOTO_SIZE, overflow: "hidden" }}>
        {node.photo ? (
          <Img
            src={staticFile(node.photo)}
            style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: node.position ?? PORTRAIT_TOP, filter: "grayscale(1) contrast(1.15) brightness(.9)" }}
          />
        ) : (
          <Silhouette />
        )}
      </div>
      <div style={{ marginTop: 12, minHeight: 72, fontFamily: fonts.type, fontWeight: 700, fontSize: fit.size, lineHeight: 1.1, color: PAPER_INK, textAlign: "center" }}>
        {fit.lines.map((line, j) => (
          <div key={j}>{line}</div>
        ))}
      </div>
    </div>
  );
};

const Note: React.FC<{ node: BoardNode }> = ({ node }) => {
  const fit = nodeFit(node.label, NOTE_INNER, 44, 24);
  return (
    <div
      style={{
        width: NOTE_W,
        boxSizing: "border-box",
        padding: "30px 28px 26px",
        background: PAPER,
        borderTop: `8px solid ${DOCU.accent}`,
        boxShadow: "6px 16px 26px rgba(0,0,0,.65)",
        fontFamily: fonts.type,
        fontWeight: 700,
        fontSize: fit.size,
        lineHeight: 1.12,
        color: PAPER_INK,
        textAlign: "center",
      }}
    >
      {fit.lines.map((line, j) => (
        <div key={j}>{line}</div>
      ))}
      <div style={{ marginTop: 14, height: 2, background: PAPER_MUTE, opacity: 0.5 }} />
    </div>
  );
};

const LinkTag: React.FC<{ text: string; x: number; y: number; tilt: number }> = ({ text, x, y, tilt }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: `translate(-50%, -50%) rotate(${tilt}deg)`,
      background: "#111",
      color: "#f1ede6",
      padding: "10px 18px 12px",
      fontFamily: fonts.type,
      fontWeight: 700,
      fontSize: 32,
      lineHeight: 1.1,
      whiteSpace: "nowrap",
      boxShadow: "4px 10px 16px rgba(0,0,0,.6)",
    }}
  >
    {text}
  </div>
);

export const linkStarts = (nodeAts: number[], asked: number[]): number[] =>
  asked.map((at, i) => Math.max(at, nodeAts[i] ?? 0, nodeAts[i + 1] ?? 0));

export const Board: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const nodes = boardNodes(props.nodes);
  const shown = nodes.length > 0 ? nodes : [{ label: "…", photo: null, person: false }];
  const links = (Array.isArray(props.links) ? props.links : []).map((l) => str(l).slice(0, 20));
  const spots = boardSpots(shown.length);
  const pins = shown.map((node, i) => pinOf(spots[i], node));
  const nodeAts = shown.map((_, i) => enterFor(`nodes.${i}`, items, from, to));
  const linkAts = linkStarts(
    nodeAts,
    shown.slice(1).map((_, i) => (items.some((it) => it.el === `links.${i}`) ? enterFor(`links.${i}`, items, from, to) : nodeAts[i + 1])),
  );
  const cam = cameraAt(frame, Math.max(1, to - from), spots, shown);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Cork />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 0,
          height: 0,
          transform: `translate(${VIEW.x - cam.x * cam.scale}px, ${VIEW.y - cam.y * cam.scale}px) scale(${cam.scale})`,
          transformOrigin: "0 0",
        }}
      >
        {SCRAPS.map(([x, y, w, h, tilt], i) => (
          <Scrap key={`scrap-${i}`} x={x} y={y} w={w} h={h} tilt={tilt} />
        ))}
        <svg width={1} height={1} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} aria-hidden="true">
          {linkAts.map((at, i) => {
            const t = interpolate(frame, [at, at + DRAW_FRAMES], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
            if (t <= 0) return null;
            const d = stringPath(pins[i], pins[i + 1]);
            return (
              <g key={`string-${i}`}>
                <path d={d} fill="none" stroke="rgba(0,0,0,.55)" strokeWidth={STRING_W + 1} transform="translate(6 12)" pathLength={100} strokeDasharray={`${100 * t} 100`} />
                <path d={d} fill="none" stroke={STRING} strokeWidth={STRING_W} strokeLinecap="round" pathLength={100} strokeDasharray={`${100 * t} 100`} />
              </g>
            );
          })}
        </svg>
        {shown.map((node, i) => (
          <div
            key={`node-${i}`}
            style={{
              position: "absolute",
              left: spots[i].x,
              top: spots[i].y,
              transform: `translate(-50%, -50%) rotate(${spots[i].tilt}deg)`,
              opacity: frame >= nodeAts[i] ? 1 : 0,
            }}
          >
            {node.photo || node.person ? <Polaroid node={node} /> : <Note node={node} />}
          </div>
        ))}
        {shown.map((_, i) => (frame >= nodeAts[i] ? <Pin key={`pin-${i}`} x={pins[i].x} y={pins[i].y} /> : null))}
        {linkAts.map((at, i) =>
          links[i] && frame >= at + DRAW_FRAMES / 2 ? (
            <LinkTag key={`tag-${i}`} text={links[i]} x={tagSpot(spots[i], spots[i + 1]).x} y={tagSpot(spots[i], spots[i + 1]).y} tilt={i % 2 ? 4 : -4} />
          ) : null,
        )}
      </div>
      <AbsoluteFill style={{ background: `linear-gradient(to bottom, rgba(13,15,18,.7) 0%, transparent 16%, transparent 70%, ${DOCU.bg} 100%)` }} />
      <Grain />
    </AbsoluteFill>
  );
};
