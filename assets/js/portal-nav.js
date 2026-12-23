// ============================================================================
// Kalasin Communicable Disease & Immunization Portal Navigation & Chrome (v2.15.46)
// - Unified Crisp White 2-Row Top Chrome on ALL 13 Dashboards (9 Surveillance + 4 Vaccine)
// - Auto-Collapsing Group Picker + Large Centered "Back to Groups" Card
// - Option A Centered Scope Bar, Bold KPI Cards, No-Scroll Tables & Universal Modal Copy-as-Image
// - PC & Mobile Performance Optimization: Cached Table Pass, Touch/Hover Media Guards, Sticky Headers
// ============================================================================
(function(){
  if (window.__kalasinPortalNavLoaded) return;
  window.__kalasinPortalNavLoaded = true;

  const SVG_ICONS = {
    calendar: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="3"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    check: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    lock: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
    clock: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>',
    bell: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
    gear: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    home: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h4.5v-6h3v6H18a1 1 0 0 0 1-1V9.5"/></svg>',
    virus: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="5.5" fill="#22c55e" stroke="#15803d" stroke-width="1.3"/><circle cx="10.2" cy="10.6" r="1.1" fill="#bbf7d0"/><circle cx="14" cy="13.2" r="0.9" fill="#bbf7d0"/><path d="M12 2.5v3.5M12 18v3.5M2.5 12H6M18 12h3.5M5.3 5.3l2.5 2.5M16.2 16.2l2.5 2.5M18.7 5.3l-2.5 2.5M7.8 16.2l-2.5 2.5" stroke="#16a34a" stroke-width="1.9" stroke-linecap="round"/><circle cx="12" cy="2.5" r="1.2" fill="#22c55e"/><circle cx="12" cy="21.5" r="1.2" fill="#22c55e"/><circle cx="2.5" cy="12" r="1.2" fill="#22c55e"/><circle cx="21.5" cy="12" r="1.2" fill="#22c55e"/></svg>',
    syringe: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"><path d="M18 2l4 4"/><path d="M17 7l3-3"/><path d="M19 9L8.7 19.3c-1 1-2.5 1-3.4 0l-.6-.6c-1-1-1-2.5 0-3.4L15 5"/><path d="M9 11l4 4"/><path d="M5 19l-3 3"/><path d="M14 4l6 6"/></svg>',
    clipboard: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1"/><line x1="9" y1="12" x2="15" y2="12"/><line x1="9" y1="16" x2="13" y2="16"/></svg>',
    sortArrows: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4v16"/><path d="M3 16l4 4 4-4"/><path d="M17 20V4"/><path d="M13 8l4-4 4 4"/></svg>',
    search: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    compact: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/></svg>',
    expand: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>'
  };

  const GROUP_EMOJIS = {
    home: "🏠", mmr2: "🛡️", pcv: "👶", epi: "📋", flu: "💉",
    vpd: "🩺", vector: "🦟", zoonosis: "🐾", food: "💧", resp: "😷",
    contact: "🖐️", sti: "🎗️", cns: "🧠", syndromic: "🌡️"
  };

  window.KALASIN_DISEASE_EMOJI_MAP = {
    "all_vpd": "📊",
    "Influenza, (Flu)": "🤧", "ไข้หวัดใหญ่": "🤧",
    "Pneumonia": "🫁", "ปอดอักเสบ": "🫁", "ปอดบวม": "🫁",
    "Coronavirus disease 2019 (COVID-19),MISC from COVID-19": "🦠", "โควิด-19": "🦠", "COVID-19": "🦠",
    "Respiratory Syncytial Virus (RSV)": "🍼", "ไวรัส RSV": "🍼", "RSV": "🍼",
    "Scarlet fever": "🤒", "ไข้ดำแดง": "🤒",
    "Legionnaires": "🚿", "โรคลีเจียนแนร์": "🚿",
    "Dengue fever": "🦟", "ไข้เด็งกี": "🦟",
    "Dengue haemorrhagic fever (DHF)": "🩸", "Dengue hemorrhagic fever": "🩸", "ไข้เลือดออก (DHF)": "🩸", "ไข้เลือดออก": "🩸",
    "Dengue shock syndrome (DSS)": "🚨", "ไข้เลือดออกช็อก": "🚨",
    "Chikungunya fever": "🦴", "ชิคุนกุนยา": "🦴",
    "Zika virus disease": "🤰", "ไวรัสซิกา": "🤰",
    "Malaria": "🌿", "มาลาเรีย": "🌿",
    "Scrub Typhus": "🕷️", "สครับไทฟัส": "🕷️",
    "Lymphatic Filariais": "🦵", "โรคเท้าช้าง": "🦵",
    "Leishmaniasis": "🪰", "โรคลิชมาเนีย": "🪰",
    "Leptospirosis, Wei's disease": "🐀", "Leptospirosis": "🐀", "ฉี่หนู": "🐀",
    "Streptococcus suis infection": "🐷", "ไข้หูดับ": "🐷",
    "Rabies, Hydrophobia": "🐕", "พิษสุนัขบ้า": "🐕",
    "Anthrax": "🐄", "แอนแทรกซ์": "🐄",
    "Brucellosis": "🐐", "บรูเซลโลสิส": "🐐",
    "Trichinosis, Trichinellosis, Trichiniasis": "🥩", "ทริคิโนสิส": "🥩",
    "Food poisoning": "🍱", "อาหารเป็นพิษ": "🍱",
    "Cholera": "🚰", "อหิวาตกโรค": "🚰",
    "Shigellosis dysentery, Bacillary dysentery": "🧻", "บิดชิเกลลา": "🧻",
    "Amoebic Dysentery, Amoebiasis": "🔬", "บิดอะมีบา": "🔬",
    "Typhoid fever": "🍲", "ไข้ไทฟอยด์": "🍲",
    "Paratyphoid fever": "🥣", "ไข้พาราไทฟอยด์": "🥣",
    "Liver fluke": "🐟", "พยาธิใบไม้ตับ": "🐟",
    "Mushroom poisoning": "🍄", "พิษจากเห็ด": "🍄",
    "Acute hepatitis A Virus": "🅰️", "ตับอักเสบเอ": "🅰️",
    "Acute hepatitis E virus": "🧫", "ตับอักเสบอี": "🧫",
    "Hand foot and mouth disease": "🖐️", "มือ เท้า ปาก": "🖐️",
    "Melioidosis": "🌱", "เมลิออยโดสิส": "🌱", "ไข้ดิน": "🌱",
    "Enterovirus Fever": "🥵", "ไข้เอนเทอโรไวรัส": "🥵",
    "Leprosy": "🩹", "โรคเรื้อน": "🩹",
    "Hookworm": "🪱", "พยาธิปากขอ": "🪱",
    "Viral conjunctivitis": "👁️", "ตาแดง": "👁️",
    "Syphilis, Congenital syphilis": "🎗️", "ซิฟิลิส": "🎗️",
    "Gonorrhea": "🔬", "หนองใน": "🔬",
    "Non-Gonococcal urethritis (NGU)": "🧫", "หนองในเทียม": "🧫",
    "Condyloma Acuminata /Venereal Warts": "🌸", "หูดหงอนไก่": "🌸",
    "Anogenital Herpes": "🔥", "เริม": "🔥",
    "Chancroid": "🩹", "แผลริมอ่อน": "🩹",
    "Lymphogranuloma Venereum/Granuloma Inguinale": "🧬", "ฝีมะม่วง": "🧬",
    "Acute hepatitis B Virus": "🅱️", "ตับอักเสบบี": "🅱️",
    "Acute hepatitis C Virus": "🧪", "ตับอักเสบซี": "🧪",
    "Acute hepatitis D virus": "💉", "ตับอักเสบดี": "💉",
    "Meningococcal meningitis": "⚡", "ไข้กาฬหลังแอ่น": "⚡",
    "Encephalitis": "🧠", "ไข้สมองอักเสบ": "🧠",
    "Unspecified meningitis": "🤕", "เยื่อหุ้มสมองอักเสบ": "🤕",
    "Varicella, Chickenpox": "🫧", "สุกใส": "🫧", "อีสุกอีใส": "🫧",
    "Mumps": "🥴", "คางทูม": "🥴",
    "Measles": "🔴", "หัด (Measles)": "🔴", "โรคหัด": "🔴",
    "Measles with complication": "🚨", "หัดแทรกซ้อน": "🚨",
    "Rubella,  Rubella without complication": "🌺", "หัดเยอรมัน": "🌺",
    "Congenital rubella syndrome": "👶", "CRS": "👶",
    "Pertussis": "😮‍💨", "ไอกรน": "😮‍💨",
    "Diphtheria": "🧣", "คอตีบ": "🧣",
    "Tetanus": "🛡️", "บาดทะยัก": "🛡️",
    "Neonatal Tetanus": "👶", "บาดทะยักทารกแรกเกิด": "👶",
    "Poliomyelitis": "🚶", "โปลิโอ": "🚶",
    "Japanese B encephalitis, J.E.": "🦟", "ไข้สมองอักเสบ JE": "🦟",
    "Acute diarrhea": "🚽", "อุจจาระร่วงเฉียบพลัน": "🚽", "อุจจาระร่วง": "🚽",
    "Fever of unknown origin (FUO)": "🌡️", "ไข้ไม่ทราบสาเหตุ": "🌡️", "FUO": "🌡️"
  };

  window.getDiseaseEmoji = function(nameOrKey, fallbackEmoji){
    const s = String(nameOrKey || "").trim();
    if (!s) return fallbackEmoji || "🦠";
    const map = window.KALASIN_DISEASE_EMOJI_MAP || {};
    if (map[s]) return map[s];
    for (const k of Object.keys(map)) {
      if (k !== "all_vpd" && s.includes(k)) return map[k];
    }
    return fallbackEmoji || "🦠";
  };

  window.KALASIN_PORTAL_REGISTRY = {
    version: "2.15.47",
    home: { id: "home", label: "หน้าหลัก", short: "หน้าหลัก", href: "index.html" },
    groups: [
      {
        id: "vaccine",
        title: "ความครอบคลุมวัคซีน (4 ระบบ)",
        items: [
          { id: "mmr2", vacKey: "mmr2", emoji: "🛡️", label: "วัคซีน MMR2", short: "วัคซีน MMR2", tag: "เข็ม 2 · 1 ปี 6 ด.", sub: "หัด-คางทูม-หัดเยอรมัน", color: "#2563eb", grad: "#60a5fa", soft: "#dbeafe", href: "dashboard.html" },
          { id: "pcv",  vacKey: "pcv",  emoji: "👶", label: "วัคซีน PCV", short: "วัคซีน PCV", tag: "2 & 4 เดือน", sub: "ปอดอักเสบเด็กเล็ก", color: "#059669", grad: "#34d399", soft: "#dcfce7", href: "PCVdashboard.html" },
          { id: "epi",  vacKey: "dtp4", emoji: "📋", label: "EPI 22 เข็ม", short: "EPI 22 เข็ม", tag: "R-Score จังหวัด", sub: "วัคซีนพื้นฐาน 22 เข็ม", color: "#d95d1e", grad: "#f97316", soft: "#ffedd5", href: "EPIdashboard.html" },
          { id: "flu",  vacKey: "flu",  emoji: "💉", label: "วัคซีนไข้หวัดใหญ่", short: "ไข้หวัดใหญ่", tag: "7 กลุ่มเสี่ยง", sub: "ตามฤดูกาล (สปสช.)", color: "#ca8a04", grad: "#facc15", soft: "#fef3c7", href: "Fludashboard.html" }
        ]
      },
      {
        id: "surveillance",
        title: "เฝ้าระวังโรคติดต่อ (9 กลุ่มโรค)",
        items: [
          { id: "vpd",       order: 1, emoji: "🩺", label: "ป้องกันด้วยวัคซีน (VPD)", color: "#4f46e5", grad: "#818cf8", soft: "#e0e7ff", href: "VPDdashboard.html" },
          { id: "vector",    order: 2, emoji: "🦟", label: "โรคติดเชื้อนำโดยแมลง",    color: "#d95d1e", grad: "#f97316", soft: "#ffedd5", href: "Vectordashboard.html" },
          { id: "zoonosis",  order: 3, emoji: "🐾", label: "โรคติดต่อสัตว์สู่คน",     color: "#059669", grad: "#34d399", soft: "#dcfce7", href: "Zoonosisdashboard.html" },
          { id: "food",      order: 4, emoji: "💧", label: "โรคทางเดินอาหารและน้ำ",   color: "#0891b2", grad: "#22d3ee", soft: "#cffafe", href: "FoodWaterdashboard.html" },
          { id: "resp",      order: 5, emoji: "😷", label: "โรคระบบทางเดินหายใจ",     color: "#2563eb", grad: "#60a5fa", soft: "#dbeafe", href: "Respdashboard.html" },
          { id: "contact",   order: 6, emoji: "🖐️", label: "โรคติดเชื้อจากการสัมผัส", color: "#b45309", grad: "#eab308", soft: "#fef3c7", href: "Contactdashboard.html" },
          { id: "sti",       order: 7, emoji: "🎗️", label: "โรคติดต่อทางเพศสัมพันธ์", color: "#7c3aed", grad: "#a855f7", soft: "#f3e8ff", href: "STIdashboard.html" },
          { id: "cns",       order: 8, emoji: "🧠", label: "โรคระบบประสาทส่วนกลาง",   color: "#db2777", grad: "#f472b6", soft: "#fce7f3", href: "CNSdashboard.html" },
          { id: "syndromic", order: 9, emoji: "🌡️", label: "กลุ่มอาการและโรคอื่นๆ",   color: "#ca8a04", grad: "#facc15", soft: "#fef3c7", href: "Syndromicdashboard.html" }
        ]
      }
    ]
  };

  function injectUnifiedChromeStyles(){
    if (document.getElementById("kalasinPortalNavStyle")) return;
    const st = document.createElement("style");
    st.id = "kalasinPortalNavStyle";
    st.textContent =
      /* ===== Unified Clean Canvas & Legacy Banner Removal (ALL 13 Dashboards) ===== */
      "body{background:#f7f9fc !important;padding:0 0 36px !important;margin:0 !important}" +
      "body::before{display:none !important}" +
      ".dashboard-container{max-width:1380px !important;width:100% !important;margin:0 auto !important;padding:0 24px !important;box-sizing:border-box !important}" +
      ".dashboard-container > .header{display:none !important}" +
      ".scope-group.nav-group.kls-nav-moved,.scope-group.kls-year-hidden{display:none !important}" +

      /* ===== Global Crisp White 2-Row Top Chrome (Image 1 Exact Match) ===== */
      ".kls-ghead{position:sticky;top:0;z-index:850;width:100%;background:#ffffff;box-shadow:0 1px 0 #e2e8f0,0 6px 24px -14px rgba(15,23,42,.16);font-family:'Prompt',system-ui,-apple-system,sans-serif}" +
      ".kls-ghead-row1{border-bottom:1px solid #eef2f7;background:#ffffff}" +
      ".kls-ghead-inner{max-width:1380px;width:100%;margin:0 auto;padding:11px 24px;display:flex;align-items:center;justify-content:space-between;gap:14px;box-sizing:border-box}" +
      ".kls-gbrand{display:flex;align-items:center;gap:11px;text-decoration:none;color:#0f172a;min-width:0;flex-shrink:0}" +
      ".kls-glogo{width:44px;height:44px;border-radius:50%;object-fit:contain;flex-shrink:0;background:#ffffff}" +
      ".kls-gbrand-txt{display:flex;flex-direction:column;min-width:0}" +
      ".kls-gbrand-title{font-size:18.5px;font-weight:800;color:#0f172a;line-height:1.18;letter-spacing:-0.015em;white-space:nowrap}" +
      ".kls-gbrand-sub{font-size:12px;font-weight:500;color:#64748b;line-height:1.25;margin-top:1px;white-space:nowrap}" +

      /* Center Elevated Year Selector */
      ".kls-gyear-wrap{display:inline-flex;align-items:center;gap:7px;padding:5px 9px 5px 14px;background:#ffffff;border:1px solid #e2e8f0;border-radius:15px;box-shadow:0 3px 12px rgba(15,23,42,.06);flex-wrap:wrap}" +
      ".kls-gyear-lbl{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;color:#334155;white-space:nowrap;padding-right:2px}" +
      ".kls-gyear-lbl svg{color:#64748b;flex-shrink:0}" +
      ".kls-gyear-btn{display:inline-flex;align-items:center;gap:5px;padding:6.5px 15px;border-radius:999px;border:1px solid #e2e8f0;background:#f8fafc;color:#1e293b;font-family:inherit;font-size:13px;font-weight:600;cursor:pointer;transition:all .16s ease;white-space:nowrap;line-height:1.2}" +
      ".kls-gyear-btn:hover{background:#f1f5f9;border-color:#cbd5e1}" +
      ".kls-gyear-btn.active{background:linear-gradient(135deg,#f05a28 0%,#dc4314 100%);color:#ffffff;border-color:transparent;font-weight:700;padding:6.5px 17px;box-shadow:0 4px 12px rgba(234,88,12,.34)}" +
      ".kls-gyear-btn.active:hover{filter:brightness(1.04)}" +
      ".kls-gyear-btn.locked{background:#f8fafc;border-color:#e2e8f0;color:#64748b;padding:4.5px 6px 4.5px 12px}" +
      ".kls-gyear-btn.locked.active{background:linear-gradient(135deg,#64748b,#475569);color:#ffffff;box-shadow:0 4px 10px rgba(71,85,105,.25)}" +
      ".kls-gyear-tag{font-size:11px;font-weight:600;padding:2.5px 9px;border-radius:999px;background:#e9eef5;color:#64748b;margin-left:2px}" +
      ".kls-gyear-btn.locked.active .kls-gyear-tag{background:rgba(255,255,255,.22);color:#ffffff}" +

      /* Right Status Pill & Utility Icons */
      ".kls-gutil{display:inline-flex;align-items:center;gap:6px;flex-shrink:0;position:relative}" +
      ".kls-gupd-pill{display:inline-flex;align-items:center;gap:6px;padding:6.5px 13px;border-radius:999px;background:#f8fafc;border:1px solid #e2e8f0;font-size:12.2px;font-weight:500;color:#475569;white-space:nowrap}" +
      ".kls-gupd-pill svg{color:#64748b;flex-shrink:0}" +
      ".kls-gicon-btn{width:35px;height:35px;border-radius:10px;border:1px solid transparent;background:transparent;color:#334155;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;transition:all .15s ease;position:relative;padding:0}" +
      ".kls-gicon-btn:hover{background:#f1f5f9;color:#0f172a;border-color:#e2e8f0}" +

      /* Popovers */
      ".kls-gpop{position:absolute;top:calc(100% + 10px);right:0;width:305px;background:#ffffff;border:1px solid #e2e8f0;border-radius:16px;box-shadow:0 18px 42px -12px rgba(15,23,42,.22);padding:12px;z-index:960;display:none;flex-direction:column;gap:5px}" +
      ".kls-gpop.open{display:flex}" +
      ".kls-gpop-title{font-size:13px;font-weight:800;color:#0f172a;padding:2px 6px 6px;border-bottom:1px solid #f1f5f9;display:flex;align-items:center;justify-content:space-between}" +
      ".kls-gpop-item{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;border-radius:10px;border:none;background:transparent;color:#1e293b;font-family:inherit;font-size:12.5px;font-weight:600;cursor:pointer;text-decoration:none;text-align:left;transition:background .12s}" +
      ".kls-gpop-item:hover{background:#f8fafc}" +
      ".kls-gpop-meta{font-size:11px;color:#64748b;padding:4px 6px;line-height:1.45}" +

      /* ===== Prominent Elevated Row 2 Toolbar (Colorful Segmented Pill Rail) ===== */
      ".kls-ghead-row2{background:linear-gradient(180deg,#ffffff 0%,#f8fafc 100%);border-bottom:1px solid #e2e8f0}" +
      ".kls-ghead-row2 .kls-ghead-inner{padding:9px 24px;gap:12px;flex-wrap:wrap}" +
      ".kls-pnav-tabs{display:inline-flex;align-items:center;gap:6px;padding:5px;border-radius:15px;background:linear-gradient(180deg,#f8fafc 0%,#eef2f7 100%);border:1px solid #e2e8f0;box-shadow:inset 0 1px 2px rgba(15,23,42,.04);flex-wrap:wrap}" +
      ".kls-pnav-home,.kls-pnav-tab{display:inline-flex;align-items:center;gap:7px;padding:7px 14px;border-radius:11px;border:1px solid transparent;background:transparent;color:#475569;font-family:inherit;font-size:13.4px;font-weight:700;text-decoration:none;cursor:pointer;transition:all .18s cubic-bezier(.22,1,.36,1);white-space:nowrap;line-height:1.2}" +
      ".kls-pnav-home{color:#3730a3;background:rgba(238,242,255,.78);border-color:rgba(199,210,254,.65)}" +
      ".kls-pnav-home:hover{background:#e0e7ff;border-color:#a5b4fc;color:#312e81;transform:translateY(-1px)}" +
      ".kls-pnav-home.active{background:linear-gradient(135deg,#4f46e5 0%,#6366f1 100%);color:#ffffff;border-color:transparent;box-shadow:0 5px 14px -3px rgba(79,70,229,.45)}" +
      ".kls-pnav-tab[data-kls-cat='surv']{color:#047857;background:rgba(236,253,245,.85);border-color:rgba(167,243,208,.75)}" +
      ".kls-pnav-tab[data-kls-cat='surv']:hover{background:#d1fae5;border-color:#6ee7b7;color:#065f46;transform:translateY(-1px)}" +
      ".kls-pnav-tab[data-kls-cat='surv'].active{background:linear-gradient(135deg,#059669 0%,#10b981 100%);color:#ffffff;border-color:transparent;box-shadow:0 5px 14px -3px rgba(5,150,105,.45)}" +
      ".kls-pnav-tab[data-kls-cat='surv'].active svg circle[fill='#22c55e']{fill:#ffffff;stroke:#dcfce7}" +
      ".kls-pnav-tab[data-kls-cat='surv'].active svg path{stroke:#dcfce7}" +
      ".kls-pnav-tab[data-kls-cat='surv'].active svg circle[fill='#bbf7d0']{fill:#6ee7b7}" +
      ".kls-pnav-tab[data-kls-cat='vac']{color:#1d4ed8;background:rgba(239,246,255,.85);border-color:rgba(191,219,254,.75)}" +
      ".kls-pnav-tab[data-kls-cat='vac']:hover{background:#dbeafe;border-color:#93c5fd;color:#1e40af;transform:translateY(-1px)}" +
      ".kls-pnav-tab[data-kls-cat='vac'].active{background:linear-gradient(135deg,#2563eb 0%,#0ea5e9 100%);color:#ffffff;border-color:transparent;box-shadow:0 5px 14px -3px rgba(37,99,235,.45)}" +
      ".kls-pnav-tab[data-kls-cat='all']{color:#6d28d9;background:rgba(245,243,255,.85);border-color:rgba(221,214,254,.8)}" +
      ".kls-pnav-tab[data-kls-cat='all']:hover{background:#ede9fe;border-color:#c4b5fd;color:#5b21b6;transform:translateY(-1px)}" +
      ".kls-pnav-tab[data-kls-cat='all'].active{background:linear-gradient(135deg,#7c3aed 0%,#a855f7 100%);color:#ffffff;border-color:transparent;box-shadow:0 5px 14px -3px rgba(124,58,237,.45)}" +
      ".kls-pnav-tab.active svg,.kls-pnav-home.active svg{color:#ffffff}" +
      ".kls-pnav-ctrls{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap;margin-left:auto}" +
      ".kls-pnav-hotbtn{border:1px solid #e2e8f0;background:#ffffff;color:#334155;border-radius:999px;padding:7.5px 16px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:all .16s ease;white-space:nowrap;box-shadow:0 1px 3px rgba(15,23,42,.06)}" +
      ".kls-pnav-hotbtn:hover{border-color:#cbd5e1;transform:translateY(-1px)}" +
      ".kls-pnav-hotbtn.hot{background:linear-gradient(90deg,#f59e0b 0%,#f97316 48%,#f43f5e 100%);color:#ffffff;border-color:transparent;box-shadow:0 5px 16px -2px rgba(249,115,22,.42)}" +
      ".kls-pnav-hotbtn.hot:hover{filter:brightness(1.05);transform:translateY(-1px)}" +
      ".kls-pnav-pillbtn{border:1px solid #cbd5e1;background:#ffffff;color:#1e293b;border-radius:10px;padding:7px 12px;font-family:inherit;font-size:12.8px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:all .15s ease;white-space:nowrap;box-shadow:0 1px 3px rgba(15,23,42,.05)}" +
      ".kls-pnav-pillbtn:hover{background:#f8fafc;border-color:#94a3b8;color:#0f172a}" +
      ".kls-pnav-pillbtn.active{background:#0f172a;color:#ffffff;border-color:#0f172a}" +
      ".kls-pnav-search{position:relative;display:inline-flex;align-items:center}" +
      ".kls-pnav-search input{width:195px;height:36px;padding:0 12px 0 34px;border-radius:10px;border:1px solid #cbd5e1;background:#ffffff;font-family:inherit;font-size:13px;color:#0f172a;outline:none;transition:all .15s ease;box-sizing:border-box;box-shadow:0 1px 3px rgba(15,23,42,.05)}" +
      ".kls-pnav-search input::placeholder{color:#94a3b8}" +
      ".kls-pnav-search input:focus{border-color:#f97316;box-shadow:0 0 0 3px rgba(249,115,22,.14);width:220px}" +
      ".kls-pnav-search-ico{position:absolute;left:11px;color:#64748b;display:inline-flex;align-items:center;pointer-events:none}" +

      /* ===== Integrated Active Context & Action Bar Inside Row 2 (Image 4 Integration!) ===== */
      ".kls-ghead-actbar{border-top:1px solid #e8edf4;background:rgba(241,245,249,.72)}" +
      ".kls-ghead-actbar .kls-ghead-inner{padding:7px 24px;gap:10px;flex-wrap:nowrap;min-height:46px}" +
      ".kls-act-context{display:inline-flex;align-items:center;gap:8px;min-width:0;flex:0 1 auto;max-width:46%}" +
      ".kls-act-badge{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:999px;background:var(--act-soft,#eff6ff);border:1px solid color-mix(in srgb,var(--act-col,#2563eb) 32%,#e2e8f0);color:var(--act-col,#2563eb);font-size:12.6px;font-weight:800;white-space:nowrap;flex-shrink:0}" +
      ".kls-act-badge-emo{font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif;font-size:14.5px;line-height:1}" +
      ".kls-act-sub{font-size:11.8px;font-weight:500;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}" +
      ".kls-act-ver{font-size:10.6px;font-weight:700;padding:2px 8px;border-radius:999px;background:#ffffff;border:1px solid #e2e8f0;color:#64748b;white-space:nowrap;flex-shrink:0}" +
      ".kls-act-btns{display:inline-flex;align-items:center;gap:5px;flex-wrap:nowrap;margin-left:auto;flex-shrink:0}" +
      ".kls-act-btn{border:none;border-radius:999px;padding:5.5px 11.5px;font-family:inherit;font-size:11.8px;font-weight:700;color:#ffffff;cursor:pointer;display:inline-flex;align-items:center;gap:4px;white-space:nowrap;transition:transform .15s ease,filter .15s ease,box-shadow .15s ease;box-shadow:0 3px 10px -2px rgba(15,23,42,.18);line-height:1.25}" +
      ".kls-act-btn:hover{transform:translateY(-1.5px);filter:brightness(1.06);box-shadow:0 6px 14px -3px rgba(15,23,42,.24)}" +
      ".kls-act-btn.t-exec{background:linear-gradient(135deg,#0284c7 0%,#0ea5e9 100%)}" +
      ".kls-act-btn.t-award{background:linear-gradient(135deg,#f59e0b 0%,#d97706 100%)}" +
      ".kls-act-btn.t-line{background:linear-gradient(135deg,#06c755 0%,#059669 100%)}" +
      ".kls-act-btn.t-print{background:linear-gradient(135deg,#475569 0%,#334155 100%)}" +
      ".kls-act-btn.t-csv{background:linear-gradient(135deg,#10b981 0%,#059669 100%)}" +
      ".kls-act-btn.t-default{background:linear-gradient(135deg,#334155 0%,#1e293b 100%)}" +

      /* ===== Cards Section Directly on Clean #f7f9fc Canvas ===== */
      ".kls-pnav-canvas{max-width:1380px;width:100%;margin:0 auto;padding:18px 24px 14px;box-sizing:border-box;font-family:'Prompt',system-ui,-apple-system,sans-serif}" +
      ".kls-pnav-canvas.collapsed{display:none !important}" +
      ".kls-pnav-body{display:flex;flex-direction:column;gap:20px;width:100%}" +
      ".kls-pnav-sec{display:flex;flex-direction:column;gap:13px}" +
      ".kls-pnav-sechead{display:flex;align-items:center;justify-content:flex-start;gap:10px;flex-wrap:wrap}" +
      ".kls-pnav-sectitle{font-size:17.5px;font-weight:800;color:#0f172a;display:inline-flex;align-items:center;gap:8px;letter-spacing:-0.01em}" +
      ".kls-pnav-secpill{display:inline-flex;align-items:center;gap:6px;padding:4px 13px;border-radius:999px;background:#eef2f7;border:1px solid #e2e8f0;font-size:12.2px;font-weight:500;color:#475569}" +
      ".kls-pnav-secpill b{color:#334155;font-weight:700}" +
      ".kls-pnav-grid-surv{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:13px}" +
      ".kls-pnav-grid-vac{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}" +

      /* ===== Soft Pastel Tint SVG-Ring Vaccine Cards (4 Columns, ~2.1:1 Ratio) ===== */
      ".kls-vac-card{position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between;padding:15px 16px 13px;border-radius:18px;background:linear-gradient(155deg,#ffffff 0%,color-mix(in srgb,var(--nc,#2563eb) 5.5%,#ffffff) 60%,color-mix(in srgb,var(--nc,#2563eb) 9%,#ffffff) 100%);border:1.5px solid color-mix(in srgb,var(--nc,#2563eb) 22%,#e2e8f0);text-decoration:none;color:#0f172a;box-shadow:0 6px 18px -10px color-mix(in srgb,var(--nc,#2563eb) 28%,transparent),0 1px 3px rgba(15,23,42,.04);transition:transform .18s cubic-bezier(.22,1,.36,1),box-shadow .18s ease,border-color .16s ease;min-height:142px;min-width:0;box-sizing:border-box}" +
      ".kls-vac-card:hover{transform:translateY(-3px);border-color:color-mix(in srgb,var(--nc,#2563eb) 46%,#e2e8f0);box-shadow:0 14px 26px -10px color-mix(in srgb,var(--nc,#2563eb) 36%,transparent)}" +
      ".kls-vac-card.is-active{border-color:var(--nc,#2563eb) !important;box-shadow:0 0 0 2.5px color-mix(in srgb,var(--nc,#2563eb) 20%,transparent),0 12px 24px -10px color-mix(in srgb,var(--nc,#2563eb) 38%,transparent) !important}" +
      ".kls-vac-top{display:flex;align-items:center;gap:12px;width:100%;min-width:0}" +
      ".kls-vac-ring{position:relative;width:56px;height:56px;flex-shrink:0;display:inline-flex;align-items:center;justify-content:center;background:#ffffff;border-radius:50%;box-shadow:0 3px 10px -4px color-mix(in srgb,var(--nc,#2563eb) 32%,transparent)}" +
      ".kls-vac-ring svg{width:56px;height:56px;transform:rotate(-90deg);display:block}" +
      ".kls-vac-ring-emo{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:20px;line-height:1;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}" +
      ".kls-vac-main{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:3px}" +
      ".kls-vac-titlerow{display:flex;align-items:center;justify-content:space-between;gap:6px;min-width:0}" +
      ".kls-vac-name{font-size:14.2px;font-weight:700;color:#0f172a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
      ".kls-vac-status{font-size:10px;font-weight:700;padding:2.5px 8px;border-radius:999px;white-space:nowrap;flex-shrink:0}" +
      ".kls-vac-status.ok{background:#10b981;color:#ffffff;box-shadow:0 2px 6px -1px rgba(16,185,129,.42)}" +
      ".kls-vac-status.warn{background:#f59e0b;color:#ffffff;box-shadow:0 2px 6px -1px rgba(245,158,11,.42)}" +
      ".kls-vac-status.viewing{background:var(--nc,#2563eb);color:#ffffff;box-shadow:0 2px 6px -1px color-mix(in srgb,var(--nc,#2563eb) 42%,transparent)}" +
      ".kls-vac-metrow{display:flex;align-items:baseline;gap:7px;flex-wrap:wrap}" +
      ".kls-vac-pct{font-size:22px;font-weight:800;color:var(--nc,#2563eb);line-height:1.1;letter-spacing:-0.02em;white-space:nowrap}" +
      ".kls-vac-pct small{font-size:13px;font-weight:700;margin-left:1px}" +
      ".kls-vac-tag{font-size:10.8px;font-weight:600;color:#334155;background:rgba(255,255,255,.85);border:1px solid color-mix(in srgb,var(--nc,#2563eb) 18%,#e2e8f0);padding:1.5px 7px;border-radius:999px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
      ".kls-vac-foot{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:9px;padding-top:8px;border-top:1px solid color-mix(in srgb,var(--nc,#2563eb) 15%,#f1f5f9);font-size:11.2px;color:#64748b;font-weight:500}" +
      ".kls-vac-go{color:var(--nc,#2563eb);font-weight:700;white-space:nowrap}" +

      /* ===== 5x2 Soft Pastel Tint Disease Cards (~1.85:1 – 2:1 Balanced Ratio) ===== */
      ".kls-pnav-card{position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between;padding:14px 14px 12px;border-radius:17px;background:linear-gradient(155deg,#ffffff 0%,color-mix(in srgb,var(--nc,#2563eb) 6%,#ffffff) 60%,color-mix(in srgb,var(--nc,#2563eb) 10%,#ffffff) 100%);border:1.5px solid color-mix(in srgb,var(--nc,#2563eb) 22%,#e2e8f0);text-decoration:none;color:#0f172a;box-shadow:0 6px 18px -10px color-mix(in srgb,var(--nc,#2563eb) 26%,transparent),0 1px 3px rgba(15,23,42,.04);transition:transform .18s cubic-bezier(.22,1,.36,1),box-shadow .18s ease,border-color .16s ease;min-height:142px;min-width:0;box-sizing:border-box}" +
      ".kls-pnav-card:hover{transform:translateY(-3px);border-color:color-mix(in srgb,var(--nc,#2563eb) 46%,#e2e8f0);box-shadow:0 14px 26px -10px color-mix(in srgb,var(--nc,#2563eb) 36%,transparent)}" +
      ".kls-pnav-card.is-active{border-color:var(--nc,#2563eb) !important;box-shadow:0 0 0 2.5px color-mix(in srgb,var(--nc,#2563eb) 20%,transparent),0 12px 24px -10px color-mix(in srgb,var(--nc,#2563eb) 38%,transparent) !important}" +
      ".kls-pnav-card.kls-summary-tile{--nc:#475569;background:linear-gradient(155deg,#f8fafc 0%,#eef2f7 100%);border:1.5px dashed #cbd5e1;cursor:default}" +
      ".kls-pnav-card.kls-summary-tile:hover{transform:none;box-shadow:0 6px 18px -10px rgba(15,23,42,.12);border-color:#94a3b8}" +
      ".kls-pnav-card-head{display:flex;align-items:center;justify-content:space-between;gap:7px;width:100%;min-width:0}" +
      ".kls-pnav-card-hl{display:flex;align-items:center;gap:9px;min-width:0;flex:1 1 auto}" +
      ".kls-pnav-cico{width:36px;height:36px;border-radius:11px;background:#ffffff;border:1px solid color-mix(in srgb,var(--nc,#2563eb) 20%,#e2e8f0);box-shadow:0 3px 8px -3px color-mix(in srgb,var(--nc,#2563eb) 26%,transparent);display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;font-size:19px;line-height:1;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}" +
      ".kls-pnav-cname{font-size:13.2px;font-weight:700;line-height:1.24;color:#0f172a;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}" +
      ".kls-pnav-acttag{font-size:9.8px;font-weight:800;padding:2px 7px;border-radius:999px;background:var(--nc,#2563eb);color:#ffffff;white-space:nowrap;flex-shrink:0}" +
      ".kls-pnav-rank{font-size:10px;font-weight:800;color:var(--nc,#2563eb);background:#ffffff;border:1px solid color-mix(in srgb,var(--nc,#2563eb) 24%,#e2e8f0);padding:1.5px 6.5px;border-radius:999px;flex-shrink:0}" +
      ".kls-pnav-metrics{display:flex;align-items:baseline;justify-content:space-between;gap:6px;width:100%;margin:11px 0 8px}" +
      ".kls-pnav-bigval{font-size:21.5px;font-weight:800;color:var(--nc,#2563eb);line-height:1.05;white-space:nowrap;letter-spacing:-0.02em}" +
      ".kls-pnav-bigval small{font-size:12px;font-weight:700;margin-left:2px;opacity:.85}" +
      ".kls-pnav-rate{font-size:10.6px;font-weight:700;color:#334155;background:rgba(255,255,255,.88);border:1px solid color-mix(in srgb,var(--nc,#2563eb) 20%,#e2e8f0);padding:2px 7px;border-radius:999px;white-space:nowrap}" +
      ".kls-pnav-bar{height:5.5px;width:100%;background:rgba(255,255,255,.88);border:1px solid color-mix(in srgb,var(--nc,#2563eb) 14%,#e2e8f0);border-radius:999px;overflow:hidden;margin-bottom:8px;display:flex}" +
      ".kls-pnav-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,var(--nc2,var(--nc,#2563eb)),var(--nc,#2563eb));transition:width .38s cubic-bezier(.22,1,.36,1)}" +
      ".kls-pnav-seg{height:100%}" +
      ".kls-pnav-sub{display:flex;align-items:center;gap:4px;font-size:11.2px;font-weight:500;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;width:100%;line-height:1.3}" +
      ".kls-pnav-sub-val{color:#1e293b;font-weight:600;overflow:hidden;text-overflow:ellipsis}" +
      ".kls-pnav-sub-emo{font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif;font-size:12.5px;line-height:1;flex-shrink:0}" +

      /* Responsive Breakpoints */
      "@media (max-width:1200px){" +
        ".kls-ghead-inner{padding:10px 16px;flex-wrap:wrap;gap:10px}" +
        ".kls-ghead-actbar .kls-ghead-inner{flex-wrap:wrap}" +
        ".kls-act-context{max-width:100%}" +
        ".kls-act-btns{flex-wrap:wrap;margin-left:0}" +
        ".kls-gyear-wrap{order:3;width:100%;justify-content:center}" +
        ".kls-pnav-grid-surv{grid-template-columns:repeat(3,minmax(0,1fr))}" +
        ".kls-pnav-grid-vac{grid-template-columns:repeat(2,minmax(0,1fr))}" +
        ".kls-pnav-card.kls-summary-tile{grid-column:1 / -1;min-height:auto}" +
        ".kls-act-sub{max-width:300px}" +
      "}" +
      "@media (max-width:768px){" +
        "html,body{overflow-x:hidden !important;max-width:100vw !important;-webkit-text-size-adjust:100% !important}" +
        ".dashboard-container{padding:0 12px !important}" +
        ".kls-ghead{position:relative}" +
        ".kls-ghead-inner,.kls-ghead-row2 .kls-ghead-inner,.kls-ghead-actbar .kls-ghead-inner{padding:9px 12px;gap:8px}" +
        ".kls-glogo{width:38px;height:38px}" +
        ".kls-gbrand-title{font-size:15px}" +
        ".kls-gbrand-sub{font-size:10.8px}" +
        ".kls-gupd-pill{display:inline-flex;font-size:10.8px;padding:4px 10px;width:100%;justify-content:center;white-space:normal;text-align:center;order:4}" +
        ".kls-gyear-wrap{padding:7px 9px;gap:5px;border-radius:13px;justify-content:center;flex-wrap:wrap}" +
        ".kls-gyear-lbl{font-size:12px;width:100%;justify-content:center}" +
        ".kls-gyear-btn{font-size:11.8px;padding:5.5px 10px}" +
        ".kls-gyear-btn.active{padding:5.5px 12px}" +
        ".kls-pnav-tabs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px;width:100%;padding:3px}" +
        ".kls-pnav-home,.kls-pnav-tab{padding:6.5px 3px;font-size:11px;justify-content:center;gap:3px}" +
        ".kls-pnav-ctrls{display:grid;grid-template-columns:1fr 1fr;gap:6px;width:100%;margin-left:0}" +
        ".kls-pnav-hotbtn,.kls-pnav-pillbtn{width:100%;justify-content:center;padding:6.5px 8px;font-size:11.2px}" +
        ".kls-pnav-search{grid-column:1 / 2;width:100%}" +
        ".kls-pnav-search input,.kls-pnav-search input:focus{width:100%}" +
        ".kls-pnav-ctrls [data-kls-nav-toggle]{grid-column:2 / 3}" +
        ".kls-act-context{width:100%}" +
        ".kls-act-sub{max-width:100%;white-space:normal;font-size:11.2px}" +
        ".kls-act-btns{width:100%;margin-left:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}" +
        ".kls-act-btn{width:100%;justify-content:center;padding:6.5px 8px;font-size:11.2px}" +
        ".kls-pnav-canvas{padding:14px 12px 10px}" +
        ".kls-pnav-sectitle{font-size:15.2px}" +
        ".kls-pnav-secpill{font-size:11px;padding:3.5px 10px}" +
        ".kls-pnav-grid-surv,.kls-pnav-grid-vac{grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:9px !important}" +
        ".kls-pnav-card.kls-summary-tile{grid-column:auto;min-height:128px}" +
        ".kls-pnav-card{padding:11px 11px 10px;border-radius:14px;min-height:128px}" +
        ".kls-pnav-card-hl{gap:7px}" +
        ".kls-pnav-cico{width:32px;height:32px;border-radius:9px;font-size:16px}" +
        ".kls-pnav-cname{font-size:12px}" +
        ".kls-pnav-rank{display:none}" +
        ".kls-pnav-metrics{flex-direction:column;gap:2px;margin:8px 0 6px}" +
        ".kls-pnav-bigval{font-size:17px}.kls-pnav-bigval small{font-size:11px}" +
        ".kls-pnav-rate,.kls-pnav-sub{font-size:10.2px}" +
        ".kls-vac-card{padding:11px 11px 9px;min-height:auto}" +
        ".kls-vac-top{gap:9px}" +
        ".kls-vac-ring,.kls-vac-ring svg{width:42px;height:42px}" +
        ".kls-vac-ring-emo{font-size:16px}" +
        ".kls-vac-name{font-size:12.5px}" +
        ".kls-vac-pct{font-size:18px}" +
        ".kls-vac-status,.kls-vac-tag{display:none}" +
        ".kls-vac-foot{font-size:10.2px;margin-top:7px;padding-top:6px}" +
        ".equity-stats-bar,#equityStatsBar,.pace-tracker-bar,#paceTrackerBar{display:grid !important;grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:6px !important;padding:8px 10px !important}" +
        ".proactive-hub,#proactiveHub .ph-grid{grid-template-columns:1fr !important;gap:10px !important}" +
        ".table-search-bar{flex-direction:column !important;align-items:stretch !important;gap:8px !important}" +
        ".table-search-bar button,.table-search-bar .btn{width:100% !important;justify-content:center !important}" +
      "}" +
      "@media (max-width:460px){.kls-pnav-grid-surv{grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:8px !important}.kls-pnav-grid-vac{grid-template-columns:1fr !important}.kls-vac-status,.kls-vac-tag{display:inline-flex}}" +
      "@media (max-width:340px){.kls-pnav-grid-surv{grid-template-columns:1fr !important}}" +
      "@media print{.kls-ghead,.kls-pnav-canvas{display:none !important}}";
    document.head.appendChild(st);
  }

  function currentFileName(){
    try { return (window.location.pathname || "").split("/").pop() || "index.html"; } catch(e) { return ""; }
  }

  function findExistingNavLinksContainer(){
    const explicit = document.getElementById("kalasinPortalNav");
    if (explicit) return explicit;
    const anchors = Array.from(document.querySelectorAll("a[href]"));
    const dashLink = anchors.find(a => {
      const h = (a.getAttribute("href") || "").split("?")[0];
      return h === "dashboard.html" || h === "PCVdashboard.html" || h === "EPIdashboard.html" || h === "VPDdashboard.html";
    });
    if (!dashLink || !dashLink.parentElement) return null;
    const n = dashLink.parentElement.querySelectorAll("a[href]").length;
    return (n >= 3 && n <= 24) ? dashLink.parentElement : null;
  }

  function findActiveRegistryItem(curFile){
    const reg = window.KALASIN_PORTAL_REGISTRY;
    const fLow = curFile.toLowerCase();
    for (const grp of reg.groups) {
      const found = grp.items.find(it => it.href.toLowerCase() === fLow);
      if (found) return Object.assign({}, found, { groupId: grp.id });
    }
    return null;
  }

  function ensureSummaryLoaded(cb){
    if (window.KALASIN_PORTAL_SUMMARY) { cb(); return; }
    if (document.getElementById("klsPortalSumLoader")) {
      document.getElementById("klsPortalSumLoader").addEventListener("load", cb, { once: true });
      return;
    }
    const s = document.createElement("script");
    s.id = "klsPortalSumLoader";
    s.src = "assets/js/portal-summary.js?v=2.15.15";
    s.async = true;
    s.onload = cb;
    s.onerror = cb;
    document.head.appendChild(s);
  }

  function getYearListAndStatus(){
    // 1. Live #yearPills (works on MMR2, PCV, EPI, and all 9 surveillance dashboards!)
    const ypBtns = Array.from(document.querySelectorAll("#yearPills .scope-btn"));
    if (ypBtns.length) {
      const yrs = [];
      const hasMap = {};
      let activeYr = "";
      ypBtns.forEach(b => {
        const m = (b.textContent || "").match(/25\d\d/);
        if (m) {
          const y = m[0];
          if (!yrs.includes(y)) yrs.push(y);
          hasMap[y] = !b.classList.contains("empty");
          if (b.classList.contains("active")) activeYr = y;
        }
      });
      if (yrs.length) {
        yrs.sort((a, b) => Number(a) - Number(b));
        return { years: yrs, hasMap, activeYr: activeYr || yrs[yrs.length - 1] };
      }
    }
    // 2. Fludashboard.html (uses #fluSeasonYear)
    const fluYrEl = document.getElementById("fluSeasonYear");
    if (fluYrEl) {
      const fy = (fluYrEl.textContent || "").trim().match(/25\d\d/);
      const y = fy ? fy[0] : "2569";
      const nextY = String(Number(y) + 1);
      return { years: [y, nextY], hasMap: { [y]: true, [nextY]: false }, activeYr: y };
    }
    // 3. Fallback to summary
    const S = window.KALASIN_PORTAL_SUMMARY;
    const yrs = (S && Array.isArray(S.years) && S.years.length) ? S.years : ["2568", "2569", "2570"];
    const hasMap = {};
    yrs.forEach(y => {
      hasMap[y] = S && S.surveillance ? Object.values(S.surveillance).some(g => g.byYear && g.byYear[y]) : (y !== "2570");
    });
    return { years: yrs, hasMap, activeYr: selectedYearState || S?.latestYear || "2569" };
  }

  function getSurvInfo(itemId, yearStr){
    const sum = window.KALASIN_PORTAL_SUMMARY?.surveillance?.[itemId];
    if (sum) {
      if (yearStr && sum.byYear && sum.byYear[yearStr]) return Object.assign({}, sum, sum.byYear[yearStr], { year: yearStr });
      if (yearStr && sum.byYear && !sum.byYear[yearStr]) return Object.assign({}, sum, { cases: 0, deaths: 0, rate: 0, activeCount: 0, topDisease: "-", year: yearStr, noData: true });
      if (typeof sum.cases === "number") return sum;
    }
    if (window.SURV_GROUP_CONFIG?.id === itemId && typeof VPD_DATA !== "undefined" && VPD_DATA.years) {
      const yrs = Object.keys(VPD_DATA.years).sort((a, b) => Number(a) - Number(b));
      const pick = (yearStr && VPD_DATA.years[yearStr]) ? yearStr : yrs[yrs.length - 1];
      const d = VPD_DATA.years?.[pick]?.diseases?.all_vpd || {};
      return { cases: Number(d.cases || 0), rate: Number(d.rate || 0), topDisease: "-", diseaseCount: (window.SURV_GROUP_CONFIG.mainDiseases || []).length, year: pick };
    }
    return null;
  }

  function getVacInfo(vacKey, yearStr){
    const v = window.KALASIN_PORTAL_SUMMARY?.vaccine?.[vacKey];
    if (v) {
      if (yearStr && v.byYear && v.byYear[yearStr]) return v.byYear[yearStr];
      if (typeof v.provPct === "number") return v;
    }
    if (typeof VPD_VAC_REF !== "undefined" && VPD_VAC_REF?.[vacKey]) {
      return { provPct: Number(VPD_VAC_REF[vacKey].provPct || 0), qLabel: VPD_VAC_REF[vacKey].qLabel || "", fiscalYear: VPD_VAC_REF[vacKey].fiscalYear || "" };
    }
    return null;
  }

  function actionBtnThemeClass(txt){
    const t = String(txt || "");
    if (t.includes("ผู้บริหาร")) return "t-exec";
    if (t.includes("ปลอดโรค") || t.includes("การ์ด")) return "t-award";
    if (t.includes("LINE")) return "t-line";
    if (t.includes("พิมพ์") || t.includes("PDF")) return "t-print";
    if (t.includes("CSV") || t.includes("Excel") || t.includes("ดาวน์โหลด") || t.includes("ส่งออก")) return "t-csv";
    return "t-default";
  }

  function buildVacRingSvg(pct, color){
    const r = 23, circ = 2 * Math.PI * r;
    const clamped = pct !== null ? Math.max(0, Math.min(100, pct)) : 0;
    const dash = (clamped / 100) * circ;
    return `<svg viewBox="0 0 56 56" aria-hidden="true">` +
      `<circle cx="28" cy="28" r="${r}" fill="none" stroke="#e8edf4" stroke-width="4.8"/>` +
      (pct !== null ? `<circle cx="28" cy="28" r="${r}" fill="none" stroke="${color}" stroke-width="4.8" stroke-linecap="round" stroke-dasharray="${dash.toFixed(1)} ${circ.toFixed(1)}"/>` : "") +
    `</svg>`;
  }

  let sortMode = sessionStorage.getItem("kls_nav_sort") || "desc";
  let isCollapsed = sessionStorage.getItem("kls_nav_collapsed") === "1";
  let activeCatTab = sessionStorage.getItem("kls_nav_cat") || "";
  let searchQuery = "";
  let selectedYearState = "";
  let openPopover = "";

  function buildCardsHtml(curFile, activeYr){
    const reg = window.KALASIN_PORTAL_REGISTRY;
    const vacGrp = reg.groups[0], survGrp = reg.groups[1];
    const activeSurv = survGrp.items.find(it => it.href.toLowerCase() === curFile.toLowerCase());
    const activeVac = vacGrp.items.find(it => it.href.toLowerCase() === curFile.toLowerCase());
    if (!activeCatTab) activeCatTab = activeVac ? "vac" : "surv";

    let survItems = survGrp.items.map(it => {
      const info = getSurvInfo(it.id, activeYr);
      return Object.assign({}, it, {
        cases: info ? Number(info.cases || 0) : null,
        rate: info ? Number(info.rate || 0) : 0,
        year: (info && info.year) || activeYr || "2569",
        noData: !!(info && info.noData),
        topDisease: info && info.topDisease && info.topDisease !== "-" ? info.topDisease : (info && info.noData ? "ยังไม่มีรายงานข้อมูล" : (info ? `${info.diseaseCount || ""} โรคในกลุ่ม` : `หมวดที่ ${it.order}`))
      });
    });

    const totalAllGroupsCases = survItems.reduce((s, x) => s + Number(x.cases || 0), 0);
    const rated = survItems.filter(x => x.cases !== null && !x.noData);
    const avgGroupRate = rated.length ? (rated.reduce((s, x) => s + Number(x.rate || 0), 0) / rated.length) : 0;
    const refYear = activeYr || (survItems.find(x => x.year)?.year) || "2569";

    const q = searchQuery.trim().toLowerCase();
    if (q) survItems = survItems.filter(it => (it.label + " " + it.topDisease).toLowerCase().includes(q));

    const maxCases = Math.max(1, ...survItems.map(x => Number(x.cases || 0)));
    if (sortMode === "desc" && survItems.some(x => x.cases !== null)) {
      survItems.sort((a, b) => (Number(b.cases ?? -1) - Number(a.cases ?? -1)) || (a.order - b.order));
    } else if (sortMode === "asc" && survItems.some(x => x.cases !== null)) {
      survItems.sort((a, b) => (Number(a.cases ?? 999999) - Number(b.cases ?? 999999)) || (a.order - b.order));
    } else {
      survItems.sort((a, b) => a.order - b.order);
    }

    const renderVacSec = () => {
      let vacItems = vacGrp.items.slice();
      if (q) vacItems = vacItems.filter(it => (it.label + " " + it.short + " " + it.sub + " " + it.tag).toLowerCase().includes(q));
      let s = `<div class="kls-pnav-sec"><div class="kls-pnav-sechead"><span class="kls-pnav-sectitle">${SVG_ICONS.syringe}<span>${vacGrp.title}</span></span><span class="kls-pnav-secpill">เป้าหมายมาตรฐานความครอบคลุม <b>≥ 95%</b> • ข้อมูล HDC &amp; สปสช.</span></div><div class="kls-pnav-grid-vac">`;
      vacItems.forEach(it => {
        const isAct = it.href.toLowerCase() === curFile.toLowerCase();
        const vInfo = getVacInfo(it.vacKey, activeYr);
        const pct = vInfo && typeof vInfo.provPct === "number" && vInfo.provPct > 0 ? vInfo.provPct : null;
        const fyTxt = vInfo && vInfo.fiscalYear ? `ปีงบฯ ${vInfo.fiscalYear}` : "";
        const footTxt = vInfo && vInfo.qLabel ? `${fyTxt ? fyTxt + " · " : ""}${vInfo.qLabel}` : it.sub;
        const statusCls = isAct ? "viewing" : (pct !== null && pct >= 95 ? "ok" : "warn");
        const statusLbl = isAct ? "กำลังดู" : (pct !== null && pct >= 95 ? "✓ ผ่าน 95%" : "เป้า 95%");
        s += `<a class="kls-vac-card${isAct ? " is-active" : ""}" href="${it.href}" style="--nc:${it.color};--ns:${it.soft}">` +
          `<div class="kls-vac-top">` +
            `<div class="kls-vac-ring">${buildVacRingSvg(pct, it.color)}<span class="kls-vac-ring-emo">${it.emoji || "💉"}</span></div>` +
            `<div class="kls-vac-main">` +
              `<div class="kls-vac-titlerow"><span class="kls-vac-name">${it.short}</span><span class="kls-vac-status ${statusCls}">${statusLbl}</span></div>` +
              `<div class="kls-vac-metrow"><span class="kls-vac-pct">${pct !== null ? pct.toFixed(1) + '<small>%</small>' : 'เปิดดู'}</span><span class="kls-vac-tag">${it.tag}</span></div>` +
            `</div>` +
          `</div>` +
          `<div class="kls-vac-foot"><span>${footTxt}</span><span class="kls-vac-go">ดูข้อมูล →</span></div>` +
        `</a>`;
      });
      s += '</div></div>';
      return s;
    };

    const renderSurvSec = () => {
      let s = `<div class="kls-pnav-sec"><div class="kls-pnav-sechead"><span class="kls-pnav-sectitle">${SVG_ICONS.virus}<span>${survGrp.title}</span></span><span class="kls-pnav-secpill">รวม <b>${totalAllGroupsCases.toLocaleString()} ราย</b> • อัตราเฉลี่ย: <b>${avgGroupRate.toFixed(1)} /แสน</b> • ข้อมูลปี พ.ศ. ${refYear}</span></div><div class="kls-pnav-grid-surv">`;
      if (!survItems.length) {
        s += `<div style="grid-column:1/-1;background:#ffffff;border:1px dashed #cbd5e1;border-radius:16px;padding:24px;text-align:center;color:#64748b;font-size:13.5px">ไม่พบกลุ่มโรคที่ตรงกับคำค้นหา "<b>${searchQuery.replace(/</g,'&lt;')}</b>"</div>`;
      } else {
        survItems.forEach((it, idx) => {
          const isAct = it.href.toLowerCase() === curFile.toLowerCase();
          const valTxt = it.cases !== null ? `${it.cases.toLocaleString()}<small>ราย</small>` : `กลุ่ม ${it.order}`;
          const rateTxt = it.cases !== null ? `${it.rate.toFixed(1)} /แสน` : "";
          const barW = it.cases !== null && it.cases > 0 ? Math.max(4, Math.min(100, Math.round(Math.pow(it.cases / maxCases, 0.72) * 100))) : 0;
          const topDisEmo = window.getDiseaseEmoji(it.topDisease, it.emoji || GROUP_EMOJIS[it.id]);
          const fmtTop = String(it.topDisease || "").replace(/\((\d[\d,]*)\)$/, "($1)");
          const subHtml = it.noData
            ? `<span>สถานะ:</span> <span class="kls-pnav-sub-val">ยังไม่มีข้อมูลปี ${refYear}</span>`
            : (it.topDisease.includes("(")
              ? `<span class="kls-pnav-sub-emo">${topDisEmo}</span><span class="kls-pnav-sub-val">${fmtTop}</span>`
              : `<span class="kls-pnav-sub-emo">${it.emoji || "🦠"}</span><span class="kls-pnav-sub-val">${it.topDisease}</span>`);
          s += `<a class="kls-pnav-card${isAct ? " is-active" : ""}" href="${it.href}" style="--nc:${it.color};--nc2:${it.grad || it.color};--ns:${it.soft}">` +
            `<div class="kls-pnav-card-head">` +
              `<div class="kls-pnav-card-hl"><span class="kls-pnav-cico">${it.emoji || GROUP_EMOJIS[it.id] || "🦠"}</span><span class="kls-pnav-cname">${it.label}</span></div>` +
              `${isAct ? '<span class="kls-pnav-acttag">กำลังดู</span>' : `<span class="kls-pnav-rank">#${idx + 1}</span>`}` +
            `</div>` +
            `<div class="kls-pnav-metrics"><span class="kls-pnav-bigval">${valTxt}</span><span class="kls-pnav-rate">${rateTxt}</span></div>` +
            `<div class="kls-pnav-bar"><div class="kls-pnav-fill" style="width:${barW}%"></div></div>` +
            `<div class="kls-pnav-sub">${subHtml}</div>` +
          `</a>`;
        });
        if (!q && survItems.length === 9) {
          const topSegs = [...survItems].sort((a, b) => Number(b.cases || 0) - Number(a.cases || 0)).filter(x => Number(x.cases || 0) > 0);
          const segTotal = Math.max(1, totalAllGroupsCases);
          const stackHtml = topSegs.length
            ? topSegs.map(x => `<div class="kls-pnav-seg" style="width:${Math.max(2, Number(x.cases || 0) / segTotal * 100).toFixed(1)}%;background:${x.color}"></div>`).join("")
            : `<div class="kls-pnav-seg" style="width:100%;background:#cbd5e1"></div>`;
          s += `<div class="kls-pnav-card kls-summary-tile">` +
            `<div class="kls-pnav-card-head">` +
              `<div class="kls-pnav-card-hl"><span class="kls-pnav-cico">📊</span><span class="kls-pnav-cname">รวมทั้ง 9 กลุ่มโรค</span></div>` +
              `<span class="kls-pnav-rank">ปี ${refYear}</span>` +
            `</div>` +
            `<div class="kls-pnav-metrics"><span class="kls-pnav-bigval" style="color:#0f172a">${totalAllGroupsCases.toLocaleString()}<small>ราย</small></span><span class="kls-pnav-rate">เฉลี่ย ${avgGroupRate.toFixed(1)} /แสน</span></div>` +
            `<div class="kls-pnav-bar">${stackHtml}</div>` +
            `<div class="kls-pnav-sub"><span class="kls-pnav-sub-val">พบรายงาน ${topSegs.length}/9 กลุ่มโรค</span></div>` +
          `</div>`;
        }
      }
      s += '</div></div>';
      return s;
    };

    if (activeCatTab === "surv") return renderSurvSec();
    if (activeCatTab === "vac") return renderVacSec();
    // "all" -> Vaccines (4) FIRST, Surveillance (9) SECOND
    return renderVacSec() + renderSurvSec();
  }

  function buildToolbarInnerHtml(){
    const reg = window.KALASIN_PORTAL_REGISTRY;
    const sortDirLabel = sortMode === "desc" ? "เรียงผู้ป่วยมาก → น้อย" : (sortMode === "asc" ? "เรียงผู้ป่วยน้อย → มาก" : "เรียงตามหมวด 1 → 9");
    return (
      '<div class="kls-pnav-tabs">' +
        `<a class="kls-pnav-home" href="${reg.home.href}">${SVG_ICONS.home}<span>หน้าหลัก</span></a>` +
        `<button type="button" class="kls-pnav-tab${activeCatTab === "surv" ? " active" : ""}" data-kls-cat="surv">${SVG_ICONS.virus}<span>กลุ่มโรค (9)</span></button>` +
        `<button type="button" class="kls-pnav-tab${activeCatTab === "vac" ? " active" : ""}" data-kls-cat="vac">${SVG_ICONS.syringe}<span>วัคซีน (4)</span></button>` +
        `<button type="button" class="kls-pnav-tab${activeCatTab === "all" ? " active" : ""}" data-kls-cat="all">${SVG_ICONS.clipboard}<span>ทั้งหมด (13)</span></button>` +
      '</div>' +
      '<div class="kls-pnav-ctrls">' +
        `<button type="button" class="kls-pnav-hotbtn${sortMode !== "order" ? " hot" : ""}" data-kls-nav-hot="1"><span>🔥</span><span>เรียงตามยอดป่วยจริง</span></button>` +
        `<button type="button" class="kls-pnav-pillbtn" data-kls-nav-dir="1">${SVG_ICONS.sortArrows}<span>${sortDirLabel}</span></button>` +
        `<div class="kls-pnav-search"><span class="kls-pnav-search-ico">${SVG_ICONS.search}</span><input type="text" id="klsNavSearchInput" placeholder="ค้นหาโรค..." value="${searchQuery.replace(/"/g, '&quot;')}"></div>` +
        `<button type="button" class="kls-pnav-pillbtn${isCollapsed ? " active" : ""}" data-kls-nav-toggle="1">${isCollapsed ? SVG_ICONS.expand : SVG_ICONS.compact}<span>${isCollapsed ? "แสดงการ์ดเมนู" : "แสดงผลแบบย่อ"}</span></button>` +
      '</div>'
    );
  }

  function buildIntegratedActionBarHtml(curFile, activeYr){
    const actItem = findActiveRegistryItem(curFile);
    const col = actItem ? actItem.color : "#2563eb";
    const soft = actItem ? actItem.soft : "#eff6ff";
    const emo = actItem ? actItem.emoji : "📊";
    const title = actItem ? actItem.label : document.title.split("|")[0].trim();

    const subEl = document.getElementById("subtitle");
    let subTxt = subEl ? (subEl.textContent || "").trim() : "";
    if (!subTxt) {
      const fluEl = document.getElementById("flu-asof-head");
      if (fluEl) subTxt = `จังหวัดกาฬสินธุ์ · ปี พ.ศ. ${activeYr} · ${fluEl.textContent.trim()}`;
    }
    subTxt = subTxt.replace(/\s*\(ข้อมูล ณ วันที่[^)]*\)\s*/g, "").trim();

    const verStr = (typeof APP_VERSION !== "undefined" && APP_VERSION) ? APP_VERSION : (actItem && actItem.groupId === "surveillance" ? (window.KALASIN_PORTAL_SUMMARY?.surveillance?.[actItem.id]?.version || "") : "");

    const origBtns = Array.from(document.querySelectorAll(".dashboard-container > .header .header-actions button"));
    const btnsHtml = origBtns.map((ob, idx) => {
      const lbl = (ob.textContent || "").replace(/\s+/g, " ").trim();
      const cls = actionBtnThemeClass(lbl);
      return `<button type="button" class="kls-act-btn ${cls}" data-kls-proxy-idx="${idx}">${lbl}</button>`;
    }).join("");

    return `<div class="kls-ghead-actbar" style="--act-col:${col};--act-soft:${soft}"><div class="kls-ghead-inner">` +
      `<div class="kls-act-context">` +
        `<span class="kls-act-badge"><span class="kls-act-badge-emo">${emo}</span><span>${title}</span></span>` +
        (subTxt ? `<span class="kls-act-sub" title="${subTxt.replace(/"/g,'&quot;')}">${subTxt}</span>` : "") +
        (verStr ? `<span class="kls-act-ver">${verStr}</span>` : "") +
      `</div>` +
      (btnsHtml ? `<div class="kls-act-btns">${btnsHtml}</div>` : "") +
    `</div></div>`;
  }

  function renderUnifiedTopChrome(){
    const curFile = currentFileName();
    let ghead = document.getElementById("klsGlobalTopHeader");
    let canvas = document.getElementById("klsPortalCardsMount");
    if (!ghead) {
      ghead = document.createElement("div");
      ghead.id = "klsGlobalTopHeader";
      ghead.className = "kls-ghead";
      document.body.insertBefore(ghead, document.body.firstChild);
    }
    if (!canvas) {
      canvas = document.createElement("section");
      canvas.id = "klsPortalCardsMount";
      canvas.className = "kls-pnav-canvas";
      ghead.insertAdjacentElement("afterend", canvas);
    }

    const { years, hasMap, activeYr } = getYearListAndStatus();
    selectedYearState = activeYr;
    const latestYr = window.KALASIN_PORTAL_SUMMARY?.latestYear || "2569";
    const datecom = window.KALASIN_PORTAL_SUMMARY?.datecom || (typeof VPD_DATA !== "undefined" && VPD_DATA.datecom) || "";

    const yearBtnsHtml = years.map(y => {
      const has = !!hasMap[y];
      const isAct = String(y) === String(activeYr);
      if (!has) {
        return `<button type="button" class="kls-gyear-btn locked${isAct ? " active" : ""}" data-kls-yr="${y}">${SVG_ICONS.lock}<span>พ.ศ. ${y}</span><span class="kls-gyear-tag">ยังไม่มีข้อมูล</span></button>`;
      }
      return `<button type="button" class="kls-gyear-btn${isAct ? " active" : ""}" data-kls-yr="${y}">${isAct ? SVG_ICONS.check : ""}<span>พ.ศ. ${y}</span></button>`;
    }).join("");

    const topGroups = (window.KALASIN_PORTAL_REGISTRY.groups[1].items || [])
      .map(it => Object.assign({}, it, { info: getSurvInfo(it.id, activeYr) }))
      .filter(it => it.info && it.info.cases > 0)
      .sort((a, b) => (b.info.cases || 0) - (a.info.cases || 0))
      .slice(0, 3);

    const bellPopHtml =
      `<div class="kls-gpop${openPopover === "bell" ? " open" : ""}" id="klsBellPopover">` +
        `<div class="kls-gpop-title"><span>🔔 สรุปเฝ้าระวังสำคัญ (ปี ${activeYr})</span></div>` +
        (topGroups.length ? topGroups.map(g => `<a class="kls-gpop-item" href="${g.href}"><span>${g.emoji} ${g.label}</span><b style="color:${g.color}">${Number(g.info.cases).toLocaleString()} ราย</b></a>`).join("") : `<div class="kls-gpop-meta">ยังไม่มีข้อมูลรายงานผู้ป่วยในปี ${activeYr}</div>`) +
        (typeof window.openOutbreakWatchModal === "function" ? `<button type="button" class="kls-gpop-item" data-kls-pop-act="outbreak" style="background:#fff7ed;color:#c2410c"><span>🚨 เปิดหน้าต่างเตือนภัยเกินมัธยฐาน</span><span>→</span></button>` : "") +
        `<div class="kls-gpop-meta">อัปเดตล่าสุด: ${datecom || ("พ.ศ. " + latestYr)}</div>` +
      `</div>`;

    const origActionBtns = Array.from(document.querySelectorAll(".dashboard-container > .header .header-actions button"));
    const gearPopHtml =
      `<div class="kls-gpop${openPopover === "gear" ? " open" : ""}" id="klsGearPopover">` +
        `<div class="kls-gpop-title"><span>⚙️ เครื่องมือและส่งออกรายงาน</span></div>` +
        origActionBtns.map((ob, idx) => `<button type="button" class="kls-gpop-item" data-kls-proxy-idx="${idx}"><span>${(ob.textContent || "").replace(/\s+/g, " ").trim()}</span><span>→</span></button>`).join("") +
        (typeof window.openVpdQuickSearch === "function" ? `<button type="button" class="kls-gpop-item" data-kls-pop-act="qsearch"><span>🔎 ค้นหาด่วน (Ctrl+K)</span><span>→</span></button>` : "") +
      `</div>`;

    ghead.innerHTML =
      `<div class="kls-ghead-row1"><div class="kls-ghead-inner">` +
        `<a class="kls-gbrand" href="index.html" title="สำนักงานสาธารณสุขจังหวัดกาฬสินธุ์">` +
          `<img class="kls-glogo" src="assets/moph-logo.png" alt="ตรากระทรวงสาธารณสุข" onerror="this.style.display='none'">` +
          `<div class="kls-gbrand-txt"><span class="kls-gbrand-title">ระบบเฝ้าระวังโรคติดต่อ</span><span class="kls-gbrand-sub">Infectious of Disease Control</span></div>` +
        `</a>` +
        `<div class="kls-gyear-wrap" role="group" aria-label="เลือกปี พ.ศ.">` +
          `<span class="kls-gyear-lbl">${SVG_ICONS.calendar}<span>เลือกปี พ.ศ. :</span></span>` +
          yearBtnsHtml +
        `</div>` +
        `<div class="kls-gutil">` +
          `<span class="kls-gupd-pill" title="${datecom.replace(/"/g,'&quot;')}">${SVG_ICONS.clock}<span>${datecom ? `ข้อมูลอัปเดตล่าสุด: ${datecom}` : `ข้อมูลอัปเดตล่าสุด: พ.ศ. ${latestYr}`}</span></span>` +
          `<button type="button" class="kls-gicon-btn" id="klsBellBtn" aria-label="การแจ้งเตือนเฝ้าระวัง" title="สรุปกลุ่มโรคเด่นประจำปี">${SVG_ICONS.bell}</button>` +
          `<button type="button" class="kls-gicon-btn" id="klsGearBtn" aria-label="เครื่องมือและตั้งค่า" title="เครื่องมือและส่งออกรายงาน">${SVG_ICONS.gear}</button>` +
          bellPopHtml + gearPopHtml +
        `</div>` +
      `</div></div>` +
      `<div class="kls-ghead-row2">` +
        `<div class="kls-ghead-inner">${buildToolbarInnerHtml()}</div>` +
        buildIntegratedActionBarHtml(curFile, activeYr) +
      `</div>`;

    canvas.classList.toggle("collapsed", isCollapsed);
    canvas.innerHTML = `<div class="kls-pnav-body">${buildCardsHtml(curFile, activeYr)}</div>`;

    // Centered "↩ ย้อนกลับเลือกกลุ่มโรค / วัคซีน" bar right under Row 2 when collapsed
    let backBar = document.getElementById("klsBackGroupBar");
    if (!backBar) {
      backBar = document.createElement("div");
      backBar.id = "klsBackGroupBar";
      backBar.style.cssText = "display:flex;justify-content:center;align-items:center;padding:12px 16px 8px;width:100%;box-sizing:border-box;";
      ghead.insertAdjacentElement("afterend", backBar);
    }
    if (isCollapsed) {
      backBar.style.display = "flex";
      backBar.innerHTML =
        `<button type="button" id="klsBackGroupBtn" style="display:inline-flex;align-items:center;gap:12px;padding:12px 32px;border-radius:999px;border:2.5px solid #4f46e5;background:linear-gradient(135deg,#e0e7ff 0%,#eef2ff 55%,#ffffff 100%);color:#1e1b4b;font-family:inherit;font-size:16px;font-weight:800;cursor:pointer;box-shadow:0 10px 24px -6px rgba(79,70,229,.42),0 2px 6px rgba(15,23,42,.06);transition:transform .16s ease,box-shadow .16s ease;">` +
        `↩ ย้อนกลับเลือกกลุ่มโรค / วัคซีน` +
        `<span style="font-size:12.5px;font-weight:800;padding:3px 12px;border-radius:999px;background:linear-gradient(135deg,#4f46e5,#6366f1);color:#fff;">แสดงทั้งหมด ▾</span>` +
        `</button>`;
      backBar.querySelector("#klsBackGroupBtn").onclick = function(e){
        e.preventDefault();
        isCollapsed = false;
        try { sessionStorage.setItem("kls_nav_collapsed", "0"); } catch(_){}
        renderUnifiedTopChrome();
      };
    } else {
      backBar.style.display = "none";
      backBar.innerHTML = "";
    }

    // Bind year switching (delegates to real #yearPills on ALL dashboards!)
    ghead.querySelectorAll("[data-kls-yr]").forEach(btn => {
      btn.onclick = function(e){
        e.preventDefault();
        e.stopPropagation();
        const y = btn.getAttribute("data-kls-yr");
        selectedYearState = y;
        const ypMatch = Array.from(document.querySelectorAll("#yearPills .scope-btn")).find(b => (b.textContent || "").includes(y));
        if (ypMatch) {
          ypMatch.click();
        } else if (typeof window.klsSelectYear === "function") {
          window.klsSelectYear(y);
        }
        setTimeout(renderUnifiedTopChrome, 30);
      };
    });

    // Bind proxied action buttons (stops propagation so capture listeners never double-fire!)
    ghead.querySelectorAll("[data-kls-proxy-idx]").forEach(btn => {
      btn.onclick = function(e){
        e.preventDefault();
        e.stopImmediatePropagation();
        const idx = Number(btn.getAttribute("data-kls-proxy-idx"));
        openPopover = "";
        const origBtns = Array.from(document.querySelectorAll(".dashboard-container > .header .header-actions button"));
        if (origBtns[idx]) origBtns[idx].click();
        setTimeout(renderUnifiedTopChrome, 30);
      };
    });

    // Bind Bell / Gear popovers
    const bellBtn = ghead.querySelector("#klsBellBtn");
    const gearBtn = ghead.querySelector("#klsGearBtn");
    if (bellBtn) bellBtn.onclick = function(e){ e.stopPropagation(); openPopover = openPopover === "bell" ? "" : "bell"; renderUnifiedTopChrome(); };
    if (gearBtn) gearBtn.onclick = function(e){ e.stopPropagation(); openPopover = openPopover === "gear" ? "" : "gear"; renderUnifiedTopChrome(); };

    ghead.querySelectorAll("[data-kls-pop-act]").forEach(btn => {
      btn.onclick = function(e){
        e.stopPropagation();
        const act = btn.getAttribute("data-kls-pop-act");
        openPopover = "";
        renderUnifiedTopChrome();
        if (act === "outbreak" && typeof window.openOutbreakWatchModal === "function") window.openOutbreakWatchModal();
        if (act === "qsearch" && typeof window.openVpdQuickSearch === "function") window.openVpdQuickSearch();
      };
    });

    // Bind Row 2 tabs & controls
    ghead.querySelectorAll("[data-kls-cat]").forEach(btn => {
      btn.onclick = function(e){
        e.preventDefault();
        activeCatTab = btn.getAttribute("data-kls-cat");
        isCollapsed = false;
        sessionStorage.setItem("kls_nav_cat", activeCatTab);
        sessionStorage.setItem("kls_nav_collapsed", "0");
        renderUnifiedTopChrome();
      };
    });
    const hotBtn = ghead.querySelector("[data-kls-nav-hot]");
    if (hotBtn) hotBtn.onclick = function(e){ e.preventDefault(); sortMode = "desc"; isCollapsed = false; sessionStorage.setItem("kls_nav_sort", sortMode); renderUnifiedTopChrome(); };
    const dirBtn = ghead.querySelector("[data-kls-nav-dir]");
    if (dirBtn) dirBtn.onclick = function(e){ e.preventDefault(); sortMode = sortMode === "desc" ? "asc" : (sortMode === "asc" ? "order" : "desc"); isCollapsed = false; sessionStorage.setItem("kls_nav_sort", sortMode); renderUnifiedTopChrome(); };
    const togBtn = ghead.querySelector("[data-kls-nav-toggle]");
    if (togBtn) togBtn.onclick = function(e){ e.preventDefault(); isCollapsed = !isCollapsed; sessionStorage.setItem("kls_nav_collapsed", isCollapsed ? "1" : "0"); renderUnifiedTopChrome(); };
    const sInp = ghead.querySelector("#klsNavSearchInput");
    if (sInp) {
      sInp.oninput = function(){
        searchQuery = this.value || "";
        const pos = this.selectionStart;
        isCollapsed = false;
        renderUnifiedTopChrome();
        const nextInp = document.getElementById("klsNavSearchInput");
        if (nextInp) { nextInp.focus(); try { nextInp.setSelectionRange(pos, pos); } catch(_){} }
      };
    }

    // Auto-collapse top group cards when user clicks any disease/vaccine card so sub-diseases stand out
    canvas.querySelectorAll("a.kls-pnav-card, a.kls-vac-ring-card").forEach(a => {
      a.addEventListener("click", () => {
        try { sessionStorage.setItem("kls_nav_collapsed", "1"); } catch(_){}
      });
    });

    // Make the active group badge in Row 2 act as a quick 1-click group switcher toggle
    ghead.querySelectorAll(".kls-act-badge").forEach(bdg => {
      bdg.style.cursor = "pointer";
      bdg.title = isCollapsed ? "คลิกเพื่อเลือกกลุ่มโรคอื่น" : "คลิกเพื่อซ่อนรายการกลุ่มโรค";
      if (!bdg.querySelector(".kls-sw-hint")) {
        const sp = document.createElement("span");
        sp.className = "kls-sw-hint";
        sp.style.cssText = "margin-left:5px;font-size:10px;font-weight:800;opacity:.85;";
        sp.textContent = isCollapsed ? "▾ เปลี่ยนกลุ่ม" : "▴ ย่อ";
        bdg.appendChild(sp);
      }
      bdg.onclick = function(e){
        e.preventDefault();
        e.stopPropagation();
        isCollapsed = !isCollapsed;
        try { sessionStorage.setItem("kls_nav_collapsed", isCollapsed ? "1" : "0"); } catch(_){}
        renderUnifiedTopChrome();
      };
    });

    // Hide redundant inline year & nav groups inside .scope-bar
    const ypGrp = document.getElementById("yearPills")?.closest(".scope-group");
    if (ypGrp) ypGrp.classList.add("kls-year-hidden");
  }

  let obsRaf = 0, obsTimer = null;
  function attachLiveObservers(){
    const schedule = () => {
      if (obsTimer) clearTimeout(obsTimer);
      obsTimer = setTimeout(() => {
        if (obsRaf) cancelAnimationFrame(obsRaf);
        obsRaf = requestAnimationFrame(() => {
          obsRaf = 0;
          if (document.getElementById("klsGlobalTopHeader")) renderUnifiedTopChrome();
        });
      }, 80);
    };
    const sub = document.getElementById("subtitle");
    if (sub) new MutationObserver(schedule).observe(sub, { childList: true, characterData: true, subtree: true });
    const yp = document.getElementById("yearPills");
    if (yp) new MutationObserver(schedule).observe(yp, { childList: true, attributes: true, attributeFilter: ["class"], subtree: true });
  }

  document.addEventListener("click", function(e){
    if (openPopover && !e.target.closest(".kls-gutil")) {
      openPopover = "";
      if (document.getElementById("klsGlobalTopHeader")) renderUnifiedTopChrome();
    }
  });

  window.addEventListener("kls-year-changed", function(ev){
    if (ev && ev.detail && ev.detail.year) {
      selectedYearState = String(ev.detail.year);
      if (document.getElementById("klsGlobalTopHeader")) renderUnifiedTopChrome();
    }
  });
  window.addEventListener("kls-dashboard-updated", function(){
    if (document.getElementById("klsGlobalTopHeader")) renderUnifiedTopChrome();
  });

  // ===== Smart Emoji Decorator Across All 13 Dashboards (v2.15.20, non-destructive & idempotent) =====
  const EMO_HAS_RE = /[\u2600-\u27BF\u{1F300}-\u{1FAFF}]/u;
  const TH_EMO_RULES = [
    [/อำเภอ/, "📍"],
    [/หน่วยบริการ|ลูกข่าย|รพ\.สต\.?/, "🏥"],
    [/เครือข่าย/, "🌐"],
    [/สังกัด/, "🏛️"],
    [/เป้าหมาย|^เป้า\b/, "🎯"],
    [/ร้อยละ|%\s*ผลงาน|ครอบคลุม/, "📈"],
    [/MMR2|PCV|ฉีดแล้ว|ผลงาน|เข็ม\s*\d/, "💉"],
    [/ยังไม่ฉีด|ขาด\s*95%|ช่องว่าง|คงเหลือ/, "⏳"],
    [/Δ|เทียบปีก่อน|เปลี่ยน/, "🔄"],
    [/ไตรมาส|ปี\s*พ\.ศ\.|เดือน/, "📅"],
    [/R-Score|คะแนน|อันดับ/, "🏆"],
    [/จำนวนเข็ม/, "🔢"],
    [/ผลรวม|รวม/, "➕"],
    [/เข็มวัคซีน|ชนิดวัคซีน/, "🧪"],
    [/ตำบลที่พบ|ตำบล/, "🏘️"],
    [/ผู้ป่วย/, "🤒"],
    [/อัตราป่วย/, "📈"],
    [/สัดส่วน/, "🥧"],
    [/เสียชีวิต/, "🕊️"]
  ];
  const HEAD_EMO_RULES = [
    [/แผนที่|Spot Map|เชิงพื้นที่/, "🗺️"],
    [/แนวโน้ม|รายสัปดาห์|รายไตรมาส|เปรียบเทียบรายปี|รายปี/, "📈"],
    [/สัดส่วน|กลุ่มอายุ|แยกตาม/, "📊"],
    [/ตาราง|รายชื่อ|รายละเอียด/, "📋"],
    [/หน่วยบริการ|เครือข่าย/, "🏥"],
    [/คลัสเตอร์|เฝ้าระวัง|เตือนภัย/, "🚨"],
    [/ปลอดโรค|ผ่านเกณฑ์|สำเร็จ/, "🏅"],
    [/ค้นหา|ตัวกรอง/, "🔎"],
    [/ดาวน์โหลด|ส่งออก|สรุป/, "📑"],
    [/วัคซีน|MMR2|PCV|EPI|ไข้หวัดใหญ่/, "💉"]
  ];

  function prependEmoji(el, rules){
    if (!el || el.dataset.klsEmo === "1") return;
    const raw = (el.textContent || "").replace(/\s+/g, " ").trim();
    if (!raw || raw.length > 90 || EMO_HAS_RE.test(raw)) { el.dataset.klsEmo = "1"; return; }
    for (const [re, em] of rules) {
      if (re.test(raw)) {
        el.insertAdjacentHTML("afterbegin", `<span class="kls-auto-emo" style="margin-right:4px;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif">${em}</span>`);
        el.dataset.klsEmo = "1";
        return;
      }
    }
    el.dataset.klsEmo = "1";
  }

  function decoratePortalEmojis(){
    try {
      // 1. Decorate table headers across ALL dashboards (skip if already has emoji or inside #klsGlobalTopHeader)
      document.querySelectorAll("table thead th").forEach(th => {
        if (th.closest("#klsGlobalTopHeader, #klsPortalCardsMount")) return;
        prependEmoji(th, TH_EMO_RULES);
      });
      // 2. Decorate plain chart/panel/section titles without emojis
      document.querySelectorAll(".chart-title, .card-title, .panel-title, .section-title, .table-title, .ph-card-title, .vph-card-title").forEach(el => {
        if (el.closest("#klsGlobalTopHeader, #klsPortalCardsMount, .vpd-modal-backdrop, .kls-ex-backdrop")) return;
        prependEmoji(el, HEAD_EMO_RULES);
      });
    } catch(_){}
  }

  window.addEventListener("kls-year-changed", () => setTimeout(decoratePortalEmojis, 120));
  window.addEventListener("kls-dashboard-updated", () => setTimeout(decoratePortalEmojis, 120));

  // ===== Option A Compact 2-Row Unified .scope-bar (v2.15.21 — applies to vaccine dashboards with quarter/inspection/toolkit) =====
  function injectOptionAScopeBarStyles(){
    if (document.getElementById("klsScopeOptAStyle")) return;
    const st = document.createElement("style");
    st.id = "klsScopeOptAStyle";
    st.textContent = `
      .scope-bar.kls-scope-optA {
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 8px 12px !important;
        padding: 10px 14px !important;
        margin-bottom: 14px !important;
        border-radius: 16px !important;
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 4px 16px -8px rgba(15, 23, 42, 0.08) !important;
        position: relative !important;
        overflow: visible !important;
      }
      .scope-bar.kls-scope-optA::before {
        height: 2.5px !important;
        border-radius: 16px 16px 0 0 !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-row1 {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 8px;
        width: 100%;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail {
        display: inline-flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 5px;
        background: #f1f5f9;
        padding: 5px 6px;
        border-radius: 15px;
        border: 1.5px solid #e2e8f0;
        box-shadow: 0 2px 8px -3px rgba(15, 23, 42, 0.06);
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-group {
        display: inline-flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        gap: 4px !important;
        margin: 0 !important;
        padding: 0 !important;
        border: none !important;
        width: auto !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-group::before,
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-group::after {
        display: none !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-label {
        display: none !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-pills {
        display: inline-flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        gap: 3px !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-sep {
        width: 1.5px;
        height: 26px;
        background: #cbd5e1;
        margin: 0 5px;
        flex-shrink: 0;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-btn {
        border: none !important;
        background: transparent !important;
        color: #334155 !important;
        font-size: 13.8px !important;
        font-weight: 700 !important;
        padding: 8px 16px !important;
        border-radius: 11px !important;
        box-shadow: none !important;
        line-height: 1.25 !important;
        white-space: nowrap !important;
        transition: all .15s ease !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-btn:hover {
        background: rgba(255, 255, 255, 0.85) !important;
        color: #0f172a !important;
      }
      .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-btn.active {
        background: linear-gradient(135deg, #4f46e5, #6366f1) !important;
        color: #ffffff !important;
        font-weight: 800 !important;
        box-shadow: 0 5px 14px -3px rgba(79, 70, 229, 0.48) !important;
      }
      .scope-bar.kls-scope-optA #ytdNoteBanner:not([hidden]) {
        display: inline-flex !important;
        align-items: center !important;
        gap: 8px !important;
        width: auto !important;
        margin: 0 !important;
        padding: 4px 10px !important;
        border-radius: 999px !important;
        background: #eef2ff !important;
        border: 1px solid #c7d2fe !important;
        font-size: 11px !important;
        color: #3730a3 !important;
        box-shadow: none !important;
      }
      .scope-bar.kls-scope-optA #ytdNoteBanner button {
        padding: 2.5px 9px !important;
        font-size: 10.8px !important;
        border-radius: 999px !important;
        white-space: nowrap !important;
      }
      .scope-bar.kls-scope-optA > .scope-group:not(.kls-nav-moved):not(.kls-year-hidden) {
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 6px 10px !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 8px 0 0 !important;
        border: none !important;
        border-top: 1px solid #f1f5f9 !important;
      }
      .scope-bar.kls-scope-optA .scope-group.toolkit-group {
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 6px 10px !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 8px 0 0 !important;
        border: none !important;
        border-top: 1px solid #f1f5f9 !important;
      }
      .scope-bar.kls-scope-optA .scope-group.toolkit-group > .scope-label {
        background: transparent !important;
        border: none !important;
        padding: 0 4px !important;
        color: #475569 !important;
        font-size: 11.8px !important;
        font-weight: 700 !important;
        box-shadow: none !important;
      }
      .scope-bar.kls-scope-optA .scope-group.toolkit-group > .scope-pills {
        display: inline-flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 6px !important;
        flex: 0 1 auto !important;
      }
      .scope-bar.kls-scope-optA .tool-pill-btn {
        border-radius: 10px !important;
        padding: 5.5px 12px !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        box-shadow: none !important;
      }
      .scope-bar.kls-scope-optA .tool-pill-btn.search {
        margin-left: 0 !important;
        min-width: 175px !important;
        justify-content: space-between !important;
        background: #f8fafc !important;
        border: 1px solid #dbe2ea !important;
        color: #475569 !important;
      }
      .scope-bar.kls-scope-optA .tool-pill-btn.search:hover {
        border-color: #0284c7 !important;
        color: #0369a1 !important;
        background: #f0f9ff !important;
      }
      @media (max-width: 768px) {
        .scope-bar.kls-scope-optA { padding: 9px 10px !important; gap: 8px !important; }
        .scope-bar.kls-scope-optA .kls-optA-time-rail { width: 100%; }
        .scope-bar.kls-scope-optA .kls-optA-time-rail .scope-btn { white-space: normal !important; max-width: 100% !important; text-align: center !important; font-size: 12px !important; padding: 6px 10px !important; }
        .scope-bar.kls-scope-optA .kls-optA-sep { display: none; }
        .scope-bar.kls-scope-optA #ytdNoteBanner:not([hidden]) { width: 100% !important; justify-content: space-between !important; flex-wrap: wrap !important; border-radius: 12px !important; }
        .scope-bar.kls-scope-optA .tool-pill-btn.search { margin-left: 0 !important; width: 100% !important; min-width: 0 !important; }
        .kls-ghead-actbar .kls-ghead-inner { flex-wrap: wrap !important; }
        .kls-act-context { flex-wrap: wrap !important; max-width: 100% !important; width: 100% !important; gap: 6px !important; }
        .kls-act-sub { width: 100% !important; white-space: normal !important; order: 3 !important; font-size: 11px !important; line-height: 1.35 !important; }
        #klsBackGroupBtn { max-width: 100% !important; font-size: 13.5px !important; padding: 10px 18px !important; flex-wrap: wrap !important; justify-content: center !important; }
        canvas { max-width: 100% !important; height: auto !important; }
      }
    `;
    document.head.appendChild(st);
  }

  function enhanceScopeBarOptionA(){
    const sb = document.querySelector(".scope-bar");
    if (!sb) return;
    const qpGrp = sb.querySelector("#quarterPills")?.closest(".scope-group");
    const ipGrp = sb.querySelector("#inspectionPills")?.closest(".scope-group") || sb.querySelector(".inspection-group");
    const tkGrp = sb.querySelector(".toolkit-group");
    const ytd = sb.querySelector("#ytdNoteBanner");
    if (!qpGrp && !ipGrp) return; // only apply to vaccine dashboards with quarter/inspection scopes

    injectOptionAScopeBarStyles();
    sb.classList.add("kls-scope-optA");

    if (!sb.querySelector(".kls-optA-row1")) {
      const row1 = document.createElement("div");
      row1.className = "kls-optA-row1";
      const rail = document.createElement("div");
      rail.className = "kls-optA-time-rail";
      if (qpGrp) rail.appendChild(qpGrp);
      if (qpGrp && ipGrp) {
        const sep = document.createElement("span");
        sep.className = "kls-optA-sep";
        rail.appendChild(sep);
      }
      if (ipGrp) rail.appendChild(ipGrp);
      row1.appendChild(rail);
      if (ytd) row1.appendChild(ytd);
      if (tkGrp) sb.insertBefore(row1, tkGrp);
      else sb.appendChild(row1);
    }
  }

  function injectBoldKpiStyles(){
    if (document.getElementById("klsBoldKpiStyle")) return;
    if (document.getElementById("vpdPills")) return; // preserve semantic colors on surveillance dashboards
    const st = document.createElement("style");
    st.id = "klsBoldKpiStyle";
    st.textContent = `
      .kpi-container {
        gap: 14px !important;
      }
      .kpi-container .kpi-card {
        border-radius: 20px !important;
        padding: 18px 18px 16px !important;
        border-width: 2px !important;
        border-style: solid !important;
        box-shadow: 0 10px 24px -10px rgba(15, 23, 42, 0.16), 0 2px 6px rgba(15, 23, 42, 0.05) !important;
        transition: transform .18s cubic-bezier(.22,1,.36,1), box-shadow .18s ease !important;
        position: relative !important;
        overflow: hidden !important;
      }
      .kpi-container .kpi-card:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 16px 32px -10px rgba(15, 23, 42, 0.22), 0 4px 10px rgba(15, 23, 42, 0.06) !important;
      }
      .kpi-container .kpi-card::after {
        content: "";
        position: absolute;
        right: -24px;
        top: -24px;
        width: 92px;
        height: 92px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.48);
        pointer-events: none;
      }
      .kpi-container .kpi-card .kpi-icon {
        width: 48px !important;
        height: 48px !important;
        margin: 0 auto 8px !important;
        border-radius: 14px !important;
        background: #ffffff !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 25px !important;
        box-shadow: 0 6px 14px -4px rgba(15, 23, 42, 0.14), inset 0 0 0 1px rgba(15, 23, 42, 0.05) !important;
        position: relative;
        z-index: 1;
      }
      .kpi-container .kpi-card .kpi-icon svg {
        width: 30px !important;
        height: 30px !important;
      }
      .kpi-container .kpi-card .kpi-title {
        font-size: 13.5px !important;
        font-weight: 800 !important;
        letter-spacing: -0.01em !important;
        position: relative;
        z-index: 1;
      }
      .kpi-container .kpi-card .kpi-value {
        font-size: 38px !important;
        font-weight: 800 !important;
        line-height: 1.08 !important;
        margin: 6px 0 !important;
        letter-spacing: -0.025em !important;
        font-variant-numeric: tabular-nums !important;
        position: relative;
        z-index: 1;
      }
      .kpi-container .kpi-card .kpi-sub {
        font-size: 12px !important;
        font-weight: 600 !important;
        position: relative;
        z-index: 1;
      }
      @keyframes klsKpiBob { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4px)} }
      @keyframes klsKpiWiggle { 0%,100%{transform:rotate(0deg)} 25%{transform:rotate(-10deg)} 75%{transform:rotate(8deg)} }
      @keyframes klsKpiPulse { 0%,100%{transform:scale(1)} 50%{transform:scale(1.1)} }
      @keyframes klsKpiTilt { 0%,100%{transform:rotate(0deg)} 30%{transform:rotate(8deg)} 70%{transform:rotate(-8deg)} }
      .kpi-container .kpi-card:nth-child(1) .kpi-icon {
        background: linear-gradient(145deg, #ffffff, #f3e8ff) !important;
        border: 1.5px solid #d8b4fe !important;
        box-shadow: 0 6px 14px -4px rgba(147, 51, 234, 0.28) !important;
      }
      .kpi-container .kpi-card:nth-child(2) .kpi-icon {
        background: linear-gradient(145deg, #ffffff, #ffedd5) !important;
        border: 1.5px solid #fdba74 !important;
        box-shadow: 0 6px 14px -4px rgba(234, 88, 12, 0.28) !important;
      }
      .kpi-container .kpi-card:nth-child(3) .kpi-icon {
        background: linear-gradient(145deg, #ffffff, #fef3c7) !important;
        border: 1.5px solid #fcd34d !important;
        box-shadow: 0 6px 14px -4px rgba(217, 119, 6, 0.30) !important;
      }
      .kpi-container .kpi-card:nth-child(4) .kpi-icon {
        background: linear-gradient(145deg, #ffffff, #ffe4e6) !important;
        border: 1.5px solid #fda4af !important;
        box-shadow: 0 6px 14px -4px rgba(225, 29, 72, 0.28) !important;
      }
      .kls-cute-ico { display: inline-flex; align-items: center; justify-content: center; font-size: 27px; line-height: 1; font-family: 'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif; }
      .kls-cute-ico.bob { animation: klsKpiBob 2.6s ease-in-out infinite; }
      .kls-cute-ico.wiggle { animation: klsKpiWiggle 3.2s ease-in-out infinite; }
      .kls-cute-ico.pulse { animation: klsKpiPulse 2.4s ease-in-out infinite; }
      .kls-cute-ico.tilt { animation: klsKpiTilt 3s ease-in-out infinite; }
      .kpi-container .kpi-card:hover .kls-cute-ico { animation-duration: 0.7s !important; }
      .kpi-container .kpi-card:nth-child(1) {
        background: linear-gradient(155deg, #f3e8ff 0%, #ede9fe 52%, #ffffff 100%) !important;
        border-color: #c084fc !important;
      }
      .kpi-container .kpi-card:nth-child(1) .kpi-title { color: #6b21a8 !important; }
      .kpi-container .kpi-card:nth-child(1) .kpi-value { color: #581c87 !important; }
      .kpi-container .kpi-card:nth-child(2) {
        background: linear-gradient(155deg, #ffe4e6 0%, #ffedd5 52%, #ffffff 100%) !important;
        border-color: #fb923c !important;
      }
      .kpi-container .kpi-card:nth-child(2) .kpi-title { color: #9a3412 !important; }
      .kpi-container .kpi-card:nth-child(2) .kpi-value { color: #7c2d12 !important; }
      .kpi-container .kpi-card:nth-child(3) {
        background: linear-gradient(155deg, #fef3c7 0%, #fde68a 48%, #ffffff 100%) !important;
        border-color: #f59e0b !important;
      }
      .kpi-container .kpi-card:nth-child(3) .kpi-title { color: #92400e !important; }
      .kpi-container .kpi-card:nth-child(3) .kpi-value { color: #78350f !important; }
      .kpi-container .kpi-card:nth-child(4) {
        background: linear-gradient(155deg, #ffe4e6 0%, #fecdd3 50%, #ffffff 100%) !important;
        border-color: #f43f5e !important;
      }
      .kpi-container .kpi-card:nth-child(4) .kpi-title { color: #9f1239 !important; }
      .kpi-container .kpi-card:nth-child(4) .kpi-value { color: #881337 !important; }
      .summary-strip, .stats-strip, .prov-stats-strip, #equityBar, .equity-strip, #equityStatsBar, .equity-stats-bar {
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 10px !important;
        padding: 10px 14px !important;
        border: 1.5px solid #e2e8f0 !important;
        border-radius: 16px !important;
        background: #ffffff !important;
        box-shadow: 0 6px 18px -8px rgba(15, 23, 42, 0.12) !important;
      }
      .equity-chip {
        display: inline-flex !important;
        align-items: center !important;
        gap: 5px !important;
        padding: 7px 14px !important;
        border-radius: 999px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        border-width: 1.5px !important;
        border-style: solid !important;
        box-shadow: 0 3px 10px -4px rgba(15, 23, 42, 0.12) !important;
      }
      .equity-chip strong { font-weight: 800 !important; font-size: 13.5px !important; }
      .equity-chip.kls-eq-good { background: linear-gradient(145deg, #ecfdf5, #d1fae5) !important; border-color: #34d399 !important; color: #065f46 !important; }
      .equity-chip.kls-eq-warn { background: linear-gradient(145deg, #fffbeb, #fef3c7) !important; border-color: #fbbf24 !important; color: #92400e !important; }
      .equity-chip.kls-eq-bad  { background: linear-gradient(145deg, #fff1f2, #ffe4e6) !important; border-color: #fb7185 !important; color: #9f1239 !important; }
      .equity-chip.kls-eq-info { background: linear-gradient(145deg, #f0f9ff, #e0f2fe) !important; border-color: #38bdf8 !important; color: #0c4a6e !important; }
      @media (max-width: 768px) {
        .kpi-container .kpi-card { padding: 13px 10px !important; border-radius: 16px !important; }
        .kpi-container .kpi-card .kpi-icon { width: 38px !important; height: 38px !important; font-size: 20px !important; }
        .kpi-container .kpi-card .kpi-value { font-size: 26px !important; }
      }
    `;
    document.head.appendChild(st);
  }

  function colorizeEquityChips(){
    const bar = document.getElementById("equityStatsBar") || document.querySelector(".equity-stats-bar") || document.getElementById("equityBar") || document.querySelector(".equity-strip");
    if (!bar) return;
    bar.querySelectorAll(".equity-chip").forEach(ch => {
      ch.classList.remove("kls-eq-good", "kls-eq-warn", "kls-eq-bad", "kls-eq-info");
      const txt = ch.textContent || "";
      if (txt.includes("ช่วงต่ำสุด")) {
        ch.classList.add("kls-eq-info");
        return;
      }
      const mPct = txt.match(/\(([\d.]+)%\)/) || txt.match(/([\d.]+)%/);
      const val = mPct ? Number(mPct[1]) : NaN;
      if (txt.includes("มัธยฐาน")) {
        ch.classList.add(val >= 95 ? "kls-eq-good" : (val >= 85 ? "kls-eq-warn" : "kls-eq-bad"));
        return;
      }
      if (!isNaN(val)) {
        ch.classList.add(val >= 75 ? "kls-eq-good" : (val >= 50 ? "kls-eq-warn" : "kls-eq-bad"));
      } else {
        ch.classList.add("kls-eq-info");
      }
    });
  }

  let eqObs = null;
  function attachEquityObserver(){
    const bar = document.getElementById("equityStatsBar") || document.querySelector(".equity-stats-bar") || document.getElementById("equityBar") || document.querySelector(".equity-strip");
    if (!bar || eqObs) return;
    colorizeEquityChips();
    eqObs = new MutationObserver(() => colorizeEquityChips());
    eqObs.observe(bar, { childList: true });
  }

  function upgradeCuteVaccineKpiIcons(){
    if (document.getElementById("vpdPills")) return; // vaccine dashboards only
    const anims = ["bob", "wiggle", "pulse", "tilt"];
    document.querySelectorAll(".kpi-container .kpi-card").forEach((card, idx) => {
      const ico = card.querySelector(".kpi-icon");
      if (!ico || ico.dataset.klsCute === "1") return;
      const title = (card.querySelector(".kpi-title")?.textContent || "").trim();
      let emo = "🎯";
      if (/ยังไม่ได้|ช่องว่าง|ต่ำกว่า/.test(title)) emo = "⏳";
      else if (/เป้าหมาย|เป้า|ผลรวม/.test(title)) emo = "🎯";
      else if (/ได้รับ|ฉีดแล้ว|จำนวนชนิด/.test(title)) emo = "💉";
      else if (/ร้อยละ|R-Score|ครอบคลุม/.test(title)) emo = "🏆";
      else if (/อำเภอ/.test(title)) emo = "📍";
      else if (/หน่วยบริการ/.test(title)) emo = "🏥";
      const anim = anims[idx % anims.length];
      ico.innerHTML = `<span class="kls-cute-ico ${anim}" aria-hidden="true">${emo}</span>`;
      ico.dataset.klsCute = "1";
    });
  }

  function injectVaccineTableOptAStyles(){
    if (document.getElementById("klsVacTblOptAStyle")) return;
    if (document.getElementById("vpdPills")) return; // vaccine dashboards only
    const st = document.createElement("style");
    st.id = "klsVacTblOptAStyle";
    st.textContent = `
      .table-wrapper, .table-wrap, .table-responsive {
        border-radius: 16px !important;
        border: 1.5px solid #dbe2ea !important;
        box-shadow: 0 6px 20px -10px rgba(15, 23, 42, 0.10) !important;
      }
      table {
        width: 100% !important;
      }
      table thead th {
        background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%) !important;
        color: #1e1b4b !important;
        border-bottom: 2px solid #c7d2fe !important;
        font-size: 11.2px !important;
        font-weight: 800 !important;
        padding: 8px 6px !important;
        white-space: nowrap !important;
        letter-spacing: -0.01em !important;
      }
      table thead th .sort-icon { color: #4f46e5 !important; opacity: 0.75 !important; }
      table tbody tr {
        background: #ffffff !important;
        opacity: 1 !important;
        transition: background .12s ease !important;
      }
      table tbody tr:nth-child(even) { background: #fafcff !important; }
      table tbody tr:hover { background: #eef2ff !important; }
      table tbody td {
        color: #0f172a !important;
        opacity: 1 !important;
        font-size: 11.8px !important;
        font-weight: 600 !important;
        padding: 6px 6px !important;
        border-bottom: 1px solid #eef2f6 !important;
        font-variant-numeric: tabular-nums !important;
        white-space: nowrap !important;
      }
      .kls-aff-badge {
        display: inline-flex; align-items: center; padding: 1.5px 6.5px; border-radius: 999px;
        font-size: 10.5px; font-weight: 800; white-space: nowrap;
      }
      .kls-aff-pao { background: #e0f2fe; color: #0369a1; border: 1px solid #7dd3fc; }
      .kls-aff-moph { background: #dcfce7; color: #047857; border: 1px solid #86efac; }
      .kls-aff-other { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }
      .kls-pct-heat {
        display: inline-flex; align-items: center; justify-content: center;
        min-width: 54px; padding: 2px 6px; border-radius: 999px;
        font-size: 11.2px; font-weight: 800; font-variant-numeric: tabular-nums;
      }
      .kls-pct-good { background: linear-gradient(145deg, #dcfce7, #bbf7d0); color: #065f46; border: 1px solid #34d399; }
      .kls-pct-warn { background: linear-gradient(145deg, #fef9c3, #fde68a); color: #92400e; border: 1px solid #fbbf24; }
      .kls-pct-bad  { background: linear-gradient(145deg, #ffe4e6, #fecdd3); color: #9f1239; border: 1px solid #fb7185; }
    `;
    document.head.appendChild(st);
  }

  let vacTblBusy = false, vacTblObsAttached = false;
  function enhanceVaccineTablesOptA(){
    if (vacTblBusy || document.getElementById("vpdPills")) return;
    vacTblBusy = true;
    try {
      document.querySelectorAll("table").forEach(tbl => {
        if (tbl.closest("#klsGlobalTopHeader, #klsPortalCardsMount")) return;
        const tbody = tbl.tBodies && tbl.tBodies[0];
        if (!tbody) return;
        const thTexts = Array.from(tbl.querySelectorAll("thead th")).map(th => th.textContent || "");
        const skipPctCols = thTexts.map(t => /Δ|ปีก่อน/.test(t));
        const rows = tbody.rows;
        for (let r = 0; r < rows.length; r++) {
          const tr = rows[r];
          if (tr.dataset.klsOptA === "1") continue;
          const cells = tr.cells;
          for (let c = 0; c < cells.length; c++) {
            const td = cells[c];
            const txt = (td.textContent || "").trim();
            if (!td.querySelector(".kls-aff-badge")) {
              if (txt === "องค์การบริหารส่วนจังหวัด" || txt === "อบจ.") {
                td.innerHTML = `<span class="kls-aff-badge kls-aff-pao">อบจ.</span>`;
                continue;
              } else if (txt === "สำนักงานสาธารณสุขจังหวัด" || txt === "สสจ.") {
                td.innerHTML = `<span class="kls-aff-badge kls-aff-moph">สสจ.</span>`;
                continue;
              }
            }
            if (!skipPctCols[c] && !td.querySelector(".kls-pct-heat") && /^\d{1,3}(?:\.\d{1,2})?%$/.test(txt) && !td.querySelector("button, a")) {
              const v = parseFloat(txt);
              const cls = v >= 95 ? "kls-pct-good" : (v >= 85 ? "kls-pct-warn" : "kls-pct-bad");
              td.innerHTML = `<span class="kls-pct-heat ${cls}">${txt}</span>`;
            }
          }
          tr.dataset.klsOptA = "1";
        }
      });
      if (!vacTblObsAttached) {
        vacTblObsAttached = true;
        let tblRaf = 0;
        const mo = new MutationObserver(() => {
          if (vacTblBusy || tblRaf) return;
          tblRaf = requestAnimationFrame(() => { tblRaf = 0; enhanceVaccineTablesOptA(); });
        });
        document.querySelectorAll("table tbody").forEach(tb => {
          if (!tb.closest("#klsGlobalTopHeader, #klsPortalCardsMount")) mo.observe(tb, { childList: true });
        });
      }
    } catch(_){} finally {
      vacTblBusy = false;
    }
  }

  function injectAllDashboardCardPalette(){
    if (document.getElementById("klsCardPaletteAAll")) return;
    const st = document.createElement("style");
    st.id = "klsCardPaletteAAll";
    st.textContent = `
      @keyframes klsCardHoverWiggle {
        0%, 100% { transform: scale(1.035) translateY(-3px) rotate(0deg); }
        25%      { transform: scale(1.035) translateY(-3px) rotate(-1.0deg); }
        50%      { transform: scale(1.035) translateY(-4px) rotate(0.9deg); }
        75%      { transform: scale(1.035) translateY(-3px) rotate(-0.6deg); }
      }
      .kls-vac-ring-card:nth-child(1) { --g1:#bfdbfe; --g2:#e6f0ff; --glow:#60a5fa; --bd:#3b82f6; --sh:rgba(37,99,235,.36); --ang:135deg; --pos:92% 14%; }
      .kls-vac-ring-card:nth-child(2) { --g1:#a7f3d0; --g2:#e3fbf0; --glow:#34d399; --bd:#10b981; --sh:rgba(5,150,105,.36); --ang:155deg; --pos:85% 88%; }
      .kls-vac-ring-card:nth-child(3) { --g1:#fed7aa; --g2:#fff1e2; --glow:#fb923c; --bd:#f97316; --sh:rgba(234,88,12,.36); --ang:125deg; --pos:95% 18%; }
      .kls-vac-ring-card:nth-child(4) { --g1:#fde68a; --g2:#fef7db; --glow:#fbbf24; --bd:#f59e0b; --sh:rgba(217,119,6,.36); --ang:160deg; --pos:88% 82%; }
      .kls-pnav-card:nth-child(1)  { --g1:#bae6fd; --g2:#e6f5ff; --glow:#38bdf8; --bd:#0284c7; --sh:rgba(2,132,199,.34); --ang:135deg; --pos:90% 15%; }
      .kls-pnav-card:nth-child(2)  { --g1:#fef08a; --g2:#fefbe0; --glow:#facc15; --bd:#eab308; --sh:rgba(234,179,8,.34); --ang:160deg; --pos:15% 85%; }
      .kls-pnav-card:nth-child(3)  { --g1:#a5f3fc; --g2:#e2fcfc; --glow:#22d3ee; --bd:#0891b2; --sh:rgba(8,145,178,.34); --ang:120deg; --pos:92% 85%; }
      .kls-pnav-card:nth-child(4)  { --g1:#d9f99d; --g2:#f1fcdb; --glow:#a3e635; --bd:#65a30d; --sh:rgba(101,163,13,.34); --ang:145deg; --pos:88% 12%; }
      .kls-pnav-card:nth-child(5)  { --g1:#e9d5ff; --g2:#f6eeff; --glow:#c084fc; --bd:#9333ea; --sh:rgba(147,51,234,.34); --ang:170deg; --pos:90% 80%; }
      .kls-pnav-card:nth-child(6)  { --g1:#fed7aa; --g2:#feeae6; --glow:#fb7185; --bd:#ea580c; --sh:rgba(234,88,12,.34); --ang:130deg; --pos:92% 18%; }
      .kls-pnav-card:nth-child(7)  { --g1:#c7d2fe; --g2:#eceeff; --glow:#818cf8; --bd:#4f46e5; --sh:rgba(79,70,229,.34); --ang:150deg; --pos:14% 16%; }
      .kls-pnav-card:nth-child(8)  { --g1:#a7f3d0; --g2:#e4fbf1; --glow:#34d399; --bd:#059669; --sh:rgba(5,150,105,.34); --ang:125deg; --pos:90% 82%; }
      .kls-pnav-card:nth-child(9)  { --g1:#fbcfe8; --g2:#ffeff5; --glow:#f472b6; --bd:#db2777; --sh:rgba(219,39,119,.34); --ang:165deg; --pos:88% 15%; }
      .kls-pnav-card:nth-child(10) { --g1:#cbd5e1; --g2:#f1f5f9; --glow:#94a3b8; --bd:#64748b; --sh:rgba(51,65,85,.28); --ang:140deg; --pos:90% 85%; }
      .kls-vac-ring-card, .kls-pnav-card, .kls-dis-card:not(.is-all) {
        background:
          radial-gradient(circle at var(--pos, 90% 15%), color-mix(in srgb, var(--glow, var(--dc-col, #60a5fa)) 32%, transparent) 0%, transparent 56%),
          linear-gradient(var(--ang, 145deg), var(--g1, color-mix(in srgb, var(--dc-col, #60a5fa) 24%, #fff)) 0%, var(--g2, color-mix(in srgb, var(--dc-col, #60a5fa) 10%, #fff)) 58%, #ffffff 100%) !important;
        border: 2px solid var(--bd, color-mix(in srgb, var(--dc-col, #60a5fa) 55%, #cbd5e1)) !important;
        box-shadow: 0 11px 24px -8px var(--sh, rgba(37,99,235,.28)), 0 2px 6px rgba(15,23,42,.05) !important;
      }
      @media (hover: hover) and (pointer: fine) {
        .kls-vac-ring-card:hover, .kls-pnav-card:hover, .kls-dis-card:not(.is-all):hover {
          animation: klsCardHoverWiggle 0.9s ease-in-out infinite !important;
          box-shadow: 0 16px 32px -8px var(--sh, rgba(37,99,235,.40)), 0 4px 12px rgba(15,23,42,.08) !important;
          z-index: 4;
        }
      }
      @media (hover: none) {
        .kls-vac-ring-card:active, .kls-pnav-card:active, .kls-dis-card:not(.is-all):active {
          transform: scale(0.98) !important;
        }
      }
      /* ===== PC & Mobile Performance + Touch UX Polish (v2.15.46) ===== */
      html { overflow-x: clip; scroll-behavior: smooth; }
      body { padding-bottom: max(28px, env(safe-area-inset-bottom)) !important; }
      button, a, .scope-btn, .tool-pill-btn, .kls-vac-ring-card, .kls-pnav-card, .kls-dis-card, .district-card, .gap-chip {
        touch-action: manipulation;
        -webkit-tap-highlight-color: transparent;
      }
      .table-wrapper, .table-wrap, .table-responsive {
        -webkit-overflow-scrolling: touch;
        overscroll-behavior-x: contain;
      }
      .table-wrapper thead th, .table-wrap thead th, .table-responsive thead th {
        position: sticky;
        top: 0;
        z-index: 3;
      }
      .kls-ex-body, .vpd-modal-body, .exec-modal-body, .modal-body {
        -webkit-overflow-scrolling: touch;
        overscroll-behavior: contain;
      }
      .charts-grid, .table-card, #immunityGapWrap {
        content-visibility: auto;
        contain-intrinsic-size: auto 420px;
      }
      @media (max-width: 1024px) and (min-width: 769px) {
        .dashboard-container { padding: 0 16px !important; }
        .kpi-container { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
      }
      @media (max-width: 768px) {
        input[type="text"], input[type="search"], select { font-size: 16px !important; }
        .kpi-container { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; gap: 10px !important; }
        .table-wrapper, .table-wrap, .table-responsive { overflow-x: auto !important; max-width: 100% !important; }
        .kls-ex-modal, .vpd-modal-dialog { max-height: 92dvh !important; border-radius: 16px !important; }
      }
      @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
          animation-duration: 0.01ms !important;
          animation-iteration-count: 1 !important;
          transition-duration: 0.01ms !important;
          scroll-behavior: auto !important;
        }
      }
    `;
    document.head.appendChild(st);
  }

  // ===== Universal Popup "Copy as Image" (html2canvas on-demand, full scrollable capture, v2.15.40) =====
  function ensureHtml2Canvas(cb){
    if (typeof window.html2canvas === "function") return cb(window.html2canvas);
    const existing = document.getElementById("klsH2cScript");
    if (existing) { existing.addEventListener("load", () => cb(window.html2canvas)); return; }
    const sc = document.createElement("script");
    sc.id = "klsH2cScript";
    sc.src = "https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js";
    sc.onload = () => cb(window.html2canvas);
    sc.onerror = () => cb(null);
    document.head.appendChild(sc);
  }

  window.klsCopyModalAsImage = function(modalEl, btn){
    if (!modalEl) return;
    const prev = btn ? btn.textContent : "";
    if (btn) { btn.disabled = true; btn.textContent = "⏳ กำลังสร้างรูป..."; }
    ensureHtml2Canvas(async h2c => {
      if (!h2c) {
        if (btn) { btn.textContent = "❌ โหลดตัวจับภาพไม่ได้"; setTimeout(() => { btn.textContent = prev; btn.disabled = false; }, 1800); }
        return;
      }
      // Temporarily expand scrollable bodies so the entire popup captures cleanly without clipping
      const scrollEls = Array.from(modalEl.querySelectorAll(".kls-ex-body, .vpd-modal-body, .exec-modal-body, .modal-body")).concat([modalEl]);
      const saved = scrollEls.map(el => ({ el, maxH: el.style.maxHeight, ov: el.style.overflow, ovY: el.style.overflowY }));
      scrollEls.forEach(el => { el.style.maxHeight = "none"; el.style.overflow = "visible"; el.style.overflowY = "visible"; });
      try {
        const canvas = await h2c(modalEl, { backgroundColor: "#ffffff", scale: 2, useCORS: true, logging: false });
        canvas.toBlob(async blob => {
          saved.forEach(s => { s.el.style.maxHeight = s.maxH; s.el.style.overflow = s.ov; s.el.style.overflowY = s.ovY; });
          if (!blob) {
            if (btn) { btn.textContent = "❌ ผิดพลาด"; setTimeout(() => { btn.textContent = prev; btn.disabled = false; }, 1600); }
            return;
          }
          try {
            if (navigator.clipboard && window.ClipboardItem) {
              await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
              if (btn) btn.textContent = "✅ คัดลอกรูปแล้ว!";
              if (typeof window.showVpdToast === "function") window.showVpdToast("✅ คัดลอกรูปภาพ Popup เรียบร้อยแล้ว!");
            } else {
              throw new Error("no-clipboard-item");
            }
          } catch (_) {
            // Automatic PNG download fallback
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `popup-${Date.now()}.png`;
            a.click();
            URL.revokeObjectURL(url);
            if (btn) btn.textContent = "💾 ดาวน์โหลด PNG แล้ว";
          }
          if (btn) setTimeout(() => { btn.textContent = prev; btn.disabled = false; }, 1800);
        }, "image/png");
      } catch (_) {
        saved.forEach(s => { s.el.style.maxHeight = s.maxH; s.el.style.overflow = s.ov; s.el.style.overflowY = s.ovY; });
        if (btn) { btn.textContent = "❌ ผิดพลาด"; setTimeout(() => { btn.textContent = prev; btn.disabled = false; }, 1600); }
      }
    });
  };

  function injectCopyImageBtnsInModals(){
    document.querySelectorAll(".kls-ex-modal, .vpd-modal-dialog, .exec-modal-card, [role='dialog']").forEach(dlg => {
      if (dlg.querySelector(".kls-copy-img-btn")) return;
      const bar = dlg.querySelector("#survExToolbar, .kls-ex-bar, .vpd-modal-foot, .exec-modal-foot, .modal-footer");
      if (!bar) return;
      const b = document.createElement("button");
      b.type = "button";
      b.className = "kls-copy-img-btn";
      b.textContent = "🖼️ คัดลอกรูปภาพ";
      b.style.cssText = "border:none;border-radius:999px;padding:5.5px 12px;font-size:11.5px;font-weight:800;font-family:inherit;cursor:pointer;background:linear-gradient(135deg,#0284c7,#2563eb);color:#ffffff;box-shadow:0 3px 10px -3px rgba(37,99,235,.45);white-space:nowrap;";
      b.onclick = ev => { ev.stopPropagation(); window.klsCopyModalAsImage(dlg, b); };
      bar.appendChild(b);
    });
  }

  function attachModalImgObserver(){
    injectCopyImageBtnsInModals();
    if (window.__klsModalImgObs) return;
    window.__klsModalImgObs = new MutationObserver(muts => {
      let relevant = false;
      for (let i = 0; i < muts.length; i++) {
        const m = muts[i];
        if (m.type === "attributes") {
          const el = m.target;
          if (el && el.classList && (el.classList.contains("open") || el.getAttribute("role") === "dialog" || el.id && /modal/i.test(el.id))) {
            relevant = true; break;
          }
        } else if (m.addedNodes && m.addedNodes.length) {
          for (let j = 0; j < m.addedNodes.length; j++) {
            const n = m.addedNodes[j];
            if (n.nodeType === 1 && (n.matches?.(".kls-ex-backdrop, .kls-ex-modal, .vpd-modal-backdrop, .vpd-modal-dialog, [role='dialog']") || n.querySelector?.(".kls-ex-modal, .vpd-modal-dialog, [role='dialog']"))) {
              relevant = true; break;
            }
          }
          if (relevant) break;
        }
      }
      if (!relevant) return;
      clearTimeout(window.__klsModalImgT);
      window.__klsModalImgT = setTimeout(injectCopyImageBtnsInModals, 100);
    });
    window.__klsModalImgObs.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
  }

  function renderPortalNav(){
    const curFile = currentFileName();
    if (curFile.toLowerCase() === "index.html") return;
    const host = findExistingNavLinksContainer();
    if (!host || host.dataset.klsNavRendered === "1") return;
    injectUnifiedChromeStyles();
    injectBoldKpiStyles();
    injectVaccineTableOptAStyles();
    injectAllDashboardCardPalette();
    attachModalImgObserver();
    upgradeCuteVaccineKpiIcons();
    host.dataset.klsNavRendered = "1";
    const navGrp = host.closest(".scope-group.nav-group");
    if (navGrp) navGrp.classList.add("kls-nav-moved");
    renderUnifiedTopChrome();
    attachLiveObservers();
    ensureSummaryLoaded(() => renderUnifiedTopChrome());
    enhanceScopeBarOptionA();
    decoratePortalEmojis();
    attachEquityObserver();
    enhanceVaccineTablesOptA();
    setTimeout(() => { enhanceScopeBarOptionA(); upgradeCuteVaccineKpiIcons(); decoratePortalEmojis(); attachEquityObserver(); colorizeEquityChips(); enhanceVaccineTablesOptA(); }, 450);
    setTimeout(() => { decoratePortalEmojis(); colorizeEquityChips(); enhanceVaccineTablesOptA(); }, 1200);
  }

  window.KALASIN_PORTAL_NAV = { render: renderPortalNav, decorateEmojis: decoratePortalEmojis };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", renderPortalNav);
  else renderPortalNav();
})();
