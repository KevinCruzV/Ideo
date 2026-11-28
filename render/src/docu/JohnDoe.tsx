import React from "react";
import { fonts } from "../theme";
import { DOCU } from "./tokens";

const SILHOUETTE = "#2a2e35";
const RULER_LINES = 10;
const RULER_FIRST = 150;
const RULER_LAST = 200;
const BIG = 600;

export const plateText = (name: string): string => {
  const text = name.trim().toUpperCase();
  return text === "" ? "INCONNU" : text;
};

export const fileNumber = (plate: string): string => {
  let hash = 0;
  for (const ch of plate) hash = (hash * 31 + ch.codePointAt(0)!) % 1000;
  return `N° 00${String(hash).padStart(3, "0")}`;
};

const graduation = (i: number): number => RULER_LAST - ((RULER_LAST - RULER_FIRST) * i) / RULER_LINES;

const rulerY = (field: number, i: number): number => Math.min(field - 1, (field * i) / RULER_LINES + (i === 0 ? 1 : 0));

export const sheetLayout = (width: number, height: number, plateMin = 0) => {
  const big = width >= BIG;
  const plateSize = Math.max(big ? 56 : 17, plateMin);
  const numberSize = big ? 24 : Math.max(10, Math.round(plateSize * 0.45));
  const gap = big ? 4 : 1;
  const share = Math.round(height * (big ? 0.15 : 0.24));
  const plateH = plateMin > 0 ? Math.max(share, Math.ceil(plateSize * 1.05 + numberSize * 1.1 + gap + 8)) : share;
  const field = height - plateH;
  const labelSize = big ? 22 : 11;
  const labels: { value: number; y: number }[] = [];
  for (let i = 0; i <= RULER_LINES; i++) {
    if (!big && i % 2 !== 0) continue;
    const y = i === RULER_LINES ? field - 6 : rulerY(field, i) + labelSize + 4;
    const previous = labels[labels.length - 1];
    if (previous && y - previous.y < labelSize + 2) continue;
    labels.push({ value: graduation(i), y });
  }
  return { big, plateH, field, labelSize, labels, plateSize, numberSize, gap };
};

export const JohnDoe: React.FC<{ width: number; height: number; plate: string; plateMin?: number }> = ({ width, height, plate, plateMin = 0 }) => {
  const { big, plateH, field, labelSize, labels, plateSize, numberSize, gap } = sheetLayout(width, height, plateMin);
  const left = big ? 28 : 6;
  const text = plateText(plate);
  const unit = Math.min(width, field * 0.8);
  const cx = width * 0.54;
  const headR = unit * 0.2;
  const headY = field * 0.36;
  const neckY = headY + headR * 1.05;
  const shoulderTop = neckY + headR * 0.35;
  const half = unit * 0.5;
  const shoulders = `M ${cx - half} ${field} C ${cx - half} ${shoulderTop + headR * 0.9}, ${cx - headR * 1.1} ${shoulderTop + headR * 0.15}, ${cx - headR * 0.42} ${neckY - headR * 0.1} L ${cx + headR * 0.42} ${neckY - headR * 0.1} C ${cx + headR * 1.1} ${shoulderTop + headR * 0.15}, ${cx + half} ${shoulderTop + headR * 0.9}, ${cx + half} ${field} Z`;
  const stroke = big ? 3 : 2;

  return (
    <div style={{ position: "relative", width, height, background: DOCU.panel, overflow: "hidden" }}>
      <svg width={width} height={field} style={{ position: "absolute", left: 0, top: 0, display: "block" }} aria-hidden="true">
        {Array.from({ length: RULER_LINES + 1 }, (_, i) => {
          const y = rulerY(field, i);
          return <line key={`line-${i}`} x1={0} y1={y} x2={width} y2={y} stroke={DOCU.mute} strokeOpacity={0.35} strokeWidth={big ? 2 : 1} />;
        })}
        {labels.map((label) => (
          <text key={`label-${label.value}`} x={left} y={label.y} fill={DOCU.mute} fontFamily={fonts.text} fontWeight={500} fontSize={labelSize}>
            {label.value}
          </text>
        ))}
        <path d={shoulders} fill={SILHOUETTE} stroke={DOCU.mute} strokeWidth={stroke} strokeLinejoin="round" />
        <ellipse cx={cx} cy={headY} rx={headR * 0.82} ry={headR} fill={SILHOUETTE} stroke={DOCU.mute} strokeWidth={stroke} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: 0,
          bottom: 0,
          width,
          height: plateH,
          background: "#000",
          boxSizing: "border-box",
          padding: big ? "0 28px" : "0 6px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap,
        }}
      >
        <div style={{ fontFamily: fonts.text, fontWeight: 700, fontSize: plateSize, lineHeight: 1.05, color: "#fff", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
          {text}
        </div>
        <div style={{ fontFamily: fonts.text, fontWeight: 500, fontSize: numberSize, color: DOCU.mute, lineHeight: 1.1 }}>{fileNumber(text)}</div>
      </div>
    </div>
  );
};
