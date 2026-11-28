import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { PAPER, PAPER_INK, PAPER_MUTE } from "../docu/Paper";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { fonts, layout } from "../theme";
import { photoSource, str } from "./coerce";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const MAX_NODES = 4;
export const CARD_W = 310;
export const PHOTO_SIZE = 274;
export const NOTE_W = 380;
export const STRING = "#b3261e";
export const STRING_W = 5;
export const SAG = 46;
const DRAW_FRAMES = 14;

export type BoardNode = { label: string; photo: string | null; person: boolean };

export const boardNodes = (value: unknown): BoardNode[] =>
  (Array.isArray(value) ? value : [])
    .filter((n): n is Record<string, unknown> => !!n && typeof n === "object")
    .map((n) => ({ label: str(n.label).slice(0, 24), photo: photoSource(n.photo), person: n.person === true }))
    .filter((n) => n.label !== "")
    .slice(0, MAX_NODES);

const LAYOUTS: Record<number, [number, number, number][]> = {
  1: [[495, 820, -2]],
  2: [
    [310, 680, -4],
    [650, 1020, 3],
  ],
  3: [
    [300, 650, -4],
    [665, 860, 3],
    [320, 1090, -2],
  ],
  4: [
    [295, 640, -4],
    [670, 720, 3],
    [300, 1020, 2],
    [675, 1100, -3],
  ],
};

export const boardSpots = (count: number): { x: number; y: number; tilt: number }[] =>
  (LAYOUTS[Math.max(1, Math.min(MAX_NODES, count))] ?? LAYOUTS[1]).map(([x, y, tilt]) => ({ x, y, tilt }));

export const nodeFit = (label: string, width: number) => fitText(label, { maxWidth: width, maxLines: 2, max: 40, min: 26 });

export const pinOf = (spot: { x: number; y: number }, node: BoardNode): { x: number; y: number } => {
  const tall = node.photo || node.person;
  return { x: spot.x, y: spot.y - (tall ? 210 : 100) };
};

export const tagSpot = (a: { x: number; y: number }, b: { x: number; y: number }): { x: number; y: number } => ({
  x: (a.x + b.x) / 2,
  y: (a.y + b.y) / 2 - 40,
});

export const stringPath = (a: { x: number; y: number }, b: { x: number; y: number }): string => {
  const mx = (a.x + b.x) / 2;
  const my = (a.y + b.y) / 2 + SAG;
  return `M ${a.x} ${a.y} Q ${mx} ${my} ${b.x} ${b.y}`;
};

const CORK_NOISE =
  "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='c'><feTurbulence type='fractalNoise' baseFrequency='.55' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .12  0 0 0 0 .07  0 0 0 0 .03  0 0 0 .55 0'/></filter><rect width='320' height='320' filter='url(%23c)'/></svg>\")";

export const Cork: React.FC = () => (
  <AbsoluteFill style={{ background: "#4a3320", backgroundImage: CORK_NOISE }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 20%, rgba(8,6,4,.72) 78%, rgba(8,6,4,.92) 100%)" }} />
    <AbsoluteFill style={{ background: `linear-gradient(to bottom, transparent 62%, ${DOCU.bg} 100%)` }} />
  </AbsoluteFill>
);

const Pin: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <div
    style={{
      position: "absolute",
      left: x - 17,
      top: y - 17,
      width: 34,
      height: 34,
      borderRadius: 17,
      background: "radial-gradient(circle at 35% 30%, #f08a7a 0%, #c0392b 45%, #6e1a12 100%)",
      boxShadow: "4px 8px 10px rgba(0,0,0,.6)",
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
  const fit = nodeFit(node.label, CARD_W - 36);
  return (
    <div style={{ width: CARD_W, boxSizing: "border-box", padding: "18px 18px 16px", background: PAPER, boxShadow: "8px 18px 30px rgba(0,0,0,.6)" }}>
      <div style={{ width: PHOTO_SIZE, height: PHOTO_SIZE, overflow: "hidden" }}>
        {node.photo ? (
          <Img
            src={staticFile(node.photo)}
            style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 25%", filter: "grayscale(1) contrast(1.12) brightness(.9)" }}
          />
        ) : (
          <Silhouette />
        )}
      </div>
      <div style={{ marginTop: 12, fontFamily: fonts.type, fontWeight: 700, fontSize: fit.size, lineHeight: 1.1, color: PAPER_INK, textAlign: "center" }}>
        {fit.lines.map((line, j) => (
          <div key={j}>{line}</div>
        ))}
      </div>
    </div>
  );
};

const Note: React.FC<{ node: BoardNode }> = ({ node }) => {
  const fit = nodeFit(node.label, NOTE_W - 56);
  return (
    <div
      style={{
        width: NOTE_W,
        boxSizing: "border-box",
        padding: "34px 28px 30px",
        background: PAPER,
        borderTop: `10px solid ${DOCU.accent}`,
        boxShadow: "8px 18px 30px rgba(0,0,0,.6)",
        fontFamily: fonts.type,
        fontWeight: 700,
        fontSize: fit.size * 1.15,
        lineHeight: 1.12,
        color: PAPER_INK,
        textAlign: "center",
      }}
    >
      {fit.lines.map((line, j) => (
        <div key={j}>{line}</div>
      ))}
    </div>
  );
};

const LinkTag: React.FC<{ text: string; x: number; y: number }> = ({ text, x, y }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: "translate(-50%, -50%) rotate(-3deg)",
      background: PAPER,
      color: STRING,
      padding: "8px 16px 10px",
      fontFamily: fonts.type,
      fontWeight: 700,
      fontSize: 34,
      lineHeight: 1.1,
      whiteSpace: "nowrap",
      boxShadow: "4px 10px 16px rgba(0,0,0,.55)",
      borderLeft: `6px solid ${STRING}`,
    }}
  >
    {text}
  </div>
);

const BoardSource: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      right: layout.safeRight - 40,
      top: layout.captionTop - 70,
      fontFamily: fonts.type,
      fontWeight: 700,
      fontSize: 30,
      letterSpacing: 1,
      color: "rgba(236,232,225,.7)",
    }}
  >
    {text}
  </div>
);

export const Board: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const nodes = boardNodes(props.nodes);
  const shown = nodes.length > 0 ? nodes : [{ label: "…", photo: null, person: false }];
  const links = (Array.isArray(props.links) ? props.links : []).map((l) => str(l).slice(0, 20));
  const spots = boardSpots(shown.length);
  const pins = shown.map((node, i) => pinOf(spots[i], node));
  const nodeAts = shown.map((_, i) => enterFor(`nodes.${i}`, items, from, to));
  const linkAts = shown.slice(1).map((_, i) => (items.some((it) => it.el === `links.${i}`) ? enterFor(`links.${i}`, items, from, to) : nodeAts[i + 1]));
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Cork />
      <svg width={layout.width} height={layout.height} style={{ position: "absolute", left: 0, top: 0 }} aria-hidden="true">
        {linkAts.map((at, i) => {
          const t = interpolate(frame, [at, at + DRAW_FRAMES], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          if (t <= 0) return null;
          return (
            <path
              key={`string-${i}`}
              d={stringPath(pins[i], pins[i + 1])}
              fill="none"
              stroke={STRING}
              strokeWidth={STRING_W}
              strokeLinecap="round"
              pathLength={100}
              strokeDasharray={`${100 * t} 100`}
              style={{ filter: "drop-shadow(3px 6px 4px rgba(0,0,0,.6))" }}
            />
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
      {str(props.source) ? <BoardSource text={str(props.source).slice(0, 40)} /> : null}
      {shown.map((node, i) => (frame >= nodeAts[i] ? <Pin key={`pin-${i}`} x={pins[i].x} y={pins[i].y} /> : null))}
      {linkAts.map((at, i) =>
        links[i] && frame >= at + DRAW_FRAMES / 2 ? (
          <LinkTag key={`tag-${i}`} text={links[i]} x={tagSpot(spots[i], spots[i + 1]).x} y={tagSpot(spots[i], spots[i + 1]).y} />
        ) : null,
      )}
    </AbsoluteFill>
  );
};
