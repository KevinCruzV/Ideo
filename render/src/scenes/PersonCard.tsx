import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { useClicks } from "../docu/Clicks";
import { JohnDoe } from "../docu/JohnDoe";
import { FACE_MARGIN, FaceFrame, faceBox, faceCenter } from "../docu/FaceFrame";
import { Photo, PHOTO_FILTER } from "../docu/Photo";
import { Grain } from "../docu/Grain";
import { sizeOf } from "../motion/motion";
import { PortraitMotion } from "../motion/PortraitMotion";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { BRAND_WIDE, fonts, layout } from "../theme";
import { num, photoSource, str } from "./coerce";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RIGHT = layout.width - layout.safeRight;
const WIDTH = RIGHT - layout.safeLeft;
const PHOTO_H = 1280;
const PHOTO_FRAME = { width: layout.width, height: PHOTO_H } as const;
const BLOCK_GAP = 28;
const SHEET_GAP = 24;
const ROLE_GAP = 18;
const NAME_LEAD = 1.1;
const ROLE_LEAD = 1.25;
export const UNKNOWN_SHEET = 440;
export const FACE_TOP = 250;
export const MAX_DROP = 240;

export const photoDrop = (face: unknown, photoSize: unknown): number => {
  const box = faceBox(face, PHOTO_FRAME, "cover", photoSize);
  return box ? Math.round(Math.min(MAX_DROP, Math.max(0, FACE_TOP - box.top))) : 0;
};
export const UNKNOWN_TOP = 430;
const BACKFILL_BLEND = 140;

export const photoBackfill = (drop: number): { height: number; blend: number } | null =>
  drop > 0 ? { height: PHOTO_H + drop, blend: Math.min(BACKFILL_BLEND, drop) } : null;

const pairOf = (value: unknown, count: number): number[] | null =>
  Array.isArray(value) && value.length === count && value.every((v) => typeof v === "number" && Number.isFinite(v)) ? (value as number[]) : null;

const photoHeight = (photoSize: unknown): number => {
  const size = pairOf(photoSize, 2);
  if (!size || size[0] <= 0 || size[1] <= 0) return 0;
  return size[1] * Math.max(PHOTO_FRAME.width / size[0], PHOTO_FRAME.height / size[1]);
};

export const photoLift = (face: unknown, photoSize: unknown): number => {
  const f = pairOf(face, 4);
  const height = photoHeight(photoSize);
  const room = height - PHOTO_H;
  if (!f || room <= 0) return 0;
  const top = -room / 2 + (f[1] - f[3] * FACE_MARGIN) * height;
  if (top >= FACE_TOP) return 0;
  return Math.round(Math.min(room / 2, FACE_TOP - top));
};

export const liftedFace = (face: unknown, photoSize: unknown): unknown => {
  const f = pairOf(face, 4);
  const lift = photoLift(face, photoSize);
  return f && lift ? [f[0], f[1] + lift / photoHeight(photoSize), f[2], f[3]] : face;
};

const photoPosition = (face: unknown, photoSize: unknown): string | undefined => {
  const lift = photoLift(face, photoSize);
  const room = photoHeight(photoSize) - PHOTO_H;
  return lift && room > 0 ? `50% ${(((room / 2 - lift) / room) * 100).toFixed(2)}%` : undefined;
};

export const personBlock = (name: string, role: string) => {
  const nameFit = fitText(name.toUpperCase(), { maxWidth: WIDTH / BRAND_WIDE, maxLines: 1, max: 88, min: 28, prefer: true });
  const roleFit = role ? fitText(role, { maxWidth: WIDTH, maxLines: 2, max: 38, min: 26, prefer: true }) : { size: 0, lines: [] as string[] };
  const nameH = nameFit.lines.length * nameFit.size * NAME_LEAD;
  const roleH = roleFit.lines.length ? ROLE_GAP + roleFit.lines.length * roleFit.size * ROLE_LEAD : 0;
  const height = nameH + roleH;
  return { nameFit, roleFit, height, top: layout.captionTop - BLOCK_GAP - height };
};

export const frameEntry = (clicks: number[], photoAt: number, nameAt: number): number =>
  clicks.length ? Math.max(photoAt, clicks[0]) : nameAt;

export const personPlate = (props: Record<string, unknown>): string => str(props.name);

export const personBlockTop = (name: string, role: string): number => personBlock(name, role).top;

export const PersonCard: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const nameText = str(props.name, "?");
  const role = str(props.role);
  const photo = photoSource(props.photo);
  const nameAt = enterFor("name", items, from, to);
  const roleAt = Math.max(nameAt + 6, enterFor("role", items, from, to));
  const photoAt = Math.min(nameAt, enterFor("avatar", items, from, to));
  const { nameFit, roleFit, height, top } = personBlock(nameText, role);
  const frameAt = frameEntry(useClicks(), photoAt, nameAt);

  const nameStyle: React.CSSProperties = {
    fontFamily: fonts.brand,
    fontWeight: 800,
    fontSize: nameFit.size,
    lineHeight: NAME_LEAD,
    color: DOCU.ink,
  };
  const roleStyle: React.CSSProperties = {
    fontFamily: fonts.text,
    fontWeight: 500,
    fontSize: roleFit.size,
    lineHeight: ROLE_LEAD,
    color: DOCU.mute,
    marginTop: ROLE_GAP,
  };

  const block = (
    <>
      <Fade at={nameAt} style={nameStyle}>
        {nameFit.lines.map((l, i) => (
          <div key={i}>{l}</div>
        ))}
      </Fade>
      {role ? (
        <Fade at={roleAt} style={roleStyle}>
          {roleFit.lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </Fade>
      ) : null}
    </>
  );

  if (!photo) {
    const center = { ...nameStyle, textAlign: "center" as const };
    return (
      <AbsoluteFill style={{ background: DOCU.bg }}>
        <Grain />
        <Fade
          at={photoAt}
          style={{
            position: "absolute",
            left: layout.safeCenterX - UNKNOWN_SHEET / 2,
            top: UNKNOWN_TOP,
            width: UNKNOWN_SHEET,
            height: UNKNOWN_SHEET,
            boxSizing: "border-box",
            border: `6px solid ${DOCU.accent}`,
            boxShadow: "0 30px 70px rgba(0,0,0,.6)",
          }}
        >
          <JohnDoe width={UNKNOWN_SHEET - 12} height={UNKNOWN_SHEET - 12} plate={personPlate(props)} />
        </Fade>
        <div style={{ position: "absolute", left: layout.safeLeft, width: WIDTH, top: UNKNOWN_TOP + UNKNOWN_SHEET + 44, textAlign: "center" }}>
          <Fade at={nameAt} style={center}>
            {nameFit.lines.map((l, i) => (
              <div key={i}>{l}</div>
            ))}
          </Fade>
          {role ? (
            <Fade at={roleAt} style={{ ...roleStyle, textAlign: "center" }}>
              {roleFit.lines.map((l, i) => (
                <div key={i}>{l}</div>
              ))}
            </Fade>
          ) : null}
        </div>
      </AbsoluteFill>
    );
  }

  const cutout = photoSource(props.cutout);
  const cutSize = sizeOf(props.photo_size);
  if (props.motion === true && cutout && cutSize) {
    const box = pairOf(props.face, 4);
    return (
      <PortraitMotion
        photo={photo}
        cutout={cutout}
        size={cutSize}
        face={box}
        name={nameText}
        role={role}
        year={str(props.year)}
        photoAt={photoAt}
        nameAt={nameAt}
        roleAt={roleAt}
        duration={Math.max(1, to - from)}
      />
    );
  }

  const seed = num(props.drift) ?? 0;
  const photoSize = props.photo_size;
  const face = liftedFace(props.face, photoSize);
  const position = photoPosition(props.face, photoSize);
  const framed = faceBox(face, PHOTO_FRAME, "cover", photoSize) !== null;
  const center = framed ? faceCenter(face, PHOTO_FRAME, "cover", photoSize) : null;
  const drop = photoDrop(face, photoSize);
  const fill = photoBackfill(drop);
  const blend = fill ? `linear-gradient(to bottom, transparent 0px, black ${fill.blend}px)` : undefined;

  return (
    <AbsoluteFill style={{ background: DOCU.bg }}>
      {fill ? (
        <Fade at={photoAt} style={{ position: "absolute", left: 0, top: 0, width: layout.width, height: fill.height, overflow: "hidden" }}>
          <Img src={staticFile(photo)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: `${PHOTO_FILTER} blur(28px) brightness(.7)`, transform: "scale(1.12)" }} />
        </Fade>
      ) : null}
      <Fade at={photoAt} style={{ position: "absolute", left: 0, top: drop, width: layout.width, height: PHOTO_H, overflow: "hidden", maskImage: blend, WebkitMaskImage: blend }}>
        <Photo src={photo} from={from} to={to} seed={seed} {...(center ? { focus: `${center.x}px ${center.y}px` } : {})} {...(position ? { position } : {})} />
      </Fade>
      {framed ? (
        <FaceFrame face={face} photoSize={photoSize} frame={PHOTO_FRAME} name={nameText} role={role} at={frameAt} from={from} to={to} seed={seed} drop={drop} />
      ) : (
        <div style={{ position: "absolute", left: layout.safeLeft, width: WIDTH, top, height }}>{block}</div>
      )}
    </AbsoluteFill>
  );
};
