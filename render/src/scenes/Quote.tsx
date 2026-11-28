import React from "react";
import { useCurrentFrame } from "remotion";
import { JohnDoe } from "../docu/JohnDoe";
import { DOCU } from "../docu/tokens";
import { useSegmentAudio } from "../chrome/AudioWave";
import { fonts, layout } from "../theme";
import { str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { SAFE_L, SAFE_W, Stage } from "./Stage";
import { enterFor } from "./timing";

export type QuoteView = "temoin" | "enregistrement";

const DOCUMENT_START = /^(lettres?|mails?|messages?|documents?|articles?)\b/i;
const RECORD_START = /^(enregistrement|t[ée]moin|anonyme)\b/i;

export const EXTRACT_TAG = "Extrait";
export const RECORD_LINE = "Enregistrement";

export type QuoteParts = { view: QuoteView; sheet: boolean; dot: boolean; topLine: string | null; tag: string };

export const quoteParts = (speaker: string): QuoteParts => {
  const clean = speaker.trim();
  if (clean === "") return { view: "temoin", sheet: false, dot: false, topLine: null, tag: EXTRACT_TAG };
  if (DOCUMENT_START.test(clean)) return { view: "enregistrement", sheet: false, dot: false, topLine: null, tag: clean };
  if (RECORD_START.test(clean)) return { view: "enregistrement", sheet: true, dot: true, topLine: RECORD_LINE, tag: clean };
  return { view: "temoin", sheet: false, dot: false, topLine: null, tag: clean };
};

export const quoteView = (speaker: string): QuoteView => quoteParts(speaker).view;

export const QUOTE_SIZE = 84;
export const RECORD_SIZE = 79;
export const QUOTE_MIN = 44;
export const QUOTE_WAVE_W = Math.min(1000, SAFE_W);
export const QUOTE_WAVE_H = 100;
export const QUOTE_MARK_SIZE = 290;
export const SHEET_SIZES = [395, 340, 290, 240, 200] as const;
export const QUOTE_PLATE = Math.ceil(28 / layout.safeScale);
export const TAG_SIZE = 53;
export const BLOCK_BOTTOM = 1000;
const MARK_H = Math.round(QUOTE_MARK_SIZE * 0.62);
const RECORD_LINE_H = 60;
const TAG_H = 92;
const GAP = 40;
const QUOTE_TOP = 140;
const RECORD_TOP = 80;
const GLYPH_EM = 0.5;
const LINE_HEIGHT = 1.25;
const WAVE_BAR_COUNT = 64;
const WAVE_FLOOR = 0.08;
const WAVE_BAR_W = 8;

export const quoteLayout = (view: QuoteView = "temoin"): { left: number; width: number; top: number } => ({
  left: SAFE_L,
  width: SAFE_W,
  top: view === "temoin" ? QUOTE_TOP : RECORD_TOP,
});

export const quoteHeight = (view: QuoteView, text: string, size: number, sheet: number): number => {
  const lines = Math.ceil((text.length * GLYPH_EM * size) / SAFE_W);
  const head = view === "temoin" ? MARK_H : RECORD_LINE_H + (sheet > 0 ? GAP + sheet : 0);
  return head + GAP + lines * size * LINE_HEIGHT + GAP + QUOTE_WAVE_H + GAP + TAG_H;
};

export const quoteFit = (view: QuoteView, text: string, hasSheet = true): { size: number; sheet: number } => {
  const base = view === "temoin" ? QUOTE_SIZE : RECORD_SIZE;
  const sheets = view === "enregistrement" && hasSheet ? SHEET_SIZES : [0];
  const top = quoteLayout(view).top;
  for (const sheet of sheets) {
    for (let size = base; size >= QUOTE_MIN; size -= 2) {
      if (top + quoteHeight(view, text, size, sheet) <= BLOCK_BOTTOM) return { size, sheet };
    }
  }
  return { size: QUOTE_MIN, sheet: sheets[sheets.length - 1] };
};

export const quoteSize = (view: QuoteView, text: string, sheet = true): number => quoteFit(view, text, sheet).size;

export const quoteBars = (levels: number[], frame: number): { heights: number[]; played: number } => {
  const length = Math.max(1, levels.length);
  const heights = Array.from({ length: WAVE_BAR_COUNT }, (_, i) => {
    const from = Math.floor((i * length) / WAVE_BAR_COUNT);
    const to = Math.max(from + 1, Math.floor(((i + 1) * length) / WAVE_BAR_COUNT));
    let sum = 0;
    for (let k = from; k < to; k++) sum += Number.isFinite(levels[k]) ? levels[k] : 0;
    return Math.min(1, Math.max(WAVE_FLOOR, sum / (to - from)));
  });
  const played = Math.min(WAVE_BAR_COUNT, Math.max(0, Math.round((frame / length) * WAVE_BAR_COUNT)));
  return { heights, played };
};

const QuoteWave: React.FC<{ levels: number[]; start: number }> = ({ levels, start }) => {
  const frame = useCurrentFrame() - start;
  const { heights, played } = quoteBars(levels, frame);
  return (
    <div style={{ width: QUOTE_WAVE_W, height: QUOTE_WAVE_H, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
      {heights.map((h, i) => (
        <div
          key={`bar-${i}`}
          style={{ width: WAVE_BAR_W, height: Math.max(6, Math.round(QUOTE_WAVE_H * h)), background: i < played ? DOCU.accent : DOCU.ink }}
        />
      ))}
    </div>
  );
};

const Tag: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      background: DOCU.accent,
      color: DOCU.ink,
      padding: "16px 29px 18px",
      fontFamily: fonts.text,
      fontWeight: 700,
      fontSize: TAG_SIZE,
      lineHeight: 1.1,
    }}
  >
    {text}
  </div>
);

const RecordLine: React.FC<{ text: string; dot: boolean }> = ({ text, dot }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 18, fontFamily: fonts.text, fontWeight: 500, fontSize: 50, lineHeight: 1.2, color: DOCU.mute }}>
    {dot ? <div style={{ width: 24, height: 24, borderRadius: 12, background: DOCU.accent }} /> : null}
    <span>{text}</span>
  </div>
);

export const Quote: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const text = str(props.text, "…");
  const { view, sheet: hasSheet, dot, topLine, tag } = quoteParts(str(props.speaker));
  const record = view === "enregistrement";
  const textAt = enterFor("text", items, from, to);
  const speakerAt = items.some((i) => i.el === "speaker") ? enterFor("speaker", items, from, to) : textAt + 10;
  const audio = useSegmentAudio();
  const { left, width, top } = quoteLayout(view);
  const { size, sheet } = quoteFit(view, text, hasSheet);
  const shown = record ? `« ${text} »` : text;
  return (
    <Stage>
      <div
        style={{
          position: "absolute",
          left,
          top,
          width,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          overflowWrap: "break-word",
        }}
      >
        {record ? (
          <>
            {topLine ? <RecordLine text={topLine} dot={dot} /> : null}
            {hasSheet ? (
              <div style={{ marginTop: topLine ? GAP : 0, width: sheet, height: sheet, border: `5px solid ${DOCU.accent}`, boxSizing: "border-box" }}>
                <JohnDoe width={sheet - 10} height={sheet - 10} plate="" plateMin={QUOTE_PLATE} />
              </div>
            ) : null}
          </>
        ) : (
          <div style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: QUOTE_MARK_SIZE, lineHeight: 0.8, height: QUOTE_MARK_SIZE * 0.62, color: DOCU.accent }}>
            «
          </div>
        )}
        <Fade at={textAt} style={{ width, marginTop: GAP }}>
          <div style={{ fontFamily: fonts.text, fontWeight: 500, fontSize: size, lineHeight: LINE_HEIGHT, color: DOCU.ink }}>{shown}</div>
        </Fade>
        {audio ? (
          <Fade at={textAt} style={{ marginTop: GAP }}>
            <QuoteWave levels={audio.levels} start={audio.start} />
          </Fade>
        ) : null}
        <Fade at={speakerAt} style={{ marginTop: GAP }}>
          <Tag text={tag} />
        </Fade>
      </div>
    </Stage>
  );
};
