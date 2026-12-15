# DEVELOPMENT.md — บันทึกการพัฒนาและส่งต่องาน (MMR2 & Vaccine/VPD Kalasin)

> ไฟล์นี้ใช้เป็น **คู่มืออ้างอิงสถาปัตยกรรม + บันทึกเวอร์ชัน (Changelog)** สำหรับการพัฒนาต่อระหว่างเครื่องทำงานและเครื่องที่บ้าน
>
> **กฎการทำงานทุกครั้งที่มีการพัฒนาต่อ:**
>
> 1. ใส่เลข **Version** ทุกครั้งที่แก้ไข (ทั้งในไฟล์ที่แก้ เช่น `APP_VERSION` / Badge / Footer ถ้ามี และในหัวข้อ Changelog ด้านล่าง)
>
> 2. อัปเดต `DEVELOPMENT.md` นี้ทุกครั้ง โดยระบุ: **เลขเวอร์ชัน, วันที่, สิ่งที่แก้/เพิ่ม, ไฟล์ที่เกี่ยวข้อง, วิธีทดสอบ, และงานค้าง/ข้อควรระวัง (ถ้ามี)** เพื่อให้เครื่องที่บ้านเปิดอ่านแล้วทำต่อได้ทันที

## เวอร์ชันปัจจุบัน (Baseline Snapshot)

* **Project Baseline:** `v2.4.2` (อัปเดตล่าสุดวันที่ 2026-12-15)

* **สถานะไฟล์ที่มีเลขเวอร์ชันในโค้ดแล้ว:**

  * `index.html` → `v2.3.4` (`APP_VERSION = 'v2.3.4'`, `#portalVer`)

  * `dashboard.html` → `v2.8.1` (`APP_VERSION = 'v2.8.1'`, `#versionBadge`, `#versionFooter`)

  * `PCVdashboard.html` → `v2.2.0` (`APP_VERSION = 'v2.2.0'`, `#versionBadge`, `#versionFooter`)

  * `EPIdashboard.html` → `v2.2.0` (`APP_VERSION = 'v2.2.0'`, `#versionBadge`, `#versionFooter`)

  * `Fludashboard.html` → `v2.2.0` (`APP_VERSION = 'v2.2.0'`, `#versionBadge`, `#versionFooter`)

## ภาพรวมสถาปัตยกรรมโปรเจค

โปรเจคนี้เป็นระบบ **Static HTML Dashboards + Python Auto-Sync Pipelines** สำหรับจังหวัดกาฬสินธุ์ เผยแพร่ผ่าน GitHub Pages (`https://zole3501-kls.github.io/MMR2/`)

### แนวคิดหลัก

1. **ไม่มี Backend / Database แยก**: ข้อมูลทั้งหมดถูกฝังเป็นตัวแปร JS (`const *_DATA = ...`) อยู่ในไฟล์ `.html` โดยตรง

2. **Python Standard Library ล้วน**: สคริปต์ sync ใช้แค่ standard library (`urllib`, `json`, `re`, `gzip`, `subprocess`, `http.cookiejar`, `statistics`, `concurrent.futures`) — ไม่มี `requirements.txt` หรือ `pyproject.toml`

3. **GitHub Actions อัตโนมัติทุกเช้า (เวลาไทย)**: ดึงข้อมูลจากต้นทาง → ตรวจสอบความถูกต้อง (cross-check) → ใช้ regex เขียนทับเฉพาะบล็อกข้อมูลใน `.html` → `git commit` & `git push` กลับขึ้น `main`

4. **ข้อจำกัด IP ต้นทาง**: API ของ HDC (`api-hdc.moph.go.th`) บล็อก IP นอกประเทศไทย ดังนั้น workflow ของ HDC (`mmr2`, `pcv`, `epi`) ต้องรัน `vpn_connect.py` (OpenVPN ผ่าน VPNGate Thailand) ก่อนดึงข้อมูล ส่วน NHSO (`bicloud.nhso.go.th`) และ DDC (`dvis3.ddc.moph.go.th`) ไม่ต้องใช้ VPN

## แผนผังไฟล์ทั้งหมดใน Repository

| หมวด | ไฟล์ | หน้าที่หลัก | แหล่งข้อมูล / หมายเหตุ | 
| ----- | ----- | ----- | ----- | 
| **Portal / PWA** | `index.html` | หน้าหลักรวมลิงก์ทั้ง 5 แดชบอร์ด, แสดงตารางเวลา Sync, Dark Mode | รองรับ PWA (`manifest.json`, `icon-192.png`, `icon-512.png`) | 
| **MMR2** | `dashboard.html` (`v2.5.4`) | ความครอบคลุม MMR2 + แผนที่ Leaflet + Executive Brief + LINE/CSV/Poster | `HDC_DATA` + `MMR2_VPD_REF` (Chart.js 4.6.1, Leaflet 1.9.4, html2canvas 1.4.1) | 
|  | `sync_hdc_mmr2.py` | ดึงรายงาน 2.1 (`71e49e4b61aafee17761601c506d5f85`), `MMR2_FIRST_YEAR=2568`, `HISTORY_YEARS=3` | อัปเดต `HDC_DATA` และดึงสรุปหัด/หัดเยอรมัน/คางทูมจาก `VPDdashboard.html` มาใส่ `MMR2_VPD_REF` | 
| **PCV** | `PCVdashboard.html` (`v1.3.0`) | ความครอบคลุม PCV 2/4 เดือน + Drop-off Rate 2→4ด. + แผนที่ Leaflet + Executive Brief + LINE + Unit Modal | `PCV_DATA` (Chart.js 4.6.1, Leaflet 1.9.4) | 
|  | `sync_hdc_pcv.py` | ดึงรายงาน 1.1 (`c88658f4d09acb8c76e6c06ffb58ebaf`), `PCV_FIRST_YEAR=2570`, `HISTORY_YEARS=1` | ไม่รวม `pcv3` (นอกแผน) | 
| **EPI** | `EPIdashboard.html` | ความครอบคลุม EPI ปกติ 22 เข็ม + R-Score | `EPI_DATA` (Chart.js 4.6.1) | 
|  | `sync_hdc_epi.py` | ดึงรายงาน 1.1 (17 เข็ม) + รายงาน 2.1 (5 เข็ม) แบบ parallel (`ThreadPoolExecutor`) | `EPI_FIRST_YEAR=2568`, `HISTORY_YEARS=3` | 
| **Flu** | `Fludashboard.html` | วัคซีนไข้หวัดใหญ่กลุ่มเสี่ยง (V11/V12) แยก 18 เครือข่าย (`KALASIN_NC`) | `FLU_DATA` (Chart.js) | 
|  | `sync_nhso_flu.py` | ดึง Tableau guest session จาก สปสช. (`bicloud.nhso.go.th`) | ไม่ต้องใช้ VPN / login | 
| **VPD** | `VPDdashboard.html` | เฝ้าระวังโรคติดต่อที่ป้องกันได้ด้วยวัคซีน (12 โรค VPD + 3 โรคเพิ่มเติม) ระดับอำเภอ/ตำบล/หมู่บ้าน + มัธยฐาน 5 ปี | `VPD_DATA` (Chart.js + Leaflet 1.9.4) | 
|  | `sync_vpd_ddc.py` | ดึง Tableau DVIS3 (`dvis3.ddc.moph.go.th`) ผ่าน `sheet29` และ `v/1` | ไม่ต้องใช้ VPN / login | 
| **Shared** | `hdc_http.py` | `fetch_json_with_retry()` พร้อม header `domain: ksn`, gzip decompression, retry backoff | ใช้ร่วมกันใน `sync_hdc_mmr2.py`, `sync_hdc_pcv.py`, `sync_hdc_epi.py` | 
|  | `vpn_connect.py` | ต่อ OpenVPN ผ่าน VPNGate Thailand (เช็ค IP หากไม่ใช่ `TH` จะลองต่อสูงสุด 5 เซิร์ฟเวอร์) | ใช้ใน GitHub Actions สำหรับ HDC | 
| **Docs** | `README.md` | เอกสารทางเทคนิคเชิงลึกและกับดัก API (อัปเดตล่าสุดช่วงก่อนเพิ่ม VPD/index) | อ่านหัวข้อ "กับดักที่พิสูจน์แล้ว" ก่อนแก้ HDC script | 
|  | `DEVELOPMENT.md` | เอกสารส่งต่องานและประวัติเวอร์ชัน (ไฟล์นี้) | อัปเดตทุกครั้งที่มีการพัฒนาต่อ | 

## ตารางเวลา GitHub Actions (`.github/workflows/`)

| Workflow | เวลาไทย | Cron (UTC) | สคริปต์ | ใช้ VPN | 
| ----- | ----- | ----- | ----- | ----- | 
| `sync_mmr2.yml` | 09:00 น. | `0 2 * * *` | `uv run sync_hdc_mmr2.py` | ใช่ | 
| `sync_pcv.yml` | 09:15 น. | `15 2 * * *` | `uv run sync_hdc_pcv.py` | ใช่ | 
| `sync_epi.yml` | 09:30 น. | `30 2 * * *` | `uv run sync_hdc_epi.py` | ใช่ | 
| `sync_flu.yml` | 10:00 น. | `0 3 * * *` | `uv run sync_nhso_flu.py` | ไม่ | 
| `sync_vpd.yml` | 08:45 น. | `45 1 * * *` | `uv run sync_vpd_ddc.py` | ไม่ | 

## คำสั่งทดสอบในเครื่อง (ไม่ push ขึ้น GitHub)

แต่ละสคริปต์มี environment variable สำหรับปิดการ `git push` เพื่อทดสอบแก้โค้ดในเครื่อง:

* `MMR2_NO_PUSH=1 uv run sync_hdc_mmr2.py` (หรือ `python sync_hdc_mmr2.py`)

* `PCV_NO_PUSH=1 uv run sync_hdc_pcv.py`

* `EPI_NO_PUSH=1 uv run sync_hdc_epi.py`

* `FLU_NO_PUSH=1 uv run sync_nhso_flu.py`

* `VPD_NO_PUSH=1 uv run sync_vpd_ddc.py`

*(หมายเหตุ: บน Windows PowerShell ตั้งค่า env ก่อนรัน เช่น `$env:MMR2_NO_PUSH="1"; python sync_hdc_mmr2.py`)*

## ประวัติการพัฒนา (Version Changelog)

### `[Project v2.4.3 | Portal v2.3.5]` — 2026-12-15 (Card Hover Pop/Scale & Unified MMR2 Royal-Blue Card Theme)
- **สิ่งที่แก้ไข / เพิ่ม:**
  1. **Hover พองและขยายใหญ่ทั้ง 5 เมนู (`.menu-card:hover`):** เพิ่มเอฟเฟกต์ `scale(1.035) translateY(-5px)` พร้อมแอนิเมชันแบบสปริง (`cubic-bezier(0.34, 1.56, 0.64, 1)`), `z-index: 20` และวงแสงเรืองสีประจำเมนู (`--card-hover-ring`) เพื่อให้การ์ดที่ชี้เมาส์พองเด่นชัดเหนือการ์ดอื่นทันที
  2. **ปรับการ์ด MMR2 ให้ใช้พื้นหลังเหมือนเมนูอื่น:** เปลี่ยน `.card-mmr2` จากพื้นไล่เฉดสีฟ้าเป็นพื้นหลังมาตรฐาน (`var(--card-bg)`) พร้อมออกแบบชุดสี **Royal Blue (`#2563eb` / `#1d4ed8`)** — กรอบสีน้ำเงิน `#93c5fd` (Hover `#2563eb`), ป้ายสถานะ `.pill-mmr2` สีฟ้าอ่อนตัวอักษรน้ำเงิน, ไอคอนโล่บนวงกลม `#dbeafe`, และปุ่ม `.cta-mmr2` สีน้ำเงินไล่เฉดตัวอักษรขาวขอบ `#93c5fd` ให้เข้าชุดกับทั้ง 5 เมนู
- **ไฟล์ที่แก้ไข:** `index.html`, `DEVELOPMENT.md`
- **วิธีทดสอบ:** เปิด `index.html` แล้วนำเมาส์ชี้ทั้ง 5 การ์ด ตรวจสอบว่าการ์ดพองขยายและเรืองแสงชัด ไม่โดนการ์ดข้างเคียงบัง และการ์ด MMR2 แสดงผลกลมกลืนกับอีก 4 เมนูทั้งโหมดสว่างและ Dark Mode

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

* **แนวทางสำหรับรอบพัฒนาถัดไป (PCV):**

  * พิจารณาจุดที่ 3: เพิ่มคอลัมน์/ตัวชี้วัด Drop-off Rate (2 เดือน → 4 เดือน) ในตารางหลัก และตรวจสอบการดึงข้อมูลปีงบฯ 2569 ใน `sync_hdc_pcv.py`

### `[Project v1.1.0 | PCV v1.1.0]` — 2026-12-14 (PCV Inspection Fix & Version Tracking)

* **สิ่งที่แก้ไข / เพิ่ม:**

  1. **แก้สูตรคำนวณโหมดตรวจราชการ (`insp1` / `insp2`) ใน `PCVdashboard.html`:** เพิ่ม helper `inspFactor()` และ `calcCoveragePct()` เพื่อคำนวณร้อยละเฉลี่ย 2 เข็ม (`(pcv1 + pcv2) / (target * 2) * 100`) แทนการหารด้วย `target` เดี่ยว (เดิมพุ่งสูงสุด 200%) โดยปรับให้สอดคล้องกันทั้งใน `buildScopedData()`, `buildDistrictGrid()`, `renderInsightsLists()`, `groupedBar()` และ `renderDashboard()`

  2. **อัปเดตข้อความที่คลาดเคลื่อน:** แก้ Tooltip เมนู `ไข้หวัดใหญ่` ให้ระบุว่าอัปเดตอัตโนมัติทุกวัน (10:00 น.) และแก้เวลาซิงค์ใน `renderNoDataBanner()` เป็น `09:15 น.` ตาม `sync_pcv.yml`

  3. **เพิ่มระบบเลขเวอร์ชันใน `PCVdashboard.html`:** เพิ่ม `APP_VERSION = 'v1.1.0'`, `#versionBadge`, `#versionFooter` และ CSS `.header-chip` / `.version-footer` ให้รูปแบบตรงกับ `dashboard.html`

* **ไฟล์ที่แก้ไข:**

  * `PCVdashboard.html`

  * `DEVELOPMENT.md`

* **แนวทางสำหรับรอบพัฒนาถัดไป (PCV):**

  * เพิ่มฟีเจอร์จุดที่ 2 (ปุ่มคัดลอกสรุปส่ง LINE, Executive Brief Modal + Print, Unit Detail Modal, แผนที่ Leaflet) และจุดที่ 3 (Drop-off Rate 2 เดือน → 4 เดือน)

### `[Project v1.0.0]` — 2026-12-14 (Baseline Study & Handoff Setup)

* **สรุป:** ศึกษาโครงสร้างโปรเจคทั้งหมดครบถ้วน และสร้างไฟล์ `DEVELOPMENT.md` เพื่อเป็นจุดอ้างอิงกลางสำหรับพัฒนาต่อระหว่างเครื่องทำงานและเครื่องที่บ้าน

* **สถานะล่าสุดที่ตรวจพบ:**

  * `dashboard.html` อยู่ที่ `v2.5.4` (มีระบบ `APP_VERSION`, `#versionBadge`, `#versionFooter`, Executive Brief, LINE summary, Poster/Print, และแผนที่เชื่อมข้อมูล `MMR2_VPD_REF` จาก `VPDdashboard.html` ผ่าน `sync_hdc_mmr2.py`)

  * หน้าอื่นๆ (`index.html`, `PCVdashboard.html`, `EPIdashboard.html`, `Fludashboard.html`, `VPDdashboard.html`) ยังไม่มีการติดป้ายเลขเวอร์ชันใน UI

* **ไฟล์ที่สร้าง/แก้ไข:**

  * สร้าง `DEVELOPMENT.md`

* **แนวทางสำหรับรอบพัฒนาถัดไป:**

  * รอรับโจทย์พัฒนาต่อจากผู้ใช้ (และทุกครั้งที่แก้ไขจะใส่เลขเวอร์ชันในไฟล์ที่เกี่ยวข้อง + บันทึกลงตาราง/หัวข้อนี้เสมอ)