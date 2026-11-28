import React from "react";
import { useCurrentFrame } from "remotion";
import { Icon, isIcon } from "../docu/Icons";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import type { SceneProps } from "./registry";
import { asRows } from "./Rows";
import { BOX_W } from "./Stage";
import { enterFor } from "./timing";

export const commonFit = (texts: string[], maxWidth: number, maxLines: number, max: number, min: number, prefer = false) => {
  const fits = texts.map((t) => fitText(t, { maxWidth, maxLines, max, min, prefer }));
  const size = Math.min(...fits.map((f) => f.size));
  return texts.map((t) => fitText(t, { maxWidth, maxLines, max: size, min: Math.min(size, min), prefer }));
};

export const CHIP_TILE = 132;
export const CHIP_PAD = 34;
export const CHIP_GAP = 34;
export const CHIP_BAR = 8;
const CHIP_SIZES = [76, 72, 66, 60, 54, 50];
export const CHIP_SLIDE = 6;

export const chipTextWidth = (): number => BOX_W - CHIP_BAR - 2 * CHIP_PAD - CHIP_TILE - CHIP_GAP;

export const chipSize = (rows: string[]): number => {
  const max = CHIP_SIZES[Math.min(CHIP_SIZES.length, Math.max(1, rows.length)) - 1];
  return Math.min(...commonFit(rows, chipTextWidth(), 2, max, 40).map((f) => f.size));
};

export const chipIcons = (value: unknown, count: number): (string | null)[] => {
  const list = Array.isArray(value) ? value : [];
  return Array.from({ length: count }, (_, i) => {
    const name = str(list[i]);
    return name && isIcon(name) ? name : null;
  });
};

export const chipEntry = (frame: number, at: number): { opacity: number; x: number } => {
  if (frame < at) return { opacity: 0, x: 0 };
  const t = Math.min(1, (frame - at) / CHIP_SLIDE);
  return { opacity: 1, x: -36 * (1 - t) * (1 - t) };
};

export const FactChips: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const chips = asRows(props.chips);
  const rows = chips.length > 0 ? chips : ["…"];
  const icons = chipIcons(props.icons, rows.length);
  const size = chipSize(rows);
  return (
    <Column props={props} valign="center">
      <div style={{ display: "flex", flexDirection: "column", gap: 30 }}>
        {rows.map((row, i) => {
          const entry = chipEntry(frame, enterFor(`chips.${i}`, items, from, to));
          return (
            <div
              key={`chip-${i}`}
              style={{
                opacity: entry.opacity,
                transform: `translateX(${entry.x}px)`,
                display: "flex",
                alignItems: "center",
                gap: CHIP_GAP,
                padding: `${CHIP_PAD - 6}px ${CHIP_PAD}px`,
                background: "rgba(18,21,26,.9)",
                borderLeft: `${CHIP_BAR}px solid ${DOCU.accent}`,
                boxShadow: "0 18px 40px rgba(0,0,0,.45)",
              }}
            >
              <div
                style={{
                  flex: "none",
                  width: CHIP_TILE,
                  height: CHIP_TILE,
                  boxSizing: "border-box",
                  border: "3px solid rgba(236,232,225,.28)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                {icons[i] ? (
                  <Icon name={icons[i] as string} size={92} color={DOCU.ink} />
                ) : (
                  <span style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: 58, color: DOCU.accent }}>{String(i + 1).padStart(2, "0")}</span>
                )}
              </div>
              <div style={{ minWidth: 0 }}>
                <div style={{ fontFamily: fonts.type, fontWeight: 700, fontSize: 30, letterSpacing: 3, color: DOCU.mute, marginBottom: 8 }}>
                  N° {String(i + 1).padStart(2, "0")}
                </div>
                <div style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: size, lineHeight: 1.14, color: DOCU.ink }}>{row}</div>
              </div>
            </div>
          );
        })}
      </div>
    </Column>
  );
};
