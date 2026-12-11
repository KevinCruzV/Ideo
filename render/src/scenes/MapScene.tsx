import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { MAP_FOCUS, MapFocus } from "../map/codes";
import { areaCodes } from "../map/areas";
import { COUNTRIES, VIEWS } from "../map/world";
import { Grain } from "../docu/Grain";
import { Clouds } from "../motion/Clouds";
import { cloudPart, flyZoom, FLY_FRAMES } from "../motion/motion";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { textWidth } from "../text/fit";
import { list, str, strList } from "./coerce";
import { fadeOf } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const OCEAN = "#0b0e12";
const LAND = "#20252c";
const BORDER = "#3a414b";
const ROUTE = "#e8e2d6";
export const MAP_BOX = { cx: layout.safeCenterX, cy: 820, w: 900, h: 900 };
export const MAP_PAD = 0.22;
export const LABEL_SIZE = 42;
const PIN = 22;

const ramp = (frame: number, at: number, length: number): number =>
  interpolate(frame, [at, at + length], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const focusOf = (value: unknown): MapFocus => {
  const key = str(value).toLowerCase();
  return (MAP_FOCUS as readonly string[]).includes(key) ? (key as MapFocus) : "world";
};

type Place = { code: string; label: string; area: string; except: boolean };

export const placesOf = (value: unknown): Place[] =>
  list(value, 6).flatMap((p) => {
    const o = p && typeof p === "object" ? (p as Record<string, unknown>) : { code: p };
    const code = str(o.code).toLowerCase();
    return COUNTRIES[code] ? [{ code, label: str(o.label).slice(0, 24), area: str(o.area).toLowerCase(), except: o.except === true }] : [];
  });

export const routeOf = (value: unknown): string[] =>
  strList(value, 6)
    .map((c) => c.toLowerCase())
    .filter((c) => COUNTRIES[c]);

export const litCodes = (place: Place): string[] => {
  if (place.except) return areaCodes(place.area || "world").filter((c) => c !== place.code);
  const all = areaCodes(place.area);
  return all.includes(place.code) ? all : [place.code, ...all];
};

export const viewCodes = (places: Place[], route: string[]): string[] => [
  ...places.flatMap((p) => (p.except ? [p.code, ...litCodes(p)] : [p.code])),
  ...route,
];

export type MapView = { scale: number; x0: number; y0: number };

export const WRAP = 2 * Math.PI * 0.8707 * 200;

export const wrapShifts = (codes: string[]): Record<string, number> => {
  const known = [...new Set(codes)].filter((c) => COUNTRIES[c]);
  if (known.length < 2) return {};
  const span = (xs: number[]) => Math.max(...xs) - Math.min(...xs);
  const plain = known.map((c) => COUNTRIES[c].cx);
  const moved = plain.map((x) => (x < WRAP / 2 ? x + WRAP : x));
  if (span(moved) >= span(plain)) return {};
  return Object.fromEntries(known.filter((c) => COUNTRIES[c].cx < WRAP / 2).map((c) => [c, WRAP]));
};

const shiftOf = (shifts: Record<string, number>, code: string): number => shifts[code] ?? 0;

export const mapView = (codes: string[], focus: MapFocus, shifts: Record<string, number> = wrapShifts(codes)): MapView => {
  const [fx, fy, fw, fh] = VIEWS[focus];
  const marks = codes.filter((c) => COUNTRIES[c]).map((c) => ({ ...COUNTRIES[c], cx: COUNTRIES[c].cx + shiftOf(shifts, c) }));
  const boxes = marks.length ? marks.map((c) => [c.cx - c.size / 2, c.cy - c.size / 2, c.cx + c.size / 2, c.cy + c.size / 2]) : [[fx, fy, fx + fw, fy + fh]];
  const minX = Math.min(...boxes.map((b) => b[0]));
  const minY = Math.min(...boxes.map((b) => b[1]));
  const maxX = Math.max(...boxes.map((b) => b[2]));
  const maxY = Math.max(...boxes.map((b) => b[3]));
  const least = Math.min(fw, 60);
  const w = Math.max(least, maxX - minX) * (1 + 2 * MAP_PAD);
  const h = Math.max(least * 0.6, maxY - minY) * (1 + 2 * MAP_PAD);
  const scale = Math.min(MAP_BOX.w / w, MAP_BOX.h / h);
  const cx = (minX + maxX) / 2;
  const cy = (minY + maxY) / 2;
  return { scale, x0: cx - MAP_BOX.cx / scale, y0: cy - MAP_BOX.cy / scale };
};

export const toScreen = (view: MapView, x: number, y: number): [number, number] => [(x - view.x0) * view.scale, (y - view.y0) * view.scale];

export const labelBox = (x: number, y: number, text: string, below: boolean): { left: number; top: number; width: number } => {
  const width = textWidth(text, LABEL_SIZE) + LABEL_SIZE * 0.8;
  const left = Math.max(layout.safeLeft - 40, Math.min(layout.width - layout.safeRight + 60 - width, x - width / 2));
  return { left, top: below ? y + PIN + 14 : y - PIN - 14 - LABEL_SIZE * 1.4, width };
};

export const MapScene: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const places = placesOf(props.places);
  const route = routeOf(props.route);
  const codes = viewCodes(places, route);
  const shifts = wrapShifts(codes);
  const wraps = Object.keys(shifts).length > 0;
  const view = mapView(codes, focusOf(props.focus), shifts);
  const moving = props.motion === true;
  const zoom = moving ? flyZoom(frame) : 1;
  const vw = layout.width / view.scale / zoom;
  const vh = layout.height / view.scale / zoom;
  const vx = view.x0 + (MAP_BOX.cx / view.scale) * (1 - 1 / zoom);
  const vy = view.y0 + (MAP_BOX.cy / view.scale) * (1 - 1 / zoom);
  const pins = places.map((p, i) => {
    const c = COUNTRIES[p.code];
    const [x, y] = toScreen(view, c.cx + shiftOf(shifts, p.code), c.cy);
    const at = enterFor(`places.${i}`, items, from, to);
    return { ...p, x, y, at: moving ? Math.max(at, FLY_FRAMES) : at };
  });
  const routePts = route.map((code) => toScreen(view, COUNTRIES[code].cx + shiftOf(shifts, code), COUNTRIES[code].cy));
  const routeAt = Math.max(moving ? FLY_FRAMES : 0, items.some((i) => i.el === "route") ? enterFor("route", items, from, to) : Math.max(0, ...pins.map((p) => p.at)) + 8);
  const routeD = routePts
    .map(([x, y], i) => {
      if (i === 0) return `M${x.toFixed(1)} ${y.toFixed(1)}`;
      const [px, py] = routePts[i - 1];
      const mx = (px + x) / 2;
      const my = (py + y) / 2 - Math.hypot(x - px, y - py) * 0.22;
      return `Q${mx.toFixed(1)} ${my.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    })
    .join(" ");
  const draw = ramp(frame, routeAt, Math.max(24, Math.min(54, routePts.length * 16)));
  const last = routePts[routePts.length - 1];
  const prev = routePts[routePts.length - 2];
  const angle =
    last && prev
      ? (Math.atan2(last[1] - ((prev[1] + last[1]) / 2 - Math.hypot(last[0] - prev[0], last[1] - prev[1]) * 0.22), last[0] - (prev[0] + last[0]) / 2) * 180) / Math.PI
      : 0;
  const stroke = 1.2 / view.scale;

  return (
    <AbsoluteFill style={{ background: OCEAN, overflow: "hidden" }}>
      <svg width={layout.width} height={layout.height} viewBox={`${vx} ${vy} ${vw} ${vh}`} style={{ position: "absolute", inset: 0 }}>
        {(wraps ? [0, WRAP] : [0]).map((dx) => (
          <g key={`land-${dx}`} transform={`translate(${dx} 0)`} fill={LAND} stroke={BORDER} strokeWidth={stroke} strokeLinejoin="round">
            {Object.entries(COUNTRIES).map(([code, c]) => (
              <path key={code} d={c.d} />
            ))}
          </g>
        ))}
        {pins.flatMap((p) => litCodes(p).map((code) => (
          <path
            key={`hl-${p.code}-${code}`}
            transform={`translate(${shiftOf(shifts, p.code)} 0)`}
            d={COUNTRIES[code].d}
            fill="rgba(201,83,63,.28)"
            stroke={DOCU.accent}
            strokeWidth={2.4 / view.scale}
            strokeLinejoin="round"
            opacity={fadeOf(frame, p.at)}
          />
        )))}
      </svg>
      <AbsoluteFill style={{ background: `linear-gradient(to bottom, ${DOCU.bg} 0%, transparent 20%, transparent 64%, ${DOCU.bg} 86%)` }} />
      <Grain />
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${MAP_BOX.cx}px ${MAP_BOX.cy}px` }}>
        {route.length >= 2 ? (
          <svg width={layout.width} height={layout.height} style={{ position: "absolute", inset: 0, overflow: "visible" }} aria-hidden="true">
            <path d={routeD} fill="none" stroke={ROUTE} strokeWidth={6} strokeLinecap="round" strokeDasharray="2 16" pathLength={1000} style={{ opacity: 0.35 * Math.min(1, draw * 4) }} />
            <path d={routeD} fill="none" stroke={ROUTE} strokeWidth={6} strokeLinecap="round" pathLength={1000} strokeDasharray={`${1000 * draw} 1000`} />
            {draw > 0.97 && last ? (
              <polygon points="0,-16 30,0 0,16" fill={ROUTE} transform={`translate(${last[0]} ${last[1]}) rotate(${angle}) translate(-20 0)`} />
            ) : null}
          </svg>
        ) : null}
        {pins.map((p) => (
          <div
            key={`pin-${p.code}`}
            style={{
              position: "absolute",
              left: p.x - PIN / 2,
              top: p.y - PIN / 2,
              width: PIN,
              height: PIN,
              borderRadius: PIN / 2,
              background: DOCU.accent,
              boxShadow: `0 0 0 ${6 + 4 * Math.sin((frame - p.at) / 6) ** 2}px rgba(201,83,63,.35)`,
              opacity: fadeOf(frame, p.at),
            }}
          />
        ))}
        {pins.map((p, i) => {
          if (!p.label) return null;
          const below = i % 2 === 1;
          const box = labelBox(p.x, p.y, p.label, below);
          return (
            <div
              key={`label-${p.code}`}
              style={{
                position: "absolute",
                left: box.left,
                top: box.top,
                padding: `4px ${Math.round(LABEL_SIZE * 0.4)}px 6px`,
                background: "rgba(13,15,18,.86)",
                borderLeft: `6px solid ${DOCU.accent}`,
                fontFamily: fonts.text,
                fontWeight: 600,
                fontSize: LABEL_SIZE,
                lineHeight: 1.3,
                color: DOCU.ink,
                whiteSpace: "nowrap",
                opacity: fadeOf(frame, p.at + 3),
              }}
            >
              {p.label}
            </div>
          );
        })}
      </AbsoluteFill>
      {moving ? <Clouds part={cloudPart(frame)} /> : null}
    </AbsoluteFill>
  );
};
