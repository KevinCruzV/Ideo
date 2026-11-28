import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "../docu/Grain";
import { bottomGradient, drift } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { fonts, layout } from "../theme";
import { num, photoSource, str } from "./coerce";
import { Fade } from "./Fade";
import { keyTitleSize } from "./KeyTitle";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const RECON_LABEL = "Reconstitution";
export const TAG_TOP = layout.captionTop - 140;
export const TAG_HEIGHT = 72;
export const TAG_BOTTOM = TAG_TOP + TAG_HEIGHT;
export const TEXT_SIZE_MAX = 96;
const RECON_SIZE = 26;
export const ILLUSTRATION_DRIFT = 0.5;
export const FALLBACK_W = layout.width - layout.safeRight - layout.safeLeft;

export const fallbackTextSize = (tag: string): number => Math.min(TEXT_SIZE_MAX, keyTitleSize(tag, FALLBACK_W));

export const illustrationView = (props: Record<string, unknown>): "image" | "text" => (photoSource(props.image) ? "image" : "text");

export const reconLabel = (style: string): string | null => (style === "argile" ? RECON_LABEL : null);

export const imageTreatment = (style: string): React.CSSProperties =>
  style === "trait" ? { filter: "grayscale(1) contrast(1.1)", mixBlendMode: "screen" } : {};

export const Illustration: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const image = photoSource(props.image);
  const tag = str(props.tag).slice(0, 28);
  const tagAt = enterFor("tag", items, from, to);
  const frame = useCurrentFrame();

  if (!image) {
    return (
      <AbsoluteFill style={{ background: DOCU.bg }}>
        {tag ? (
          <Fade
            at={tagAt}
            style={{
              position: "absolute",
              left: layout.safeLeft,
              width: FALLBACK_W,
              top: layout.stageTop,
              fontFamily: fonts.brand,
              fontWeight: 700,
              fontSize: fallbackTextSize(tag),
              lineHeight: 1.16,
              color: DOCU.ink,
              overflowWrap: "break-word",
            }}
          >
            {tag}
          </Fade>
        ) : null}
      </AbsoluteFill>
    );
  }

  const recon = reconLabel(str(props.style));
  const motion = drift(frame, to - from, num(props.drift) ?? 0, ILLUSTRATION_DRIFT);
  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <Img
        src={staticFile(image)}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", transform: `translateX(${motion.x * 100}%) scale(${motion.scale})`, ...imageTreatment(str(props.style)) }}
      />
      <AbsoluteFill style={{ background: bottomGradient(55) }} />
      <Grain />
      {recon ? (
        <div
          style={{
            position: "absolute",
            right: layout.safeRight - 40,
            top: layout.captionTop / 2,
            transform: "translate(50%, -50%) rotate(-90deg)",
            whiteSpace: "nowrap",
            fontFamily: fonts.text,
            fontWeight: 600,
            fontSize: RECON_SIZE,
            letterSpacing: 4,
            color: DOCU.mute,
          }}
        >
          {recon}
        </div>
      ) : null}
      {tag ? (
        <Fade
          at={tagAt}
          style={{
            position: "absolute",
            left: layout.safeLeft,
            top: TAG_TOP,
            height: TAG_HEIGHT,
            boxSizing: "border-box",
            maxWidth: layout.width - layout.safeRight - layout.safeLeft,
            background: DOCU.accent,
            color: DOCU.ink,
            padding: "12px 22px 14px",
            fontFamily: fonts.text,
            fontWeight: 700,
            fontSize: 40,
            lineHeight: 1.15,
            whiteSpace: "nowrap",
          }}
        >
          {tag}
        </Fade>
      ) : null}
    </AbsoluteFill>
  );
};
