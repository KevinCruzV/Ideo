import React from "react";
import { AbsoluteFill } from "remotion";
import { Mark } from "./docu/Mark";
import { Photo } from "./docu/Photo";
import { DOCU, markParts } from "./docu/tokens";
import { photoSource } from "./scenes/coerce";
import { fitText } from "./text/fit";
import { BRAND_WIDE, fonts } from "./theme";

export type CoverLook = Record<string, unknown> & { name?: string };

export type CoverProps = {
  title: string;
  hook?: string;
  picto?: string | null;
  photo?: string | null;
  look?: CoverLook | null;
  part: number;
  total: number;
  label: string;
  mood?: "dark";
  accent?: string;
};

export const COVER_FRAMES = 60;
export const COVER_TOP = 240;
export const COVER_BOTTOM = 1680;
export const TITLE_BOTTOM = 1590;
export const TITLE_MIN_X = 130;
export const TITLE_MAX_X = 860;
export const TITLE_MAX = 96;
export const TITLE_MIN = 44;
export const TITLE_LINE = 1.1;
const TITLE_LINES = 5;

export const partTag = (label: string, part: number, total: number): string | null =>
  total > 1 ? `${label} ${part}/${total}` : null;

export const coverTitleFit = (title: string) =>
  fitText(title, { maxWidth: (TITLE_MAX_X - TITLE_MIN_X) / BRAND_WIDE, maxLines: TITLE_LINES, max: TITLE_MAX, min: TITLE_MIN });

export const coverTitleBox = (lines: number, size: number): { top: number; bottom: number } => ({
  top: TITLE_BOTTOM - lines * size * TITLE_LINE,
  bottom: TITLE_BOTTOM,
});

const plain = (line: string): string => line.replace(/ /g, " ");

export const lineParts = (lines: string[], accent?: string): { before: string; mark: string; after: string }[] => {
  const flat = lines.map(plain);
  const whole = markParts(flat.join(" "), accent);
  let offset = 0;
  return flat.map((line) => {
    const start = offset;
    const end = start + line.length;
    offset = end + 1;
    if (!whole) return { before: line, mark: "", after: "" };
    const from = Math.max(start, whole.before.length);
    const to = Math.min(end, whole.before.length + whole.mark.length);
    if (to <= from) return { before: line, mark: "", after: "" };
    return { before: line.slice(0, from - start), mark: line.slice(from - start, to - start), after: line.slice(to - start) };
  });
};

export const Cover: React.FC<CoverProps> = ({ title, photo, part, total, label, accent }) => {
  const picture = photoSource(photo);
  const fit = coverTitleFit(title);
  const parts = lineParts(fit.lines, accent);
  const tag = partTag(label, part, total);
  return (
    <AbsoluteFill style={{ background: DOCU.bg }}>
      {picture ? <Photo src={picture} from={0} to={COVER_FRAMES} zoom={0} /> : null}
      <div
        style={{
          position: "absolute",
          top: COVER_TOP + 40,
          right: 1080 - TITLE_MAX_X,
          fontFamily: fonts.brand,
          fontWeight: 600,
          fontSize: 26,
          color: DOCU.mute,
        }}
      >
        ideo
      </div>
      {tag ? (
        <div
          style={{
            position: "absolute",
            left: TITLE_MIN_X,
            top: COVER_TOP + 40,
            fontFamily: fonts.text,
            fontWeight: 600,
            fontSize: 30,
            color: DOCU.mute,
          }}
        >
          {tag}
        </div>
      ) : null}
      <div
        style={{
          position: "absolute",
          left: TITLE_MIN_X,
          bottom: 1920 - TITLE_BOTTOM,
          width: TITLE_MAX_X - TITLE_MIN_X + 40,
          fontFamily: fonts.brand,
          fontWeight: 700,
          fontSize: fit.size,
          lineHeight: TITLE_LINE,
          color: DOCU.ink,
          textAlign: "left",
        }}
      >
        {parts.map((p, i) => (
          <div key={`title-${i}`} style={{ whiteSpace: "nowrap" }}>
            {p.before}
            {p.mark ? <Mark>{p.mark}</Mark> : null}
            {p.after}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
