import { describe, expect, test } from "vitest";
import { hookFrameType, hookView } from "./Hook";

describe("accroche et question de fin", () => {
  test("l'accroche s'ouvre sur une photo quand il y en a une", () => {
    expect(hookView({ text: "Dis-moi pourquoi", photo: "photo-a-b.jpg" })).toBe("photo");
    expect(hookView({ text: "Dis-moi pourquoi" })).toBe("text");
  });

  test("la question de fin n'est jamais écrite en grand", () => {
    expect(hookView({ text: "Et toi ?", role: "question", photo: "photo-a-b.jpg" })).toBe("photo");
    expect(hookView({ text: "Et toi ?", role: "question" })).toBe("none");
  });

  test("la photo de l'accroche est en plein cadre", () => {
    expect(hookFrameType({ photo: "photo-a-b.jpg" })).toBe("image");
    expect(hookFrameType({ text: "x" })).toBeUndefined();
  });
});
