import React from "react";
import { DOCU } from "./tokens";

export const Mark: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <span
    style={{
      background: DOCU.accent,
      color: DOCU.ink,
      padding: "0 .14em",
      boxDecorationBreak: "clone",
      WebkitBoxDecorationBreak: "clone",
    }}
  >
    {children}
  </span>
);
