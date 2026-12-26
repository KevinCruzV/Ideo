import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Grain } from "../docu/Grain";
import { bottomGradient, PHOTO_FILTER } from "../docu/Photo";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import {
  bannerFit,
  CAR_H,
  COVER_TITLE_BOTTOM,
  COVER_TITLE_LINE,
  coverTitleFit,
  FOOT,
  MARGIN_X,
  markedRuns,
  pagePhoto,
  TEXT_W,
  TOP,
} from "./layout";

export type Source = { media: string; date?: string };
export type Entry = { date: string; texte: string };
export type Box = { x: number; y: number; w: number; h: number };

export type PageProps = {
  type: string;
  index: number;
  total: number;
  rubrique?: string;
  titre?: string;
  texte?: string;
  photo?: string;
  credit?: string;
  cadrage?: string;
  nom?: string;
  role?: string;
  auteur?: string;
  contexte?: string;
  valeur?: string;
  legende?: string;
  cadre?: Box;
  dates?: Entry[];
  sources?: Source[];
  annonce?: string;
};

const ink = DOCU.ink;
const shadow = "0 2px 16px rgba(0,0,0,.85)";

const Marked: React.FC<{ text: string }> = ({ text }) => (
  <>
    {markedRuns(text).map((run, i) =>
      run.mark ? (
        <span key={i} style={{ background: DOCU.accent, color: ink, padding: "0 .12em", boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>
          {run.text}
        </span>
      ) : (
        <span key={i}>{run.text}</span>
      ),
    )}
  </>
);

const Rubrique: React.FC<{ text?: string; style?: React.CSSProperties }> = ({ text, style }) =>
  text ? (
    <div style={{ fontFamily: fonts.text, fontWeight: 700, fontSize: 26, letterSpacing: ".18em", color: DOCU.accent, textTransform: "uppercase", ...style }}>
      {text}
    </div>
  ) : null;

const Picture: React.FC<{ src: string; fit?: "cover" | "contain"; filter?: string; position?: string }> = ({ src, fit = "cover", filter = PHOTO_FILTER, position }) => (
  <Img
    src={staticFile(src)}
    style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: fit, objectPosition: position ?? "50% 35%", filter }}
  />
);

const Chrome: React.FC<{ index: number; total: number; credit?: string }> = ({ index, total, credit }) => (
  <>
    <div style={{ position: "absolute", left: MARGIN_X, top: TOP, fontFamily: fonts.brand, fontWeight: 600, fontSize: 26, color: DOCU.mute, textShadow: shadow }}>ide</div>
    <div style={{ position: "absolute", right: MARGIN_X, bottom: FOOT - 16, fontFamily: fonts.text, fontSize: 22, color: DOCU.mute }}>
      {index}/{total}
    </div>
    {credit ? (
      <div style={{ position: "absolute", left: MARGIN_X, bottom: FOOT - 16, fontFamily: fonts.text, fontSize: 18, color: DOCU.mute, maxWidth: TEXT_W - 120 }}>
        © {credit}
      </div>
    ) : null}
  </>
);

const Body: React.FC<{ children: React.ReactNode; center?: boolean }> = ({ children, center = true }) => (
  <div
    style={{
      position: "absolute",
      left: MARGIN_X,
      width: TEXT_W,
      top: 170,
      bottom: 150,
      display: "flex",
      flexDirection: "column",
      justifyContent: center ? "center" : "flex-start",
    }}
  >
    {children}
  </div>
);

const Cover: React.FC<PageProps> = ({ rubrique, titre = "", photo, cadrage }) => {
  const fit = coverTitleFit(titre);
  const src = pagePhoto(photo);
  return (
    <>
      {src ? <Picture src={src} position={cadrage} /> : null}
      <AbsoluteFill style={{ background: bottomGradient(38) }} />
      <Grain />
      <div style={{ position: "absolute", left: MARGIN_X, width: TEXT_W, bottom: CAR_H - COVER_TITLE_BOTTOM }}>
        <Rubrique text={rubrique} style={{ marginBottom: 22, textShadow: shadow }} />
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: fit.size, lineHeight: COVER_TITLE_LINE, color: ink, textShadow: shadow }}>
          {fit.lines.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      </div>
    </>
  );
};

const Banner: React.FC<PageProps> = ({ titre = "", photo, cadrage }) => {
  const fit = bannerFit(titre);
  const src = pagePhoto(photo);
  return (
    <>
      {src ? <Picture src={src} position={cadrage} /> : null}
      <AbsoluteFill style={{ background: bottomGradient(45) }} />
      <Grain />
      <div style={{ position: "absolute", left: MARGIN_X, width: TEXT_W, bottom: CAR_H - COVER_TITLE_BOTTOM, display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 8 }}>
        {fit.lines.map((line, i) => (
          <div key={i} style={{ background: DOCU.accent, color: ink, fontFamily: fonts.serif, fontWeight: 800, fontSize: fit.size, lineHeight: 1.12, padding: "2px 18px" }}>
            {line}
          </div>
        ))}
      </div>
    </>
  );
};

const Text: React.FC<PageProps> = ({ rubrique, texte = "" }) => (
  <Body>
    <Rubrique text={rubrique} style={{ marginBottom: 30 }} />
    <div style={{ fontFamily: fonts.serif, fontWeight: 400, fontSize: 48, lineHeight: 1.36, color: ink }}>
      <Marked text={texte} />
    </div>
  </Body>
);

const Chronology: React.FC<PageProps> = ({ rubrique, dates = [] }) => (
  <Body>
    <Rubrique text={rubrique} style={{ marginBottom: 36 }} />
    <div style={{ borderLeft: `3px solid ${DOCU.mute}55`, paddingLeft: 40, display: "flex", flexDirection: "column", gap: 44 }}>
      {dates.map((entry, i) => (
        <div key={i}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 44, color: DOCU.accent, marginBottom: 8 }}>{entry.date}</div>
          <div style={{ fontFamily: fonts.serif, fontSize: 38, lineHeight: 1.3, color: ink }}>
            <Marked text={entry.texte} />
          </div>
        </div>
      ))}
    </div>
  </Body>
);

const Portrait: React.FC<PageProps> = ({ photo, nom = "", role, cadrage }) => {
  const src = pagePhoto(photo);
  return (
    <>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: CAR_H * 0.74, overflow: "hidden" }}>
        {src ? <Picture src={src} position={cadrage ?? "50% 25%"} /> : null}
        <AbsoluteFill style={{ background: bottomGradient(60) }} />
        <Grain />
      </div>
      <div style={{ position: "absolute", left: MARGIN_X, width: TEXT_W, top: CAR_H * 0.7 }}>
        <span style={{ background: DOCU.accent, color: ink, fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, padding: "4px 18px", lineHeight: 1.3 }}>{nom}</span>
        {role ? <div style={{ fontFamily: fonts.serif, fontSize: 38, color: DOCU.mute, marginTop: 22, lineHeight: 1.3 }}>{role}</div> : null}
      </div>
    </>
  );
};

const Quote: React.FC<PageProps> = ({ texte = "", auteur, contexte, photo }) => {
  const src = pagePhoto(photo);
  return (
    <>
      {src ? <Picture src={src} filter={`${PHOTO_FILTER} blur(14px) brightness(.45)`} /> : null}
      <Grain />
      <Body>
        <div style={{ fontFamily: fonts.serif, fontSize: 150, lineHeight: 0.6, color: DOCU.accent, height: 70 }}>«</div>
        <div style={{ fontFamily: fonts.serifItalic, fontStyle: "italic", fontSize: 54, lineHeight: 1.3, color: ink }}>{texte}</div>
        <div style={{ fontFamily: fonts.text, fontWeight: 700, fontSize: 30, color: DOCU.accent, marginTop: 40, letterSpacing: ".04em" }}>{auteur}</div>
        {contexte ? <div style={{ fontFamily: fonts.serif, fontSize: 30, color: DOCU.mute, marginTop: 10, lineHeight: 1.3 }}>{contexte}</div> : null}
      </Body>
    </>
  );
};

const Document: React.FC<PageProps> = ({ rubrique, photo, cadre, legende }) => {
  const src = pagePhoto(photo);
  return (
    <Body>
      <Rubrique text={rubrique} style={{ marginBottom: 28 }} />
      <div style={{ position: "relative", background: DOCU.panel, height: 720, padding: 24 }}>
        <div style={{ position: "relative", width: "100%", height: "100%" }}>
          {src ? <Picture src={src} fit="contain" filter="grayscale(.4) contrast(1.05)" /> : null}
          {cadre ? (
            <div
              style={{
                position: "absolute",
                left: `${cadre.x * 100}%`,
                top: `${cadre.y * 100}%`,
                width: `${cadre.w * 100}%`,
                height: `${cadre.h * 100}%`,
                border: `5px solid ${DOCU.accent}`,
                borderRadius: 6,
              }}
            />
          ) : null}
        </div>
      </div>
      {legende ? (
        <div style={{ fontFamily: fonts.serif, fontSize: 38, lineHeight: 1.32, color: ink, marginTop: 34 }}>
          <Marked text={legende} />
        </div>
      ) : null}
    </Body>
  );
};

const Figure: React.FC<PageProps> = ({ rubrique, valeur = "", texte = "" }) => (
  <Body>
    <Rubrique text={rubrique} style={{ marginBottom: 20 }} />
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: valeur.length > 8 ? 130 : 180, lineHeight: 1, color: ink }}>{valeur}</div>
    <div style={{ width: 120, height: 8, background: DOCU.accent, margin: "40px 0" }} />
    <div style={{ fontFamily: fonts.serif, fontSize: 44, lineHeight: 1.34, color: ink }}>
      <Marked text={texte} />
    </div>
  </Body>
);

const formatDate = (value?: string): string => {
  if (!value) return "";
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  return m ? `${m[3]}/${m[2]}/${m[1]}` : value;
};

const End: React.FC<PageProps> = ({ sources = [], annonce }) => (
  <Body>
    {annonce ? (
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: ink, lineHeight: 1.2, marginBottom: 70 }}>
        <Marked text={annonce} />
      </div>
    ) : null}
    <Rubrique text="Sources" style={{ marginBottom: 30 }} />
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      {sources.map((s, i) => (
        <div key={i} style={{ fontFamily: fonts.serif, fontSize: 38, color: ink, lineHeight: 1.3 }}>
          {s.media}
          {s.date ? <span style={{ color: DOCU.mute }}>, {formatDate(s.date)}</span> : null}
        </div>
      ))}
    </div>
    <div style={{ width: 120, height: 4, background: DOCU.mute, opacity: 0.4, margin: "70px 0 60px" }} />
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color: ink }}>Abonnez-vous</div>
    <div style={{ fontFamily: fonts.brand, fontWeight: 700, fontSize: 40, color: ink, marginTop: 24 }}>
      <span style={{ background: DOCU.accent, padding: "0 .2em" }}>ide</span>
    </div>
  </Body>
);

export const PAGES: Record<string, React.FC<PageProps>> = {
  couverture: Cover,
  bandeau: Banner,
  texte: Text,
  chronologie: Chronology,
  portrait: Portrait,
  citation: Quote,
  document: Document,
  chiffre: Figure,
  fin: End,
};

export const PageChrome = Chrome;
