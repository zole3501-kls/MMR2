# DEVELOPMENT.md — บันทึกการพัฒนาและส่งต่องาน (MMR2 & Vaccine/Communicable Disease Portal Kalasin)

> ไฟล์นี้ใช้เป็น **คู่มืออ้างอิงสถาปัตยกรรม + บันทึกเวอร์ชัน (Changelog)** สำหรับการพัฒนาต่อระหว่างเครื่องทำงานและเครื่องที่บ้าน
>
> **กฎการทำงานทุกครั้งที่มีการพัฒนาต่อ:**
>
> 1. ใส่เลข **Version** ทุกครั้งที่แก้ไข (ทั้งในไฟล์ที่แก้ เช่น `APP_VERSION` / Badge / Footer ถ้ามี และในหัวข้อ Changelog ด้านล่าง)
>
> 2. อัปเดต `DEVELOPMENT.md` นี้ทุกครั้ง โดยระบุ: **เลขเวอร์ชัน, วันที่, สิ่งที่แก้/เพิ่ม, ไฟล์ที่เกี่ยวข้อง, วิธีทดสอบ, และงานค้าง/ข้อควรระวัง (ถ้ามี)** เพื่อให้เครื่องที่บ้านเปิดอ่านแล้วทำต่อได้ทันที

## เวอร์ชันปัจจุบัน (Baseline Snapshot)

* **Project Baseline:** `v2.15.46` (อัปเดตล่าสุดวันที่ 2026-12-23)

* **สถานะไฟล์ที่มีเลขเวอร์ชันในโค้ดแล้ว (รวม 13 แดชบอร์ด + Shared Assets):**

  * `index.html` → `v2.5.6` (`APP_VERSION = 'v2.5.6'`, `#portalVer` — ปรับแต่งประสิทธิภาพ PC & Mobile: ย่อรูปมาสคอต/โลโก้ `@3x` ลดขนาด −86.9%, แยก Hover Wiggle เฉพาะเมาส์ PC + `:active` บนมือถือ, `viewport-fit=cover`, `decoding="async"`, `overscroll-behavior: contain`)

  * `dashboard.html` → `v2.10.22` (`APP_VERSION = 'v2.10.22'`, `#versionBadge`, `#versionFooter`)

  * `PCVdashboard.html` → `v2.3.17` (`APP_VERSION = 'v2.3.17'`, `#versionBadge`, `#versionFooter`)

  * `EPIdashboard.html` → `v2.3.14` (`APP_VERSION = 'v2.3.14'`, `#versionBadge`, `#versionFooter`)

  * `Fludashboard.html` → `v2.3.10` (`APP_VERSION = 'v2.3.10'`, `#versionBadge`, `#versionFooter`)

  * `VPDdashboard.html` → `v2.5.29` (ต้นแบบหลักเฝ้าระวังโรค + โทนสีน้ำเงินอินดิโก้ `#4f46e5` + การ์ดโรคย่อยกริด **5×3** Soft Pastel Tint ไร้แถบซ้ายแข็ง + มาสคอต)

  * `Vectordashboard.html` → `v1.0.15` (กลุ่มโรคติดเชื้อที่นำโดยแมลง — โทนสีส้มอิฐ `#d95d1e`)

  * `Zoonosisdashboard.html` → `v1.0.15` (กลุ่มโรคติดต่อจากสัตว์สู่คน — โทนสีเขียวมรกต `#059669`)

  * `FoodWaterdashboard.html` → `v1.0.15` (กลุ่มโรคระบบทางเดินอาหารและน้ำ — โทนสีฟ้าน้ำทะเล `#0891b2`)

  * `Respdashboard.html` → `v1.0.15` (กลุ่มโรคติดเชื้อระบบทางเดินหายใจ — โทนสีน้ำเงินแซฟไฟร์ `#2563eb`)

  * `Contactdashboard.html` → `v1.0.15` (กลุ่มโรคติดเชื้อจากการสัมผัส — โทนสีทองอำพันเข้ม `#b45309`)

  * `STIdashboard.html` → `v1.0.15` (กลุ่มโรคติดต่อทางเพศสัมพันธ์ — โทนสีม่วงไวโอเล็ต `#7c3aed`)

  * `CNSdashboard.html` → `v1.0.15` (กลุ่มโรคติดเชื้อระบบประสาทส่วนกลาง — โทนสีชมพูกุหลาบ `#db2777`)

  * `Syndromicdashboard.html` → `v1.0.15` (การเฝ้าระวังกลุ่มอาการและโรคเฝ้าระวังอื่นๆ — โทนสีทองอำพัน `#ca8a04`)

  * **Shared Assets (`v2.15.46`):** `assets/geo/kalasin-geo.js`, `assets/js/portal-nav.js`, `assets/js/portal-summary.js`, `assets/css/surveillance-engine.css`, `assets/js/surveillance-engine.js`, `assets/js/ddc-groups-manifest.json`

## ภาพรวมสถาปัตยกรรมโปรเจค

โปรเจคนี้เป็นระบบ **Static HTML Dashboards + Shared Geo/Surveillance Engine + Python Auto-Sync Pipelines** สำหรับจังหวัดกาฬสินธุ์ เผยแพร่ผ่าน GitHub Pages (`https://zole3501-kls.github.io/MMR2/`)

### แนวคิดหลัก

1. **ไม่มี Backend / Database แยก**: ข้อมูลทั้งหมดถูกฝังเป็นตัวแปร JS (`const *_DATA = ...`) อยู่ในไฟล์ `.html` แต่ละระบบโดยตรง ขณะที่พิกัดภูมิศาสตร์ (`kalasin-geo.js`), เมนูนำทาง (`portal-nav.js`), สรุปยอดหน้าแรก (`portal-summary.js`) และโครงสร้าง CSS/JS ของระบบเฝ้าระวังโรค (`surveillance-engine.css` / `surveillance-engine.js`) แยกเป็นไฟล์กลางเพื่อลดความซ้ำซ้อน

2. **Python Standard Library ล้วน**: สคริปต์ sync ใช้แค่ standard library (`urllib`, `json`, `re`, `gzip`, `subprocess`, `http.cookiejar`, `statistics`, `concurrent.futures`) — ไม่มี `requirements.txt` หรือ `pyproject.toml`

3. **GitHub Actions อัตโนมัติทุกเช้า (เวลาไทย)**: ดึงข้อมูลจากต้นทาง → ตรวจสอบความถูกต้อง (cross-check) → เขียนทับเฉพาะบล็อกข้อมูลใน `.html` และอัปเดต `portal-summary.js` → `git commit` & `git push` กลับขึ้น `main`

4. **ข้อจำกัด IP ต้นทาง**: API ของ HDC (`api-hdc.moph.go.th`) บล็อก IP นอกประเทศไทย ดังนั้น workflow ของ HDC (`mmr2`, `pcv`, `epi`) ต้องรัน `vpn_connect.py` (OpenVPN ผ่าน VPNGate Thailand) ก่อนดึงข้อมูล ส่วน NHSO (`bicloud.nhso.go.th`) และ DDC (`dvis3.ddc.moph.go.th`) ไม่ต้องใช้ VPN

## แผนผังไฟล์ทั้งหมดใน Repository

| หมวด | ไฟล์ | หน้าที่หลัก | แหล่งข้อมูล / หมายเหตุ |
| ----- | ----- | ----- | ----- |
| **Portal / PWA** | `index.html` (`v2.4.0`) | หน้าหลักรวมลิงก์ทั้ง 13 แดชบอร์ด (4 วัคซีน + 9 กลุ่มโรค), ค้นหารายโรค, Dark Mode, ตาราง Sync | รองรับ PWA (`manifest.json`, `icon-192.png`, `icon-512.png`) + โมดอลแนะนำการรันครั้งแรก |
| **Shared Assets** | `assets/geo/kalasin-geo.js` | พิกัดขอบเขต 18 อำเภอ / 134 ตำบล และประชากรฐาน `KALASIN_POP` / `KALASIN_TAMBON_POP` | สร้างจาก `--migrate-phase1` ใช้ร่วมกันทั้ง 13 แดชบอร์ด |
|  | `assets/js/portal-nav.js` | เมนูนำทางกลาง (`KALASIN_PORTAL_REGISTRY`) ครบ 4 วัคซีน + 9 กลุ่มโรค | เปลี่ยนสีป้าย Dropdown ตามกลุ่มโรคที่เปิดอยู่โดยอัตโนมัติ |
|  | `assets/js/portal-summary.js` | ดึงยอดผู้ป่วย อัตราป่วย โรคเด่น และความครอบคลุมวัคซีนล่าสุดไปแสดงบนการ์ดใน `index.html` | อัปเดตอัตโนมัติทุกครั้งที่รัน `sync_vpd_ddc.py` |
|  | `assets/css/surveillance-engine.css` | สไตล์กลางของแดชบอร์ดเฝ้าระวังโรคทั้ง 9 กลุ่ม (แผนที่, กราฟ, ตารางพาสเทล, โมดอลผู้บริหาร/หมู่บ้าน) | สกัดจาก `VPDdashboard.html` ด้วย `--migrate-phase2` |
|  | `assets/js/surveillance-engine.js` (`v2.15.7`) | Engine JS กลางของแดชบอร์ดเฝ้าระวังโรคทั้ง 9 กลุ่ม + โมดอลเจาะลึกครบ 4 การ์ด + โปสเตอร์/PNG เต็มหน้า + พิมพ์ A4 สี | ใช้ร่วมกันทั้ง 9 กลุ่มโรค ลดโค้ดซ้ำซ้อนกว่า 2.5 MB |
| **Vaccine (4)** | `dashboard.html` + `sync_hdc_mmr2.py` | ความครอบคลุมวัคซีน MMR2 (รายงาน 2.1) + เชื่อมผู้ป่วยหัด/หัดเยอรมัน/คางทูม (`MMR2_VPD_REF`) | HDC API (`71e49e4b61aafee17761601c506d5f85`) |
|  | `PCVdashboard.html` + `sync_hdc_pcv.py` | ความครอบคลุมวัคซีน PCV 2/4 เดือน + Drop-off Rate 2→4ด. | HDC API (`c88658f4d09acb8c76e6c06ffb58ebaf`) |
|  | `EPIdashboard.html` + `sync_hdc_epi.py` | ความครอบคลุมวัคซีนพื้นฐาน EPI 22 เข็ม + R-Score + `EPI_VPD_REF` | HDC API รายงาน 1.1 + 2.1 แบบขนาน |
|  | `Fludashboard.html` + `sync_nhso_flu.py` | วัคซีนไข้หวัดใหญ่ตามฤดูกาล 7 กลุ่มเสี่ยง แยก 18 เครือข่าย + `FLU_VPD_REF` | สปสช. Tableau (`bicloud.nhso.go.th`) |
| **Surveillance (9)** | `VPDdashboard.html` (`v2.5.21`) | 1. กลุ่มโรคติดเชื้อที่ป้องกันได้ด้วยวัคซีน (12 โรคหลัก + 3 โรคเปรียบเทียบ) | ต้นแบบหลัก · เชื่อม `VPD_VAC_REF` รายปี (`byYear`) |
|  | `Vectordashboard.html` (`v1.0.7`) | 2. กลุ่มโรคติดเชื้อที่นำโดยแมลง (ไข้เด็งกี DF, ไข้เลือดออก DHF/DSS, ชิคุนกุนยา, ซิกา, มาลาเรีย, สครับไทฟัส ฯลฯ) | DDC Tableau DVIS3 + เมทริกซ์ระบาดวิทยา 4 โซน SRRT |
|  | `Zoonosisdashboard.html` (`v1.0.7`) | 3. กลุ่มโรคติดต่อจากสัตว์สู่คน (ฉี่หนู, ไข้หูดับ S. suis, พิษสุนัขบ้า, แอนแทรกซ์, บรูเซลโลสิส ฯลฯ) | DDC Tableau DVIS3 + มาตรการ One Health |
|  | `FoodWaterdashboard.html` (`v1.0.7`) | 4. กลุ่มโรคระบบทางเดินอาหารและน้ำ (อาหารเป็นพิษ, อหิวาต์, บิด, ไทฟอยด์, พยาธิใบไม้ตับ, เห็ดพิษ, HAV/HEV) | DDC Tableau DVIS3 + สุขาภิบาลอาหารและน้ำ |
|  | `Respdashboard.html` (`v1.0.7`) | 5. กลุ่มโรคติดเชื้อระบบทางเดินหายใจ (ไข้หวัดใหญ่, ปอดอักเสบ, COVID-19/MIS-C, RSV, ไข้ดำแดง, ลีเจียนแนร์) | DDC Tableau DVIS3 + เฝ้าระวังคลัสเตอร์ 608 |
|  | `Contactdashboard.html` (`v1.0.7`) | 6. กลุ่มโรคติดเชื้อจากการสัมผัส (มือเท้าปาก HFMD, เมลิออยโดสิส/ไข้ดิน, เอนเทอโรไวรัส, โรคเรื้อน ฯลฯ) | DDC Tableau DVIS3 (`sheet29` + `v/1`) |
|  | `STIdashboard.html` (`v1.0.7`) | 7. กลุ่มโรคติดต่อทางเพศสัมพันธ์ (ซิฟิลิส, หนองใน, หนองในเทียม, เริม, หูด, LGV, ตับอักเสบ B/C/D) | DDC Tableau DVIS3 + คัดกรอง ANC/เยาวชน |
|  | `CNSdashboard.html` (`v1.0.7`) | 8. กลุ่มโรคติดเชื้อระบบประสาทส่วนกลาง (ไข้กาฬหลังแอ่น, ไข้สมองอักเสบ, เยื่อหุ้มสมองอักเสบ) | DDC Tableau DVIS3 (`sheet29` + `v/1`) |
|  | `Syndromicdashboard.html` (`v1.0.7`) | 9. การเฝ้าระวังกลุ่มอาการและโรคเฝ้าระวังอื่นๆ ทั้งหมดใน DVIS3 (อุจจาระร่วงเฉียบพลัน, ตาแดงไวรัส, FUO ฯลฯ) | DDC Tableau DVIS3 (Dynamic Catch-All 100%) |
|  | `sync_vpd_ddc.py` (`v2.15.7`) | สคริปต์หลักรวมทั้งโหมดอัปเกรด UI ออฟไลน์ (`--patch-ui-only`) และซิงก์ข้อมูลจริงครบ 9 กลุ่มโรค (`--sync-all-groups`) | พร้อมสำหรับ GitHub Actions รอบ 08:45 น. 100% |
| **Network/Docs** | `hdc_http.py`, `vpn_connect.py`, `DEVELOPMENT.md` | HTTP retry helper สำหรับ HDC, สคริปต์ต่อ OpenVPN Thailand และเอกสารส่งต่องานกลาง | อัปเดตทุกครั้งที่มีการพัฒนาต่อ |

## ตารางเวลา GitHub Actions (`.github/workflows/`)

*(ทุก workflow ใช้ `concurrency: group: kalasin-data-sync` และ `cancel-in-progress: false` เพื่อป้องกันการ push ชนกัน)*

| Workflow | เวลาไทย | Cron (UTC) | สคริปต์ | ใช้ VPN |
| ----- | ----- | ----- | ----- | ----- |
| `sync_vpd.yml` | 08:45 น. | `45 1 * * *` | `uv run sync_vpd_ddc.py --sync-all-groups` (ซิงก์ครบทั้ง 9 กลุ่มโรค + `portal-summary.js`) | ไม่ |
| `sync_mmr2.yml` | 09:00 น. | `0 2 * * *` | `sync_hdc_mmr2.py` → `sync_hdc_pcv.py` → `sync_hdc_epi.py` → `sync_vpd_ddc.py --vac-ref-only` | ใช่ |
| `sync_flu.yml` | 10:00 น. | `0 3 * * *` | `uv run sync_nhso_flu.py` → `sync_vpd_ddc.py --vac-ref-only` | ไม่ |
| `sync_pcv.yml` | Manual | `workflow_dispatch` | `uv run sync_hdc_pcv.py` | ใช่ |
| `sync_epi.yml` | Manual | `workflow_dispatch` | `uv run sync_hdc_epi.py` → `sync_vpd_ddc.py --vac-ref-only` | ใช่ |

## คำสั่งทดสอบในเครื่อง (ไม่ push ขึ้น GitHub)

* **อัปเกรด UI + Engine กลาง + สรุปยอดหน้าพอร์ทัลให้ครบทั้ง 9 แดชบอร์ดทันที (~1 วินาที ไม่ยิง API):**
  `uv run sync_vpd_ddc.py --patch-ui-only`

* **รันซิงก์ข้อมูลจริงจาก DDC Tableau DVIS3 ครบทั้ง 9 กลุ่มโรคโดยไม่ push อัตโนมัติ:**
  `$env:VPD_NO_PUSH="1"; uv run sync_vpd_ddc.py --sync-all-groups`

* **ซิงก์ข้อมูลเฉพาะกลุ่มโรคเดียว (เช่น `vector`, `zoonosis`, `resp`):**
  `$env:VPD_NO_PUSH="1"; uv run sync_vpd_ddc.py --group vector`

* **ทดสอบเปิดผ่าน Local HTTP Server (เหมือนสภาพแวดล้อมจริงบน GitHub Pages):**
  `uv run python -m http.server 8080`

## ประวัติการพัฒนา (Version Changelog)

### `[Project v2.15.46 | PC & Mobile Performance, Accessibility & Touch UX Optimization]` — 2026-12-23

* **สิ่งที่แก้ไข / เพิ่ม (ครบทั้ง 13 แดชบอร์ด + `index.html` + Shared Assets):**
  * **Image Asset Optimization (−86.9% payload):** ย่อรูป `assets/mascot-nurse.png` (`450.1 KB → 42.4 KB`), `assets/mascot-vial.png` (`402.8 KB → 58.5 KB`), และ `assets/moph-logo.png` (`71.9 KB → 20.7 KB`) เป็นความละเอียด `@3x` คมชัด พร้อมเพิ่ม `decoding="async"`, `loading="lazy"`, และ `width`/`height` ลด CLS
  * **JS Runtime & DOM Efficiency (`portal-nav.js` `v2.15.46`):** แคชหัวตารางใน `enhanceVaccineTablesOptA()` จาก `O(N×M)` DOM query เหลือ `O(1)` พร้อมทำเครื่องหมายแถวที่ประมวลผลแล้ว, กรอง `MutationObserver` เฉพาะโหนดโมดอลจริง, และรวมคิว `renderUnifiedTopChrome()` ด้วย `requestAnimationFrame`
  * **PC & Mobile UX + Accessibility:** ปลดล็อก pinch-to-zoom (`maximum-scale=5.0, viewport-fit=cover`) ครบทั้ง 13 แดชบอร์ด, เพิ่ม `preconnect`/`dns-prefetch` ไป `cdn.jsdelivr.net`, แยกเอฟเฟกต์ Hover Wiggle ให้อยู่ใน `@media (hover: hover) and (pointer: fine)` (มือถือใช้ `:active` ตอบสนองไวไม่ค้างสั่น + ลดการใช้ GPU โดยลบ `will-change` ถาวร), รองรับ `prefers-reduced-motion`, เพิ่ม `touch-action: manipulation`, `overscroll-behavior: contain`, `content-visibility: auto`, Sticky `thead th`, และตั้ง `font-size: 16px` บนช่องค้นหามือถือกัน iOS Safari auto-zoom
* **ไฟล์ที่เกี่ยวข้อง:** `assets/mascot-nurse.png`, `assets/mascot-vial.png`, `assets/moph-logo.png`, `assets/js/portal-nav.js`, `assets/js/surveillance-engine.js`, `sync_vpd_ddc.py`, `index.html` (`v2.5.6`), แดชบอร์ดทั้ง 13 หน้า, `DEVELOPMENT.md`

### `[Project v2.15.38–v2.15.45 | Universal Popup Copy-as-Image, Auto-Collapse Navigation, Mobile Hardening & Git/GitHub CI Cleanup]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม (ครบทั้ง 13 แดชบอร์ด + `index.html` + GitHub Actions & Sync Pipelines):**
  * **`v2.15.38–v2.15.40`:** จัดปุ่มเครื่องมือวิเคราะห์ให้อยู่กึ่งกลางทุกแดชบอร์ด, เปลี่ยนปุ่มเปรียบเทียบอำเภอและจำลองตามฉีดให้แสดงผลแบบ **Popup Modal** และเพิ่มปุ่ม **🖼️ คัดลอกรูปภาพ (`window.klsCopyModalAsImage`)** บนหน้าต่าง Popup ทุกหน้าของทั้ง 13 แดชบอร์ดและหน้าแรก `index.html` (`v2.5.5`)
  * **`v2.15.41–v2.15.43`:** ยุบแผงการ์ดเลือกกลุ่มโรค/วัคซีนด้านบนอัตโนมัติเมื่อเลือกกลุ่มเพื่อให้โรคย่อยเด่นชัดขึ้น, เพิ่มความเข้มของการ์ดโรคย่อยที่กำลังดู (`3px` border + `4px` ring), และเพิ่มการ์ด **`↩ ย้อนกลับเลือกกลุ่มโรค / วัคซีน`** (`#klsBackGroupBtn`) ขนาดใหญ่ตรงกลางใต้แถบเมนูเรียงตามยอดป่วยจริง
  * **`v2.15.44`:** ปรับปรุงการแสดงผลบนมือถือ (`390×844`) ครบทุกหน้า — ขยาย `.kls-act-sub` เต็มความกว้างไม่บีบปุ่มเครื่องมือ, รองรับการตัดบรรทัดป้ายไตรมาสใน `EPIdashboard.html`, และป้องกัน `<canvas>` กราฟล้นจอ
  * **`v2.15.45` (Code & GitHub Cleanup):**
    * รวมฟังก์ชันจัดการ Git ไว้ที่ `hdc_http.py` (`resolve_git_exe`, `clean_git_desktop_ini`, `ensure_git_identity`, `commit_and_push_paths`) ลบโค้ด `run_git()` ที่ซ้ำซ้อนในสคริปต์ซิงก์ทั้ง 5 ตัว และทำความสะอาดไฟล์ `desktop.ini` จาก Google Drive ใน `.git/` อัตโนมัติก่อนรัน Git
    * แก้โหมด `--vac-ref-only` ใน `sync_vpd_ddc.py` ให้ commit & push `VPDdashboard.html` และ `assets/js/portal-summary.js` กลับขึ้น GitHub หลังซิงก์วัคซีนเสร็จ (ขณะที่ `--patch-ui-only` ยังคงทำงานออฟไลน์ในเครื่อง 100%)
    * อัปเดต `.github/workflows/sync_vpd.yml` (`setup-uv@v5`, `python-version: "3.13"`, `Init Git`, `timeout-minutes: 30`, `TZ: Asia/Bangkok`) และ `sync_pcv.yml` (เพิ่ม `Sync VPD Ref`) พร้อมเพิ่ม `.gitattributes` ล็อกบรรทัดแบบ `LF` ป้องกันปัญหา CRLF/LF ชนกันระหว่าง Windows และ Ubuntu CI
    * ซิงก์ชุดอิโมจิทั้ง 65 โรคใน `assets/js/portal-nav.js` (`v2.15.45`) และ `index.html` (`v2.5.5`) ให้ตรงกับ `surveillance-engine.js` 100%
* **ไฟล์ที่เกี่ยวข้อง:** `hdc_http.py`, `sync_vpd_ddc.py`, `sync_hdc_mmr2.py`, `sync_hdc_pcv.py`, `sync_hdc_epi.py`, `sync_nhso_flu.py`, `.github/workflows/sync_vpd.yml`, `.github/workflows/sync_pcv.yml`, `.gitattributes`, `.gitignore`, `assets/js/portal-nav.js`, `index.html`, แดชบอร์ดทั้ง 13 หน้า, `DEVELOPMENT.md`

### `[Project v2.15.26–v2.15.37 | Option A No-Scroll Vaccine Tables & Distinct Dual-Tone Pastel Palette with Continuous Hover Wiggle]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม (ใน [portal-nav.js](assets/js/portal-nav.js) และ [index.html](index.html), ครบทั้ง 13 แดชบอร์ด):**
  * **`v2.15.26–v2.15.27`:** ตารางหน่วยบริการแดชบอร์ดวัคซีนแบบ **Option A** หัวตารางพาสเทลแถวเดียวไม่หักคำ, ป้ายย่อ `อบจ.` / `สสจ.`, ป้ายสี Heat-Cell `%`, บีบระยะให้ครบทั้ง **10 คอลัมน์ของ PCV** โดยไม่ต้องเลื่อนแนวนอน (`1318.4px <= 1330.4px`)
  * **`v2.15.28–v2.15.37`:** ชุดสีการ์ด **Dual-Tone Candy Pastel (~3.5×, 9 คู่สีแยกขาดไม่ซ้ำ)** + วงแสงพาสเทล `radial-gradient` + **ขอบสี `2px`** + เงาสีฟุ้ง + **เอฟเฟกต์ Hover ขยายใหญ่ขึ้นและสั่นไหวต่อเนื่อง (`klsCardHoverWiggle infinite`)** ครบทั้งหน้าแรก `index.html`, แผงการ์ดด้านบนของทั้ง 13 แดชบอร์ด, และการ์ดโรคย่อยทั้ง 9 กลุ่ม
* **ไฟล์ที่เกี่ยวข้อง:** `index.html`, `assets/js/portal-nav.js` (`v2.15.37`), `sync_vpd_ddc.py` (`v2.15.37`), แดชบอร์ดทั้ง 13 หน้า (cache-bust `?v=2.15.37`), `DEVELOPMENT.md`

### `[Project v2.15.22–v2.15.25 | Centered Option A Scope Bar, Bold KPI Cards, Dynamic #equityStatsBar & Cute Animated Icons]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม (ใน [portal-nav.js](assets/js/portal-nav.js), ใช้ร่วมกันทุกแดชบอร์ด):**
  * **`v2.15.22`:** จัดแถว `ไตรมาส / ตรวจราชการ` (ขยายใหญ่ `13.8px`) และแถว `เครื่องมือช่วยวิเคราะห์` ให้อยู่ **กึ่งกลางสมมาตร** พร้อมซ่อนแถวเมนู/ปีเดิม (`:not(.kls-nav-moved):not(.kls-year-hidden)`)
  * **`v2.15.23`:** อัปเกรดการ์ด **KPI 4 ใบ** ของแดชบอร์ดวัคซีนให้เด่นชัด (ขอบสี `2px`, ไล่เฉดพาสเทลเข้มขึ้น, เงายกมิติ, ตัวเลข `38px` โดยไม่กระทบสีสถานะของ 9 แดชบอร์ดโรค)
  * **`v2.15.24`:** จัดแถบ **`#equityStatsBar`** (`หน่วยบริการผ่าน 95%`, `อำเภอผ่าน 95%`, `มัธยฐาน`, `ช่วงต่ำสุด–สูงสุด`) ให้อยู่ **กึ่งกลาง** และใส่สีตามผลงานจริงอัตโนมัติ (เขียว/เหลือง/แดง/ฟ้า)
  * **`v2.15.25`:** เปลี่ยนไอคอนบนการ์ด KPI 4 ใบของแดชบอร์ดวัคซีนเป็น **อิโมจิน่ารักขยับได้** (`🎯` bob, `💉` wiggle, `🏆` pulse, `⏳` tilt) ในกรอบ squircle สีเข้าชุดกับการ์ด
* **ไฟล์ที่เกี่ยวข้อง:** `assets/js/portal-nav.js` (`v2.15.25`), `sync_vpd_ddc.py` (`v2.15.25`), แดชบอร์ดทั้ง 13 หน้า + `index.html` (cache-bust `?v=2.15.25`), `DEVELOPMENT.md`

### `[Project v2.15.21 | Option A Compact 2-Row Unified .scope-bar Across Vaccine Dashboards]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ปรับ **`.scope-bar`** ของแดชบอร์ดวัคซีน (`dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html`) เป็น **Option A — Compact 2-Row Unified Bar** ใน [portal-nav.js](assets/js/portal-nav.js) (`v2.15.21`):
    * รวม **`ไตรมาส`** และ **`ตรวจราชการ`** ไว้ในราง Segmented Pill Rail เดียวกัน (คั่นด้วยเส้นตั้งบางสีเทาอ่อน)
    * ย่อแถบสถานะ **`#ytdNoteBanner`** (`โหมดสะสม...`) ให้กะทัดรัดเป็นป้ายโค้งมนในกลุ่มแถวบน
    * จัดแถว **`เครื่องมือช่วยวิเคราะห์`** ชิดซ้าย และผลัก **`🔍 ค้นหาด่วน Ctrl+K`** เป็นช่องค้นหาชิดขวาอย่างสมดุล
* **ไฟล์ที่เกี่ยวข้อง:** `assets/js/portal-nav.js` (`v2.15.21`), `sync_vpd_ddc.py` (`v2.15.21`), แดชบอร์ดทั้ง 13 หน้า + `index.html` (cache-bust `?v=2.15.21`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบผ่าน `http://127.0.0.1:8765` (`dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html`, Desktop `1440×900` และ Mobile `390×844` — 0 JS console error, 0 horizontal overflow)

### `[Project v2.15.20 | Complete Matching Emojis Across All 13 Dashboards]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * อัปเกรด `LOCAL_DIS_EMOJI` ใน [sync_vpd_ddc.py](sync_vpd_ddc.py) (`v2.15.20`) ครบทั้ง **65 ชนิดโรค** ให้ตรงความหมายและแยกชัดไม่ซ้ำ (เช่น ปอดอักเสบ `🫁`, โควิด-19 `🦠`, RSV `🍼`, ลีเจียนแนร์ `🚿`, อีสุกอีใส `🫧`, คางทูม `🥴`, หัดเยอรมัน `🌺`, บาดทะยักทารก `👶`, ตับอักเสบซี `🧪`, ตับอักเสบอี `🧫`, อหิวาต์ `🚰`, บิดชิเกลลา `🧻`, ซิฟิลิส `🎗️`, เยื่อหุ้มสมองอักเสบ `🤕`, ไข้เอนเทอโรไวรัส `🥵`)
  * ตกแต่งหัวตาราง `#dataTable` ของ **9 แดชบอร์ดโรค** (`📍 อำเภอ / ตำบล`, `🏘️ ตำบลที่พบโรค`, `🤒 ผู้ป่วย (ราย)`, `📈 อัตราป่วย/แสน`, `🥧 สัดส่วนจังหวัด`, `🕊️ เสียชีวิต (ราย)`), KPI ใบที่ 1 (`🤒`), และแถวสรุปท้ายตาราง (`📊`) พร้อมเก็บป้ายซ้ำซ้อนบนแถว `↳ ต.ไม่ระบุ`
  * เพิ่ม **`decoratePortalEmojis()`** ใน [portal-nav.js](assets/js/portal-nav.js) (`v2.15.20`) เติมชุดอิโมจิตรงความหมายให้หัวตารางและหัวข้อของ **4 แดชบอร์ดวัคซีน** (`dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`) แบบ idempotent (ไม่ซ้ำซ้อน) และจัดลำดับกฎ `% ผลงาน` ให้ใช้ `📈`
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.20`), `assets/js/portal-nav.js` (`v2.15.20`), `assets/js/surveillance-engine.js` (`v2.15.20`), แดชบอร์ดทั้ง 13 หน้า + `index.html` (cache-bust `?v=2.15.20`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบผ่านเบราว์เซอร์ที่ `http://127.0.0.1:8765` (`Respdashboard`, `VPDdashboard`, `dashboard`, `Fludashboard`, 0 JS console error, ไม่มีกล่องสี่เหลี่ยมขาด glyph หรืออิโมจิซ้ำ; ยังไม่ commit/push ขึ้น Git)

### `[Project v2.15.19 | Tambon Detail Popup Modal & Unified Clickable District/Tambon Names]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * เพิ่มหน้าต่างเด้งระดับตำบล **`window.openTambonDetailModal()`** ใช้โครงสร้างเดียวกับ **`#survExplorerModal`** (`openDeathsDetailModal()` / `openDistrictDetailModal()`) ครบทั้ง **9 แดชบอร์ดโรคติดต่อ**:
    1. **คลิกชื่ออำเภอ (`อ.xxx🔍`)** → เปิด `#survExplorerModal` รายละเอียดอำเภอ (พร้อมปุ่ม `🔎 ดูตำบล` เจาะต่อไปตำบลได้ทันที)
    2. **คลิกชื่อตำบล (`↳ ต.xxx🔍`)** → เปิด `#survExplorerModal` รายละเอียดตำบลแทน `#vpdVillageModal` เดิม แสดง **3 KPI**, **3 แท็บ** (`🏠 รายหมู่บ้าน` พร้อมปุ่ม `🗺️ ซูมพิกัด`, `🦠 จำแนกรายโรค`, `📅 เทียบรายปี`), ปุ่ม `⬅️ อ.xxx` ย้อนกลับไปอำเภอ, `🗺️ แผนที่` และ `📋 LINE`
    3. **เพิ่มเส้นประสีธีม + ไอคอน `🔍` จางๆ** ให้ทั้งชื่ออำเภอและชื่อตำบล เพื่อให้เห็นชัดเจนว่าคลิกได้
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.19`), `assets/js/surveillance-engine.js` (`v2.15.19`), แดชบอร์ดทั้ง 13 หน้า + `index.html` (cache-bust `?v=2.15.19`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** เปิด `http://127.0.0.1:8765/Respdashboard.html` ค้นหา `ร่องคำ` คลิกทั้ง `อ.ร่องคำ` และ `↳ ต.ร่องคำ` (ตรวจสอบแล้วที่ `1440×900`, 0 JS console error; ยังไม่ commit/push ขึ้น Git)

### `[Project v2.15.18 | Option C Compact Heat-Cell District Table & District Detail Popup Modal]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ปรับปรุงตารางรายอำเภอ (`#dataTable`) และแถบกรองด่วน (`#vpdTableQuickBar`) ใน [sync_vpd_ddc.py](sync_vpd_ddc.py) → [surveillance-engine.js](assets/js/surveillance-engine.js) ให้ครบทั้ง **9 แดชบอร์ดโรคติดต่อ**:
    1. **Compact Heat-Cell Table (แนวทาง C):** ปลดล็อก inner scrollbar บน Desktop (`1440×900`) ให้เห็นครบทั้ง **18–19 อำเภอ + แถวสรุปรวม (`#klsHeatFoot`)** ในหน้าจอเดียว, สีหัวตารางและแถบกรองเข้าชุดกับธีมกลุ่มโรคจริง, ป้ายอันดับ `🥇1`, `🥈2`, `🥉3`, `#4–#19`, ตัวนับจริงบนปุ่มกรอง, Heat-Cell ไล่เฉดความรุนแรงในคอลัมน์ผู้ป่วยและอัตราป่วย/แสน (ใส่ลูกน้ำหลักพันทั้งแถวอำเภอและตำบลย่อย เช่น `4,001.0`), หลอดความครอบคลุมตำบล, คอลัมน์เสียชีวิตซ่อน `0` เป็น `—` เพื่อให้ `🚨` เด่นชัด
    2. **ปุ่ม `🗺️ แผนที่` และ `📋 LINE` กะทัดรัดครบทุกอำเภอ:** แสดงครบทุกแถวไม่ซ้ำกัน (`copyKlsDistLine()`)
    3. **คลิกชื่ออำเภอเปิดหน้าต่างเด้ง (`window.openDistrictDetailModal()`):** ใช้โครงสร้างเดียวกับ `openDeathsDetailModal()` แสดง 3 KPI (ผู้ป่วย/อัตรา/YoY, ผู้เสียชีวิต/CFR, การกระจายพื้นที่), 3 แท็บ (`รายตำบล / หมู่บ้าน` พร้อมชิปหมู่บ้านกดซูมแผนที่ได้, `จำแนกรายโรค`, `เทียบรายปี`), ปุ่ม `🗺️ ดูบนแผนที่` และ `📋 คัดลอกส่ง LINE`
    4. **คงปุ่ม `+` / `−` ขยายตำบลในตารางไว้เหมือนเดิม** และรองรับมือถือ (`390×844`) ไร้ horizontal overflow
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.18`), `assets/js/surveillance-engine.js` (`v2.15.18`), แดชบอร์ดทั้ง 13 หน้า + `index.html` (cache-bust `?v=2.15.18`), `DEVELOPMENT.md`
* **Rollback Backup:** เก็บไฟล์ `v2.15.17` เดิมไว้ที่ scratch directory `rollback_v21517/` (ยังไม่ commit/push ขึ้น Git ตามคำขอผู้ใช้)

### `[Project v2.15.17 | Soft Pastel Tint 4/5-Col Sub-Disease Cards, Zero Left Stripe & Mascot Decorations Across All 9 Surveillance Dashboards]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ออกแบบแผงเลือกชนิดโรคย่อย (`#klsSubDisToolbar` + `#vpdPills` + `#extraPills`) ใน [sync_vpd_ddc.py](sync_vpd_ddc.py) (`v2.15.17`) → rebuild [surveillance-engine.js](assets/js/surveillance-engine.js) มีผลครบทั้ง **9 แดชบอร์ดโรคติดต่อ**:
    1. **กริด 4/5 คอลัมน์อัจฉริยะ (ไร้ช่องแหว่ง 100% ทุกแดชบอร์ด):**
       * `syndromic` (3 โรค) → **4×1** (`is-all` span 1)
       * `contact`, `cns` (4 โรค) → **5×1** (`is-all` span 1)
       * `resp`, `zoonosis` (6 โรค) → **4×2** (`is-all` span 2, การ์ดโรคย่อย `313.6 × 142.0px`, สัดส่วน `2.21 : 1`)
       * `vector` (9 โรค) → **5×2** (`is-all` span 1, ทุกใบ `248.5 × 149.3px`, สัดส่วน `1.66 : 1`)
       * `food`, `sti` (10 โรค) → **4×3** (`is-all` span 2)
       * `vpd` (12 โรค) → **5×3** (`is-all` span 3, การ์ดโรคย่อย `248.5 × 142–145px`, สัดส่วน `~1.73 : 1`)
    2. **สไตล์ Soft Pastel Tint Surface แยกโทนสีชัด (ไร้แถบซ้ายแข็ง):** พื้นหลังไล่เฉดพาสเทล 4–9% ต่อการ์ดตามชุดสีแยกโทนชัด, ขอบบางสีเข้ากัน, เงาละมุน, การ์ดปลอดโรค (0 ราย) เป็นโทนมิ้นต์พาสเทล พร้อมป้าย `✓ กำลังดู` เมื่อคลิกเลือก
    3. **ตกแต่งน่ารัก & ชัดเจน:** ป้ายมาสคอต `assets/mascot-vial.png` ข้างหัวข้อ, น้องพยาบาล `assets/mascot-nurse.png` แอบโผล่บนการ์ดสรุปรวม, เหรียญอันดับ `🥇 #1` `🥈 #2` `🥉 #3`, ป้าย `🌿 ปลอดโรค`, และแอนิเมชันไอคอนกระดิกเมื่อชี้เมาส์
    4. **Mobile (`390×844`):** กริด 2 คอลัมน์, ย้ายป้ายอันดับไปมุมขวาบนเพื่อให้ชื่อโรคภาษาไทยแสดงเต็มบรรทัดสวยงาม, การ์ดสรุปรวมจัดวางตัวเลขและป้ายอัตราป่วยไม่ซ้อนทับกัน
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.17`), `assets/js/surveillance-engine.js` (`v2.15.17`), `VPDdashboard.html` (`v2.5.29`), กลุ่มโรคที่ 2–9 ทั้ง 8 ไฟล์ (`v1.0.15`), `dashboard.html` / `PCVdashboard.html` / `EPIdashboard.html` / `Fludashboard.html` / `index.html` (cache-bust `?v=2.15.17`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วเปิดทดสอบผ่าน `http://127.0.0.1:8765` (ยังไม่ commit/push ขึ้น GitHub ตามคำขอผู้ใช้)

### `[index.html v2.5.4 | Separate Executive Summary Modals for Vaccines & Surveillance]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * แยกปุ่มและหน้าต่าง **สรุปข้อมูลสำหรับผู้บริหาร** ออกเป็น 2 เมนูอิสระใน [index.html](index.html) (`v2.5.4`) รองรับทั้งการคัดลอกสรุปส่ง LINE และการพิมพ์รายงาน A4 / PDF (`body.printing-portal-exec`):
    1. **`📑 สรุปผู้บริหาร (วัคซีน)` (`#openVacExecBtn` → `#vacExecModal`):**
       * 4 KPI สรุป (`4 ระบบ`, `2 / 4 ผ่านเป้า ≥95%`, ค่าเฉลี่ย `73.3%`, `2 ระบบ ต่ำกว่าเกณฑ์/กำลังเก็บ`)
       * กราฟแท่งแนวนอนเปรียบเทียบความครอบคลุมทั้ง 4 ระบบพร้อมเส้นเป้าสีแดง `95%`
       * ตารางสรุปรายระบบวัคซีนพร้อมส่วนต่างเทียบเป้า 95%, ป้ายสถานะ และลิงก์ `เปิดดู ↗`
    2. **`📑 สรุปผู้บริหาร (9 กลุ่มโรค)` (`#openSurvExecBtn` → `#survExecModal`):**
       * 4 KPI สรุป (`26,992 ราย ▼-21.8% เทียบปี 2568`, ผู้เสียชีวิตสะสม `6 ราย CFR 0.022%`, อัตราป่วยเฉลี่ย `221.5 /แสน`, `9 / 9 กลุ่ม มีผู้เสียชีวิต 3 กลุ่ม`)
       * การ์ด Insight 3 ช่อง (3 กลุ่มโรคพบสูงสุด, แนวโน้มเพิ่มขึ้นสูงสุด YoY: `โรคติดเชื้อจากการสัมผัส ▲+87.5%`, กลุ่มที่พบผู้เสียชีวิต: `ทางเดินหายใจ 1 / สัมผัส 2 / สัตว์สู่คน 3`)
       * กราฟจัดอันดับผู้ป่วยครบทั้ง 9 กลุ่มโรค (`#1–#9`) พร้อมสัดส่วน `%` และอัตราเปลี่ยนแปลงเทียบปี 2568
* **วิธีทดสอบ:** เปิด `http://127.0.0.1:8765/index.html` แล้วกดทดสอบเปิดทั้ง `#vacExecModal` และ `#survExecModal` (ตรวจสอบผ่านเบราว์เซอร์ที่ 1440×900, 0 JS console error; ยังไม่ commit/push ขึ้น GitHub ตามคำขอผู้ใช้)

### `[index.html v2.5.3 | Mascots, Soft Pastel Ambient Glow & Playful Micro-Interactions]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ตกแต่งหน้าแรก [index.html](index.html) (`v2.5.3`) ด้วยมาสคอต `assets/mascot-vial.png` และ `assets/mascot-nurse.png` (Floating greeting chips คู่หัวข้อส่วนวัคซีนและส่วน 9 กลุ่มโรค, น้องพยาบาลแอบโผล่บนการ์ดสรุปรวมใบที่ 10), พื้นหลังไล่เฉดพาสเทลละมุน, แอนิเมชันกระดิกเมื่อชี้เมาส์ และแถบริบบิ้นข้อความด้านล่าง
* **ไฟล์ที่เกี่ยวข้อง:** `index.html` (`v2.5.3`)

### `[Project v2.15.16 | Balanced 5×2 Soft Pastel Tint Cards & Zero-Left-Stripe Design]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ปรับการ์ด **เฝ้าระวังโรคติดต่อ (9 กลุ่มโรค)** ใน [index.html](index.html) (`v2.5.2`) และ [portal-nav.js](assets/js/portal-nav.js) (มีผลครบทั้ง 13 แดชบอร์ด):
    * **Desktop:** กริด **5 คอลัมน์ × 2 แถว** (9 กลุ่มโรค + การ์ดสรุปรวม `รวมทั้ง 9 กลุ่มโรค` ใบที่ 10 พร้อม Stacked Color Bar) ขนาดจริง `256 × 142px` (**สัดส่วน `1.80 : 1`** ไม่มีช่องว่างกลางการ์ดและไม่มีช่องแหว่งท้ายแถว)
    * **Mobile (`390×844`):** กริด **2 คอลัมน์ × 5 แถว** สมดุลลงตัว (`171.6 × 135.6px`, horizontal overflow = `0`)
    * **สไตล์สี:** พื้นหลังไล่เฉด **Soft Pastel Tint (6–10%)** ทั่วทั้งใบ, **ตัดแถบเส้นซ้ายแข็งออกทั้งหมด**, ใช้ขอบบางสีเข้ากัน + เงาละมุน, ไอคอนบนกล่องสีขาวนูน, ป้ายอันดับ `#1–#9` และป้ายอัตราป่วย/แสนพื้นขาวอ่านชัดเจน
  * ปรับการ์ด **ความครอบคลุมวัคซีน (4 ระบบ)** ให้เป็นสไตล์ **Soft Pastel Tint** ชุดเดียวกัน (`322.5 × 144px`, สัดส่วน `2.24 : 1`) พร้อมป้ายสถานะสีทึบเด่นชัด (`✓ ผ่าน 95%` / `เป้า 95%`) และวงแหวน SVG บนพื้นวงกลมสีขาว

### `[Project v2.15.15 | Unified Chrome Across All 13 Dashboards, Vaccines-First SVG Ring Cards, Integrated Action Bar, Clickable Deaths Modal & No Auto-Scroll]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม (ครบทั้ง 7 ข้อตามความต้องการผู้ใช้):**
  1. **แถบหัวบนสีขาว 2 ชั้นมาตรฐานเดียวครบทั้ง 13 แดชบอร์ด (`assets/js/portal-nav.js` `v2.15.15`):** ขยายจาก 9 หน้าโรคติดต่อให้ครอบคลุมทั้ง 4 หน้าวัคซีน (`dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`) พร้อมซิงก์ปุ่มเลือกปี พ.ศ. สดกับ `#yearPills` / `#fluSeasonYear` ของทุกหน้า
  2. **หน้าหลักนำความครอบคลุมวัคซีน 4 ระบบขึ้นก่อน (`index.html` `v2.5.1`):** เปลี่ยนค่าเริ่มต้นเป็นแท็บ `หน้าหลัก` แสดงกลุ่มวัคซีน (4 ระบบ) ด้านบนสุด และกลุ่มเฝ้าระวังโรคติดต่อ (9 กลุ่มโรค) ด้านล่าง พร้อมออกแบบการ์ดวัคซีนใหม่เป็น **วงแหวน SVG Progress Ring** ขนาดกะทัดรัดสมดุลพร้อมป้ายสถานะ `✓ ผ่าน 95%` / `เป้า 95%`
  3. **ตัดการเด้งเลื่อนลงแผนที่เมื่อคลิกเลือกโรคย่อย (`surveillance-engine.js`):** ลบ `mapCard.scrollIntoView(...)` ออกจาก `window.selectDisease()` ทำให้คลิกเลือกไข้เลือดออก ไข้หวัดใหญ่ หรือโรคใดๆ แล้วอัปเดตข้อมูลอยู่กับที่ทันที
  4. **การ์ด `ผู้เสียชีวิต (ราย)` คลิกดูรายละเอียดได้ (`window.openDeathsDetailModal()`):** กดได้ทั้งการ์ด KPI ใบที่ 2 เปิดโมดอลแสดง 3 KPI (ยอดเสียชีวิต/YoY, CFR %, จำนวนอำเภอ/ตำบล) พร้อม 3 แท็บ (`รายอำเภอ / ตำบล`, `จำแนกรายโรค`, `เทียบรายปี`) และปุ่มคัดลอกสรุปส่ง LINE
  5. **แถบเมนูแถวที่ 2 เด่นชัดสวยงาม:** ปรับกลุ่มแท็บเป็น **Segmented Pill Rail** พื้น `#eef2f7` มีแท็บ active สีขาวนูนพร้อมเงาชัดเจน ปุ่ม `🔥 เรียงตามยอดป่วยจริง` ไล่เฉดส้ม-ชมพูเด่นชัด และปุ่มควบคุม/ช่องค้นหาขอบคมชัดมีมิติ
  6. **ตัดแบนเนอร์หัวสีเดิม (ภาพที่ 3) ออกครบทั้ง 13 แดชบอร์ด:** ซ่อน `.dashboard-container > .header` ด้วย CSS เพื่อไม่ให้ซ้ำซ้อนกับแถบหัวบนสีขาวมาตรฐานใหม่ (คง element ใน DOM เพื่อความเข้ากันได้ของ JS)
  7. **รวมชุดปุ่มส่งออก/สรุป (ภาพที่ 4) เข้ามาไว้ในแถบเมนูแถวที่ 2:** แสดงป้ายชื่อแดชบอร์ดที่กำลังเปิด (พร้อมสีธีมกลุ่มและข้อมูลบริบทล่าสุด) คู่กับชุดปุ่มสีสด (`สรุปข้อมูลผู้บริหาร`, `การ์ดปลอดโรค`, `คัดลอกสรุปส่ง LINE`, `พิมพ์รายงาน / PDF`, `ดาวน์โหลดตาราง CSV`) ด้านขวา เชื่อมต่อตรงเข้าฟังก์ชันเดิมของทั้ง 13 แดชบอร์ด
* **ไฟล์ที่เกี่ยวข้อง:** `index.html` (`v2.5.1`), `assets/js/portal-nav.js` (`v2.15.15`), `assets/js/portal-summary.js`, `assets/js/surveillance-engine.js` (`v2.15.15`), `sync_vpd_ddc.py` (`v2.15.15`), แดชบอร์ดโรคติดต่อทั้ง 9 ไฟล์ (`VPD v2.5.28`, กลุ่มโรคที่ 2–9 `v1.0.14`), 4 ไฟล์วัคซีน (cache-bust `?v=2.15.15`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วเปิดทดสอบผ่าน Local Server (`http://127.0.0.1:8765`) ทั้ง Desktop และ Mobile (ยังไม่ commit/push ขึ้น GitHub ตามคำขอผู้ใช้)

### `[Project v2.15.14 | Clean Modern White Header, Multi-Year Selector & Redesigned 9-Group Card Graphics]` — 2026-12-22

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ปรับโฉมกราฟิกแดชบอร์ดทั้งหน้าพอร์ทัลหลัก (`index.html` `v2.5.0`) และส่วนหัว/แถบนำทางกลาง (`assets/js/portal-nav.js` `v2.15.14`) ให้ตรงตามภาพต้นแบบ:
    1. **แถบหัวบนสีขาวสะอาด 2 ชั้น (Full-Width Clean Chrome):** โลโก้กระทรวงสาธารณสุข + `ระบบเฝ้าระวังโรคติดต่อ / Infectious of Disease Control`, กล่องเลือกปี พ.ศ. ลอยตรงกลาง (`พ.ศ. 2568`, `✓ พ.ศ. 2569` สีส้มสด, `🔒 พ.ศ. 2570 ยังไม่มีข้อมูล`) เชื่อมต่อสลับปีได้จริงทั้งในหน้าแรกและทุกแดชบอร์ดโรค, ป้าย `ข้อมูลอัปเดตล่าสุด: พ.ศ. 2569`, ปุ่มกระดิ่งแจ้งเตือน และปุ่มตั้งค่า/ส่งออกรายงาน
    2. **แถบเมนูและตัวกรองแถวที่ 2:** แท็บ `หน้าหลัก`, `กลุ่มโรค (9)`, `วัคซีน (4)`, `ทั้งหมด (13)` สไตล์ปุ่มแบนโปร่งสะอาด คู่กับปุ่มไล่เฉดส้ม-ชมพู `🔥 เรียงตามยอดป่วยจริง`, `⇅ เรียงผู้ป่วยมาก → น้อย`, ช่องค้นหามุมโค้ง `🔍 ค้นหาโรค...`, และ `⊟ แสดงผลแบบย่อ`
    3. **การ์ด 9 กลุ่มโรค (กริด 3×3 บนพื้นหลัง `#f7f9fc`):** แถบสีโค้งด้านซ้าย + กล่องไอคอนพาสเทล 48×48px เคียงชื่อกลุ่มโรคและตัวเลขใหญ่สีประจำกลุ่ม + อัตราป่วยต่อแสนชิดขวาในบรรทัดเดียวกัน + หลอดสัดส่วนไล่เฉด + บรรทัดโรคเด่นด้านล่าง และปรับสูตรคำนวณ `อัตราเฉลี่ย` ให้เป็นค่าเฉลี่ยอัตราป่วยจริงของทั้ง 9 กลุ่มโรค (`221.5 /แสน` ปี 2569)
    4. **อัปเกรด `portal-summary.js` เป็นข้อมูลหลายปี (`byYear`) + ดึงค่าวัคซีน `PCV`:** รองรับการสลับดูข้อมูลปี 2568 / 2569 บนการ์ดได้ทันที และแสดงร้อยละความครอบคลุมจริงครบทั้ง 4 ระบบวัคซีน (MMR2, PCV, EPI, Flu)
    5. **แก้ไขบั๊กธีมและหัวข้อในแดชบอร์ดกลุ่มโรคที่ 2–9 (`sync_vpd_ddc.py`):** แก้ CSS selector `.header` และข้อความ `<h1>` ให้ทุกกลุ่มโรคแสดงสีธีมและชื่อกลุ่มโรคตรงตามจริง พร้อมซ่อนป้ายหัวข้อซ้ำซ้อนและปรับปุ่มลอย `ค้นหาด่วน` ไม่ให้บังการ์ดด้านล่าง
* **ไฟล์ที่เกี่ยวข้อง:** `index.html` (`v2.5.0`), `assets/js/portal-nav.js` (`v2.15.14`), `assets/js/portal-summary.js`, `assets/css/surveillance-engine.css`, `assets/js/surveillance-engine.js` (`v2.15.14`), `sync_vpd_ddc.py` (`v2.15.14`), แดชบอร์ดโรคติดต่อทั้ง 9 ไฟล์ (`VPD v2.5.27`, กลุ่มโรคที่ 2–9 `v1.0.13`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วเปิด `index.html`, `Respdashboard.html`, `VPDdashboard.html`, `dashboard.html` ผ่าน `uv run python -m http.server 8080` ทดสอบทั้งหน้าจอ Desktop (1440×900) และ Mobile (390×844) (ยังไม่ commit/push ขึ้น GitHub ตามคำขอผู้ใช้)

### `[Project v2.15.7 | Complete 4-Card Drill-Down Explorer Modals (Outbreak Watch & High-Risk Age Alert)]` — 2026-12-21

* **สิ่งที่แก้ไข / เพิ่ม:**
  * เพิ่มหน้าต่างคลิกดูรายละเอียดเชิงลึก (`#survExplorerModal`) ให้กับอีก 2 เมนูใน **ศูนย์เฝ้าระวังโรคเชิงรุก (`#proactiveSurveillanceHub`)** ทำให้ครบทั้ง 4 การ์ดในทุกแดชบอร์ดและทุกโรคย่อย:
    1. **`🚨 เตือนภัยเกินค่ามัธยฐาน (Outbreak Watch)` → `window.openOutbreakWatchModal()`:** คลิกได้ที่หัวข้อการ์ด ป้ายมุมขวา ตัวเลขหลัก หรือปุ่ม `📋 ดูรายละเอียดรายสัปดาห์ / ทุกโรค →` แสดง KPI 3 ช่อง (สัปดาห์ล่าสุดเทียบมัธยฐาน, จำนวนสัปดาห์ที่เกินเกณฑ์ในปีนั้น, สัปดาห์พีคสุด) พร้อมแท็บสลับดู `เฉพาะสัปดาห์ที่เกินมัธยฐาน`, `ดูครบทุกสัปดาห์ (W1–W52)` และ `เทียบทุกโรคย่อยในกลุ่ม` (กดสลับโรคได้ในคลิกเดียว) และปุ่มคัดลอกส่ง LINE
    2. **`👶 กลุ่มอายุเสี่ยงสูงสุด (High-Risk Age Alert)` → `window.openAgeAlertModal()`:** คลิกได้ที่หัวข้อการ์ด ป้ายมุมขวา หลอดช่วงอายุ หรือปุ่ม `📋 ดูรายละเอียดครบทั้ง 10 ช่วงวัย →` แสดง KPI สรุป 3 กลุ่มวัยหลัก (`เด็ก 0–14 ปี`, `วัยทำงาน 15–59 ปี`, `ผู้สูงอายุ 608 (60+ ปี)`), ปุ่มสลับเรียงตามผู้ป่วยสูงสุดหรือเรียงตามช่วงอายุ, อัตราป่วยจำเพาะวัยโดยประมาณ, ข้อแนะนำการเฝ้าระวังรายวัย และปุ่มคัดลอกส่ง LINE
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.7`), `assets/js/surveillance-engine.js` (`v2.15.7`), `VPDdashboard.html` (`v2.5.21`), แดชบอร์ดกลุ่มโรคที่ 2–9 ทั้ง 8 ไฟล์ (`v1.0.7`), `assets/js/portal-summary.js`, `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วคลิกทดสอบทั้ง 4 การ์ดในส่วนศูนย์เฝ้าระวังโรคเชิงรุก

### `[Project v2.15.6 | Standardized Year Line Colors Across All Dashboards (2569=Red, 2568=Blue)]` — 2026-12-21

* **สิ่งที่แก้ไข / เพิ่ม:**
  * เพิ่มฟังก์ชัน `getLockedYearStyle(yrStr)` ล็อกสีประจำปี พ.ศ. ให้เป็นมาตรฐานเดียวกันในทุกแดชบอร์ดและทุกโรคย่อย (แก้ปัญหาในหน้าธีมสีน้ำเงิน เช่น `Respdashboard.html` ที่เส้นปี 2569 เคยเป็นสีน้ำเงินซ้ำกับปี 2568):
    * **ปี พ.ศ. 2569:** ล็อกเป็น **สีแดงสด (`#e11d48`)** เสมอ
    * **ปี พ.ศ. 2568:** ล็อกเป็น **สีฟ้าสด (`#0284c7`)** เสมอ (แม้เมื่อคลิกสลับปุ่มเลือกดูปี 2568 เป็นปีหลัก เส้นปี 2568 ก็ยังคงเป็นสีฟ้าคู่กับเส้นเทียบปี 2569 สีแดง)
    * **ค่ามัธยฐาน 5 ปีย้อนหลัง:** เส้นประสีเทาเข้ม (`#64748b`) พร้อมพื้นระบายสีเทาอ่อนโปร่งแสง
  * บังคับใช้มาตรฐานสีเดียวกันครบทั้งกราฟหน้าหลัก (`#weeklyChart` ทั้งโหมดรายสัปดาห์และสะสม) และกราฟในหน้าต่างสรุปผู้บริหาร (`#vpdExecEpiCanvas` -> รูปโปสเตอร์, ไฟล์ PNG และแผ่นรายงานพิมพ์สี A4)
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.6`), `assets/js/surveillance-engine.js` (`v2.15.6`), `VPDdashboard.html` (`v2.5.20`), แดชบอร์ดกลุ่มโรคที่ 2–9 (`v1.0.6`)
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วตรวจกราฟแนวโน้มรายสัปดาห์ใน `Respdashboard.html` และสลับปุ่มปี `2569` ↔ `2568`

### `[Project v2.15.5 | Full-Page Executive Poster/PNG, Comprehensive LINE SitRep, Full-Color A4 Print & Restored Daily Sync]` — 2026-12-21

* **สิ่งที่แก้ไข / เพิ่ม (ครบทั้ง 4 หัวข้อในเมนูสรุปข้อมูลผู้บริหาร + ไปป์ไลน์รายวัน):**
  * **[1.1 & 1.3] คัดลอกรูปโปสเตอร์ & ดาวน์โหลด PNG เต็มหน้า (`captureFullExecPosterBlob`):** ย้ายชุดกราฟทั้ง 4 ช่อง (`#vpdExecVisualSuite`) เข้าไว้ภายในกรอบ `#vpdExecPosterCapture` ปลดล็อก `max-height` / `overflow` ใน `onclone` และแปลง `<canvas>` สดทุกช่องเป็นภาพความละเอียดสูงระดับ **2x HD** ทำให้ได้ภาพโปสเตอร์ครบตั้งแต่แบนเนอร์หัวจรดท้ายพร้อมตั้งชื่อไฟล์ตามรหัสกลุ่มโรคอัตโนมัติ
  * **[1.2] คัดลอกสรุปส่ง LINE ฉบับผู้บริหาร (`copyLineSummary`):** สรุปสาระสำคัญครบทุกมิติ (ผู้ป่วย/อัตราป่วย/เทียบปีก่อน, เสียชีวิต/CFR, สัดส่วน IPD/OPD, เพศ, ขอบเขตอำเภอ/ตำบล, สัญญาณมัธยฐาน 5 ปี & Peak Week, โรคเด่นในกลุ่ม, Top 3 กลุ่มอายุเสี่ยง, คลัสเตอร์หมู่บ้าน, Top 5 อำเภอ, มาตรการควบคุมโรค/วัคซีน และลิงก์ตรงหน้าแดชบอร์ด)
  * **[1.4] ระบบพิมพ์รายงานผู้บริหาร A4 สีเต็มรูปแบบ (`printVpdExecSummary` / `#klsExecPrintSheet`):** แก้ปัญหากฎ `@media print` เดิมซ่อนโมดอลผู้บริหาร โดยสร้างแผ่นพิมพ์ A4 แนวตั้งเฉพาะกิจ (`-webkit-print-color-adjust: exact`) แสดงแบนเนอร์ไล่สีตามธีมกลุ่มโรค การ์ด KPI 4 สี กราฟความละเอียดสูง 2×2 ช่อง ตาราง Top 6 อำเภอ และข้อเสนอแนะเชิงปฏิบัติการสมดุลครบจบใน **1 หน้า A4**
  * **รวมไปป์ไลน์ดึงข้อมูลอัตโนมัติรายวัน (`VizQLClient` + `sync_all_or_group`)** กลับเข้าใน `sync_vpd_ddc.py` ครบถ้วน พร้อมใช้งานกับ GitHub Actions รอบ 08:45 น. ทันทีโดยไม่มีงานค้าง
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.5`), `assets/js/surveillance-engine.js` (`v2.15.5`), `VPDdashboard.html` (`v2.5.19`), แดชบอร์ดกลุ่มโรคที่ 2–9 (`v1.0.5`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วเปิด `📑 สรุปข้อมูลผู้บริหาร` ทดสอบปุ่ม `คัดลอก LINE`, `คัดลอกรูปโปสเตอร์`, `PNG` และ `พิมพ์`

### `[Project v2.15.4 | Executive Summary 10-Age-Group Bar Chart & IPD/OPD Severity Strip Fix]` — 2026-12-20

* **สิ่งที่แก้ไข / เพิ่ม:**
  * แก้ไขบั๊ก `ReferenceError: labels is not defined` ภายในฟังก์ชัน `drawExecAgeAndSeverity()` เดิมของโมดอล **สรุปข้อมูลผู้บริหาร (`#vpdExecModal`)** ซึ่งทำให้พื้นที่แคนวาสกราฟกลุ่มอายุและแถบความรุนแรงว่างเปล่า
  * เพิ่มฟังก์ชัน `window.renderExecAgeChartAndSeverity()` วาดกราฟแท่งผู้ป่วยตามกลุ่มอายุครบทั้ง 10 ช่วงวัย (`#vpdExecAgeCanvas`) เรียงลำดับจากวัยทารกถึงผู้สูงอายุอัตโนมัติ เน้นสีช่วงวัยที่เสี่ยงสูงสุดตามโทนสีประจำกลุ่มโรค พร้อมปลั๊กอินแสดง **จำนวนราย** และ **สัดส่วนร้อยละ (`%`)** เหนือแท่งกราฟทุกช่วงวัย (รองรับการพิมพ์ PDF และส่งออกภาพ PNG คมชัด)
  * อัปเกรดแถบสรุปความรุนแรงด้านล่างกราฟ (`#vpdExecSeverityStrip`) เป็นหลอดสัดส่วน 2 สี **ผู้ป่วยใน (IPD)** เทียบกับ **ผู้ป่วยนอก (OPD)** พร้อมแสดงร้อยละ สัดส่วนเพศชายต่อหญิง และอัตราป่วยตาย (`CFR %`) สำหรับกลุ่มโรคที่ 2–9 (หรือสถานะความครอบคลุมวัคซีนสำหรับหน้า VPD) และผูก Hook เข้ากับ `openVpdExecSummary` เพื่อให้รีเฟรชกราฟตรงตามโรคย่อยและปี พ.ศ. ที่เลือกทุกครั้ง
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.4`), `assets/js/surveillance-engine.js` (`v2.15.4`), `VPDdashboard.html` (`v2.5.18`), แดชบอร์ดกลุ่มโรคที่ 2–9 ทั้ง 8 ไฟล์ (`v1.0.4`), `assets/js/portal-summary.js`, `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วเปิดเมนู `📑 สรุปข้อมูลผู้บริหาร` ทดสอบทั้งภาพรวมกลุ่มโรคและเมื่อสลับเลือกโรคย่อย/ปี พ.ศ.

### `[Project v2.15.3 | Balanced 3-Row District Cards, 6×3 Exact Grid & 4-Tier Severity Colors]` — 2026-12-20

* **สิ่งที่แก้ไข / เพิ่ม:**
  * ปรับโครงสร้างการ์ดทั้ง 18 อำเภอในส่วนดัชนีการกระจายโรค/วัคซีน (`#gapGrid` -> `.gap-chip.kls-gc-v3`) และส่วนเลือกพื้นที่ด้านบน (`#districtGrid` -> `.district-card.kls-dc-v2`) เป็น **แนวตั้ง 3 แถวสมดุล**: แถวที่ 1 ชื่ออำเภอเต็มคำบรรทัดเดียว (`nowrap` ไม่ฉีกคำ เช่น *อ.กมลาไสย*, *อ.กุฉินารายณ์*) คู่ป้ายเทียบปีก่อน (`▲/▼`), แถวที่ 2 จำนวนผู้ป่วยคู่กับอัตราป่วยต่อแสนในระนาบเดียวกัน, และแถวที่ 3 แคปซูลสถานะเต็มความกว้าง `100%`
  * ปรับ Grid ของ `#districtGrid` และ `#gapGrid` เป็น **6 คอลัมน์ × 3 แถว** บนจอคอมพิวเตอร์, **3 × 6** บนแท็บเล็ต และ **2 × 9** บนมือถือ หาร 18 อำเภอลงตัวทุกขนาดหน้าจอ ไม่มีช่องว่างแหว่งท้ายตาราง
  * ปรับเกณฑ์สีการ์ดเป็น **4 ระดับความรุนแรงสมดุล** (`crit` แดงเร่งควบคุมพิเศษ, `warn` ส้มเฝ้าระวังปานกลาง, `low` เขียวพบประปรายควบคุมได้, `zero` เทามิ้นต์ปลอดโรค 0 ราย) ไม่ให้ขึ้นสีแดงเกือบทั้งจังหวัดในกลุ่มโรคที่พบบ่อย
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.3`), `assets/js/surveillance-engine.js` (`v2.15.3`), แดชบอร์ดทั้ง 9 กลุ่มโรค (`VPD v2.5.17`, กลุ่มโรคที่ 2–9 `v1.0.3`)
* **วิธีทดสอบ:** รัน `uv run sync_vpd_ddc.py --patch-ui-only` แล้วตรวจความสมดุลของตัวอักษรและกริด 6×3 ทั้งบนหน้าจอ PC และ Mobile

### `[Project v2.15.2 | Dynamic Sub-Disease Proactive Hub, Interactive Cluster/Spatial Modals, 3-Line Epi Curve & Attack-Rate Cards]` — 2026-12-20

* **สิ่งที่แก้ไข / เพิ่ม (ครบทั้ง 6 รายการ):**
  1. **Outbreak Watch ตรงตามโรคย่อยที่เลือก:** เมื่อเลือกโรคย่อย การ์ดที่ 1 จะคำนวณสัปดาห์ล่าสุดเทียบมัธยฐาน 5 ปี สัปดาห์ที่ระบาดสูงสุด (Peak Week) จำนวนสัปดาห์ที่เกินมัธยฐาน และแสดงชิปอำเภอที่พบผู้ป่วยโรคนั้นสูงสุดโดยตรง (พร้อมแก้บั๊ก apostrophe ในชื่อโรค เช่น `Leptospirosis, Wei's disease`)
  2. **High-Risk Age Alert & กราฟช่วงอายุดึงคีย์จริงจาก DVIS3:** แก้ปัญหาคีย์ช่วงอายุไม่ตรงกับ `AGE_ORDER` คงที่ โดยดึงและเรียงช่วงอายุตามตัวเลขจริงจาก `dis.age` ทำให้ทั้งการ์ดกลุ่มอายุเสี่ยงสูงสุดและกราฟแท่ง `#ageChart` แสดงผลตรงตามโรคย่อยที่เลือก 100%
  3. **โมดอลคลิกดูจุดคลัสเตอร์ทั้งหมด (`openAllClustersModal`):** คลิกป้ายจำนวนคลัสเตอร์ หัวข้อการ์ด หรือปุ่ม `📋 ดูครบทั้ง XX จุดคลัสเตอร์ →` เพื่อเปิดดูรายชื่อหมู่บ้านคลัสเตอร์ทั้งหมด กรองอำเภอ ค้นหา คัดลอกส่ง LINE และกดชี้จุดบนแผนที่ Spot Map ได้ทุกแถว
  4. **โมดอลคลิกดูการกระจายโรคเชิงพื้นที่รายอำเภอ (`openSpatialSpreadModal`):** คลิกดูรายละเอียดอำเภอเป้าหมายควบคุม อำเภอที่พบโรค หรือครบทั้ง 18 อำเภอ พร้อมรายชื่อตำบลที่พบสูงสุด 3 อันดับแรกในแต่ละอำเภอและปุ่มเจาะลึก
  5. **กราฟรายสัปดาห์ครบทั้ง 3 เส้นทุกโรค/ทุกแดชบอร์ด:** เติม `prevYearWeekly` จากข้อมูลปีก่อนหน้าในไฟล์อัตโนมัติ ปลดล็อกตัวกรอง `none:disease_gr:nk` บนชีต `v/1` และเพิ่มระบบคำนวณมัธยฐาน 5 ปีย้อนหลังจาก `sheet29` อัตโนมัติ พร้อมโหมดด่วน `--sync-medians-only`
  6. **การ์ดเลือกพื้นที่ 18 อำเภอแสดงอัตราป่วยต่อแสน:** เพิ่มอัตราป่วยต่อแสนประชากร จำนวนตำบลที่พบโรค และหลอดสัดส่วนอัตราป่วยบนการ์ดทั้ง 18 อำเภอและป้ายภาพรวมจังหวัด
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.2`), `assets/js/surveillance-engine.js` (`v2.15.2`), แดชบอร์ดทั้ง 9 กลุ่มโรค (`VPD v2.5.16`, กลุ่มโรคที่ 2–9 `v1.0.2`)

### `[Project v2.15.1 | Sub-Disease Pill Selector Fix & Non-VPD Spatial Epidemiological Matrix]` — 2026-12-20

* **สิ่งที่แก้ไข / เพิ่ม:**
  * แก้ไข `__adaptSurvMetaVar` ใน `surveillance-engine.js` ให้กำหนด `group = "vpd"` สำหรับโรคหลักในกลุ่มโรคที่ 2–9 เพื่อให้ `renderScopeBar()` และ `renderDiseaseBreakdown()` สร้างปุ่มเลือกโรคย่อย (`#vpdPills`) และกราฟแท่งเปรียบเทียบรายโรค (`#diseaseChart`) ครบทั้ง 62 โรคใน DVIS3 (พร้อมเพิ่มคำแปลภาษาไทยสำหรับชื่อโรคสะกดแบบอังกฤษ เช่น `Dengue haemorrhagic fever (DHF)` → `ไข้เลือดออก (DHF)` แยกจาก `ไข้เด็งกี (DF)` ชัดเจน)
  * ถอดข้อความและตัวชี้วัดวัคซีนออกจากกลุ่มโรคที่ 2–9 ทั้งหมด (คงไว้เฉพาะ `VPDdashboard.html`) และแทนที่ด้วย **ดัชนีการกระจายโรคระดับตำบล & แนวโน้มเทียบปีก่อน (Spatial Spread & YoY)**, **เมทริกซ์ 4 โซนจัดลำดับความสำคัญควบคุมโรค SRRT (`% ตำบลปลอดโรค vs อัตราป่วยต่อแสน`)** และ **มาตรการป้องกันควบคุมโรคหลักประจำกลุ่มโรค**
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.1`), `assets/js/surveillance-engine.js` (`v2.15.1`), แดชบอร์ดกลุ่มโรคที่ 2–9 (`v1.0.1`)

### `[Project v2.15.0 | Phase 2 Shared Surveillance Engine, 9-Group DVIS3 Dashboards & Portal v2.4.0]` — 2026-12-20

* **สิ่งที่แก้ไข / เพิ่ม (ครบทั้งงานที่ 1–4):**
  1. **[งานที่ 1 — `VPDdashboard.html` (`v2.5.15`) & สูตร `VPD_VAC_REF` รายปีตามทางเลือกที่ 2]:**
     * อัปเกรด `extract_vaccine_coverage_ref()` ใน `sync_vpd_ddc.py` ให้เก็บข้อมูลความครอบคลุมวัคซีนทุกปีไว้ใน `VPD_VAC_REF[key].byYear` (`"2568"`, `"2569"`, `"2570"`, ...) ครอบคลุม `mmr2`, `pcv`, `mmr`, `hbv3`, `dtp4`, `opv4`, `je2`, `hib3`, `rota`, `bcg` และ `flu`
     * ปีงบประมาณที่สิ้นสุดแล้วคำนวณครบ 4 ไตรมาส (`Q1–Q4` · ป้าย `"ครบ 4 ไตรมาส"`) ส่วนปีงบประมาณปัจจุบันที่ยังเดินไม่ครบปี อ่านเดือน/ปีจาก `datecom` แล้วรวมเฉพาะไตรมาสที่ถึงเกณฑ์จริง (`Q1`, `Q1–Q2`, `Q1–Q3`, `Q1–Q4`) โดยไม่นำเป้าหมายไตรมาสในอนาคตมาเป็นตัวหาร (พร้อม fallback เมื่อเป้าเป็น 0) และตั้งค่าระดับบนสุดเริ่มต้นตรงกับปีล่าสุดใน `VPD_DATA.years`
     * เพิ่ม `vpdVacSyncAndBadgePatch` (capture-phase click listener ก่อน `renderAll` + hook `renderAll`) ซิงก์ `VPD_VAC_REF` ตามปุ่มเลือกปี พ.ศ. อัตโนมัติ และปรับป้ายบนการ์ดทั้ง 18 อำเภอเป็น `"⚠️ วัคซีน XX.X%"` / `"✅ วัคซีน XX.X%"` พร้อม Tooltip ระบุชื่อวัคซีน ปีงบประมาณ และไตรมาสอ้างอิง
  2. **[งานที่ 2 — แยก Engine กลางเฟส 2 & โหมด `--discover-ddc-groups`]:**
     * เพิ่มโหมด `--migrate-phase2` (พร้อม `--dry-run` / `--rollback`) สกัด CSS และ JS ทั้งหมดของ `VPDdashboard.html` ออกเป็น `assets/css/surveillance-engine.css` และ `assets/js/surveillance-engine.js` พร้อมตัวแปลงกลุ่มโรคไดนามิก `__adaptSurvMetaVar` โดยใช้ `kalasin-geo.js` และ `portal-nav.js` ร่วมกัน
     * เพิ่มโหมด `--discover-ddc-groups` เชื่อมต่อ DDC Tableau DVIS3 (`sheet29` และ `v/1`) ดึงรายชื่อ `[none:disease_gr:nk]` และ `[none:disease:nk]` ทั้งประเทศและที่พบจริงใน จ.กาฬสินธุ์ แบบไดนามิก 100% บันทึกลง `assets/js/ddc-groups-manifest.json`
  3. **[งานที่ 3 — ขยายแดชบอร์ดเฝ้าระวังโรคครบทั้ง 9 กลุ่มโรค]:**
     * สร้างและรองรับการซิงก์อัตโนมัติครบทั้ง 9 แดชบอร์ด (`VPDdashboard.html`, `Vectordashboard.html`, `Zoonosisdashboard.html`, `FoodWaterdashboard.html`, `Respdashboard.html`, `Contactdashboard.html`, `STIdashboard.html`, `CNSdashboard.html`, `Syndromicdashboard.html`) แยกโทนสีประจำกลุ่มชัดเจน
  4. **[งานที่ 4 — อัปเดตพอร์ทัลกลาง `index.html` (`v2.4.0`), `portal-nav.js` & `portal-summary.js`]:**
     * อัปเดต `KALASIN_PORTAL_REGISTRY` ใน `assets/js/portal-nav.js` (`v2.15.0`) ให้มีครบทั้ง 4 ระบบวัคซีน + 9 กลุ่มโรคเฝ้าระวัง (รวม 13 ระบบ)
     * สร้าง `assets/js/portal-summary.js` ดึงยอดผู้ป่วย อัตราป่วยต่อแสน โรคเด่น และความครอบคลุมวัคซีนไปแสดงบนการ์ดหน้าแรกอัตโนมัติ และอัปเดต `index.html` (`v2.4.0`) พร้อมโมดอลแนะนำการรันสร้างไฟล์ครั้งแรก (ป้องกัน `ERR_FILE_NOT_FOUND`) รวมถึงอัปเดต `.github/workflows/sync_vpd.yml`
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.15.0`), `assets/js/portal-nav.js`, `assets/js/portal-summary.js`, `assets/css/surveillance-engine.css`, `assets/js/surveillance-engine.js`, `index.html` (`v2.4.0`), `VPDdashboard.html` (`v2.5.15`), แดชบอร์ดกลุ่มโรคใหม่ทั้ง 8 ไฟล์, `.github/workflows/sync_vpd.yml`, `DEVELOPMENT.md`
* **วิธีทดสอบ:** รัน `$env:VPD_NO_PUSH="1"; uv run sync_vpd_ddc.py --sync-all-groups` แล้วเปิด `index.html` และสลับทดสอบทั้ง 9 กลุ่มโรคและปุ่มเลือกปี พ.ศ.

### `[Project v2.14.0 | Phase 1 Shared Geo & Portal Navigation Extraction]` — 2026-12-20

* **สิ่งที่แก้ไข / เพิ่ม:** แยกข้อมูลพิกัดขอบเขต 18 อำเภอ / 134 ตำบล และประชากรฐานออกเป็น `assets/geo/kalasin-geo.js` และแยกแถบเมนูนำทางกลางออกเป็น `assets/js/portal-nav.js` ด้วย `uv run sync_vpd_ddc.py --migrate-phase1` ช่วยลดขนาดไฟล์ซ้ำซ้อนของทั้ง 5 แดชบอร์ดเดิมลงอย่างมีนัยสำคัญ พร้อมอัปเกรด `VPDdashboard.html` ถึงรุ่น `v2.5.14` (เพิ่มโมดอลรายหมู่บ้าน `vpdVillageClickPatch`, `matrixSmartSuiteScript` v4 และ `vpdExecVisualPatch` 4 ช่องสำหรับผู้บริหาร)
* **ไฟล์ที่เกี่ยวข้อง:** `sync_vpd_ddc.py` (`v2.14.0`), `assets/geo/kalasin-geo.js`, `assets/js/portal-nav.js`, `dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`, `VPDdashboard.html` (`v2.5.14`)

### `[Project v2.13.7 | MMR2 v2.10.18 & VPD v2.5.5 UI Patch Scripts]` — 2026-12-19

* **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มฟังก์ชันอัปเกรดส่วนแสดงผลแบบ idempotent และโหมด `--patch-ui-only` ให้ครบทั้ง 5 แดชบอร์ด:
  * `sync_hdc_mmr2.py` (`v2.13.7`): เพิ่ม `apply_mmr2_frontend_fixes()` แก้ไขข้อความปุ่มกรอง `&lt; 85% (เร่งด่วน)` ใน `dashboard.html` และแสดงวันที่ซิงก์จริงจาก `HDC_DATA` ใน `#versionBadge` / `#versionFooter` (`v2.10.18`)
  * `sync_vpd_ddc.py` (`v2.13.7`): เพิ่ม `apply_vpd_frontend_fixes()` แสดงวันที่ซิงก์จริงจาก `VPD_DATA.datecom` ใน `#versionBadge` / `#versionFooter` (`v2.5.5`) และรองรับ `--patch-ui-only`
* **ไฟล์ที่เกี่ยวข้อง:** `sync_hdc_mmr2.py`, `sync_vpd_ddc.py`, `dashboard.html`, `VPDdashboard.html`, `DEVELOPMENT.md`

### `[Project v2.13.6 | Flu v2.3.6, EPI v2.3.10, PCV v2.3.13 & Portal v2.3.7]` — 2026-12-18..19

* **สิ่งที่แก้ไข / เพิ่ม:**
  * รวมรอบดึงข้อมูล HDC ทั้ง 3 ระบบ (`MMR2`, `PCV`, `EPI`) และ `sync_vpd_ddc.py --vac-ref-only` ไว้ใน `sync_mmr2.yml` เวลา 09:00 น. เพื่อต่อ VPN เพียงรอบเดียว พร้อมเพิ่ม `concurrency: group: kalasin-data-sync` ทุก workflow
  * เพิ่มโหมด `--patch-ui-only` ใน `sync_nhso_flu.py`, `sync_hdc_epi.py` และ `sync_hdc_pcv.py` เพื่อแก้บั๊กแผนที่ 134 ตำบล (`properties.d` / `properties.t`), โหมดนำเสนอ R-Score, Spotlight แถวตาราง/Duel Bar, ปี พ.ศ. ไดนามิก และแสดงเวลาซิงก์จริงใน `#versionBadge` / `#versionFooter`
  * อัปเดต `index.html` (`v2.3.7`) ให้ตรงกับตารางเวลา Auto-Sync 09:00 น. และเลขเวอร์ชันล่าสุดของทุกแดชบอร์ด
* **ไฟล์ที่เกี่ยวข้อง:** `sync_nhso_flu.py`, `sync_hdc_epi.py`, `sync_hdc_pcv.py`, `.github/workflows/sync_*.yml`, `index.html`, `DEVELOPMENT.md`

### `[Project v2.11.1 | Terminology & Unit Name Standardisation Across Vaccine Dashboards]` — 2026-12-16

* **สิ่งที่แก้ไข:** ปรับคำเรียกและรูปแบบชื่อหน่วยบริการในศูนย์วิเคราะห์เชิงรุกครบทุกแดชบอร์ดที่เกี่ยวข้อง (`MMR2 v2.10.16`, `PCV v2.3.11`, `EPI v2.3.8`, `Flu v2.3.4`; ตรวจ `VPD v2.4.0` แล้วไม่พบคำเก่า):
  * เปลี่ยน `อัตราเร่งที่ต้องทำเพื่อแตะ 95%` → `อัตราเร่งเพื่อสร้างภูมิคุ้มกันหมู่ (Herd immunity)`
  * เปลี่ยน `จำลองเก็บตก 80/20 (What-if)` → `หน่วยบริการที่ขาดเยอะ ต้องเร่งติดตาม`
  * เปลี่ยนการย่อชื่อหน่วยบริการในการ์ดเก็บตกจาก `บ.` → `รพ.สต.`
  * เปลี่ยน `เด็กกลุ่มเสี่ยงสะสมข้ามปี` → `เด็กกลุ่มเสี่ยงที่ไม่ได้ฉีดวัคซีนสะสม`
* **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html` (`v2.10.16`), `PCVdashboard.html` (`v2.3.11`), `EPIdashboard.html` (`v2.3.8`), `Fludashboard.html` (`v2.3.4`), `DEVELOPMENT.md`

### `[Project v2.11.0 | VPD v2.4.0 — Complete 4 Epidemiological Charts]` — 2026-12-16

* **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มกราฟทางระบาดวิทยาให้ครบทั้ง 4 ตัวใน `VPDdashboard.html` (`v2.4.0`) โดยใช้ข้อมูลเดิมใน `VPD_DATA` และ `VPD_VAC_REF`:
  * **ปุ่มสลับ `รายสัปดาห์ ↔ สะสม (Cumulative Epi Curve)`** บนกราฟแนวโน้มรายสัปดาห์ เทียบยอดสะสมปีปัจจุบัน ปีก่อน และค่ามัธยฐาน 5 ปี
  * **ปุ่มสลับ `จำนวนราย ↔ อัตราป่วย/แสน (Attack Rate)`** บนกราฟพื้นที่รายอำเภอและรายตำบล (คำนวณจาก `KALASIN_POP` / `KALASIN_TAMBON_POP`)
  * **กราฟสัดส่วนบุคคลและความรุนแรง** — โดนัท 2 คู่: สัดส่วนผู้ป่วยใน IPD vs ผู้ป่วยนอก OPD (`#severityChart`) และสัดส่วนเพศชาย vs หญิง พร้อมอัตราส่วน (`#sexChart`)
  * **กราฟ Quadrant ช่องว่างภูมิคุ้มกัน (`#immunityScatterChart`)** — พล็อต % ความครอบคลุมวัคซีน vs อัตราป่วย/แสน ทั้ง 18 อำเภอ แบ่ง 4 โซนสี พร้อมป้ายชื่ออำเภอเลี่ยงซ้อนทับอัตโนมัติและคลิกจุดเพื่อเจาะดูอำเภอได้ทันที
* **ไฟล์ที่เกี่ยวข้อง:** `VPDdashboard.html` (`v2.4.0`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบไวยากรณ์ `<script>` ด้วย `node --check` ผ่าน 100% และยืนยัน `VPD_DATA` / `VPD_VAC_REF` ครบถ้วน

### `[Project v2.10.0 | Executive 2-Act Presentation Mode Across All 5 Dashboards]` — 2026-12-16

* **สิ่งที่แก้ไข / เพิ่ม:** อัปเกรด **โหมดนำเสนอ (`window.ExecPres`)** ครบทั้ง 5 แดชบอร์ด (`MMR2 v2.10.15`, `PCV v2.3.10`, `EPI v2.3.7`, `Flu v2.3.3`, `VPD v2.3.3`):
  * **ช่วงที่ 1 — ภาพรวมจังหวัด (3 สเต็ป):** นำเสนอภาพรวมทั้งจังหวัดก่อน (1/3 KPI & เป้าหมาย → 2/3 แผนที่ 18 อำเภอ → 3/3 ศูนย์วิเคราะห์เชิงรุก) โดยให้เวลาพักนานกว่าปกติ 1.35×
  * **ช่วงที่ 2 — เจาะลึก 18 อำเภอทีละอำเภอ:** ซูมแผนที่ขอบเขต 134 ตำบลอัตโนมัติทุกอำเภอ พร้อมสลับการเรียงลำดับ (`เด่น→เร่ง`, `เร่ง→เด่น`, `ก–ฮ`) และปุ่ม `🎯 ข้าม 0 ราย` ในเมนู VPD
  * **ป้ายสรุปผู้บรรยาย (`#execPresCard`)** ลอยมุมจอแสดง 3 ประเด็นสำคัญสำหรับอ่านออกไมค์ (มีปุ่ม `💬 ป้ายสรุป` ให้ซ่อน/แสดงได้ตลอดเวลา)
  * **แถบควบคุมโหมดนำเสนอ (`#execPresHud`)** ครบทุกคำสั่ง (`◀`, `⏸/▶`, `▶`, `🌐 ภาพรวม`, `🔀 ลำดับ`, `⏩ 6วิ/4วิ/2.5วิ`, `💬 ป้ายสรุป`, `🔁 วนลูป`, `✕ จบ`) พร้อมคีย์ลัด `Space` / `←` / `→` / `Esc`
* **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html` (`v2.10.15`), `PCVdashboard.html` (`v2.3.10`), `EPIdashboard.html` (`v2.3.7`), `Fludashboard.html` (`v2.3.3`), `VPDdashboard.html` (`v2.3.3`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบไวยากรณ์ทุก `<script>` ในทั้ง 5 ไฟล์ด้วย `node --check` ผ่าน 100% และยืนยันข้อมูลอัตโนมัติครบถ้วน

### `[Project v2.9.1 | Hotfix KPI Count-Up Negative Value Bug]` — 2026-12-16

* **สิ่งที่แก้ไข:** แก้ไขบั๊กตัวเลข KPI แสดงค่าติดลบ (เช่น `-635`, `-53.62%`) ที่เกิดจาก 2 สาเหตุในทั้ง 5 แดชบอร์ด:
  * แก้ไข `requestAnimationFrame` ใน `animateCountValue` (`dashboard.html`) และ Motion Pack ให้ตั้ง `t0 = now` ในเฟรมแรกและจำกัดช่วง `Math.max(0, Math.min(1, ...))` เพื่อไม่ให้ค่า `p` ติดลบเมื่อ timestamp ของ `rAF` มาก่อน `performance.now()`
  * ป้องกัน `MutationObserver` ของ Motion Pack ชนกับ `animateCountValue` เดิมใน `dashboard.html` (`typeof animateCountValue !== 'function'`)
  * ทวนสอบสูตร `getUseQuarters`: ใน `MMR2` ไตรมาส 1 (`1`) กับตรวจราชการรอบที่ 1 (`insp1`) ใช้ข้อมูลชุดเดียวกัน 100%; ส่วนใน `PCV` โหมดตรวจราชการ (`insp1`/`insp2`) จงใจรวมผลงาน 2 เข็ม (`pcv1 + pcv2`) ตามนิยามตรวจราชการ
* **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html` (`v2.10.14`), `PCVdashboard.html` (`v2.3.9`), `EPIdashboard.html` (`v2.3.6`), `Fludashboard.html` (`v2.3.2`), `VPDdashboard.html` (`v2.3.2`), `DEVELOPMENT.md`

### `[Project v2.9.0 | All 5 Dashboards Motion & Micro-Interaction Pack]` — 2026-12-16

* **สิ่งที่แก้ไข / เพิ่ม:** ติดตั้งชุดเอฟเฟกต์ **Motion & Micro-Interaction Pack** ครบทั้ง 5 แดชบอร์ด (`MMR2 v2.10.13`, `PCV v2.3.8`, `EPI v2.3.5`, `Flu v2.3.1`, `VPD v2.3.1`) โดยคงธีมสีและโครงสร้างข้อมูลอัตโนมัติเดิมครบถ้วน:
  * **Smooth KPI Count-Up** — ตัวเลข KPI วิ่งนุ่มนวล 480ms แบบ ease-out ทุกครั้งที่เปิดหน้าหรือเปลี่ยนตัวกรอง
  * **Live Pulse Beacon** — วงแหวนชีพจรเรดาร์รอบจุดคลัสเตอร์ `≥2` ราย/หมู่บ้านบน Spot Map (VPD) และป้ายเตือนระดับวิกฤตในทุกแดชบอร์ด
  * **Holographic Gold Shimmer + Subtle 3D Tilt** — แสงฟอยล์ทองวิ่งผ่านเกียรติบัตร Digital Award Card และเอียงตามเมาส์อย่างนุ่มนวล พร้อมระบบหยุดเอฟเฟกต์อัตโนมัติขณะจับภาพ PNG (`html2canvas` wrapper)
  * **Animated Duel Bar (Tug-of-War)** — แถบเปรียบเทียบสองฝั่งยืดหดแบบแอนิเมชันในโหมด `⚔️ เทียบ 2 อำเภอ`
  * **Auto-Tour Countdown Progress Bar** — เส้นแถบนับถอยหลังด้านล่างแถบ `.tour-hud` ในโหมดทัวร์ 18 อำเภอ
  * **Ambient Header Aurora Glow + Staggered KPI Entrance** — แสงพื้นหลังหัวหน้าเคลื่อนไหวช้าๆ ตามสีธีมและการ์ด KPI ทยอยลอยขึ้นเป็นจังหวะ
  * **Guardrails** — รองรับ `@media (prefers-reduced-motion: reduce)` และปิดแอนิเมชันอัตโนมัติขณะพิมพ์ (`@media print`) และขณะส่งออกรูปภาพ
* **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html` (`v2.10.13`), `PCVdashboard.html` (`v2.3.8`), `EPIdashboard.html` (`v2.3.5`), `Fludashboard.html` (`v2.3.1`), `VPDdashboard.html` (`v2.3.1`), `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบไวยากรณ์ทุก `<script>` ในทั้ง 5 ไฟล์ด้วย `node --check` ผ่าน 100% และยืนยันตัวแปร `HDC_DATA`, `PCV_DATA`, `EPI_DATA`, `FLU_DATA`, `VPD_DATA` ครบถ้วน

### `[Project v2.8.3 | VPD v2.3.0 (Part 3 Complete)]` — 2026-12-16 (VPD Mobile Responsiveness Polish & Formal Versioning)

* **สิ่งที่แก้ไข / เพิ่ม:** ปิดงานพัฒนา `VPDdashboard.html` ส่วนที่ 3 (ครบทั้ง 3 ส่วน) โดยคงข้อมูล `VPD_DATA` และ `VPD_VAC_REF` ครบถ้วน:
  * ติดตั้งระบบเลขเวอร์ชันมาตรฐาน (`APP_VERSION = 'v2.3.0'`, `#versionBadge` บนส่วนหัว, `#versionFooter` ท้ายหน้า) ครบทุกแดชบอร์ดในพอร์ทัล
  * ปรับแต่งการแสดงผลมือถือแบบละเอียด (`≤768px`, `≤720px`, `≤640px`): ปุ่มส่วนหัวแบบตาราง 2 คอลัมน์, แถบเลือก 12+ โรคแบบปัดเลื่อนแนวนอน (`#vpdPills` / `#extraPills`), ปุ่มโหมดแผนที่แบบ 2 คอลัมน์, ย่อขนาดป้ายชื่อ 134 ตำบล (`.map-tambon-label`), การ์ดอำเภอแนวนอนไม่ซ้อนทับ, การ์ด Insights ขอบคลื่นชิดขอบพอดี, โมดอลผู้บริหารแบบปุ่ม 2 คอลัมน์ และปุ่ม `.qs-fab` ยกเหนือ `#btnBackToTop` อย่างสะอาดตา
* **ไฟล์ที่เกี่ยวข้อง:** `VPDdashboard.html`, `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบไวยากรณ์ inline `<script>` ด้วย `node --check` ผ่าน 100% และยืนยันตัวแปร `APP_VERSION`, `VPD_DATA`, `VPD_VAC_REF`, `KALASIN_TAMBON_BOUNDARY` ครบถ้วน

### `[Project v2.8.2 | VPD Part 2]` — 2026-12-16 (VPD Vector Map + 134 Tambons, 6×3 Pastel Cards, Kawaii Charts, Scalloped Insights & Power Tools)

* **สิ่งที่แก้ไข / เพิ่ม:** อัปเกรด `VPDdashboard.html` ส่วนที่ 2 โดยคงธีม Surveillance Crimson Rose (`#be123c`) และข้อมูล `VPD_DATA` / `VPD_VAC_REF` เดิมครบถ้วน:
  * แผนที่เวกเตอร์ไร้ลายน้ำพื้นหลัง `#f1f5f9` พร้อมเจาะลึกขอบเขต **134 ตำบล** (`KALASIN_TAMBON_BOUNDARY`) เมื่อเลือกอำเภอ โดยคงโหมด Spot Map รายหมู่บ้าน / คลัสเตอร์ (`≥2` ราย) / อัตราป่วยต่อแสน / สรุปรายอำเภอ และฟังก์ชันซูมคลัสเตอร์จากส่วนที่ 1
  * การ์ดอำเภอ 6×3 สไตล์พาสเทลขอบซ้ายแบ่งตามระดับความรุนแรง (0 ราย, 1–10, 11–30, >30 ราย) พร้อมไฮไลต์เชื่อมแผนที่
  * กราฟแท่ง **Kawaii Glossy** (`vpdKawaiiGlossPlugin`) พร้อมไล่สีเงาวาวในกราฟรายอำเภอ/ตำบล, กราฟกลุ่มอายุ 10 ช่วงวัย และกราฟจำแนก 12 โรค
  * การ์ด Insights ขอบคลื่นสีพาสเทลพร้อมมาสคอต SVG, ตัวนับจำนวนพื้นที่ และปุ่มคลิกได้ (คลิกอำเภอปลอดโรคเพื่อเปิดการ์ดชื่นชมได้ทันที)
  * ชุดเครื่องมือวิเคราะห์ (`⚔️ เทียบ 2 อำเภอ`, `🎬 ทัวร์ 18 อำเภอ` + HUD, `🔎 ค้นหาด่วน Ctrl+K` + ปุ่มลอย `.qs-fab`) และเอฟเฟกต์ **5-Zone Spotlight Hover**
* **ไฟล์ที่เกี่ยวข้อง:** `VPDdashboard.html`, `DEVELOPMENT.md`
* **วิธีทดสอบ:** ตรวจสอบไวยากรณ์ inline `<script>` ด้วย `node --check` ผ่าน 100% และตรวจสอบว่าไม่เหลือ `tile.openstreetmap.org` รวมถึงข้อมูล `VPD_DATA` / `VPD_VAC_REF` ครบถ้วน
* **งานค้าง:** ส่วนที่ 3 — ปรับแต่งการแสดงผลมือถือ VPD แบบละเอียด (ปุ่มโรค 12+ โรค, ตาราง, โมดอล, ป้ายตำบล) และติดเลขเวอร์ชัน (`APP_VERSION`, `#versionBadge`, `#versionFooter`)

### [v2.6.1] — 2026-12-16 (`PCVdashboard.html` → `v2.3.1`)
- **ปรับกราฟิกกราฟแท่งรายอำเภอและกราฟแท่งเปรียบเทียบสังกัดใน `PCVdashboard.html` ให้เหมือน MMR2**:
  - จัดหัวการ์ดแบบ `.chart-clean-head` (ชื่อกราฟด้านซ้าย + คำอธิบายเส้นประ 90%/95% เรียงชิดขวาในแถวเดียวกัน) บนการ์ดสีขาวขอบมนสะอาดตา
  - ปรับแท่งกราฟเป็นมุมมนเงา (`pcvBarGlossPlugin`, `borderRadius: 10/14`, `borderSkipped: false`), ถอดเส้นตารางแนวตั้งแกน X ออก, เพิ่ม `%` บนตัวเลขปลายแท่ง
  - จัดป้ายชื่อสังกัดบนแกน X ของกราฟขวาเป็น **แนวนอน 2 บรรทัดอ่านง่าย** (ไม่เอียง 45°)
  - เพิ่ม **Bar Spotlight Hover** (ชี้แท่งใดหรี่แท่งอื่นลงเหลือ 25%) + เชื่อม Sync ส่องอำเภอบนแผนที่ และคลิกแท่งกราฟเพื่อเจาะลึกอำเภอหรือเปิดดู รพ.สต. ได้ทันที
- **ไฟล์ที่เกี่ยวข้อง**: `PCVdashboard.html` (`v2.3.1`), `DEVELOPMENT.md` (`v2.6.1`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ตรวจสอบกราฟแท่งทั้งสองฝั่ง: หัวการ์ดเรียงแถวเดียว, แท่งเงามุมมนไม่มีเส้นตารางตั้ง, ป้ายสังกัดแนวนอน 2 บรรทัด, ชี้แท่งแล้ว Spotlight + ส่องแผนที่ทำงานครบ

### [v2.6.0] — 2026-12-16 (`PCVdashboard.html` → `v2.3.0`)
- **อัปเกรด `PCVdashboard.html` ให้สวยงามและมีฟีเจอร์ครบเทียบเท่า `dashboard.html` (MMR2 `v2.10.11`)**:
  - **ดีไซน์การ์ด 18 อำเภอแบบโปร่งสบายตา 6 คอลัมน์ × 3 แถว**: พื้นหลังพาสเทลเรียบพร้อมแถบสีเน้นด้านซ้าย `4.5px`, ป้ายเปอร์เซ็นต์สี่เหลี่ยมมุมมน, Spotlight Hover และ Card↔Map Sync
  - **แผนที่ Vector Choropleth สะอาดตา + ล็อคขอบเขตเข้มงวด + แผนที่รายตำบล 134 ตำบล**: ฝัง `KALASIN_TAMBON_BOUNDARY`, ถอด Tile ภายนอกที่ติดลายน้ำ/403, ใส่หน้ากากบังพื้นที่นอกจังหวัด/นอกอำเภอ, ล็อคการซูมและลากเฉพาะพื้นที่ที่เลือก, และเมื่อเข้าอำเภอแสดงโพลิกอนตำบลขอบขาว+ป้าย `ต.ชื่อตำบล XX%` คลิกเปิดรายชื่อ รพ.สต. และกราฟ Q1–Q4 ได้ทันที
  - **ศูนย์วิเคราะห์เชิงรุก (`#proactiveHub`) 4 การ์ดสำหรับ PCV**: จำลองเก็บตก 80/20 (แสดงครบ Top 5 / Top 10 / Top 15 พร้อมเลขลำดับ), อัตราเร่งรายเดือนสู่ 95%, **ติดตาม Drop-off เข็ม 2→4 เดือน**, และตรวจคุณภาพข้อมูล & เทียบสังกัด
  - **ครบ 5 เครื่องมือช่วยวิเคราะห์**: เทียบ 2 อำเภอ (`#vsModal` พร้อม Synchronized Row Spotlight), สไลเดอร์จำลองตามฉีด (`#simModal` + พลุฉลอง 100%), การ์ดชื่นชมผลงานส่ง LINE (`#awardModal` + เด้งอัตโนมัติ **2.5 วินาที** เมื่อเปิดดู รพ.สต. ที่ผ่าน ≥95%), โหมดนำเสนอห้องประชุม (`#tourBar`), และค้นหาด่วนลอยตัว (`Ctrl+K`) + ปุ่ม `🖼️ คัดลอกรูปภาพ` ในหน้ารายละเอียดหน่วยบริการ
  - **ตรวจราชการรอบที่ 1 (`insp1`)**: ปรับให้คำนวณและแสดงเฉพาะ **ไตรมาสที่ 1** ตรงกับ MMR2
- **ไฟล์ที่เกี่ยวข้อง**: `PCVdashboard.html` (`v2.3.0`), `DEVELOPMENT.md` (`v2.6.0`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ทดสอบเปิดการ์ด 18 อำเภอ, แผนที่จังหวัด↔ตำบล, ศูนย์วิเคราะห์เชิงรุก, เครื่องมือทั้ง 5 ตัว และเด้งการ์ดชื่นชม 2.5 วินาทีเมื่อคลิก รพ.สต. ที่ผ่าน ≥95%

### [v2.5.11] — 2026-12-16 (`dashboard.html` → `v2.10.12`)
- **ปรับดีไซน์การ์ด 18 อำเภอให้โปร่ง สบายตา แบบ 6 คอลัมน์ × 3 แถวพร้อมแถบสีด้านซ้าย (`dashboard.html`)**:
  - จัดกริดการ์ดอำเภอเป็น **6 คอลัมน์ × 3 แถว** บนหน้าจอเดสก์ท็อป (ยืดหยุ่นลง 4 / 3 / 2 คอลัมน์บนแท็บเล็ตและมือถือ)
  - เปลี่ยนพื้นหลังเป็นสีพาสเทลเรียบโปร่ง (`#eff8ff` / `#ecfdf5` / `#f7fee7` / `#fff7ed` / `#fef2f2`) พร้อมขอบสีอ่อนและ **แถบสีเน้นด้านซ้าย `4.5px`** ตามระดับผลงาน
  - ปรับป้ายเปอร์เซ็นต์เป็นสี่เหลี่ยมมุมมน (`border-radius: 8px`) สีสดตัดตัวอักษรขาวคมชัด พร้อมคงจุดแจ้งเตือน VPD แยกรายโรคหลังชื่ออำเภอ, YoY และ Spotlight Hover ครบถ้วน
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.11`), `DEVELOPMENT.md` (`v2.5.11`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ตรวจสอบแผงการ์ด 18 อำเภอบน PC และมือถือ → เรียง 6×3 สะอาดตา แถบสีซ้ายคมชัด และคลิกเลือก/ชี้แผนที่ทำงานครบ

### [v2.5.10] — 2026-12-16 (`dashboard.html` → `v2.10.10`)
- **ปรับเกณฑ์ "ตรวจราชการรอบที่ 1 (`insp1`)" ให้คำนวณและแสดงเฉพาะไตรมาสที่ 1 (`dashboard.html`)**:
  - แก้ `getUseQuarters('insp1')` จาก `[1, 2]` เป็น `[1]`
  - อัปเดตป้ายชื่อปุ่ม หัวข้อกราฟแนวโน้ม รายงานสรุปผู้บริหาร โปสเตอร์ LINE และป้ายย่อ (`Q1+2` → `Q1`) ให้แสดงเป็น `รอบที่ 1 (ไตรมาส 1)` ครบทุกจุด
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.10`), `DEVELOPMENT.md` (`v2.5.10`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - กดปุ่ม `รอบที่ 1 (ไตรมาส 1)` → ยืนยันว่าตัวเลข KPI, กราฟ, แผนที่ และตารางตรงกับไตรมาสที่ 1 ทุกจุด

### [v2.5.9] — 2026-12-16 (`dashboard.html` → `v2.10.9`)
- **ปรับแผนที่ระดับตำบลให้สะอาดเหมือนแผนที่จังหวัด + ลบลายน้ำแผนที่ฐานถาวร (`dashboard.html`)**:
  - **นำวงกลมความครอบคลุมวัคซีนของ รพ.สต. ออกทั้งหมด** เพราะเฉดสีของโพลิกอนตำบลสื่อระดับความครอบคลุมชัดเจนอยู่แล้ว และแสดง **ป้ายชื่อตำบล + เปอร์เซ็นต์ (`ต.ชื่อตำบล XX%`)** แบบป้ายขาวขอบมนเหมือนแผนที่ระดับจังหวัดทุกประการ
  - **แสดงวงกลมเรดาร์เฉพาะตำบลที่พบผู้ป่วย VPD** (หัดสีแดง / หัดเยอรมันสีม่วง / คางทูมสีน้ำเงิน พร้อมตัวเลขจำนวนผู้ป่วยและคลื่นเรดาร์เมื่อ <95%) โดยจัดระยะไม่ให้ทับป้ายชื่อตำบล
  - คลิกที่โพลิกอนตำบลใดก็ได้เพื่อเปิด Popup ดูรายชื่อ รพ.สต. ในตำบลนั้นและกดเปิดกราฟ Q1–Q4 ได้ทันที
  - ลบ Tile ภายนอกที่ติดลายน้ำ `"API KEY REQUIRED"` ออก เปลี่ยนเป็นพื้นหลัง Vector Choropleth สีพาสเทลสะอาดตา (`#f1f5f9`, `fillOpacity: 0.88`) โหลดทันทีและไม่มีลายน้ำรบกวน
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.9`), `DEVELOPMENT.md` (`v2.5.9`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - เปิดแผนที่ระดับจังหวัดและคลิกเข้าอำเภอ → ไม่มีลายน้ำพื้นหลัง, แผนที่ตำบลแสดงเฉดสี+ป้าย `ต.ชื่อตำบล XX%` สะอาดตา, มีวงกลมเรดาร์เฉพาะตำบลที่เกิดโรค VPD และคลิกตำบลเปิดดู รพ.สต. ได้ครบ

### [v2.5.8] — 2026-12-16 (`dashboard.html` → `v2.10.8`)
- **ปรับแผนที่ระดับอำเภอให้สไตล์เดียวกับระดับจังหวัด + แก้ไขภาพพื้นหลัง OSM 403 Access Blocked (`dashboard.html`)**:
  - เปลี่ยน Base Map Tile จาก `tile.openstreetmap.org` (ซึ่งติด 403 Access Blocked เมื่อเปิดผ่าน `file://` หรือ iframe) เป็น **CARTO Voyager** (`basemaps.cartocdn.com/rastertiles/voyager`) ที่คมชัด สะอาดตา และไม่ติดบล็อก
  - ปรับสไตล์โพลิกอนตำบล (`mmr2TambonLayer`) ให้เหมือนแผนที่ระดับจังหวัดทุกประการ: เส้นขอบสีขาวทึบคม (`#ffffff`, `weight: 1.8`, ไม่มีเส้นประ), ความทึบสีผลงาน `fillOpacity: 0.74` (และ `0.88` เมื่อ Spotlight Hover / `0.24` สำหรับตำบลอื่น) พร้อมเส้นกรอบนอกอำเภอสีน้ำเงินอินดิโก้สะอาดตา
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.8`), `DEVELOPMENT.md` (`v2.5.8`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - เปิดแผนที่ระดับจังหวัดและคลิกเข้าดูระดับอำเภอ → พื้นหลังแผนที่แสดงปกติไม่มีคำเตือน 403 และโพลิกอนตำบลมีเฉดสี+ขอบขาวคมชัดเหมือนระดับจังหวัด

### [v2.5.7] — 2026-12-16 (`dashboard.html` → `v2.10.7`)
- **ปรับเวลาแสดงการ์ดชื่นชมผลงานอัตโนมัติเป็น 2.5 วินาที (`dashboard.html`)**:
  - เปลี่ยนระยะเวลาปิดอัตโนมัติใน `openUnitModal()` จาก `1000ms` เป็น `2500ms` เพื่อให้อ่านชื่อหน่วย เปอร์เซ็นต์ และอันดับจังหวัดได้ทันก่อนเฟดปิดลง
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.7`), `DEVELOPMENT.md` (`v2.5.7`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - คลิก รพ.สต. ที่ผ่านเกณฑ์ ≥95% → การ์ดชื่นชมเด้งแสดง 2.5 วินาทีแล้วเฟดปิดอัตโนมัติ

### [v2.5.6] — 2026-12-16 (`dashboard.html` → `v2.10.6`)
- **การ์ดชื่นชมผลงาน (Digital Award Card) เด้งอัตโนมัติ 1 วินาทีเมื่อเปิดดู รพ.สต. (`dashboard.html`)**:
  - เมื่อคลิกเปิดหน้าต่างรายละเอียด รพ.สต. (`openUnitModal`) ที่ทำผลงานผ่านเกณฑ์ ≥95% จะแสดงการ์ดชื่นชมผลงาน (`#awardModal`) พร้อมพลุฉลองอัตโนมัติทันที แล้วค่อยๆ เฟดปิดลงเองภายใน 1 วินาที (`1000ms`) เพื่อเผยหน้ารายละเอียด Q1–Q4 ด้านล่าง
  - หากกดปุ่ม `🏅 การ์ดชื่นชม` ด้วยตนเอง (จากหัวหน้าต่าง รพ.สต. หรือแถบเครื่องมือด้านบน) การ์ดจะเปิดค้างไว้ตามปกติเพื่อให้คัดลอกหรือดาวน์โหลดส่ง LINE ได้
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.6`), `DEVELOPMENT.md` (`v2.5.6`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - คลิก รพ.สต. ที่ทำได้ ≥95% จากตาราง/แผนที่ → การ์ดชื่นชมเด้งขึ้นทันทีและหายไปใน 1 วินาที เหลือหน้ารายละเอียด Q1–Q4; กดปุ่ม `🏅 การ์ดชื่นชม` เพื่อเปิดค้างและคัดลอกส่ง LINE ได้ตามปกติ

### [v2.5.5] — 2026-12-16 (`dashboard.html` → `v2.10.5`)
- **แก้ไขรายชื่อหน่วยบริการในการ์ดจำลองเก็บตก 80/20 (What-if) แสดงไม่ครบ Top 10 / Top 15 (`dashboard.html`)**:
  - ปลดการตัดอาร์เรย์เดิม `topN.slice(0, 6)` ใน `phParetoBody` ให้แสดงครบทุกหน่วยตามแท็บที่เลือก (`Top 5`, `Top 10`, `Top 15`)
  - เพิ่มเลขลำดับ (`1.`, `2.`, ...) หน้าชื่อแต่ละหน่วย พร้อมระบุจำนวนหน่วยที่แสดงจริง (`X แห่ง`) และแสดงชื่ออำเภอใน Tooltip
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.5`), `DEVELOPMENT.md` (`v2.5.5`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - กดสลับแท็บ `Top 5`, `Top 10`, `Top 15` ในการ์ด `🎯 จำลองเก็บตก 80/20 (What-if)` และยืนยันว่าแสดงครบทุกหน่วยตามจำนวนที่เลือก

### [v2.5.4] — 2026-12-16 (`dashboard.html` → `v2.10.4`)
- **อัปเกรดการ์ดแนวโน้มความครอบคลุม MMR2 รายปีงบประมาณ ครบ 5 ฟีเจอร์ (`dashboard.html`)**:
  1. **สลับมุมมอง "📈 รายปีงบฯ" ↔ "📅 เทียบ Q1–Q4 ข้ามปี"** (`setTrendMode`): แสดงเส้น Q1–Q4 ของทุกปีงบประมาณซ้อนกันในกราฟเดียว พร้อมเน้นเส้นปีที่กำลังเลือกอยู่
  2. **ป้ายส่วนต่าง YoY กลางเส้น + คลิกจุดสลับปี**: วางป้ายเม็ดยา `▲+X%` / `▼-X%` กลางเส้นเชื่อมระหว่างปี เพิ่มวงแหวนไฮไลต์รอบจุดปีที่กำลังเลือกอยู่ และคลิกจุดปีบนกราฟเพื่อสลับปีทั้งแดชบอร์ดได้ทันที
  3. **โซนสีพื้นหลังเกณฑ์ (Safety Zone Shading) + แถบสรุปอัตโนมัติ (`#trendSmartPills`)**: ระบายพื้นหลังเขียวมิ้นต์อ่อน ≥95% และชมพูอ่อน <85% พร้อมป้ายสรุปปีที่สูงสุดและจำนวนเด็กที่ขาดเกณฑ์ 95% ของปีที่เลือก
  4. **ปุ่มเปิด–ปิด "🚨 ซ้อนผู้ป่วย VPD รายปี"** (`toggleTrendVpdOverlay`): แสดงแท่งจำนวนผู้ป่วย VPD (หัด/หัดเยอรมัน/คางทูม) บนแกนขวาคู่กับเส้นความครอบคลุมวัคซีน
  5. **ปรับปรุง Tooltip + ปุ่มคัดลอกภาพกราฟ (`copyTrendCardImage`)**: วาดเส้นประ 90%/95% ผ่าน plugin แทน dataset (ตัดจุดวงกลมและบรรทัดซ้ำซ้อนใน Tooltip ออก) แสดงข้อมูลเชิงลึกครบ (ฉีดแล้ว/เป้าหมาย, เด็กยังไม่ฉีด, ขาด 95%, YoY, VPD) และเพิ่มปุ่ม `🖼️ คัดลอกกราฟ` (ซ่อนแถบปุ่มตอนจับภาพ พร้อม Fallback ดาวน์โหลด PNG)
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.4`), `DEVELOPMENT.md` (`v2.5.4`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ทดสอบสลับโหมดรายปีงบฯ ↔ เทียบ Q1–Q4 ข้ามปี, กดเปิด/ปิดซ้อนผู้ป่วย VPD, คลิกจุดปีบนกราฟเพื่อสลับปีทั้งหน้า, ตรวจ Tooltip และกดปุ่มคัดลอกกราฟ

### [v2.5.3] — 2026-12-16 (`dashboard.html` → `v2.10.3`)
- **ปรับจุดแจ้งเตือนผู้ป่วย VPD บนการ์ดอำเภอ (`dashboard.html`)**:
  - ย้ายจุดเตือนจากหน้าชื่ออำเภอไปวาง **ด้านหลังชื่ออำเภอ** (`.dc-vpd-badges` ภายใน `.dc-name`)
  - **แยกรายโรคตามสีเดียวกับแผนที่** พร้อมใส่ **ตัวเลขจำนวนผู้ป่วยไว้ตรงกลางวงกลม** และเอฟเฟกต์กระพริบเรดาร์ตามสีโรค (`dcVpdDotPulse`):
    - สีแดง (`.vpd-measles`): โรคหัด (Measles)
    - สีม่วง (`.vpd-rubella`): โรคหัดเยอรมัน (Rubella)
    - สีน้ำเงิน (`.vpd-mumps`): โรคคางทูม (Mumps)
  - มี Tooltip แสดงชื่อโรคและจำนวนผู้ป่วยเมื่อชี้ และคงเอฟเฟกต์ขอบการ์ดเรืองแสง (`risk-pulse`) สำหรับอำเภอเสี่ยงสูง (`<95%` + พบผู้ป่วย VPD)
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.3`), `DEVELOPMENT.md` (`v2.5.3`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ตรวจสอบการ์ดอำเภอที่มีผู้ป่วย VPD (เช่น ยางตลาด, กมลาไสย, กุฉินารายณ์, นามน, ร่องคำ, หนองกุงศรี) ว่าวงกลมกระพริบอยู่หลังชื่ออำเภอ แยกสีตามโรคและแสดงตัวเลขตรงกลางคมชัด

### [v2.5.2] — 2026-12-16 (`dashboard.html` → `v2.10.2`)
- **ล็อคขอบเขตแผนที่แบบเข้มงวด + หน้ากากบังพื้นที่ภายนอก (Strict Map Lock + Inverted Frost Mask) (`dashboard.html`)**:
  - **ระดับจังหวัด (ภาพรวมทั้งจังหวัด)**: ล็อคแผนที่ไว้เฉพาะ จ.กาฬสินธุ์ ด้วย `zoomSnap: 0.25`, `inertia: false`, `maxBoundsViscosity: 1.0`, ปิดการลากแผนที่ (`dragging.disable()`) เมื่ออยู่ที่ระดับซูมเริ่มต้น และจำกัดขอบเขตการเลื่อน (`panInsideBounds`) เมื่อซูมเข้า พร้อมหน้ากากสีอ่อน (`mmr2MaskLayer` ใน pane `mmr2MaskPane` z-index 320) บังพื้นที่จังหวัดข้างเคียงทั้งหมด ซูมเข้า–ออกดู 18 อำเภอได้เท่านั้น
  - **ระดับอำเภอ (เมื่อเลือกการ์ดอำเภอ)**: ล็อคแผนที่และหน้ากากบังพื้นที่เฉพาะอำเภอที่เลือก ซ่อนขอบเขตอำเภออื่นและป้องกันการคลิกหลุดไปอำเภออื่น ทำได้แค่ซูมเข้า–ออกและเลื่อนดูตำบล/หน่วยบริการภายในอำเภอนั้นเท่านั้น
  - แก้ไข Race Condition จาก `flyToBounds` ที่ถูกขัดจังหวะ โดยคำนวณ `minZoom` จาก `getBoundsZoom()` โดยตรงและยกเลิก `mmr2PendingLockHandler` เก่าก่อนสั่งบินทุกครั้ง
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.2`), `DEVELOPMENT.md` (`v2.5.2`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ทดสอบโหมดจังหวัด: ลากแผนที่ออกไปจังหวัดข้างเคียงไม่ได้, ซูมเข้า–ออกดูอำเภอได้, จังหวัดรอบนอกถูกบังด้วยหน้ากากเรียบร้อย
  - ทดสอบโหมดอำเภอ: คลิกการ์ดอำเภอ → แผนที่ล็อคและบังพื้นที่รอบนอกเหลือเฉพาะอำเภอที่เลือก ซูมเข้า–ออกดูตำบลและหมุด รพ.สต. ได้โดยไม่หลุดออกนอกอำเภอ

### [v2.5.1] — 2026-12-16 (`dashboard.html` → `v2.10.1`)
- **Spotlight Hover Suite ครบ 5 จุดทั่วแดชบอร์ด (`dashboard.html`)**:
  1. **Chart.js Bar Charts (`districtChartInst`, `agencyChartInst`)**: ชี้แท่งกราฟใดให้แท่งนั้นคมชัดพร้อมขอบเข้มและหรี่แท่งอื่นเหลือ 26% พร้อมเชื่อม Sync ส่องอำเภอหรือหมุด รพ.สต. บนแผนที่แบบเรียลไทม์ (`applyBarChartSpotlight`)
  2. **ตารางรายชื่อหน่วยบริการ (`#tableBody`)**: ชี้แถว รพ.สต. ให้แถวนั้นเด่นขึ้นพร้อมแถบสีเกณฑ์ด้านซ้าย (`--row-accent`) และหรี่แถวอื่นลง พร้อม Sync ไปส่องอำเภอ (โหมดจังหวัด) หรือขยายหมุด+ป้าย รพ.สต. บนแผนที่ (โหมดอำเภอ) ผ่าน `highlightMapUnitPin`
  3. **แผงการ์ด 18 อำเภอ (`.district-grid`)**: หรี่การ์ดอำเภออื่นลงอย่างนุ่มนวล (`opacity: 0.56`) เมื่อชี้การ์ดใดการ์ดหนึ่ง ควบคู่กับ Card↔Map Sync
  4. **ขอบเขตตำบลบนแผนที่ (`mmr2TambonLayer`)**: ชี้ตำบลใดให้ขอบเขตตำบลนั้นสว่างเด่นขึ้นพร้อมหรี่ตำบลรอบข้าง และเน้นหมุด+ป้าย รพ.สต. ที่อยู่ในตำบลนั้นผ่าน `highlightMapTambonPins`
  5. **การ์ด KPI, Proactive Hub และโหมดเทียบ 2 อำเภอ (`#vsModal`)**: เพิ่มแสงเรืองอ่อนๆ ตามปลายเมาส์ (Cursor Radial Spotlight) บน `.kpi-card` และ `.ph-card` และเพิ่ม Synchronized Row Spotlight ในหน้าเทียบ 2 อำเภอให้แถวตัวชี้วัดเดียวกันสว่างพร้อมกันทั้งฝั่งซ้ายและขวา (รองรับ `prefers-reduced-motion` และซ่อนอัตโนมัติใน `@media print`)
- **ไฟล์ที่เกี่ยวข้อง**: `dashboard.html` (`v2.10.1`), `DEVELOPMENT.md` (`v2.5.1`)
- **วิธีทดสอบ**:
  - ตรวจสอบไวยากรณ์ JavaScript ทุกบล็อกด้วย `node --check` ผ่านครบทั้งหมด
  - ทดสอบชี้กราฟแท่ง, แถวตาราง รพ.สต., การ์ดอำเภอ, โพลิกอนตำบล, การ์ด KPI/Proactive Hub และแถวเทียบ 2 อำเภอ แล้วเลื่อนเมาส์ออกเพื่อยืนยันว่าคืนค่าสี/ความทึบเดิมครบทุกจุด

### `[Project v2.5.0 | MMR2 v2.10.0]` — 2026-12-16 (5 Interactive Power Features: VS Battle, What-if Slider, Award Card, Presentation Tour & Ctrl+K Search)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มลูกเล่นเชิงโต้ตอบครบทั้ง 5 ฟีเจอร์พร้อมแถบเครื่องมือใน `.scope-bar` และปุ่มลอยตัวใน `dashboard.html` (`v2.10.0`) (ซ่อนอัตโนมัติใน `@media print`):
  1. **โหมดเทียบ 2 อำเภอตัวต่อตัว (`#vsModal` / `openDistrictVsModal`):** เลือก 2 อำเภอมาเทียบกันพร้อมปุ่มสลับฝั่ง (`⇄`) แสดงความครอบคลุม `%`, มงกุฎผู้นำ, เด็กยังไม่ฉีด, ขาด 95%, แนวโน้ม YoY, สัดส่วน รพ.สต. ผ่าน 95%, แยกสังกัด และ VPD
  2. **สไลเดอร์จำลองตามฉีดเพิ่ม (`#simModal` / `openWhatIfSliderModal`):** ลากจำนวนเด็กที่จะตามฉีดเพิ่มพร้อมปุ่มลัด (`+1/+5/+10/แตะ 95%/ครบ 100%`) ดู `%`, สีเกณฑ์, อันดับจังหวัดใหม่ และจำนวนคนที่ต้องฉีดเพิ่มเพื่อแซงอำเภออันดับถัดไปแบบเรียลไทม์ (พร้อม Confetti เมื่อแตะ 100%)
  3. **การ์ดชื่นชมผลงานส่ง LINE (`#awardModal` / `openAwardPickerOrCurrent` & ปุ่ม `🏅 การ์ดชื่นชม` ใน `#unitModal`):** สร้างเกียรติบัตรดิจิทัลสำหรับอำเภอและ รพ.สต. ที่ผ่าน `≥95%` / `100%` พร้อมคัดลอกรูป PNG ลงคลิปบอร์ดส่ง LINE หรือดาวน์โหลด PNG ได้ทันที
  4. **โหมดนำเสนอห้องประชุม (`#tourBar` / `togglePresentationTour`):** เข้าสู่หน้าจอสะอาดตาสำหรับขึ้นโปรเจกเตอร์ พร้อมแถบควบคุมเล่นอัตโนมัติ (`4.5 / 6 / 8 วิ`), กดย้อนกลับ/ถัดไป ให้แผนที่บินซูมไล่ดูครบ 18 อำเภอพร้อมสรุปตัวเลขสำคัญ
  5. **ช่องค้นหาด่วนลอยตัว (`#quickSearchModal` / `#quickSearchFab` / `Ctrl+K`):** พิมพ์ค้นหาชื่ออำเภอ ตำบล หรือ รพ.สต. จากจุดไหนก็ได้ พร้อมรองรับปุ่มลูกศรขึ้น–ลงและ Enter เพื่อบินซูมแผนที่หรือเปิดหน้ารายละเอียด Q1–Q4 ทันที
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → ทดสอบทั้ง 5 ปุ่มในแถบ `✨ เครื่องมือช่วยวิเคราะห์` รวมถึงปุ่ม `🏅 การ์ดชื่นชม` ในหน้าต่าง รพ.สต. ที่ได้ ≥95% และกด `Ctrl+K` เพื่อทดสอบค้นหาด่วน

### `[Project v2.4.20 | MMR2 v2.9.17]` — 2026-12-16 (Subdistrict-Level VPD Radar Pulse Overlay & Auto-Sync)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มวงกลมผู้ป่วยโรค VPD พร้อมวงคลื่นเรดาร์ระดับตำบลใน `dashboard.html` (`v2.9.17`) และอัปเดตสคริปต์ซิงก์อัตโนมัติ `sync_hdc_mmr2.py`:
  - **ข้อมูล VPD รายตำบล (`MMR2_VPD_REF.years[y].tambons`):** ดึงยอดผู้ป่วยหัด (Measles), หัดเยอรมัน (Rubella) และคางทูม (Mumps) แยกรายตำบลจาก `VPDdashboard.html` มาฝังใน `dashboard.html` และปรับ `build_mmr2_vpd_ref()` ใน `sync_hdc_mmr2.py` ให้ซิงก์ระดับตำบลอัตโนมัติทุกเช้า
  - **วงคลื่นเรดาร์ VPD รายตำบลบนแผนที่ระดับอำเภอ:** เมื่อคลิกเข้าดูรายอำเภอ แสดงวงกลมโรคตามสี (แดง/ม่วง/น้ำเงิน) พร้อมวงคลื่นเรดาร์ (`.vpd-pulse`) เฉพาะตำบลที่มีผู้ป่วยและมี MMR2 `<95%`, ขยายรับเมาส์เมื่อชี้, แสดงรายละเอียด VPD ใน Tooltip ของตำบล และผ่านระบบกันชนไม่ให้ทับหมุด รพ.สต. หรือป้ายชื่อ
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `sync_hdc_mmr2.py`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → คลิกเข้าดู อ.ยางตลาด (ต.นาดี หัด 1, ต.บัวบาน คางทูม 1, ต.หัวงัว คางทูม 1) หรือ อ.กุฉินารายณ์ (ต.กุดค้าว, ต.กุดหว้า, ต.บัวขาว) → ตรวจสอบว่าเห็นวงกลมโรคพร้อมวงคลื่นเรดาร์ในตำบลที่ `<95%`, ชี้เมาส์ขยายตัวพร้อม Tooltip และไม่ซ้อนทับหมุด รพ.สต.

### `[Project v2.4.19 | MMR2 v2.9.16]` — 2026-12-16 (Numbered Unit Pins & Zero-Overlap Pin/Label/Tambon Layout)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มตัวเลขร้อยละในวงกลมหมุดหน่วยบริการ และอัปเกรดระบบกันชนให้วงกลม ป้ายชื่อหน่วยบริการ และป้ายชื่อตำบลไม่ซ้อนทับกันใน `dashboard.html` (`v2.9.16`):
  - **ตัวเลขในวงกลมหมุดหน่วยบริการ (`.map-unit-pin`):** ขยายขนาดวงกลมเป็น `26×26px` พร้อมแสดงตัวเลขร้อยละความครอบคลุมสีขาวตัวหนา (`Math.round(u.percent)` หรือ `-` เมื่อไม่มีเป้าหมาย) ตรงกลางวงกลมทุกแห่ง
  - **กันชนวงกลมไม่ให้ซ้อนกัน (Screen-Space Pin Repulsion):** เพิ่มตัวคำนวณแยกวงกลมหมุดหน่วยบริการใน `layoutMapLabels()` ระยะห่างขั้นต่ำ `31px` ผ่าน `--pin-dx` / `--pin-dy` ทำให้หมุดที่อยู่ใกล้กันในตำบลเดียวกันกระจายตัวชัดเจนไม่ซ้อนทับกันในทุกระดับซูม
  - **กันชนตัวหนังสือกับวงกลมและชื่อตำบล:** บันทึกกรอบของทุกวงกลมลงใน `placed[]` ก่อนวางป้ายชื่อหน่วยบริการ (`.map-unit-label` ยึดตำแหน่งตามหมุดที่ขยับแล้ว) และป้ายชื่อตำบล (`.map-tambon-label` ใน `mmr2LabelLayer`) เพื่อให้ตัวหนังสือไม่ทับวงกลมและไม่ทับกันเอง
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → คลิกเข้าดู อ.กุฉินารายณ์ หรืออำเภอที่มีหลาย รพ.สต. ในตำบลเดียวกัน → ตรวจสอบว่าทุกวงกลมมีตัวเลขร้อยละอยู่ข้างใน ไม่มีวงกลมซ้อนกัน ป้ายชื่อหน่วยบริการไม่โดนวงกลมทับ และป้ายชื่อตำบล (`ต.xxx`) วางอยู่ในพื้นที่ว่างไม่ซ้อนทับ

### `[Project v2.4.18 | MMR2 v2.9.15]` — 2026-12-16 (Fix Choropleth Color Reset on Hover & Add Subdistrict Labels on District Map)
- **สิ่งที่แก้ไข / เพิ่ม:** แก้ปัญหาแผนที่อำเภอเปลี่ยนเป็นสีฟ้าค่าเริ่มต้นของ Leaflet หลังเอาเมาส์ชี้ และเพิ่มป้ายชื่อตำบลในโหมดระดับอำเภอใน `dashboard.html` (`v2.9.15`):
  - **เก็บเฉดสีตามผลงาน (`_baseStyle`):** บันทึกสไตล์สีตามเกณฑ์ผลงานของแต่ละอำเภอไว้บน `layer._baseStyle` และใช้ `lyr.setStyle(lyr._baseStyle)` แทน `mmr2BoundaryLayer.resetStyle(lyr)` ใน `highlightMapDistrict()` ทำให้เฉดสีตามเกณฑ์ความครอบคลุม (`100%` ฟ้า, `95–99%` เขียวเข้ม, `90–94%` เขียวอ่อน, `85–89%` ส้ม, `<85%` แดง) คงอยู่ถูกต้องเสมอทั้งตอนชี้และหลังเอาเมาส์ออก
  - **แสดงชื่อตำบลบนแผนที่ระดับอำเภอ (`.map-tambon-label`):** เมื่อคลิกเลือกอำเภอ แสดงป้ายชื่อตำบล (`ต.ชื่อตำบล`) แบบโปร่งแสงขอบเส้นประตรงกลางแต่ละตำบลแยกความต่างจากป้ายชื่อหน่วยบริการชัดเจน (`zIndexOffset: -50`)
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → ตรวจสอบว่าทั้ง 18 อำเภอแสดงเฉดสีตามผลงาน (แดง/ส้ม/เขียว/ฟ้า) และเมื่อชี้เมาส์เข้า–ออกสีไม่เพี้ยนเป็นสีฟ้า → คลิกเลือกอำเภอใดก็ได้เพื่อตรวจสอบว่าแสดงชื่อตำบล (`ต.xxx`) ครบทุกตำบลพร้อมเส้นประและสีผลงานรายตำบล

### `[Project v2.4.17 | MMR2 v2.9.14]` — 2026-12-16 (5-Suite Interactive Leaflet Map Effects)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มเอฟเฟคแผนที่ครบทั้ง 5 ชุดใน `dashboard.html` (`v2.9.14`) พร้อมเปลี่ยน renderer เป็น SVG (`preferCanvas: false`) เพื่อให้ transition คมชัดและรองรับ CSS animation เต็มรูปแบบ (ปิดอัตโนมัติใน `@media print` และ `prefers-reduced-motion`):
  1. **Radar Pulse Ring (`.map-vpd-circle.vpd-pulse`):** วงคลื่นเรดาร์แผ่ออกตามสีโรค (แดง/ม่วง/น้ำเงิน) รอบจุดพบผู้ป่วย VPD ในอำเภอที่ความครอบคลุม `<95%` พร้อมขยายรับเมาส์เมื่อชี้
  2. **Spotlight Hover:** ชี้เมาส์บนอำเภอในโหมดจังหวัดจะเน้นขอบสีน้ำเงินเข้ม (`weight: 3.4`, `fillOpacity: 0.92`) และดรอปความทึบอำเภออื่นลงเบาๆ (`0.36`) เพื่อโฟกัสพื้นที่ชัดขึ้น
  3. **Card ↔ Map Bidirectional Sync (`highlightMapDistrict`):** ชี้เมาส์ที่การ์ดอำเภอด้านบนจะไฮไลต์อำเภอนั้นและป้ายชื่อบนแผนที่แบบเรียลไทม์ทันที
  4. **Smooth Fly-In Zoom & Staggered Pin Pop-In:** สลับระหว่างจังหวัดและอำเภอด้วย `flyToBounds` (`0.55s`) ก่อนล็อกขอบเขต `maxBounds` + `minZoom` พร้อมหมุด รพ.สต. (`.map-unit-pin`) เด้งโผล่ทีละจุด (`unitPinPopIn`) และขยายตัวรับเมาส์
  5. **100% Sparkle Halo (`.map-unit-pin.perfect-100`):** หมุด รพ.สต. ที่ทำได้ `100%` มีวงแสงสีฟ้ากะพริบเบาๆ พร้อมดาวสีทอง `★` มุมบนขวา
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → ชี้เมาส์ที่การ์ดอำเภอและดูแผนที่ไฮไลต์ตาม → สังเกตวงคลื่นเรดาร์บนอำเภอเสี่ยงสูงที่มีผู้ป่วย VPD → คลิกเข้าดูอำเภอเพื่อดูการบินซูม (`flyToBounds`) หมุด รพ.สต. เด้งโผล่ทีละจุด และดาว `★` พร้อมแสงสีฟ้าบนหน่วยบริการที่ได้ `100%`

### `[Project v2.4.16 | MMR2 v2.9.13]` — 2026-12-16 (De-Overlapped VPD Map Badges & Dynamic Province/District Map Lock)
- **สิ่งที่แก้ไข / เพิ่ม:** แก้ปัญหาวงกลมโรค VPD ซ้อนทับกันบนแผนที่ และล็อกขอบเขตแผนที่ตามระดับจังหวัด/อำเภอใน `dashboard.html` (`v2.9.13`):
  - **วงกลมโรค VPD ไม่ซ้อนกันทุกซูมเลเวล:** รวมวงกลมโรคในอำเภอเดียวกัน (หัด / หัดเยอรมัน / คางทูม) ไว้ในกลุ่ม `.map-vpd-cluster` (`display: inline-flex; gap: 4px; zIndexOffset: 600`) แทนการคำนวณพิกัดลองจิจูดแยกจุดที่ทำให้ซ้อนกันตอนซูมออก พร้อมอัปเดต `layoutMapLabels()` ให้กันชนทั้งระหว่างวงกลมโรคข้ามอำเภอและระหว่างป้ายชื่ออำเภอกับวงกลมโรค (แม้ปิดป้ายชื่ออำเภอก็ยังกันชนให้)
  - **ล็อกขอบเขตแผนที่ (`lockMapToBounds`):** ตั้ง `maxBoundsViscosity: 1.0`, `bounceAtZoomLimits: true`, `scrollWheelZoom: true` และคำนวณ `minZoom` + `maxBounds` แบบไดนามิก:
    - โหมด **ภาพรวมจังหวัด (`ทั้งหมด`)**: ล็อกกรอบอยู่ที่จังหวัดกาฬสินธุ์ (`pad(0.06)`) ซูมเข้า-ออกดูรายอำเภอได้ แต่เลื่อนออกไปจังหวัดอื่นไม่ได้
    - โหมด **รายอำเภอ**: ล็อกกรอบอยู่ที่อำเภอที่เลือก (`pad(0.12)`) ซูมเข้า-ออกดูรายตำบลและหน่วยบริการได้ แต่เลื่อนออกนอกอำเภอไม่ได้
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → ดู อ.ยางตลาด และอำเภอที่มีหลายโรคบนแผนที่ว่าวงกลมโรคเรียงข้างกันชัดเจนไม่ซ้อนกันและไม่ทับป้ายชื่อ → ลองลากแผนที่ออกนอกจังหวัดกาฬสินธุ์ (ต้องถูกล็อก) → คลิกเลือกการ์ดอำเภอแล้วลองลากออกนอกอำเภอ (ต้องถูกล็อกเฉพาะอำเภอนั้น แต่ซูมเข้า-ออกดูตำบลได้ปกติ)

### `[Project v2.4.15 | MMR2 v2.9.12]` — 2026-12-16 (5-Suite Interactive Micro-Effects & Print-Safe Animations)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มชุดเอฟเฟค Micro-Interactions ครบทั้ง 5 ชุดใน `dashboard.html` (`v2.9.12`) พร้อมปิดอัตโนมัติใน `@media print` และ `prefers-reduced-motion`):
  1. **KPI Count-Up (`animateCountValue`):** ตัวเลขเป้าหมาย ฉีดได้ ร้อยละ และยังไม่ฉีด วิ่งนับขึ้นนุ่มๆ (`460ms` ease-out cubic) พร้อมเอฟเฟคเด้งเบาๆ (`.fx-pop`) ทุกครั้งที่เปลี่ยนปี ไตรมาส สังกัด หรืออำเภอ
  2. **Soft Risk Pulse:** จุดชีพจรสีแดง (`.dc-risk-dot`) และเงาเรืองแสงเตือนเบาๆ (`.risk-pulse`) เฉพาะการ์ดอำเภอเสี่ยงสูง (`<95%` + พบผู้ป่วย VPD)
  3. **Pastel Mini Confetti (`launchCuteConfetti`):** ประกายดาวพาสเทลโปรยเบาๆ (~1 วินาที) เมื่อคลิกเลือกอำเภอหรือเปิดหน้ารายละเอียดหน่วยบริการที่ทำผลงานได้ `100%`
  4. **Color-Matched Hover Lift & Shimmer:** การ์ดอำเภอและการ์ด Proactive Hub ลอยขึ้นพร้อมเงาเรืองแสงตามโทนสีเกณฑ์ และแถบแสง Shimmer วิ่งผ่านบนปุ่ม `ส่งออกเพื่อ LINE` กับ `สรุปข้อมูลผู้บริหาร`
  5. **Staggered Reveal (`.fx-stagger-in`):** การ์ดอำเภอและการ์ด Proactive Hub ลอยขึ้นมาต่อเนื่องกันเป็นจังหวะเมื่อสลับตัวกรอง
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → สลับปี/ไตรมาสเพื่อดูตัวเลข KPI วิ่งนับขึ้นและ Staggered Reveal → สังเกตจุดชีพจรสีแดงบนการ์ดอำเภอเสี่ยงสูง → คลิกหน่วยบริการที่ได้ 100% เพื่อดูประกายดาวฉลอง → ทดสอบสั่งพิมพ์ว่าไม่มีเอฟเฟคค้างบนกระดาษ

### `[Project v2.4.14 | MMR2 v2.9.11]` — 2026-12-16 (Expanded 2:1 Side-by-Side Chart Proportions & Wrapped Agency Labels)
- **สิ่งที่แก้ไข / เพิ่ม:** ขยายพื้นที่กราฟแท่งผลงานรายอำเภอไปทางขวามากขึ้นและปรับกราฟแท่งเปรียบเทียบสังกัดให้กระชับสมดุลใน `dashboard.html` (`v2.9.11`):
  - **สัดส่วน 2:1 (~67% / 33%):** ปรับ `.charts-container` เป็น `minmax(0, 2fr) minmax(0, 1fr)` (และ `1.75fr : 1fr` ช่วง `641px–960px`) เพื่อให้กราฟรายอำเภอทั้ง 18 อำเภอมีพื้นที่หายใจกว้างขึ้น แท่งกราฟ (`maxBarThickness: 40`) และชื่ออำเภอ (`11px`) ไม่เบียดกัน
  - **กราฟเปรียบเทียบสังกัดสมดุล:** ปรับความหนาแท่งกราฟสังกัด (`maxBarThickness: 84`) และขึ้นบรรทัดใหม่ให้ชื่อสังกัดยาว (`สำนักงานสาธารณสุข / จังหวัด (สสจ.)`, `องค์การบริหาร / ส่วนจังหวัด (อบจ.)`) อ่านตรงๆ ไม่เอียงและไม่ชนขอบ
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` บน PC และหน้าต่างพรีวิว ตรวจสอบว่ากราฟรายอำเภอกว้าง ~2 ใน 3 ของแถว แท่งและชื่ออำเภอโปร่งไม่อึดอัด และกราฟสังกัดด้านขวาแสดง 2 บรรทัดอ่านชัดสมดุล

### `[Project v2.4.13 | MMR2 v2.9.10]` — 2026-12-16 (Fix Conflicting Breakpoints Stacking Side-by-Side Charts)
- **สิ่งที่แก้ไข / เพิ่ม:** แก้สาเหตุที่การ์ดกราฟรายอำเภอและกราฟเปรียบเทียบสังกัดยังเรียงบน–ล่างในหน้าต่างขนาดกลาง/Canvas (`641px–991px`) ใน `dashboard.html` (`v2.9.10`):
  - **ล้าง Media Query ซ้ำซ้อน:** ลบกฎเก่า `.charts-container { grid-template-columns: 1fr !important; }` ที่ซ่อนอยู่ใน `@media (max-width: 991px)` และ `@media (max-width: 768px)` และลดจุดเปลี่ยนเป็นเรียงบน–ล่างให้เกิดเฉพาะจอมือถือแนวตั้ง (`<= 640px`) เพื่อให้หน้าจอ PC, แท็บเล็ต และหน้าต่างแบ่งครึ่งแสดงซ้าย–ขวาแถวเดียวกัน 50/50 ตลอด
  - **ป้องกันตัวเลขซ้อนบนกราฟสังกัด:** ปิด `datalabels` ซ้ำซ้อนบน `agencyChart` เนื่องจาก `agencyBarGlossPlugin` วาดป้ายตัวเลขบนยอดแท่งอยู่แล้ว
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` ทั้งแบบเต็มจอและหน้าต่างพรีวิว (> 640px) ตรวจสอบว่าการ์ดกราฟแท่งผลงานรายอำเภออยู่ด้านซ้าย และกราฟแท่งเปรียบเทียบสังกัดอยู่ด้านขวาในแถวเดียวกันทันที

### `[Project v2.4.12 | MMR2 v2.9.9]` — 2026-12-16 (Clean 50/50 Side-by-Side Chart Cards Matching PCV Style)
- **สิ่งที่แก้ไข / เพิ่ม:** ปรับเลย์เอาต์การ์ดกราฟแท่งผลงานรายอำเภอ (ซ้าย) และกราฟแท่งเปรียบเทียบสังกัด (ขวา) ให้เป็นแบบ **50/50 สะอาดตา** ตามรูปแบบตัวอย่างใน `dashboard.html` (`v2.9.9`):
  - **Equal 50/50 Grid:** ปรับ `.charts-container` เป็น `grid-template-columns: repeat(2, minmax(0, 1fr))` ความสูงเท่ากัน (`430px`) บนเดสก์ท็อป และเรียงซ้อนอัตโนมัติเมื่อหน้าจอ `<= 960px`
  - **การ์ดขาวสะอาดตา:** เอาพื้นหลังพาสเทลชั้นนอก กรอบซ้อนชั้นใน และมาสคอตหัวการ์ดออก ใช้หัวข้อแถบสีซ้าย + คำอธิบายเส้นเป้าหมาย 90% / 95% ด้านล่าง ให้พื้นที่กราฟกว้างโปร่งเต็มการ์ดทั้งสองฝั่ง
  - **สัดส่วนแท่งกราฟและตัวเลข:** ปรับแท่งกราฟรายอำเภอให้เรียวคม (`maxBarThickness: 26`, `borderRadius: 10`) และปรับแท่งกราฟสังกัดให้กว้างสมดุล (`maxBarThickness: 170`) พร้อมเปิดแสดงตัวเลขร้อยละบนยอดแท่งกราฟสังกัด
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` บน PC (> 960px) ตรวจสอบว่าการ์ดซ้ายและขวากว้างเท่ากัน 50/50 ความสูงเสมอกัน หัวข้อและเส้นเป้าหมาย 90%/95% เรียงสะอาดตา แท่งกราฟสังกัดมีตัวเลขกำกับด้านบน

### `[Project v2.4.11 | MMR2 v2.9.8]` — 2026-12-16 (Side-by-Side Balanced District & Agency Bar Charts)
- **สิ่งที่แก้ไข / เพิ่ม:** จัดวางกราฟแท่งผลงานรายอำเภอ (ซ้าย) และกราฟแท่งเปรียบเทียบสังกัด (ขวา) ให้อยู่แถวเดียวกันอย่างสมดุลใน `dashboard.html` (`v2.9.8`):
  - **สัดส่วน Grid แถวเดียวกัน:** ปรับ `.charts-container` เป็น `grid-template-columns: minmax(0, 1.85fr) minmax(0, 1fr)` (`align-items: stretch`) ให้ฝั่งซ้าย (~65%) รองรับ 18 อำเภอได้ไม่อึดอัด และฝั่งขวา (~35%) แสดงกราฟสังกัดได้พอดี พร้อมเรียงซ้อนอัตโนมัติบนหน้าจอ `<= 1024px`
  - **ความสูงและหัวการ์ดสมดุล:** ปรับความสูง `.chart-head-row` (`min-height: 70px`), ย่อขนาดมาสคอตการ์ดสังกัด (`118×58px`), ซ่อนเมฆกลางที่กินพื้นที่ และตั้ง `.canvas-container` ให้ `flex: 1 1 auto` เพื่อให้ขอบการ์ดและพื้นที่กราฟซ้าย–ขวาเสมอกันพอดี
  - **สัดส่วนแท่งกราฟ:** ปรับ `agencyChart` `maxBarThickness: 92` (จาก `280`) และปรับขนาดตัวอักษรแกน X ของ `districtChart` (`10.5px`) ให้คมชัดไม่เบียดกัน
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` บนหน้าจอ PC (> 1024px) แล้วตรวจสอบว่ากราฟแท่งผลงานรายอำเภออยู่ซ้ายและกราฟแท่งเปรียบเทียบสังกัดอยู่ขวาในแถวเดียวกัน ขอบล่างเสมอกัน แท่งกราฟสมดุล และบนมือถือ/แท็บเล็ต (`<= 1024px`) เรียงซ้อนลงมาปกติ

### `[Project v2.4.10 | MMR2 v2.9.7]` — 2026-12-16 (Copy Image Button on Service Unit Detail Modal)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มปุ่ม **`🖼️ คัดลอกรูปภาพ`** บริเวณมุมขวาบนของหน้าต่างรายละเอียดหน่วยบริการ (`#unitModal`) ข้างปุ่มปิด (`✕`) ใน `dashboard.html` (`v2.9.7`):
  - **ปุ่ม & Layout Responsive:** จัดกลุ่มปุ่มใน `.unit-modal-head-actions` ด้วยสไตล์ glass-pill เข้ากับหัวการ์ด พร้อมปรับขนาดกะทัดรัดอัตโนมัติบนหน้าจอมือถือ (`<= 768px`)
  - **ฟังก์ชัน `copyUnitModalImage()`:** ใช้ `html2canvas` เรนเดอร์การ์ด `#unitModal` แบบเต็มความสูง (ไม่โดนตัดแม้มีสโครลบาร์) พร้อมคัดลอกกราฟ `<canvas>` รายไตรมาส (`Q1–Q4`) และซ่อนปุ่มหัวการ์ดระหว่างจับภาพ เติมท้ายเครดิต `MMR2 Dashboard v2.9.7 · สสจ.กาฬสินธุ์`
  - **Clipboard + Fallback:** คัดลอกภาพ PNG ลง Clipboard (`ClipboardItem`) เพื่อกดวางใน LINE / เอกสารได้ทันที และหากเบราว์เซอร์ไม่รองรับจะดาวน์โหลดเป็นไฟล์ `.png` ให้โดยอัตโนมัติ
- **ไฟล์ที่เกี่ยวข้อง:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → คลิกแถวหรือกราฟของหน่วยบริการใดก็ได้เพื่อเปิด `#unitModal` → กดปุ่ม `🖼️ คัดลอกรูปภาพ` มุมขวาบน → ตรวจสอบว่าแสดงสถานะ `✓ คัดลอกรูปภาพแล้ว` และนำภาพไปวาง (`Ctrl+V`) ใน LINE หรือเอกสารได้ครบทั้งกราฟ ตาราง Q1–Q4 และเปรียบเทียบข้ามปีงบฯ

### `[Project v2.4.9 | MMR2 v2.9.6]` — 2026-12-16 (Single-Page Full A4 Print Fix for Executive Summary)
- **สิ่งที่แก้ไข / เพิ่ม:** แก้ปัญหาการกดปุ่ม `🖨️ พิมพ์ / PDF รายงานผู้บริหาร` แล้วข้อมูลออกไม่ครบหรือถูกตัดขอบใน `dashboard.html` (`v2.9.6`):
  - ปลดล็อก `html, body.printing-exec { overflow: visible !important; height: auto !important; }` (แก้การถูกตัดตามความสูงหน้าจอจาก `body.style.overflow = 'hidden'` ขณะเปิด Modal)
  - ซ่อนองค์ประกอบอื่นทั้งหมดระหว่างพิมพ์ (`#jpgPreviewModal`, `#toast`, `.btn-back-to-top` ฯลฯ) และจัดขนาด/ระยะห่างภายใน `.exec-modal-dialog` (`zoom: 0.92`, ฟอนต์ 10–11.5px, padding กะทัดรัด) ให้ทุกส่วน (Verdict, KPI 4 ช่อง, แถบความก้าวหน้า, กราฟแท่งสังกัด/ระดับผลงาน, Top 5/เร่งติดตาม, แนวโน้มรายปี และข้อเสนอแนะ) พิมพ์ออกครบจบเต็มหน้า A4 พอดี **1 หน้า**
- **ไฟล์ที่แก้ไข:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` → กด `📑 สรุปข้อมูลผู้บริหาร` → กด `🖨️ พิมพ์ / PDF รายงานผู้บริหาร` แล้วตรวจในหน้า Print Preview ว่าข้อมูลครบทุกหัวข้อบน A4 แผ่นเดียว

### `[Project v2.4.8 | MMR2 v2.9.5]` — 2026-12-15 (Pastel Proactive Intelligence Hub: 80/20 What-if, Monthly Pace, Multi-Year Cohort & HDC Data Quality)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มส่วน **ศูนย์วิเคราะห์เชิงรุกครบมิติ (`#proactiveHub`)** ในธีมพาสเทลการ์ตูน 4 การ์ดที่อัปเดตตามทุกตัวกรองใน `dashboard.html` (`v2.9.5`):
  1. **จำลองเก็บตก 80/20 (What-if Simulator):** เลือก `Top 5 / Top 10 / Top 15` หน่วยที่ขาดเป้ามากสุด พร้อมแถบจำลองเปอร์เซ็นต์ที่จะขยับขึ้นและปุ่มคลิกดูรายไตรมาสของแต่ละหน่วย
  2. **อัตราเร่งที่ต้องทำเพื่อแตะ 95% (Required Monthly Pace):** คำนวณยอดขาดเป้า 95%, จำนวนเด็กที่ต้องฉีดเฉลี่ยต่อเดือน/สัปดาห์ตามเดือนที่เหลือของปีงบประมาณ และชี้เป้า 3 พื้นที่ที่ต้องเร่งมากสุด
  3. **เด็กกลุ่มเสี่ยงสะสมข้ามปี (Multi-Year Susceptible Cohort):** รวมยอดเด็กที่ยังไม่ได้ฉีดสะสมข้ามปีงบประมาณ (2568–2570) แยกรายปี พร้อมชี้เป้า 5 พื้นที่สะสมสูงสุดเพื่อเฝ้าระวังคลัสเตอร์โรคหัด
  4. **ตรวจคุณภาพข้อมูล & เทียบสังกัด (HDC Audit):** นับหน่วยเป้าหมาย = 0, มีเป้าแต่ฉีด 0, และเกิน 100% พร้อมแถบเปรียบเทียบความครอบคลุมแยกสังกัด (สธ. vs อปท. ฯลฯ)
- **ไฟล์ที่แก้ไข:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` เลื่อนดูส่วนศูนย์วิเคราะห์เชิงรุก ลองกดสลับ `Top 5 / 10 / 15`, คลิกหน่วย/อำเภอ และทดสอบเปลี่ยนปีงบประมาณ/อำเภอทั้งบน PC และ Mobile

### `[Project v2.4.7 | MMR2 v2.9.4]` — 2026-12-15 (Balanced Wide PC Bars & Mobile Horizontal Bar Chart)
- **สิ่งที่แก้ไข / เพิ่ม:** ปรับสัดส่วนกราฟแท่งผลงานหลัก (`#districtChart`) ใน `dashboard.html` (`v2.9.4`) ให้สมดุลและอ่านง่ายทั้งบน PC และ Mobile:
  - **บน PC (`>680px`):** ขยาย `maxBarThickness` จาก `36` เป็น `78`, ตั้ง `barPercentage: 0.74`, `categoryPercentage: 0.82` และ `borderRadius: 16` เพื่อให้แท่งกราฟอวบสมดุลเต็มพื้นที่เมื่อดูรายอำเภอ (เช่น 10 หน่วยบริการ) ไม่ห่างกันเกินไป
  - **บนมือถือ (`≤680px`):** สลับกราฟเป็น **แนวนอน (`indexAxis: 'y'`)** อัตโนมัติ พร้อมปรับความสูงกล่องตามจำนวนแถว (`34px/แถว`) และปรับ `barTargetLinesPlugin` + `districtBarGlossPlugin` ให้รองรับแนวตั้งและแนวนอนครบถ้วน เพื่อให้อ่านชื่อหน่วยบริการและค่า `%` ได้ชัดเจนไม่เอียงซ้อนกัน
- **ไฟล์ที่แก้ไข:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` คลิกเลือกอำเภอ (เช่น อ.สมเด็จ) ทั้งบนจอ PC และ Mobile (≤680px)

### `[Project v2.4.6 | MMR2 v2.9.3]` — 2026-12-15 (Subdistrict Dashed-Border Choropleth Map on District Drill-down)
- **สิ่งที่แก้ไข / เพิ่ม:** เพิ่มขอบเขตแผนที่ระดับตำบลจริงครบทั้ง 134 ตำบล 18 อำเภอของจังหวัดกาฬสินธุ์ (`KALASIN_TAMBON_BOUNDARY`) ใน `dashboard.html` (`v2.9.3`):
  - เมื่อคลิกเลือกอำเภอจากกริดการ์ดหรือแผนที่ แผนที่จะวาด **เส้นประ (`dashArray: '5, 5'`) แบ่งเขตรายตำบล** ภายในขอบเขตอำเภอ พร้อม **ลงสีพื้นที่แต่ละตำบลตามระดับความครอบคลุม MMR2** (ชุดสี 5 ระดับเดียวกับแผนที่ระดับจังหวัด: 100%, 95–99%, 90–94%, 85–89%, <85%)
  - แสดง Tooltip สรุปยอดความครอบคลุมระดับตำบล (`ต.xxx · ความครอบคลุม % · ฉีด/เป้า · จำนวนหน่วย`) เมื่อชี้เมาส์หรือแตะบนพื้นที่ตำบล พร้อมไฮไลต์ขอบตำบล
- **ไฟล์ที่แก้ไข:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` แล้วคลิกการ์ดรายอำเภอ (เช่น อ.สมเด็จ, อ.สหัสขันธ์) ตรวจสอบว่ามีเส้นประแบ่งรายตำบล ลงสีตามเกณฑ์ความครอบคลุม และเมื่อกดกลับดูภาพรวมจังหวัดเส้นตำบลจะซ่อนกลับตามปกติ

### `[Project v2.4.5 | MMR2 v2.9.2]` — 2026-12-15 (Anti-Overlap Smart Labels for Risk Matrix & Leaflet Map)
- **สิ่งที่แก้ไข / เพิ่ม:** แก้ปัญหาป้ายชื่อซ้อนทับกันทั้งบนหน้าจอ Desktop และ Mobile ใน `dashboard.html` (`v2.9.2`):
  1. **Risk Matrix (`#riskMatrixChart`):** เปลี่ยนจากการวางป้ายคงที่ด้านบนเป็นปลั๊กอิน `smartScatterLabelsPlugin` ที่คำนวณกล่องข้อความจริง (AABB collision detection) จัดลำดับความสำคัญให้พื้นที่เสี่ยงสูงก่อน หาตำแหน่งว่างรอบจุดอัตโนมัติ (บน/ล่าง/ซ้าย/ขวา/เหลื่อมชั้น) พร้อมพื้นหลังแคปซูลขาวและเส้นโยงเมื่อต้องขยับไกลจุด
  2. **แผนที่ Leaflet (`#mmr2Map`):** เพิ่มระบบ `layoutMapLabels()` จัดตำแหน่งป้ายชื่อหน่วยบริการและชื่ออำเภออัตโนมัติใน 12 ทิศทางรอบจุด (และคำนวณใหม่ทุกครั้งที่ซูม/เลื่อน/ปรับขนาดจอ) โดยให้หน่วยที่ความครอบคลุมต่ำกว่าได้แสดงก่อน และซ่อนป้ายที่แน่นเกินไปชั่วคราวจนกว่าจะซูมเข้า (ยังคงแตะจุดเพื่อดูข้อมูลได้ครบทุกหน่วย)
- **ไฟล์ที่แก้ไข:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` ทั้งบนคอมพิวเตอร์และมือถือ ดูกราฟ Risk Matrix และคลิกเลือกอำเภอ (เช่น อ.สหัสขันธ์) เพื่อดูป้ายชื่อหน่วยบริการบนแผนที่ พร้อมลองซูมเข้า-ออก

### `[Project v2.4.4 | MMR2 v2.9.1]` — 2026-12-15 (Cute Kids/Cartoon Compact Header & Rainbow Control Panel)
- **สิ่งที่แก้ไข / เพิ่ม:**
  1. **ปรับส่วนหัว `dashboard.html` (`v2.9.1`) ให้กะทัดรัดและสมดุลขึ้น:** จัด `.header-right-stack` เป็นแนวนอน (`row-reverse`) วางภาพพยาบาลและเด็กน้อย (`width: 118px`, เพิ่มแอนิเมชันลอยเบาๆ `heroKidsFloat`) ข้างปุ่มดำเนินการ 3 สี ช่วยลดความสูงและพื้นที่ว่างของ Header ลงอย่างสมดุล
  2. **ออกแบบโทนการ์ตูนเด็กๆ พาสเทลสดใส:** ปรับพื้นหลัง Header เป็นฟ้าพาสเทลสดใสพร้อมแสงกลมนุ่มนวล, ปุ่มดำเนินการสไตล์ลูกอม 3 มิติขอบขาว, แถบสายรุ้งพาสเทล 4 สีบน `.scope-bar`, ป้ายหัวข้อ `.scope-label` ทรงแคปซูลสีฟ้าอ่อน และปุ่มกรองเด้งนุ่มนวลตอนชี้เมาส์
  3. **ปรับเลขเวอร์ชันให้ตรงกันทั้งไฟล์:** อัปเดต `#versionBadge`, `#versionFooter` และ `APP_VERSION` เป็น `v2.9.1`
- **ไฟล์ที่แก้ไข:** `dashboard.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `dashboard.html` ในเบราว์เซอร์ (Desktop/Mobile) ตรวจสอบความสมดุลของ Header และการทำงานของปุ่ม LINE, ผู้บริหาร, CSV, ตัวกรองปี/ไตรมาส/ตรวจราชการ

### `[Project v2.4.3 | Portal v2.3.5]` — 2026-12-15 (Card Hover Pop/Scale & Unified MMR2 Royal-Blue Card Theme)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **Hover พองและขยายใหญ่ทั้ง 5 เมนู (`.menu-card:hover`):** เพิ่มเอฟเฟกต์ `scale(1.035) translateY(-5px)` พร้อมแอนิเมชันแบบสปริง (`cubic-bezier(0.34, 1.56, 0.64, 1)`), `z-index: 20` และวงแสงเรืองสีประจำเมนู (`--card-hover-ring`) เพื่อให้การ์ดที่ชี้เมาส์พองเด่นชัดเหนือการ์ดอื่นทันที

  2. **ปรับการ์ด MMR2 ให้ใช้พื้นหลังเหมือนเมนูอื่น:** เปลี่ยน `.card-mmr2` จากพื้นไล่เฉดสีฟ้าเป็นพื้นหลังมาตรฐาน (`var(--card-bg)`) พร้อมออกแบบชุดสี **Royal Blue (`#2563eb` / `#1d4ed8`)** — กรอบสีน้ำเงิน `#93c5fd` (Hover `#2563eb`), ป้ายสถานะ `.pill-mmr2` สีฟ้าอ่อนตัวอักษรน้ำเงิน, ไอคอนโล่บนวงกลม `#dbeafe`, และปุ่ม `.cta-mmr2` สีน้ำเงินไล่เฉดตัวอักษรขาวขอบ `#93c5fd` ให้เข้าชุดกับทั้ง 5 เมนู

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

* **วิธีทดสอบ:** เปิด `index.html` แล้วนำเมาส์ชี้ทั้ง 5 การ์ด ตรวจสอบว่าการ์ดพองขยายและเรืองแสงชัด ไม่โดนการ์ดข้างเคียงบัง และการ์ด MMR2 แสดงผลกลมกลืนกับอีก 4 เมนูทั้งโหมดสว่างและ Dark Mode

### `[Project v2.4.2 | Portal v2.3.4]` — 2026-12-15 (High-Visibility Pulsing CTA Buttons on All 5 Portal Cards)

* **สิ่งที่แก้ไข / เพิ่ม:** ปรับปุ่มเปิดหน้าแดชบอร์ด (`.card-cta`) ทั้ง 5 เมนูใน `index.html` (`v2.3.4`) ให้โดดเด่นและสังเกตเห็นได้ทันที:

  * เพิ่มกรอบ `2px solid` ที่ตัดกับพื้นหลังชัดเจน และปรับพื้นหลังปุ่ม PCV/EPI/Flu/VPD เป็นสีทึบไล่เฉดตัวอักษรขาว (ส่วน MMR2 ใช้พื้นขาวตัวอักษรน้ำเงินเข้มตัดขอบทอง `#fde047`)

  * เพิ่มแอนิเมชันแสงเรืองกระพริบที่กรอบ (`ctaRingPulse`) และลูกศรขยับ (`ctaArrowNudge`) วนซ้ำทุก 1.8 วินาที ทั้งบนหน้าจอ Desktop และ Mobile

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

* **วิธีทดสอบ:** เปิด `index.html` ในเบราว์เซอร์ (ทั้งโหมดสว่าง/มืด และขนาด Desktop/Mobile) ตรวจสอบว่าปุ่ม `.card-cta` ทั้ง 5 การ์ดมีกรอบชัดและกระพริบเรียบร้อย โดยไม่ดันเลย์เอาต์ 1 หน้าจอล้น

### `[Project v2.4.1 | Portal v2.3.3 | MMR2 v2.8.1]` — 2026-12-14 (Official MOPH Seal & Balanced Header Layout)

* **สิ่งที่แก้ไข / เพิ่ม:** เปลี่ยนโลโก้ด้านซ้ายใน `dashboard.html` (`v2.8.1`) และ `index.html` (`v2.3.3`) เป็นตราสัญลักษณ์กระทรวงสาธารณสุขจริง (`assets/moph-logo.png`) พร้อมจัดระยะห่างและขนาดองค์ประกอบในแถบ Header ของหน้า MMR2 ให้สมดุล

* **ไฟล์ที่สร้าง/แก้ไข:** `assets/moph-logo.png`, `dashboard.html`, `index.html`, `DEVELOPMENT.md`

### `[Project v2.4.0 | MMR2 v2.8.0]` — 2026-12-14 (MMR2 Pastel Illustrated UI Redesign)

* **สิ่งที่แก้ไข / เพิ่ม:**

  * ปรับโฉม [dashboard.html](dashboard.html) (`v2.8.0`) ให้สอดคล้องกับหน้า Portal และภาพต้นแบบ:

    * แบนเนอร์หัวเว็บสีน้ำเงิน-ฟ้าไล่เฉดพร้อมตราสัญลักษณ์ สธ., ข้อความ `MMR2` สีทอง, ภาพประกอบพยาบาลถือโล่และเด็กน้อย (`assets/mmr2-hero-art.png`) และปุ่มดำเนินการ 3 สีแบบ Pill (LINE เขียว, ผู้บริหาร ส้ม, CSV ม่วง)

    * แผงควบคุมสีขาวโค้งมนพร้อมปุ่ม Active สีน้ำเงิน-ม่วง และแถบแจ้งเตือนสีฟ้าอ่อน

    * การ์ด KPI 4 สีพาสเทลพร้อมคลื่นสีด้านล่างและไอคอน SVG ใหม่ (โล่เป้าหมาย, เข็มฉีดยา, บอร์ดเช็กลิสต์, นาฬิกาทราย)

    * ปรับแถบเตือน VPD เป็นโทนชมพูพาสเทล และเพิ่มแถบริบบิ้นสโลแกน `💗 สร้างภูมิคุ้มกัน เพื่อสุขภาพที่ดีกว่า ของคนกาฬสินธุ์ 💗` ด้านล่าง

* **ไฟล์ที่สร้าง/แก้ไข:** `dashboard.html`, `assets/mmr2-hero-art.png`, `DEVELOPMENT.md`

### `[Project v2.3.2 | Portal v2.3.2]` — 2026-12-14 (Fix Mobile Card Overlap)

* **สิ่งที่แก้ไข / เพิ่ม:** จำกัด `height: 100dvh; overflow: hidden` ไว้เฉพาะหน้าจอ PC (`min-width: 1081px`) และปลดล็อก flow บนมือถือ/แท็บเล็ต (`flex: none; overflow-y: auto`) พร้อมจัดกริดการ์ด 5 เมนู (MMR2 + 2×2) และ Auto-Sync 2 คอลัมน์ให้ไม่ซ้อนทับกันและอ่านชัดบนมือถือ

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

### `[Project v2.3.1 | Portal v2.3.1]` — 2026-12-14 (Balance Top Hero & Bottom Showcase Proportions)

* **สิ่งที่แก้ไข / เพิ่ม:** ขยายความสูงและขนาดตัวอักษร/มาสคอตของ Hero Banner ด้านบน และส่วน Showcase + คลื่นสีน้ำเงินด้านล่างใน `index.html` (`v2.3.1`) ให้สมดุลเต็มตาและยังคงพอดี 1 หน้าจอ

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

### `[Project v2.3.0 | Portal v2.3.0]` — 2026-12-14 (Single-Screen Zero-Scroll Fit on Desktop & Mobile)

* **สิ่งที่แก้ไข / เพิ่ม:**

  * ปรับขนาด, padding, gap และสัดส่วนการ์ดใน `index.html` (`v2.3.0`) ด้วย `100dvh` flex layout เพื่อให้ทุกองค์ประกอบ (Hero Banner, แถบกรอง/ค้นหา, การ์ด Bento 5 เมนู, Auto-Sync Schedule 5 ระบบ และ Footer 3 คุณค่า) แสดงผลพอดีใน **1 หน้าจอโดยไม่ต้องเลื่อนลง** ทั้งบนคอมพิวเตอร์และมือถือ (บนมือถือจัด Bento เป็น MMR2 เต็มแถว + 2x2 และ Auto-Sync เป็นแถบ 5 คอลัมน์กะทัดรัด; มี fallback scroll อัตโนมัติเฉพาะหน้าจอที่เตี้ยกว่า 620px)

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

### `[Project v2.2.0 | Portal v2.2.0]` — 2026-12-14 (Auto-Sync Schedule & Footer Redesign matching Reference)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **ปรับส่วน Auto-Sync Schedule ใน `index.html` (`v2.2.0`) ให้ตรงกับแบบรูปที่ 2:**

     * กล่องพื้นฟ้าอ่อนไล่เฉด + ไอคอนสายฟ้าวงกลมสีฟ้า + หัวข้อ `ตารางดึงข้อมูลอัตโนมัติทุกวัน (Auto-Sync Schedule)` (สีชมพูมาเจนต้า) + เส้นคั่นสีฟ้าอ่อน + ป้ายสีเขียว `ผ่านระบบอัตโนมัติครบถ้วน 5 ระบบสำหรับวันนี้แล้ว`

     * การ์ด 5 ระบบพร้อม **มุมโค้งสีแยก 5 สี** (ฟ้า, เขียวอ่อน, ม่วง, เหลืองส้ม, เขียวมิ้นต์), ไอคอน SVG ชัดเจน (เข็มฉีดยา, ขวดวัคซีน, บอร์ดเช็กลิสต์, ไวรัสยิ้ม, กราฟแท่งขึ้น) และปุ่มสถานะพาสเทลพร้อมวงกลมติ๊กถูกสีเขียว

  2. **ปรับส่วนล่าง Footer Showcase:**

     * ด้านซ้าย: พยาบาลพร้อมกล่องคำพูด `ข้อมูลพร้อม... เพื่อสุขภาพที่ดีกว่า ของคนกาฬสินธุ์ 💗`

     * ตรงกลาง: การ์ด 3 คุณค่าหลัก (`อัปเดตข้อมูล อัตโนมัติทุกวัน` | `ข้อมูลถูกต้อง เชื่อถือได้` | `ร่วมสร้างสุขภาพดี ให้ประชาชน`)

     * ด้านขวา: มาสคอตขวดวัคซีนถือโล่พื้นหลังโปร่งใส (`assets/mascot-vial.png`) วางบนคลื่นสีน้ำเงินด้านล่างสุด

* **ไฟล์ที่สร้าง/แก้ไข:** `index.html`, `assets/mascot-vial.png`, `DEVELOPMENT.md`

### `[Project v2.1.0 | Portal v2.1.0]` — 2026-12-14 (Kalasin Illustrated Portal UI Redesign)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **ออกแบบหน้าแรก `index.html` (`v2.1.0`) ใหม่ตามภาพต้นแบบ:**

     * แบนเนอร์คลื่นสีฟ้าไล่เฉดพร้อมภาพประกอบพระธาตุยาคูและดอกลีลาวดี (`assets/hero-kalasin-banner.jpg`) + ตราสัญลักษณ์ สธ. + สโลแกน `สร้างภูมิคุ้มกัน เพื่อสุขภาพที่ดีกว่า 💗` + นาฬิกาเวลาไทยและปุ่ม Dark Mode

     * มาสคอตพยาบาลถือโล่วัคซีนพื้นหลังโปร่งใส (`assets/mascot-nurse.png`) ด้านซ้ายของเลย์เอาต์ Bento 5 การ์ด (MMR2 การ์ดเด่นสีฟ้า 2 คอลัมน์, PCV เขียว, EPI ส้ม, ไข้หวัดใหญ่ ฟ้า, VPD ชมพู)

     * ตาราง Auto-Sync Schedule 5 ระบบเรียงตามเวลาจริงล่าสุด (`08:45` VPD → `09:00` MMR2 → `09:15` PCV → `09:30` EPI → `10:00` ไข้หวัดใหญ่) พร้อมป้ายไม้ `วัคซีนครบ เด็กไทยแข็งแรง 💗` และภาพโรงพยาบาลด้านล่าง

     * คงฟังก์ชันกรองหมวดหมู่, ค้นหาทันที, Dark Mode และคีย์ลัด `1–5` ครบถ้วน

* **ไฟล์ที่สร้าง/แก้ไข:** `index.html`, `assets/hero-kalasin-banner.jpg`, `assets/mascot-nurse.png`, `DEVELOPMENT.md`

### `[Project v2.0.0]` — 2026-12-14 (Portal Layout Redesign)

* **สิ่งที่แก้ไข / เพิ่ม:** ออกแบบหน้า Portal ใหม่ตามโจทย์ โดยเปลี่ยนการจัดวางเป็น asymmetric command-center grid

  * ขยายพื้นที่หน้าให้เมนูหายใจขึ้น และทำ MMR2 เป็น feature card หลัก

  * จัด PCV/EPI เป็นเมนูทางลัด และวาง Flu/VPD เป็นการ์ดกว้างแถวล่าง แทนกริด 3+2 แบบเดิม

  * เปลี่ยนการ์ดมือถือเป็นรายการแนวนอนอ่านง่าย และจัด Auto-Sync เป็นลำดับขั้นที่แยกสีชัด

  * คงข้อความ เมนู ลิงก์ ตัวกรอง ค้นหา แชร์ ธีม นาฬิกา และตรรกะ JavaScript เดิม

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

* **วิธีตรวจ:** เปิด `index.html` ในเบราว์เซอร์และตรวจภาพ desktop/mobile; ไม่ได้เปลี่ยนหรือตรวจตรรกะ JavaScript

* **งานค้าง / ข้อควรระวัง:** ไม่มี

### `[Project v1.9.0]` — 2026-12-14 (Godly-Inspired Portal Refinement)

* **สิ่งที่แก้ไข / เพิ่ม:** ปรับงานภาพหน้า Portal ต่อจากแนวทาง Light/Grid และ UI สุขภาพจาก Godly โดยไม่คัดลอกหน้าตาเว็บตัวอย่าง

  * ลดความเด่นของไล่สีและเงา ให้พื้นหลังมี texture บาง ๆ และให้การ์ดขาวอ่านง่าย

  * คุมส่วนหัวและสถานะเลือกหมวดหมู่เป็น teal/navy ให้ชัด แต่ไม่แย่งสายตาจากเมนู

  * ลดความโค้งและเอฟเฟ็กต์ของการ์ด พร้อมใช้แถบสีสั้นและสีประจำหมวดเป็นตัวแยกประเภท

  * ลดสีสันของ Auto-Sync ให้เหลือเส้นนำทางโทนเดียว และใช้แถบสีเล็กแยกขั้นตอน

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

* **วิธีตรวจ:** เปิด `index.html` และดูภาพหน้าจอ local desktop/mobile; ไม่ได้เปลี่ยนตรรกะ JavaScript

* **งานค้าง / ข้อควรระวัง:** ไม่มี

### `[Project v1.8.0]` — 2026-12-14 (Portal Visual Refresh)

* **สิ่งที่แก้ไข / เพิ่ม:** ปรับภาพกราฟิกหน้า Portal ให้มีลำดับสายตาและมิติชัดขึ้น โดยคงข้อความ ลำดับการ์ด โครงสร้างเมนู และ JavaScript เดิมไว้

  * ปรับพื้นหลังและส่วนหัวให้ใช้โทน teal–indigo ที่มีคอนทราสต์ชัดขึ้น

  * เพิ่มแสงเน้นประจำการ์ดและปรับพื้นผิว ปุ่ม และเงาให้สม่ำเสมอ

  * ทำแถบตาราง Auto-Sync ให้แยกแต่ละขั้นตอนด้วยสีประจำเมนู

  * เก็บการจัดวางตัวกรองและข้อความแบรนด์บนจอแคบไม่ให้เบียดกัน

* **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`

* **วิธีตรวจ:** เปิดหน้า `index.html` ในเบราว์เซอร์และตรวจภาพรวมบนจอ desktop กับ mobile; ไม่ได้เปลี่ยนหรือทดสอบตรรกะการทำงาน

* **งานค้าง / ข้อควรระวัง:** ไม่มี

### `[Project v1.7.0 | PCV/EPI/Flu v2.2.0]` — 2026-12-14 (Risk & Catch-up Matrix across PCV, EPI, Flu)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **`PCVdashboard.html` (`v2.2.0`):** เพิ่ม Catch-up Matrix (`#riskMatrixChart`) พล็อต `% ความครอบคลุม` เทียบ `จำนวนเด็กที่ขาดเป้า 95%` (คลิกจุดเพื่อกรองอำเภอได้ทันที)

  2. **`EPIdashboard.html` (`v2.2.0`):** เพิ่ม `EPI_VPD_REF` จาก `VPDdashboard.html` และ Risk Matrix (`#riskMatrixChart`) เทียบ `% ความครอบคลุม` กับ `ผู้ป่วยโรค EPI-VPD`

  3. **`Fludashboard.html` (`v2.2.0`):** เพิ่ม `FLU_VPD_REF` (`Influenza, (Flu)`) จาก `VPDdashboard.html` และ Risk Matrix (`#riskMatrixChart`) เทียบ `% ความครอบคลุม` กับ `ผู้ป่วยไข้หวัดใหญ่` (พร้อมแก้ hook `updateKPIs` ให้เรนเดอร์ทั้ง `#equityStatsBar` และ `#riskMatrixChart` ทันทีที่โหลดหน้า)

  4. **รวมไฟล์ `.md` ให้เหลือไฟล์เดียว:** ลบ `README.md` เดิมออกและใช้ `DEVELOPMENT.md` เป็นเอกสารกลางเพียงไฟล์เดียวของโปรเจค

* **ไฟล์ที่แก้ไข:**

  * `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`, `DEVELOPMENT.md` (และลบ `README.md`)

### `[Project v1.6.0 | PCV/EPI/Flu v2.1.0]` — 2026-12-14 (Feature Parity with MMR2 v2.7.0)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **`PCVdashboard.html` (`v2.1.0`) & `EPIdashboard.html` (`v2.1.0`):**

     * เพิ่มแถบสถิติความเหลื่อมล้ำ (`#equityStatsBar`: % หน่วยผ่าน 95%, % อำเภอผ่าน 95%, Median, Min–Max)

     * เพิ่มแถบติดตามความก้าวหน้ารายไตรมาส (`#paceTrackerBar`: Q1–Q4 คลิกกรองได้ทันที)

     * เพิ่ม `Δ ปีก่อน` (`yoyDelta`) บนการ์ด 18 อำเภอ, คอลัมน์ในตารางหลัก และไฟล์ส่งออก CSV

     * เพิ่มปุ่ม `🎯 เรียงตามขาดเป้า 95% มากสุด` และปุ่ม `📲 คัดลอกหน่วย <95% ส่ง LINE` (แสดงครบทุกหน่วย ไม่จำกัด 30 แห่ง)

  2. **`Fludashboard.html` (`v2.1.0`):**

     * เพิ่มแถบสถิติความเหลื่อมล้ำ (`#equityStatsBar`) และปุ่ม `📲 คัดลอกหน่วย <95% ส่ง LINE` (แสดงครบทุกหน่วย)

* **ไฟล์ที่แก้ไข:**

  * `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`, `DEVELOPMENT.md`

### `[Project v1.5.0 | MMR2 v2.7.0]` — 2026-12-14 (MMR2 Actionable Features: Risk Matrix, Pace Tracker & LINE Follow-up)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **Risk Matrix (`#riskMatrixChart`):** กราฟ Scatter 4 ช่องเทียบความครอบคลุม MMR2 (%) กับจำนวนผู้ป่วยหัด/หัดเยอรมัน/คางทูมจาก `MMR2_VPD_REF` (18 อำเภอ) พร้อมโซนสีพื้นที่เสี่ยงสูง (`<95%` + พบผู้ป่วย) และคลิกจุดบนกราฟเพื่อกรองอำเภอได้ทันที

  2. **Quarterly Pace Tracker (`#paceTrackerBar`):** แถบติดตามความก้าวหน้ารายไตรมาส Q1–Q4 เทียบเกณฑ์ 90%/95% ตามขอบเขตที่กรอง พร้อมคลิกสลับไปดูรายไตรมาสได้ทันที

  3. **ปุ่มคัดลอกรายชื่อหน่วยบริการ <95% ส่ง LINE (`copyFollowupLine()`):** เรียงตามจำนวนเด็กที่ขาดเป้า 95% มากสุดก่อน พร้อมยอดรวมและลิงก์แดชบอร์ด สำหรับส่งเข้ากลุ่ม LINE ระดับอำเภอ/จังหวัด

  4. **อัปเดตเวอร์ชันในโค้ด:** `APP_VERSION = 'v2.7.0'`, `#versionBadge`, `#versionFooter`

* **ไฟล์ที่แก้ไข:**

  * `dashboard.html`, `DEVELOPMENT.md`

### `[Project v1.4.0 | MMR2 v2.6.0]` — 2026-12-14 (MMR2 High-Impact Statistics & Cross-Repo Fixes)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **สถิติเชิงลึกใน `dashboard.html` (`v2.6.0`):**

     * **แถบสถิติความเหลื่อมล้ำ (`#equityStatsBar`):** แสดงสัดส่วนหน่วยบริการผ่านเกณฑ์ ≥95%, จำนวนอำเภอผ่าน ≥95%, ค่ามัธยฐาน (Median) และช่วงต่ำสุด–สูงสุด (Min–Max) ตามขอบเขตที่กรอง

     * **ตัวเลขเทียบปีก่อนหน้า (`Δ ปีก่อน` / `yoyDelta`):** คำนวณเทียบปีงบประมาณก่อนหน้าใน `buildScopedData()` และแสดงผลทั้งบนการ์ด 18 อำเภอ, คอลัมน์ใหม่แบบเรียงลำดับได้ในตารางหลัก (`data-col="yoyDelta"`), และในไฟล์ส่งออก CSV (`เทียบปีก่อน(%)`)

     * **Priority Catch-up (ขาดเป้า 95%):** ปรับคอลัมน์ตารางให้เรียงตาม `gap95` ได้โดยตรง (`data-col="gap95"`) พร้อมปุ่มลัด `🎯 เรียงตามขาดเป้า 95% มากสุด` (`sortByGap95()`) และปรับตรรกะเรียงค่า `null` ให้ไปอยู่ท้ายสุดเสมอ

  2. **แก้ไขข้อผิดพลาดย่อยทั้งระบบ:**

     * แก้ Tooltip เมนู `ไข้หวัดใหญ่` ใน `dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html` เป็น `(อัปเดตอัตโนมัติทุกวัน 10:00 น.)`

     * ล็อกเวอร์ชัน CDN (`chart.js@4.6.1`, `chartjs-plugin-datalabels@2.2.0`) ใน `Fludashboard.html` และ `VPDdashboard.html`

     * ปรับ Cron ของ `sync_vpd.yml` เป็น `08:45 น.` (`45 1 * * *`) ให้รันก่อน `sync_mmr2.yml` (`09:00 น.`) เพื่อให้ `MMR2_VPD_REF` ได้ข้อมูลวันปัจจุบัน

     * ปรับ `sync_mmr2.yml`, `sync_pcv.yml`, `sync_epi.yml` ให้ใช้ `uv run vpn_connect.py` และเพิ่มการแตกไฟล์ `deflate` (`zlib`) ใน `hdc_http.py`

* **ไฟล์ที่แก้ไข:**

  * `dashboard.html`, `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`, `VPDdashboard.html`

  * `hdc_http.py`, `.github/workflows/sync_*.yml`, `DEVELOPMENT.md`

### `[Project v1.3.0 | PCV v1.3.0]` — 2026-12-14 (PCV Drop-off Rate 2→4m & HDC FY2569 Verification)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **เพิ่มตัวชี้วัดอัตราขาดนัด 2 เดือน → 4 เดือน (Drop-off Rate) ใน `PCVdashboard.html`:**

     * คำนวณ `dropoff = pcv1 - pcv2` และ `dropoff_pct` ใน `buildScopedData()`

     * เพิ่มการ์ด KPI ที่ 4 (`#kpiDropoff`, `#kpiDropoffSub`) แสดงร้อยละและจำนวนเด็กที่ยังรอรับเข็ม 4 เดือน

     * เพิ่มคอลัมน์ `ขาดนัด 2→4ด.` แบบเรียงลำดับได้ (`data-col="dropoff_pct"`) ทั้งโหมดปกติและโหมดตรวจราชการ พร้อม Badge สีตามระดับ (`≥20%` แดง, `10–19%` ส้ม, `<10%` เขียวอ่อน, `0%` เขียว)

     * เพิ่มคอลัมน์ `ขาดนัด 2ด.→4ด. (คน)` และ `อัตราขาดนัด (%)` ในไฟล์ส่งออก CSV (`exportTableToCSV`)

  2. **ตรวจสอบข้อมูล HDC ปีงบฯ 2569 (`sync_hdc_pcv.py`):** ยิง API รายงาน 1.1 (`c88658f4d09acb8c76e6c06ffb58ebaf`, `year=2569`) แล้วพบว่ามีเพียง 1 แถวว่าง (`Rows with pcv1/pcv2 > 0: 0`) จึงยืนยันว่า `PCV_FIRST_YEAR = 2570` ใน `sync_hdc_pcv.py` ถูกต้องแล้ว ไม่ต้องแก้ไข

  3. **อัปเดตเวอร์ชันในโค้ด:** `APP_VERSION = 'v1.3.0'`, `#versionBadge`, `#versionFooter`

* **ไฟล์ที่แก้ไข:**

  * `PCVdashboard.html`

  * `DEVELOPMENT.md`

### `[Project v1.2.0 | PCV v1.2.0]` — 2026-12-14 (PCV Executive Brief, LINE Summary, Unit Modal & Leaflet Map)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **ปุ่มคัดลอกสรุปส่ง LINE (`copyLineSummary`):** สรุปยอดความครอบคลุมทั้ง PCV 2 เดือนและ 4 เดือน พร้อม Top 3 / พื้นที่เร่งติดตาม และ Toast แจ้งเตือน

  2. **หน้าต่างสรุปข้อมูลผู้บริหาร (`openExecSummary` / `#execModal`) + โหมดพิมพ์ PDF (`printExecSummary`):** แสดง Verdict, KPI 4 ช่อง (รวมส่วนต่าง 2ด.→4ด.), แถบความก้าวหน้า 90%/95%, การกระจายระดับผลงาน, ตารางเปรียบเทียบสังกัด, Top 5 / พื้นที่ <90% และข้อเสนอแนะเชิงปฏิบัติ

  3. **Unit Detail Modal (`openUnitModal` / `#unitModal`):** คลิกแถวหน่วยบริการในตารางเพื่อดูรายละเอียดรายไตรมาส Q1–Q4 (กราฟแท่งเปรียบเทียบ 2 เดือน vs 4 เดือน + ตารางรายไตรมาส + อัตราขาดติดตาม 2ด.→4ด.)

  4. **แผนที่ภูมิศาสตร์รายอำเภอ (Leaflet `#pcvMap` + `KALASIN_BOUNDARY`):** แสดงความครอบคลุมทั้ง 18 อำเภอพร้อมป้ายชื่อ/เปอร์เซ็นต์ Popup สรุปทั้ง 2 เข็ม และคลิกที่อำเภอบนแผนที่เพื่อกรองข้อมูลได้

  5. **อัปเดตเวอร์ชันในโค้ด:** `APP_VERSION = 'v1.2.0'`, `#versionBadge`, `#versionFooter`

* **ไฟล์ที่แก้ไข:**

  * `PCVdashboard.html`

  * `DEVELOPMENT.md`

### `[Project v1.1.0 | PCV v1.1.0]` — 2026-12-14 (PCV Inspection Fix & Version Tracking)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **แก้สูตรคำนวณโหมดตรวจราชการ (`insp1` / `insp2`) ใน `PCVdashboard.html`:** เพิ่ม helper `inspFactor()` และ `calcCoveragePct()` เพื่อคำนวณร้อยละเฉลี่ย 2 เข็ม (`(pcv1 + pcv2) / (target * 2) * 100`) แทนการหารด้วย `target` เดี่ยว (เดิมพุ่งสูงสุด 200%) โดยปรับให้สอดคล้องกันทั้งใน `buildScopedData()`, `buildDistrictGrid()`, `renderInsightsLists()`, `groupedBar()` และ `renderDashboard()`

  2. **อัปเดตข้อความที่คลาดเคลื่อน:** แก้ Tooltip เมนู `ไข้หวัดใหญ่` ให้ระบุว่าอัปเดตอัตโนมัติทุกวัน (10:00 น.) และแก้เวลาซิงค์ใน `renderNoDataBanner()` เป็น `09:15 น.` ตาม `sync_pcv.yml`

  3. **เพิ่มระบบเลขเวอร์ชันใน `PCVdashboard.html`:** เพิ่ม `APP_VERSION = 'v1.1.0'`, `#versionBadge`, `#versionFooter` และ CSS `.header-chip` / `.version-footer` ให้รูปแบบตรงกับ `dashboard.html`

* **ไฟล์ที่แก้ไข:**

  * `PCVdashboard.html`

  * `DEVELOPMENT.md`

### `[Project v1.0.0]` — 2026-12-14 (Baseline Study & Handoff Setup)

* **สรุป:** ศึกษาโครงสร้างโปรเจคทั้งหมดครบถ้วน และสร้างไฟล์ `DEVELOPMENT.md` เพื่อเป็นจุดอ้างอิงกลางสำหรับพัฒนาต่อระหว่างเครื่องทำงานและเครื่องที่บ้าน

* **ไฟล์ที่สร้าง/แก้ไข:** สร้าง `DEVELOPMENT.md`

### 2026-12-16 — `VPDdashboard.html` (Part 1 Upgrade) — Proactive Surveillance Hub, Executive Summary Modal & Zero-Case Award Card
- **Proactive Surveillance Hub (`#proactiveSurveillanceHub`)**: Added 4 VPD-specific epidemiological intelligence cards (Outbreak & 5-Year Median Watch with clickable exceeding-disease chips, Active Cluster Radar `≥2` cases/village with one-click Spot Map zoom, High-Risk Age Alert with top-3 age progress bars & vaccine cross-link, and Immunity Gap Priority ranking high-risk districts from `VPD_VAC_REF`).
- **Executive Summary Modal (`#vpdExecModal`)**: Added `📑 สรุปข้อมูลผู้บริหาร` modal with 4 executive KPIs, Top 5 Hotspot Districts, Active Clusters & High-Risk Age summary, and one-click LINE text copy, PNG poster capture (`html2canvas`), PNG download, and Print.
- **Zero-Case Digital Award Card (`#vpdAwardModal`)**: Added `🏅 การ์ดปลอดโรค (0 ราย)` certificate in exact MMR2 gold-bordered design with dropdown picker for all 0-case districts, pastel confetti, LINE image copy, and PNG download; preserved `VPD_DATA` and `VPD_VAC_REF` untouched.

### 2026-12-16 — `Fludashboard.html` (`v2.3.0`) — Full MMR2 Visual & Interactive Parity (Warm Amber Theme + 5-Tier Performance Colors)
- **Theme & Performance Color Separation**: Kept Influenza's **Warm Amber Sun** (`#d97706`/`#f59e0b`) as the primary UI theme (centered `FLU` `.header-mark`, toolbar, Proactive Hub, modals, FAB), while strictly applying 5-tier performance colors (`#0284c7`, `#059669`, `#65a30d`, `#ea580c`, `#dc2626`) across all district cards, choropleth map, Kawaii glossy bar charts, and badges.
- **Visual & Map Upgrades**: Upgraded to 6×3 flat pastel left-accent district cards, watermark-free `#f1f5f9` locked vector choropleth map with 134-tambon drill-down (`KALASIN_TAMBON_BOUNDARY`), MMR2-exact Kawaii glossy vertical bar chart (`#pctChart` `0%–118%` with #1 star-leaf badge + 90%/95% dashed lines), smart collision-avoiding pill labels with leader lines on `#riskMatrixChart`, Pastel Illustrated Insights Cards (`≥95%` / `<90%`), and Cute Pastel Proactive Intelligence Hub (80/20 What-if Top 5/10/15, Gap 90%/95%, V11 vs V12 progress breakdown, NHSO Audit).
- **5 Power Features, Digital Award Card & Mobile Parity**: Added District VS (`#vsModal`), Catch-up Simulator (`#simModal`), exact MMR2 Digital Award Card (`#awardModal` with picker + LINE copy/PNG + 2.5s auto-popup on `≥95%` units), Auto-Tour 18 Districts (`#tourBar`), Quick Search (`Ctrl+K` + lifted `.qs-fab`), `#unitModal` image/award buttons, 5-Zone Spotlight Hover, and full mobile responsiveness; preserved `const FLU_DATA` untouched for `sync_nhso_flu.py`.

### 2026-12-16 — `EPIdashboard.html` (`v2.3.4`) — Default Initial View Set to R-Score
- **Default Mode (`rscoreMode = true`)**: Changed the initial state of `EPIdashboard.html` to open directly in **R-Score** composite mode (overview across all active EPI vaccines), while still allowing one-click switching to any individual vaccine pill in reports 1.1 and 2.1.

### 2026-12-16 — `EPIdashboard.html` (`v2.3.3`) — Full Mobile Responsiveness Fix
- **Floating FAB Overlap Fix**: Lifted `.qs-fab` above `#btnBackToTop` (`bottom: 66px` desktop / `bottom: 58px` mobile) so the corner buttons never collide.
- **District Cards, Risk Matrix & Map Labels (`≤768px` / `≤720px`)**: Switched mobile `.district-card` from fixed `66px` height to flexible horizontal row (`min-height: 54px`) with clean text ellipsis matching MMR2 & PCV, adjusted `.risk-matrix-wrap` height to `280px` on mobile, and scaled `.map-tambon-label` down to `9px`.
- **Modals & Power Tools (`#execModal`, `#unitModal`, `#awardModal`, `.tour-hud`, `.tool-pill-btn`)**: Added full MMR2-parity mobile layouts for Executive Summary Modal (2-col KPI/action grids, `94dvh`), Unit Modal (compact action buttons, wrapping head), Digital Award Card (`≤560px` compact typography + full-width LINE/PNG buttons), constrained Auto-Tour HUD (`max-width: calc(100vw - 20px)`), and compact toolbar pills.

### 2026-12-16 — `PCVdashboard.html` (`v2.3.7`) — Full Mobile Responsiveness Fix
- **Floating FAB Overlap Fix**: Lifted `.qs-fab` above `#btnBackToTop` (`bottom: 66px` desktop / `bottom: 58px` mobile, hiding `.tool-kbd` on small screens) so the two corner buttons never collide.
- **District Cards & Map Labels (`≤768px` / `≤720px`)**: Switched mobile `.district-card` from fixed `66px` height to flexible horizontal row (`min-height: 54px`) with clean text ellipsis matching MMR2, and scaled `.map-tambon-label` down to `9px` for crisp mobile choropleth legibility.
- **Modals & Power Tools (`#execModal`, `#unitModal`, `#awardModal`, `.tour-hud`, `.tool-pill-btn`)**: Added full MMR2-parity mobile layouts for Executive Summary Modal (2-col KPI/action grids, `94dvh`), Unit Modal (compact action buttons, wrapping head), Digital Award Card (`≤560px` compact typography + full-width LINE/PNG buttons), constrained Auto-Tour HUD (`max-width: calc(100vw - 20px)`), and compact toolbar pills.

### 2026-12-16 — `dashboard.html` (`v2.10.12`) — Mobile Polish (Award Card, Toolkit Pills & Tour HUD)
- **Digital Award Card Mobile Responsive (`≤560px`)**: Compacted `#awardModal`, `.award-card-canvas` (`18px 14px`), trophy (`40px`), title (`19px`), score pill (`28px` with wrap), chips, footer, and stacked full-width LINE copy / PNG download buttons for small phones (`360–430px`).
- **Toolbar & Auto-Tour HUD (`≤640px`)**: Compacted `.tool-pill-btn` sizing for balanced wrapping and constrained `.tour-hud` with `max-width: calc(100vw - 20px)` and `flex-wrap: wrap` so it never overflows narrow viewports.

### 2026-12-16 — `EPIdashboard.html` (`v2.3.2`) — Smart Non-Overlapping Risk Matrix Labels & Award Card Fix
- **Risk Matrix Smart Labels (`epiRiskSmartLabels`)**: Replaced static `datalabels` on `#riskMatrixChart` with a collision-avoiding pill-label plugin with thin leader lines and dot-hitbox avoidance so clustered districts at `100%` never overlap each other or cover dots; expanded X-axis max to `103%` with chart padding.
- **Digital Award Card Fix (Normal Single-Vaccine Mode + Toolbar Bootstrap)**: Added missing `window._currentUnitModalItem`, `#btnUnitAward` toggle, and 2.5s auto-popup trigger to the default single-vaccine branch of `openUnitModal`; hardened `openAwardPickerModal()` to source from full `data` (unaffected by performance filters) and pre-select the active district like MMR2; moved initial `refreshAll()` after all Power Feature / Proactive Hub declarations so every feature initializes cleanly on load.
