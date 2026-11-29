import React from "react";
import { useCurrentFrame } from "remotion";
import { useSegmentAudio } from "../chrome/AudioWave";
import { Icon } from "../docu/Icons";
import { DoubleRule, Paper, PAPER_INK, pushScale, Redacted } from "../docu/Paper";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { str } from "./coerce";
import { Column } from "./Column";
import type { SceneProps } from "./registry";
import { BOX_W } from "./Stage";
import { enterFor } from "./timing";

export type QuoteView = "audio" | "document";

const DOCUMENT_START = /^(lettres?|mails?|e-mails?|courriers?|messages?|documents?|articles?|notes?|rapports?|actes?|contrats?|comptes?[ -]rendus?|carnets?|procès-verbal|pv|sms|letters?|memos?|reports?|minutes)\b/i;
const PHONE_START = /^(enregistrement|écoute|ecoute|appel|recording|phone)\b/i;

export const EXTRACT_TAG = "Extrait";

export type QuoteParts = { view: QuoteView; phone: boolean; tag: string };

export const quoteParts = (speaker: string): QuoteParts => {
  const clean = speaker.trim();
  if (clean === "") return { view: "audio", phone: false, tag: EXTRACT_TAG };
  if (DOCUMENT_START.test(clean)) return { view: "document", phone: false, tag: clean };
  return { view: "audio", phone: PHONE_START.test(clean), tag: clean };
};

export const quoteView = (speaker: string): QuoteView => quoteParts(speaker).view;

export const QUOTE_SIZES: [number, number][] = [
  [60, 76],
  [110, 68],
  [160, 64],
  [Infinity, 62],
];

export const quoteSize = (text: string): number => (QUOTE_SIZES.find(([most]) => text.length <= most) ?? QUOTE_SIZES[QUOTE_SIZES.length - 1])[1];

export const QUOTE_PAD = 56;
export const QUOTE_WAVE_H = 96;
const WAVE_BAR_COUNT = 56;
const WAVE_FLOOR = 0.08;
const WAVE_BAR_W = 7;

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

export const timecode = (frames: number): string => {
  const seconds = Math.max(0, Math.floor(frames / 30));
  return `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
};

const Wave: React.FC<{ levels: number[]; start: number; width: number }> = ({ levels, start, width }) => {
  const frame = useCurrentFrame() - start;
  const { heights, played } = quoteBars(levels, frame);
  return (
    <div style={{ width, height: QUOTE_WAVE_H, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
      {heights.map((h, i) => (
        <div
          key={`bar-${i}`}
          style={{ width: WAVE_BAR_W, height: Math.max(6, Math.round(QUOTE_WAVE_H * h)), background: i < played ? DOCU.accent : "rgba(236,232,225,.55)" }}
        />
      ))}
    </div>
  );
};

const AudioCard: React.FC<{ text: string; parts: QuoteParts; textAt: number; tagAt: number }> = ({ text, parts, textAt, tagAt }) => {
  const frame = useCurrentFrame();
  const audio = useSegmentAudio();
  const inner = BOX_W - 2 * QUOTE_PAD;
  const elapsed = audio ? frame - audio.start : frame;
  return (
    <div
      style={{
        width: BOX_W,
        boxSizing: "border-box",
        padding: QUOTE_PAD,
        background: "rgba(14,16,20,.92)",
        border: "2px solid rgba(236,232,225,.14)",
        boxShadow: "0 30px 80px rgba(0,0,0,.55)",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 18, fontFamily: fonts.type, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: DOCU.mute }}>
        <div style={{ width: 22, height: 22, borderRadius: 11, background: DOCU.accent, opacity: Math.floor(frame / 15) % 2 === 0 ? 1 : 0.35 }} />
        <span>REC</span>
        <span style={{ marginLeft: "auto" }}>{timecode(elapsed)}</span>
      </div>
      <div style={{ height: 2, background: "rgba(236,232,225,.14)", margin: "30px 0 34px" }} />
      <div style={{ display: "flex", gap: 22, opacity: frame >= textAt ? 1 : 0 }}>
        <div style={{ flex: "none", fontFamily: fonts.brand, fontWeight: 700, fontSize: 120, lineHeight: 0.9, color: DOCU.accent }}>«</div>
        <div style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: quoteSize(text), lineHeight: 1.22, color: DOCU.ink, paddingTop: 6 }}>{text}</div>
      </div>
      {audio ? (
        <div style={{ marginTop: 40 }}>
          <Wave levels={audio.levels} start={audio.start} width={inner} />
        </div>
      ) : null}
      <div style={{ marginTop: 36, display: "flex", alignItems: "center", gap: 18, opacity: frame >= tagAt ? 1 : 0 }}>
        {parts.phone ? (
          <div style={{ width: 70, height: 70, flex: "none", border: `3px solid ${DOCU.accent}`, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Icon name="phone" size={52} color={DOCU.ink} />
          </div>
        ) : null}
        <div style={{ background: DOCU.accent, color: DOCU.ink, padding: "12px 24px 14px", fontFamily: fonts.text, fontWeight: 700, fontSize: 46, lineHeight: 1.1 }}>
          {parts.tag}
        </div>
      </div>
    </div>
  );
};

const DocumentCard: React.FC<{ text: string; tag: string; textAt: number; span: number }> = ({ text, tag, textAt, span }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ transform: `scale(${pushScale(frame, span)})` }}>
      <Paper width={BOX_W - 20} padding={64}>
        <div style={{ fontFamily: fonts.type, fontWeight: 700, fontSize: 32, letterSpacing: 2, textTransform: "uppercase", color: PAPER_INK }}>{tag}</div>
        <DoubleRule />
        <Redacted widths={[92, 64, 80]} height={20} />
        <div style={{ height: 34 }} />
        <div style={{ fontFamily: fonts.type, fontWeight: 400, fontSize: quoteSize(text) * 0.82, lineHeight: 1.45, color: PAPER_INK, opacity: frame >= textAt ? 1 : 0 }}>
          <span
            style={{
              textDecorationLine: "underline",
              textDecorationColor: DOCU.accent,
              textDecorationThickness: 5,
              textUnderlineOffset: 10,
            }}
          >
            {text}
          </span>
        </div>
        <div style={{ height: 34 }} />
        <Redacted widths={[78, 96, 41]} height={20} />
      </Paper>
    </div>
  );
};

export const Quote: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const text = str(props.text, "…");
  const parts = quoteParts(str(props.speaker));
  const textAt = enterFor("text", items, from, to);
  const tagAt = items.some((i) => i.el === "speaker") ? enterFor("speaker", items, from, to) : textAt;
  return (
    <Column props={props} valign="center">
      {parts.view === "document" ? <DocumentCard text={text} tag={parts.tag} textAt={textAt} span={Math.max(1, to - from)} /> : <AudioCard text={text} parts={parts} textAt={textAt} tagAt={tagAt} />}
    </Column>
  );
};
