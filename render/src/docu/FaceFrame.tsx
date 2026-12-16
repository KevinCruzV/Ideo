import React from "react";
import { fitText, textWidth, type Fit } from "../text/fit";
import { fonts, layout } from "../theme";
import { Fade } from "../scenes/Fade";
import { usePhotoMotion } from "./Photo";
import { DOCU } from "./tokens";

export const FACE_MARGIN = 0.18;
export const FACE_LINE = 5;
const NAME_SIZE = 44;
const ROLE_SIZE = 30;
const NAME_LEAD = 1.15;
const ROLE_LEAD = 1.25;
const ROLE_GAP = 4;
const PAD_X = 22;
const PAD_TOP = 12;
const PAD_BOTTOM = 14;
const CAPTION_GAP = 28;
const RIGHT = layout.width - layout.safeRight;
const LABEL_MAX = RIGHT - layout.contentLeft;

export type Size = { width: number; height: number };
export type Box = { left: number; top: number; width: number; height: number };
export type Point = { x: number; y: number };
export type FitMode = "cover" | "contain";

const numbers = (value: unknown, count: number): number[] | null =>
  Array.isArray(value) && value.length === count && value.every((v) => typeof v === "number" && Number.isFinite(v)) ? (value as number[]) : null;

const placement = (frame: Size, fit: FitMode, imageSize?: unknown) => {
  const size = numbers(imageSize, 2);
  if (imageSize !== undefined && (!size || size[0] <= 0 || size[1] <= 0)) return null;
  const [iw, ih] = size ?? [frame.width, frame.height];
  const scale = fit === "cover" ? Math.max(frame.width / iw, frame.height / ih) : Math.min(frame.width / iw, frame.height / ih);
  const width = iw * scale;
  const height = ih * scale;
  return { left: (frame.width - width) / 2, top: (frame.height - height) / 2, width, height };
};

const rawBox = (face: unknown, frame: Size, fit: FitMode, imageSize?: unknown): Box | null => {
  const f = numbers(face, 4);
  if (!f || f[2] <= 0 || f[3] <= 0) return null;
  const p = placement(frame, fit, imageSize);
  if (!p) return null;
  return { left: p.left + f[0] * p.width, top: p.top + f[1] * p.height, width: f[2] * p.width, height: f[3] * p.height };
};

const clampBox = (left: number, top: number, right: number, bottom: number, frame: Size): Box => {
  const l = Math.min(frame.width, Math.max(0, left));
  const t = Math.min(frame.height, Math.max(0, top));
  const r = Math.min(frame.width, Math.max(l, right));
  const b = Math.min(frame.height, Math.max(t, bottom));
  return { left: l, top: t, width: r - l, height: b - t };
};

export const faceBox = (face: unknown, frame: Size, fit: FitMode = "cover", imageSize?: unknown): Box | null => {
  const raw = rawBox(face, frame, fit, imageSize);
  if (!raw) return null;
  const mx = raw.width * FACE_MARGIN;
  const my = raw.height * FACE_MARGIN;
  const box = clampBox(raw.left - mx, raw.top - my, raw.left + raw.width + mx, raw.top + raw.height + my, frame);
  return box.width > 0 && box.height > 0 ? box : null;
};

export const faceCenter = (face: unknown, frame: Size, fit: FitMode = "cover", imageSize?: unknown): Point | null => {
  const raw = rawBox(face, frame, fit, imageSize);
  return raw ? { x: raw.left + raw.width / 2, y: raw.top + raw.height / 2 } : null;
};

export const zoomBox = (box: Box, scale: number, origin: Point, frame: Size, shift = 0): Box => {
  const left = origin.x + (box.left - origin.x) * scale + shift;
  const top = origin.y + (box.top - origin.y) * scale;
  return clampBox(left, top, left + box.width * scale, top + box.height * scale, frame);
};

export type Label = { left: number; top: number; width: number; height: number; nameFit: Fit; roleFit: Fit; frame: Box };

export const faceLabel = (name: string, role: string, faceArea: Box): Label => {
  let box = faceArea;
  const room = LABEL_MAX - 2 * PAD_X;
  const nameFit = fitText(name, { maxWidth: room, maxLines: 2, max: NAME_SIZE, min: NAME_SIZE });
  const roleFit = role ? fitText(role, { maxWidth: room, maxLines: 2, max: ROLE_SIZE, min: ROLE_SIZE }) : { size: ROLE_SIZE, lines: [] as string[] };
  const widest = Math.max(...nameFit.lines.map((l) => textWidth(l, NAME_SIZE) + 0.6 * NAME_SIZE), ...roleFit.lines.map((l) => textWidth(l, ROLE_SIZE) + 0.6 * ROLE_SIZE), 0);
  const width = Math.min(LABEL_MAX, Math.ceil(widest + 2 * PAD_X));
  const roleH = roleFit.lines.length ? ROLE_GAP + roleFit.lines.length * ROLE_SIZE * ROLE_LEAD : 0;
  const height = PAD_TOP + nameFit.lines.length * NAME_SIZE * NAME_LEAD + roleH + PAD_BOTTOM;
  const left = Math.min(RIGHT - width, Math.max(layout.contentLeft, box.left));
  box = { ...box, left, width: Math.max(0, Math.min(RIGHT, box.left + box.width) - left) };
  const limit = layout.captionTop - CAPTION_GAP;
  const below = box.top + box.height - FACE_LINE;
  const above = box.top - height + FACE_LINE;
  if (below + height <= limit) return { left, top: below, width, height, nameFit, roleFit, frame: box };
  if (above >= layout.marginTop) return { left, top: above, width, height, nameFit, roleFit, frame: box };
  const under = Math.max(layout.marginTop, Math.min(limit, box.top + box.height) - height);
  const frame = { ...box, height: Math.max(0, under + height - box.top) };
  return { left, top: under, width, height, nameFit, roleFit, frame };
};

type FaceFrameProps = {
  face: unknown;
  photoSize: unknown;
  frame: Size;
  name: string;
  role: string;
  at: number;
  from: number;
  to: number;
  seed?: number;
  drop?: number;
};

export const FaceFrame: React.FC<FaceFrameProps> = ({ face, photoSize, frame, name, role, at, from, to, seed = 0, drop = 0 }) => {
  const box = faceBox(face, frame, "cover", photoSize);
  const center = faceCenter(face, frame, "cover", photoSize);
  const motion = usePhotoMotion(from, to, seed, 1, center ? center.x / layout.width : 0.5);
  if (!box || !center) return null;
  const zoomed = zoomBox(box, motion.scale, center, frame, motion.x * frame.width);
  const shown = { ...zoomed, top: zoomed.top + drop };
  const label = faceLabel(name, role, shown);
  return (
    <Fade at={at} style={{ position: "absolute", inset: 0 }}>
      <div
        style={{
          position: "absolute",
          left: label.frame.left,
          top: label.frame.top,
          width: label.frame.width,
          height: label.frame.height,
          border: `${FACE_LINE}px solid ${DOCU.accent}`,
          boxSizing: "border-box",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: label.left,
          top: label.top,
          maxWidth: RIGHT - label.left,
          background: DOCU.accent,
          color: DOCU.ink,
          padding: `${PAD_TOP}px ${PAD_X}px ${PAD_BOTTOM}px`,
          fontFamily: fonts.text,
        }}
      >
        <div style={{ fontWeight: 700, fontSize: NAME_SIZE, lineHeight: NAME_LEAD }}>
          {label.nameFit.lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </div>
        {label.roleFit.lines.length ? (
          <div style={{ fontWeight: 500, fontSize: ROLE_SIZE, lineHeight: ROLE_LEAD, marginTop: ROLE_GAP }}>
            {label.roleFit.lines.map((l, i) => (
              <div key={i}>{l}</div>
            ))}
          </div>
        ) : null}
      </div>
    </Fade>
  );
};
