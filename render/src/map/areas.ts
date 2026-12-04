import { COUNTRIES } from "./world";

const AREAS: Record<string, string[]> = {
  europe: "ad al at ax ba be bg by ch cy cz de dk ee es fi fo fr gb gg gr hr hu ie im is it je li lt lu lv mc md me mk mt nl no pl pt ro rs ru se si sk sm ua va".split(" "),
  africa: "ao bf bi bj bw cd cf cg ci cm cv dj dz eg eh er et ga gh gm gn gq gw ke km lr ls ly ma mg ml mr mu mw mz na ne ng rw sc sd sh sl sn so ss st sz td tg tn tz ug za zm zw".split(" "),
  asia: "ae af am az bd bh bn bt cn ge hk id il in iq ir jo jp kg kh kp kr kw kz la lb lk mm mn mo mv my np om ph pk ps qa ru sa sg sy th tj tl tm tr tw uz vn ye".split(" "),
  "middle-east": "ae bh cy eg il iq ir jo kw lb om ps qa sa sy tr ye".split(" "),
  "north-america": "ag ai aw bb bl bm bs bz ca cr cu cw dm do gd gl gt hn ht jm kn ky lc mf ms mx ni pa pm pr sv sx tc tt us vc vg vi".split(" "),
  "south-america": "ar bo br cl co ec fk gy pe py sr uy ve".split(" "),
  oceania: "as au ck fj fm gu ki mh mp nc nf nr nu nz pf pg pn pw sb to vu wf ws".split(" "),
};

export const areaCodes = (area: string): string[] => (area === "world" ? Object.keys(COUNTRIES).filter((c) => c !== "aq") : (AREAS[area] ?? []).filter((c) => COUNTRIES[c]));
