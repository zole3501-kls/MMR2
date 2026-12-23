# -*- coding: utf-8 -*-
"""
ระบบดึงข้อมูลจาก HDC API เพื่ออัพเดทแดชบอร์ด EPI ปกติ (เข็มที่เหลือจาก MMR2 และ PCV) อัตโนมัติ
================================================================
ดึงสองรายงานต่อปีงบประมาณ แล้วรวมเป็นแถวเดียวต่อหน่วยบริการ:
  รายงาน 1.1 (เด็กอายุครบ 1 ปี)  EXCHANGE_ID c88658f4d09acb8c76e6c06ffb58ebaf  -> 17 เข็ม
  รายงาน 2.1 (เด็กอายุครบ 2 ปี)  EXCHANGE_ID 71e49e4b61aafee17761601c506d5f85  -> 5 เข็ม
ไม่รวม MMR2 (รายงาน 2.1 มีแดชบอร์ดแล้ว) และ PCV 2/4 เดือน (รายงาน 1.1 มีแดชบอร์ดแล้ว)
และไม่นับ PCV 6 เดือน เพราะ HDC ระบุเป็น "นอกแผน"
พร้อมซิงก์ยอดผู้ป่วยโรคป้องกันได้ด้วยวัคซีน EPI (EPI_VPD_REF) จาก VPDdashboard.html อัตโนมัติ

วิธีใช้:
  1. รันปกติ: uv run sync_hdc_epi.py
  2. อัปเกรดเฉพาะ UI + EPI_VPD_REF ในเครื่องทันที (ไม่ยิง API): uv run sync_hdc_epi.py --patch-ui-only
  3. ทดสอบโดยไม่ push: EPI_NO_PUSH=1 uv run sync_hdc_epi.py

หมายเหตุ: ปีงบประมาณไทยเริ่ม 1 ตุลาคม ดังนั้น ปีงบประมาณ = ปี ค.ศ. + 543 (+1 ถ้าเดือน >= 10)
"""

import os
import re
import sys
import io
import json
import urllib.request
import subprocess
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor
from hdc_http import fetch_json_with_retry, commit_and_push_paths

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SCRIPT_VERSION = "v2.13.11"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

BANGKOK = timezone(timedelta(hours=7))
EXCHANGE_IDS = {
    'r11': "c88658f4d09acb8c76e6c06ffb58ebaf",
    'r21': "71e49e4b61aafee17761601c506d5f85",
}
QUARTERS = (1, 2, 3, 4)

R11_INDICATORS = (
    ('bcg', 'bcg', 'BCG แรกเกิด'),
    ('hbv', 'hbv', 'HBV แรกเกิด'),
    ('dtp1', 'dtp1', 'DTP 2 เดือน'),
    ('dtp2', 'dtp2', 'DTP 4 เดือน'),
    ('dtp3', 'dtp3', 'DTP 6 เดือน'),
    ('hbv2', 'hbv2', 'HBV 2 เดือน'),
    ('hbv4', 'hbv4', 'HBV 4 เดือน'),
    ('hbv3', 'hbv3', 'HBV 6 เดือน'),
    ('hib1', 'hib1', 'Hib 2 เดือน'),
    ('hib2', 'hib2', 'Hib 4 เดือน'),
    ('hib3', 'hib3', 'Hib 6 เดือน'),
    ('ipv1', 'ipv1', 'IPV 2 เดือน'),
    ('ipv2', 'ipv', 'IPV 4 เดือน'),
    ('opv3', 'opv3', 'OPV 6 เดือน'),
    ('mmr', 'mmr', 'MMR 9 เดือน'),
    ('rota1', 'rota1', 'Rota 2 เดือน'),
    ('rota', 'rota', 'Rota (ครบถ้วนตามเกณฑ์)'),
)
R21_INDICATORS = (
    ('dtp4', 'dtp4', 'DTP 1 ปี 6 เดือน'),
    ('opv4', 'opv4', 'OPV 1 ปี 6 เดือน'),
    ('je2', 'je2', 'LAJE/JE 1 ปี'),
    ('pcv4', 'pcv4', 'PCV 1 ปี'),
    ('mmr1', 'mmr1', 'MMR1 เก็บตก'),
)
QBLOCK = 1 + len(R11_INDICATORS) + 1 + len(R21_INDICATORS)
NCOLS = 4 + 4 * QBLOCK

EPI_FIRST_YEAR = 2568
HISTORY_YEARS = 3

EPI_CORE_VPD_DISEASES = (
    "Congenital rubella syndrome",
    "Diphtheria",
    "Japanese B encephalitis, J.E.",
    "Measles",
    "Measles with complication",
    "Mumps",
    "Neonatal Tetanus",
    "Pertussis",
    "Poliomyelitis",
    "Rubella,  Rubella without complication",
    "Tetanus",
)


def find_git_exe():
    import shutil
    git_path = shutil.which('git')
    if git_path:
        return git_path
    standard_paths = [
        r"C:\Program Files\Git\cmd\git.exe",
        r"C:\Program Files (x86)\Git\cmd\git.exe",
    ]
    userprofile = os.environ.get('USERPROFILE', '')
    if userprofile:
        github_desktop_dir = os.path.join(userprofile, r"AppData\Local\GitHubDesktop")
        if os.path.exists(github_desktop_dir):
            for root, dirs, files in os.walk(github_desktop_dir):
                if 'git.exe' in files:
                    return os.path.join(root, 'git.exe')
    for p in standard_paths:
        if os.path.exists(p):
            return p
    return "git"


def find_repo_dir(repo_name):
    if os.path.isdir(os.path.join(SCRIPT_DIR, '.git')):
        return SCRIPT_DIR
    parent_dir = os.path.dirname(SCRIPT_DIR)
    if os.path.isdir(os.path.join(parent_dir, '.git')):
        return parent_dir
    paths_to_check = [os.path.join(r"C:\GitRepos", repo_name)]
    userprofile = os.environ.get('USERPROFILE', '')
    if userprofile:
        paths_to_check.extend([
            os.path.join(userprofile, "OneDrive", "เอกสาร", "GitHub", repo_name),
            os.path.join(userprofile, "OneDrive", "Documents", "GitHub", repo_name),
            os.path.join(userprofile, "Documents", "GitHub", repo_name),
            os.path.join(userprofile, repo_name),
        ])
    for p in paths_to_check:
        if os.path.exists(p) and os.path.isdir(os.path.join(p, '.git')):
            return p
    return None


GIT_EXE = find_git_exe()
GIT_DIR = find_repo_dir('MMR2')
if not GIT_DIR:
    print("❌ ไม่พบโฟลเดอร์ Git Repository ของ MMR2")
    sys.exit(1)

HTML_PATH = os.path.join(GIT_DIR, 'EPIdashboard.html')
PUSH_TO_GITHUB = os.environ.get('EPI_NO_PUSH') != '1'


def current_fiscal_year():
    now = datetime.now(BANGKOK)
    return now.year + 543 + (1 if now.month >= 10 else 0)


def num(value):
    if value is None or value == '':
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def fmt_num(value):
    if value is None:
        return ''
    return str(int(value)) if value == int(value) else str(value)


def fetch_one(report, year):
    url = (
        f"https://api-hdc.moph.go.th/v1/reports/province/data/{EXCHANGE_IDS[report]}"
        f"?table_display=provider&year={year}&month=ALL&zone=07&province_code=46"
        "&district_code=ALL&subdistrict_code=ALL&department_code=ALL&organization_type=ALL"
        "&ministry=ALL&hospital=ALL&service_plan=ALL&jurisdiction_code=ALL"
        "&freeze_month=ALL&mental_code=ALL&mental_group_code=ALL&custom=[]"
    )
    data_json, err = fetch_json_with_retry(url, label=f"EPI-{report}-{year}", timeout=30)
    if err or not data_json:
        print(f"❌ เรียก HDC API รายงาน {report} ปี {year} ไม่สำเร็จ: {err}")
        return None, None, 'error'

    if not data_json.get('ok'):
        print(f"❌ HDC API รายงาน {report} ปี {year} ตอบกลับ ok: false")
        return None, None, 'error'

    rows = data_json.get('rows') or []
    if not rows:
        return '', [], 'not_published'
    datecom_raw = rows[0].get('datecom')
    inner = rows[0].get('data') or []
    if not datecom_raw or not inner:
        return '', [], 'not_published'
    if 'เวลา' not in datecom_raw and ':' not in datecom_raw:
        now_bkk = datetime.now(BANGKOK)
        datecom = f"{datecom_raw} เวลา {now_bkk.strftime('%H:%M')} น."
    else:
        datecom = datecom_raw
    return datecom, inner, None


def has_any_value(item, indicators):
    return any(num(item.get(f'{qkey}q{q}')) is not None
               for _, qkey, _ in indicators for q in QUARTERS) \
        or any(num(item.get(f'targetq{q}')) is not None for q in QUARTERS)


def fetch_hdc_data(year):
    print(f"🌐 กำลังดึงข้อมูล EPI จาก HDC API ปีงบประมาณ {year} (รายงาน 1.1 + 2.1 พร้อมกัน)...")
    got = {}
    reasons = {}
    datecoms = {}

    with ThreadPoolExecutor(max_workers=2) as executor:
        future_r11 = executor.submit(fetch_one, 'r11', year)
        future_r21 = executor.submit(fetch_one, 'r21', year)
        res_r11 = future_r11.result()
        res_r21 = future_r21.result()

    for report, indicators, (datecom, inner, reason) in [
        ('r11', R11_INDICATORS, res_r11),
        ('r21', R21_INDICATORS, res_r21)
    ]:
        reasons[report] = reason
        if reason == 'error':
            return None, None, 'error'
        if reason == 'not_published':
            got[report] = []
            continue
        usable = [it for it in inner if (it.get('a_code') or '').strip() and has_any_value(it, indicators)]
        print(f"✅ ปี {year} รายงาน {report}: ณ วันที่ {datecom} · {len(usable)} หน่วยที่มีข้อมูล (API ส่งมา {len(inner)})")
        got[report] = usable
        datecoms[report] = datecom

    if not got['r11'] and not got['r21']:
        print(f"⚠️  ปีงบประมาณ {year} ยังไม่มีข้อมูลในระบบ HDC (ว่างทั้งสองรายงาน)")
        return '', {'r11': [], 'r21': []}, 'not_published'
    if not got['r11'] or not got['r21']:
        empty = 'r11' if not got['r11'] else 'r21'
        print(f"⚠️  ปี {year}: รายงาน {empty} ว่างแต่อีกรายงานมีข้อมูล — เข็มของรายงานที่ว่างจะปล่อยเป็นช่องว่าง")
    datecom = datecoms.get('r11') or datecoms.get('r21')
    return datecom, got, None


EPI_BLOCK_RE = re.compile(r'const EPI_DATA = \{[\s\S]*?\n\};')
EPI_VPD_REF_RE = re.compile(r'const EPI_VPD_REF = (\{[\s\S]*?\});')
MMR2_BLOCK_RE = re.compile(r'const HDC_DATA = \{[\s\S]*?\n\};')
PCV_BLOCK_RE = re.compile(r'const PCV_DATA = \{[\s\S]*?\n\};')
YEAR_ENTRY_RE = re.compile(
    r'"(\d{4})":\s*\{\s*datecom:\s*(null|"(?:[^"\\]|\\.)*"),\s*rows:\s*`([\s\S]*?)`'
    r'(?:,\s*note:\s*(null|"(?:[^"\\]|\\.)*"))?\s*\}'
)


def parse_row_metadata(line, metadata_map):
    parts = line.split(',')
    if len(parts) < 4:
        return
    try:
        idx = int(parts[0])
    except ValueError:
        idx = 999
    district = parts[1].strip()
    unit_full = parts[2].strip()
    agency = parts[3].strip()
    hospcode = unit_full.split(':')[0].strip() if ':' in unit_full else unit_full
    if hospcode and hospcode not in metadata_map:
        metadata_map[hospcode] = (idx, district, unit_full, agency)


def parse_existing(html_content):
    metadata_map = {}
    years = {}
    block = EPI_BLOCK_RE.search(html_content)
    if not block:
        print("❌ ไม่พบบล็อกข้อมูล EPI_DATA ในไฟล์ HTML")
        sys.exit(1)
    for m in YEAR_ENTRY_RE.finditer(block.group(0)):
        year, datecom_raw, rows, note_raw = m.group(1), m.group(2), m.group(3), m.group(4)
        datecom = None if datecom_raw == 'null' else json.loads(datecom_raw)
        note = None if not note_raw or note_raw == 'null' else json.loads(note_raw)
        years[year] = {'datecom': datecom, 'rows': rows.strip(), 'note': note}
    for year in sorted(years, reverse=True):
        for line in years[year]['rows'].split('\n'):
            if line.strip():
                parse_row_metadata(line.strip(), metadata_map)
    print(f"✅ อ่านข้อมูลเดิมสำเร็จ ({len(years)} ปี, {len(metadata_map)} หน่วยบริการ)")
    return metadata_map, years


def load_sibling_metadata(git_dir, metadata_map):
    added = 0
    siblings = (
        ('dashboard.html', MMR2_BLOCK_RE),
        ('PCVdashboard.html', PCV_BLOCK_RE),
    )
    for fname, block_re in siblings:
        fpath = os.path.join(git_dir, fname)
        if not os.path.exists(fpath):
            continue
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
        except OSError:
            continue
        block = block_re.search(content)
        if not block:
            continue
        rows_by_year = {m.group(1): m.group(3).strip() for m in YEAR_ENTRY_RE.finditer(block.group(0))}
        for year in sorted(rows_by_year, reverse=True):
            for line in rows_by_year[year].split('\n'):
                line = line.strip()
                if not line:
                    continue
                parts = line.split(',')
                if len(parts) < 4:
                    continue
                unit_full = parts[2].strip()
                hospcode = unit_full.split(':')[0].strip() if ':' in unit_full else unit_full
                district = parts[1].strip()
                if hospcode and district and hospcode not in metadata_map:
                    parse_row_metadata(line, metadata_map)
                    added += 1
    if added:
        print(f"ℹ️  ยืมเมตาดาต้าหน่วยบริการเพิ่มเติมจาก MMR2/PCV ได้ {added} หน่วย")


KNOWN_DISTRICTS = (
    'เมืองกาฬสินธุ์', 'กมลาไสย', 'กุฉินารายณ์', 'คำม่วง', 'ฆ้องชัย', 'ดอนจาน',
    'ท่าคันโท', 'นาคู', 'นามน', 'ยางตลาด', 'ร่องคำ', 'สมเด็จ',
    'สหัสขันธ์', 'สามชัย', 'หนองกุงศรี', 'ห้วยผึ้ง', 'ห้วยเม็ก', 'เขาวง'
)


def infer_district_from_item(item, unit_name):
    for key in ('district_name', 'amphur_name', 'amp_name', 'district', 'amphur'):
        val = (item.get(key) or '').strip()
        if val:
            clean = re.sub(r'^(อำเภอ|อ\.)\s*', '', val).strip()
            for d in KNOWN_DISTRICTS:
                if d in clean or clean in d:
                    return d
    for d in KNOWN_DISTRICTS:
        if d in unit_name:
            return d
    return ''


def infer_agency_from_item(item):
    for key in ('department_name', 'organization_type_name', 'ministry_name', 'agency', 'a_name'):
        val = (item.get(key) or '').strip()
        if 'อบจ' in val or 'องค์การบริหารส่วนจังหวัด' in val:
            return 'องค์การบริหารส่วนจังหวัด'
    return 'สำนักงานสาธารณสุขจังหวัด'


def _sum_vpd_diseases_for_year(dis_map, keys, include_zeros=False):
    total = 0
    dists = {d: 0 for d in KNOWN_DISTRICTS} if include_zeros else {}
    for dk in keys:
        dobj = dis_map.get(dk)
        if not dobj:
            continue
        total += int(dobj.get('cases', 0) or 0)
        for dname, dinfo in (dobj.get('districts') or {}).items():
            if dname == 'ไม่ระบุ':
                continue
            c = int((dinfo or {}).get('cases', 0) or 0)
            if include_zeros or c > 0:
                dists[dname] = dists.get(dname, 0) + c
    return total, dict(sorted(dists.items()))


def build_epi_vpd_ref(git_dir, existing_html=None):
    vpd_path = os.path.join(git_dir, 'VPDdashboard.html')
    if not os.path.exists(vpd_path):
        return None
    try:
        with open(vpd_path, 'r', encoding='utf-8') as f:
            raw = f.read()
    except OSError:
        return None
    idx = raw.find('const VPD_DATA')
    if idx < 0:
        return None
    chunk = raw[idx:]
    m_dc = re.search(r'datecom:\s*"([^"]*)"', chunk)
    m_yr = re.search(r'const VPD_DATA\s*=\s*\{[\s\S]*?years:\s*(\{[\s\S]*?\})\s*\};', chunk)
    if not m_yr:
        return None
    try:
        vpd_years = json.loads(m_yr.group(1))
    except json.JSONDecodeError:
        return None

    candidates = [
        EPI_CORE_VPD_DISEASES + ("Acute hepatitis B Virus",),
        EPI_CORE_VPD_DISEASES,
        ("all_vpd",),
    ]
    chosen_keys = candidates[0]
    include_zeros = False

    if existing_html:
        m_old = EPI_VPD_REF_RE.search(existing_html)
        if m_old:
            try:
                old_obj = json.loads(m_old.group(1))
                old_years = old_obj.get('years') or {}
                for y_obj in old_years.values():
                    d_map = (y_obj or {}).get('districts') or {}
                    if d_map:
                        include_zeros = any(v == 0 for v in d_map.values())
                        break
                for hist_y in sorted(set(old_years.keys()) & set(vpd_years.keys())):
                    old_tot = (old_years.get(hist_y) or {}).get('total')
                    if old_tot is None:
                        continue
                    dis_map = (vpd_years.get(hist_y) or {}).get('diseases', {})
                    for cand in candidates:
                        t_cand, _ = _sum_vpd_diseases_for_year(dis_map, cand, include_zeros)
                        if t_cand == int(old_tot):
                            chosen_keys = cand
                            break
            except json.JSONDecodeError:
                pass

    years_out = {}
    for y in sorted(vpd_years.keys(), reverse=True)[:3]:
        dis_map = (vpd_years.get(y) or {}).get('diseases', {})
        tot, dists = _sum_vpd_diseases_for_year(dis_map, chosen_keys, include_zeros)
        years_out[y] = {'total': tot, 'districts': dists}

    if not years_out:
        return None
    latest_y = sorted(years_out.keys(), reverse=True)[0]
    return {
        'datecom': m_dc.group(1) if m_dc else '',
        'latestYear': latest_y,
        'years': years_out,
    }


MATRIX_SMART_PATCH = r"""<style id="matrixSmartSuiteStyle">
.matrix-zoom-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:4px 0 6px}
.matrix-zoom-btn{border:1.5px solid #cbd5e1;background:#fff;color:#334155;border-radius:999px;padding:4px 11px;font-size:11.5px;font-weight:700;cursor:pointer;font-family:inherit;transition:all .15s;display:inline-flex;align-items:center;gap:4px}
.matrix-zoom-btn:hover{border-color:#6366f1;color:#4338ca;background:#eef2ff;transform:translateY(-1px)}
.matrix-zoom-btn.active{background:linear-gradient(135deg,#4f46e5,#7c3aed);color:#fff;border-color:transparent;box-shadow:0 3px 10px rgba(79,70,229,.25)}
.matrix-qcard-clickable{cursor:pointer !important;transition:transform .14s,box-shadow .14s}
.matrix-qcard-clickable:hover{transform:translateY(-1px)}
.matrix-qcard-active-zoom{outline:2.5px solid #6366f1 !important;outline-offset:1px}
.matrix-card-unlocked{height:auto !important;max-height:none !important;overflow:visible !important}
</style>
<script id="matrixSmartSuiteScript">
(function(){
  if (typeof Chart === "undefined" || window.__matrixSmartSuiteV4) return;
  window.__matrixSmartSuiteV4 = true;

  function isMatrixChart(chart){
    if (!chart || !chart.canvas) return false;
    const id = chart.canvas.id || "";
    if (id === "riskMatrixChart" || id === "immunityScatterChart") return true;
    const t = chart.config && chart.config.type;
    return t === "scatter" || t === "bubble";
  }

  function getPointRadius(el){
    const r = (el && el.options && Number(el.options.radius)) || 13;
    return Math.max(12, r);
  }

  function disableMetaClip(chart){
    (chart._metasets || []).forEach(m => {
      if (m) m._clip = { left: false, top: false, right: false, bottom: false, disabled: true };
    });
  }

  let layoutLock = false;
  function fixMatrixContainerLayout(canvas){
    if (!canvas || layoutLock) return;
    layoutLock = true;
    try {
      const wrap = canvas.parentElement;
      if (!wrap) return;

      const isCardItself = wrap.classList.contains("card") ||
                           wrap.classList.contains("chart-card") ||
                           wrap.classList.contains("risk-card") ||
                           wrap.tagName === "SECTION" ||
                           !!wrap.querySelector("h2, h3, h4");

      if (!isCardItself && wrap.parentElement) {
        let afterCanvas = false;
        const toMove = [];
        Array.from(wrap.children).forEach(ch => {
          if (ch === canvas) { afterCanvas = true; return; }
          if (!afterCanvas) return;
          if (ch.classList.contains("chartjs-size-monitor")) return;
          const pos = window.getComputedStyle(ch).position;
          if (pos === "absolute" || pos === "fixed") return;
          toMove.push(ch);
        });
        toMove.forEach(ch => {
          wrap.parentElement.insertBefore(ch, wrap.nextSibling);
        });
      } else if (isCardItself) {
        wrap.classList.add("matrix-card-unlocked");
      }

      let anc = wrap.parentElement;
      let hitCard = isCardItself;
      while (anc && anc !== document.body) {
        const tag = anc.tagName;
        if (tag === "MAIN" || anc.classList.contains("container") || anc.classList.contains("main-content")) break;

        const cs = window.getComputedStyle(anc);
        if (cs.overflowY !== "auto" && cs.overflowY !== "scroll") {
          if (anc.scrollHeight > anc.clientHeight + 2 || (anc.style.height && anc.style.height !== "auto")) {
            anc.classList.add("matrix-card-unlocked");
          }
          if (cs.display === "grid" && cs.gridTemplateRows && !cs.gridTemplateRows.includes("auto")) {
            anc.style.gridAutoRows = "minmax(min-content, auto)";
          }
        }

        if (hitCard) break;
        if (anc.classList.contains("card") || anc.classList.contains("chart-card") || anc.classList.contains("risk-card") || tag === "SECTION") {
          anc.classList.add("matrix-card-unlocked");
          anc.style.position = "relative";
          hitCard = true;
        }
        anc = anc.parentElement;
      }
    } catch(e) {
    } finally {
      layoutLock = false;
    }
  }

  function runRepulsion(chart){
    const area = chart.chartArea;
    if (!area || area.right <= area.left || area.bottom <= area.top) return;
    disableMetaClip(chart);

    const nodes = [];
    (chart.data.datasets || []).forEach((ds, di) => {
      const meta = chart.getDatasetMeta(di);
      if (!meta || meta.hidden) return;
      if (meta.type && meta.type !== "scatter" && meta.type !== "bubble") return;
      meta._clip = { left: false, top: false, right: false, bottom: false, disabled: true };
      const xScale = meta.xScale || (chart.scales && chart.scales.x);
      const yScale = meta.yScale || (chart.scales && chart.scales.y);
      (meta.data || []).forEach((el, pi) => {
        if (!el || el.skip) return;
        const raw = (ds.data || [])[pi];
        const parsed = (meta._parsed && meta._parsed[pi]) || raw || {};
        const px = (xScale && typeof parsed.x === "number") ? xScale.getPixelForValue(parsed.x) : el.x;
        const py = (yScale && typeof parsed.y === "number") ? yScale.getPixelForValue(parsed.y) : el.y;
        if (isNaN(px) || isNaN(py)) return;
        const r = getPointRadius(el);
        nodes.push({ el, di, pi, r, x: px, y: py, ox: px, oy: py, raw: raw || {} });
      });
    });

    if (!nodes.length) {
      chart._matrixNodes = [];
      return;
    }

    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        if (Math.abs(nodes[i].x - nodes[j].x) < 0.8 && Math.abs(nodes[i].y - nodes[j].y) < 0.8) {
          const ang = ((j * 137.5) % 360) * Math.PI / 180;
          nodes[j].x += Math.cos(ang) * 4;
          nodes[j].y += Math.sin(ang) * 4;
        }
      }
    }

    const ITERS = 75;
    const PAD_GAP = 5.5;
    for (let it = 0; it < ITERS; it++) {
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          const a = nodes[i], b = nodes[j];
          let dx = b.x - a.x;
          let dy = b.y - a.y;
          let dist = Math.hypot(dx, dy);
          const minDist = a.r + b.r + PAD_GAP;
          if (dist < minDist) {
            if (dist < 0.01) { dx = 1; dy = 0.2; dist = Math.hypot(dx, dy); }
            const push = (minDist - dist) * 0.54;
            const ux = dx / dist, uy = dy / dist;
            a.x -= ux * push;
            a.y -= uy * push;
            b.x += ux * push;
            b.y += uy * push;
          }
        }
      }
      for (const n of nodes) {
        n.x += (n.ox - n.x) * 0.055;
        n.y += (n.oy - n.y) * 0.055;
        n.x = Math.max(area.left + n.r + 3, Math.min(area.right - n.r - 3, n.x));
        n.y = Math.max(area.top + n.r + 3, Math.min(area.bottom - n.r - 3, n.y));
      }
    }

    for (const n of nodes) {
      n.el.x = n.x;
      n.el.y = n.y;
    }
    chart._matrixNodes = nodes;
  }

  const matrixSmartPlugin = {
    id: "matrixSmartSuite",

    beforeUpdate(chart){
      try {
        if (!isMatrixChart(chart)) return;
        chart.options.clip = false;
        chart.options.animations = Object.assign({}, chart.options.animations || {}, { x: false, y: false });
        chart.options.layout = chart.options.layout || {};
        const pad = chart.options.layout.padding;
        if (!pad || typeof pad === "number") {
          const base = typeof pad === "number" ? pad : 0;
          chart.options.layout.padding = {
            top: Math.max(base, 24),
            right: Math.max(base, 26),
            bottom: Math.max(base, 20),
            left: Math.max(base, 22)
          };
        } else {
          pad.top = Math.max(pad.top || 0, 24);
          pad.right = Math.max(pad.right || 0, 26);
          pad.bottom = Math.max(pad.bottom || 0, 20);
          pad.left = Math.max(pad.left || 0, 22);
        }

        (chart.data.datasets || []).forEach(ds => {
          ds.clip = false;
          if (ds.type && ds.type !== "scatter" && ds.type !== "bubble") return;
          if (!ds.borderColor) ds.borderColor = "#ffffff";
          if (!ds.borderWidth || ds.borderWidth < 2.2) ds.borderWidth = 2.4;
          if (!ds.hoverBorderWidth || ds.hoverBorderWidth < 3) ds.hoverBorderWidth = 3.2;
          if (!ds.hoverBorderColor) ds.hoverBorderColor = "#0f172a";
        });

        const sc = chart.options.scales || {};
        if (!chart._origScaleBounds && sc.x && sc.y) {
          chart._origScaleBounds = {
            xMin: sc.x.min, xMax: sc.x.max,
            yMin: sc.y.min, yMax: sc.y.max
          };
        }
        if (chart._customZoomBounds && sc.x && sc.y) {
          sc.x.min = chart._customZoomBounds.xMin;
          sc.x.max = chart._customZoomBounds.xMax;
          sc.y.min = chart._customZoomBounds.yMin;
          sc.y.max = chart._customZoomBounds.yMax;
        }
      } catch(e){}
    },

    afterDatasetUpdate(chart, args){
      try {
        if (!isMatrixChart(chart)) return;
        const datasets = chart.data.datasets || [];
        let lastScatterIdx = -1;
        datasets.forEach((ds, idx) => {
          const m = chart.getDatasetMeta(idx);
          if (m && !m.hidden && (!m.type || m.type === "scatter" || m.type === "bubble")) lastScatterIdx = idx;
        });
        if (args.index === lastScatterIdx) {
          runRepulsion(chart);
        }
      } catch(e){}
    },

    beforeDatasetsDraw(chart){
      try {
        if (!isMatrixChart(chart)) return;
        disableMetaClip(chart);
        if (!chart._matrixNodes || !chart._matrixNodes.length) runRepulsion(chart);
        if (!chart._matrixNodes) return;

        const ctx = chart.ctx;
        ctx.save();
        for (const n of chart._matrixNodes) {
          n.el.x = n.x;
          n.el.y = n.y;
          const dist = Math.hypot(n.x - n.ox, n.y - n.oy);
          if (dist > 7) {
            ctx.beginPath();
            ctx.setLineDash([2.5, 2.5]);
            ctx.strokeStyle = "rgba(71,85,105,0.5)";
            ctx.lineWidth = 1.2;
            ctx.moveTo(n.ox, n.oy);
            ctx.lineTo(n.x, n.y);
            ctx.stroke();
            ctx.beginPath();
            ctx.setLineDash([]);
            ctx.fillStyle = "rgba(71,85,105,0.6)";
            ctx.arc(n.ox, n.oy, 2.3, 0, Math.PI * 2);
            ctx.fill();
          }
        }
        ctx.restore();
      } catch(e){}
    },

    afterEvent(chart, args){
      try {
        if (!isMatrixChart(chart)) return;
        const ev = args.event;
        if (!ev) return;
        if (ev.type === "mouseout") {
          if (chart._hoveredNode) {
            chart._hoveredNode = null;
            args.changed = true;
          }
          return;
        }
        if (ev.type === "mousemove" || ev.type === "click") {
          const active = chart.getElementsAtEventForMode(ev, "nearest", { intersect: true }, true);
          const hit = active && active.length ? active[0] : null;
          const prev = chart._hoveredNode;
          const same = (!prev && !hit) || (prev && hit && prev.datasetIndex === hit.datasetIndex && prev.index === hit.index);
          if (!same) {
            chart._hoveredNode = hit ? { datasetIndex: hit.datasetIndex, index: hit.index } : null;
            args.changed = true;
          }
        }
      } catch(e){}
    },

    afterDraw(chart){
      try {
        if (!isMatrixChart(chart)) return;
        ensureZoomToolbar(chart);
        const hv = chart._hoveredNode;
        if (!hv || !chart._matrixNodes) return;
        const node = chart._matrixNodes.find(n => n.di === hv.datasetIndex && n.pi === hv.index);
        if (!node || !node.el) return;

        const ctx = chart.ctx;
        const el = node.el;
        const r = getPointRadius(el) + 3;
        const bg = (el.options && el.options.backgroundColor) || "#4f46e5";
        const raw = node.raw || {};
        const numLbl = raw.num ?? raw.idx ?? raw.rank ?? raw.no ?? (typeof raw.i === "number" ? raw.i + 1 : (node.pi + 1));

        ctx.save();
        ctx.beginPath();
        ctx.arc(el.x, el.y, r + 5, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(99,102,241,0.2)";
        ctx.fill();

        ctx.beginPath();
        ctx.arc(el.x, el.y, r, 0, Math.PI * 2);
        ctx.fillStyle = bg;
        ctx.fill();
        ctx.lineWidth = 3.2;
        ctx.strokeStyle = "#0f172a";
        ctx.stroke();

        if (numLbl !== null && numLbl !== undefined && chart.canvas.id === "riskMatrixChart") {
          ctx.fillStyle = "#ffffff";
          ctx.font = "700 12px Prompt, Kanit, sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillText(String(numLbl), el.x, el.y + 0.5);
        }
        ctx.restore();
      } catch(e){}
    }
  };

  Chart.register(matrixSmartPlugin);

  function liveChart(canvas){
    return (typeof Chart.getChart === "function" && Chart.getChart(canvas)) || null;
  }

  function collectAllPoints(chart){
    const pts = [];
    (chart.data.datasets || []).forEach((ds, di) => {
      const meta = chart.getDatasetMeta(di);
      if (!meta || meta.hidden) return;
      if (meta.type && meta.type !== "scatter" && meta.type !== "bubble") return;
      (ds.data || []).forEach((d, pi) => {
        if (d && typeof d.x === "number" && typeof d.y === "number") {
          pts.push({ x: d.x, y: d.y, raw: d, di, pi });
        }
      });
    });
    return pts;
  }

  function zoomChartToPoints(chart, pts, modeKey){
    if (!chart || !pts || !pts.length) return;
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    pts.forEach(p => {
      if (p.x < minX) minX = p.x;
      if (p.x > maxX) maxX = p.x;
      if (p.y < minY) minY = p.y;
      if (p.y > maxY) maxY = p.y;
    });
    const spanX = Math.max(6, maxX - minX);
    const spanY = Math.max(4, maxY - minY);
    const padX = spanX * 0.16;
    const padY = spanY * 0.18;

    chart._customZoomBounds = {
      xMin: Math.max(0, Math.floor((minX - padX) * 10) / 10),
      xMax: Math.min(105, Math.ceil((maxX + padX) * 10) / 10),
      yMin: Math.max(0, Math.floor(minY - padY)),
      yMax: Math.ceil(maxY + padY)
    };
    if (chart._customZoomBounds.xMax - chart._customZoomBounds.xMin < 8) {
      chart._customZoomBounds.xMax = Math.min(105, chart._customZoomBounds.xMin + 8);
    }
    if (chart._customZoomBounds.yMax - chart._customZoomBounds.yMin < 5) {
      chart._customZoomBounds.yMax = chart._customZoomBounds.yMin + 5;
    }
    chart._activeZoomMode = modeKey || "focus";
    chart.update("none");
    syncZoomButtons(chart);
  }

  function resetChartZoom(chart){
    if (!chart) return;
    chart._customZoomBounds = null;
    chart._activeZoomMode = null;
    if (chart._origScaleBounds && chart.options.scales) {
      const b = chart._origScaleBounds;
      if (chart.options.scales.x) { chart.options.scales.x.min = b.xMin; chart.options.scales.x.max = b.xMax; }
      if (chart.options.scales.y) { chart.options.scales.y.min = b.yMin; chart.options.scales.y.max = b.yMax; }
    }
    const card = chart.canvas.closest(".card, .chart-card, section, div");
    if (card) card.querySelectorAll(".matrix-qcard-active-zoom").forEach(el => el.classList.remove("matrix-qcard-active-zoom"));
    chart.update("none");
    syncZoomButtons(chart);
  }

  function syncZoomButtons(chart){
    if (!chart || !chart.canvas) return;
    const card = chart.canvas.closest(".card, .chart-card, .risk-card, section") || chart.canvas.parentElement?.parentElement;
    const bar = card && card.querySelector(".matrix-zoom-bar");
    if (!bar) return;
    const mode = chart._activeZoomMode;
    const focusBtn = bar.querySelector('[data-zm="dense"]');
    const resetBtn = bar.querySelector('[data-zm="reset"]');
    if (focusBtn) focusBtn.classList.toggle("active", mode === "dense");
    if (resetBtn) resetBtn.style.display = mode ? "inline-flex" : "none";
  }

  function matchQuadrantPoints(allPts, labelText){
    const t = String(labelText || "");
    if (t.includes("เร่งด่วน") || t.includes("เสี่ยงสูง") || t.includes("อันตราย")) {
      const sub = allPts.filter(p => p.x < 90 && p.y > 0);
      return sub.length ? sub : allPts.filter(p => p.x < 95 && p.y > 0);
    }
    if (t.includes("ติดตาม") || (t.includes("วัคซีนสูง") && t.includes("ป่วยสูง"))) {
      return allPts.filter(p => p.x >= 95 && p.y > 0);
    }
    if (t.includes("ปลอดภัย") || t.includes("ผ่านเกณฑ์")) {
      const sub = allPts.filter(p => p.x >= 95 && p.y === 0);
      return sub.length ? sub : allPts.filter(p => p.x >= 95);
    }
    if (t.includes("เฝ้าระวัง") || t.includes("เสี่ยงเงียบ")) {
      const sub = allPts.filter(p => p.x < 95 && p.y >= 0);
      return sub.length ? sub : allPts.filter(p => p.x < 95);
    }
    return allPts;
  }

  function bindLegendHover(sectionCard, canvas, chart){
    sectionCard.querySelectorAll("span, div, button, li").forEach(el => {
      if (el.contains(canvas) || el.children.length > 2 || el.dataset.zmLegendBound) return;
      const m = (el.textContent || "").trim().match(/^(\d{1,2})\.\s*\S+/);
      if (!m) return;
      el.dataset.zmLegendBound = "1";
      const targetNum = Number(m[1]);
      el.style.cursor = "pointer";
      el.addEventListener("mouseenter", () => {
        const ch = liveChart(canvas) || chart;
        if (!ch._matrixNodes) return;
        const hit = ch._matrixNodes.find(n => {
          const r = n.raw || {};
          const num = r.num ?? r.idx ?? r.rank ?? r.no ?? (typeof r.i === "number" ? r.i + 1 : null);
          return Number(num) === targetNum || (n.pi + 1) === targetNum;
        });
        if (hit) {
          ch._hoveredNode = { datasetIndex: hit.di, index: hit.pi };
          ch.draw();
        }
      });
      el.addEventListener("mouseleave", () => {
        const ch = liveChart(canvas) || chart;
        if (ch && ch._hoveredNode) {
          ch._hoveredNode = null;
          ch.draw();
        }
      });
    });
  }

  function ensureZoomToolbar(chart){
    if (!chart || !chart.canvas) return;
    const canvas = chart.canvas;
    fixMatrixContainerLayout(canvas);

    const wrap = canvas.parentElement;
    if (!wrap) return;
    const sectionCard = wrap.closest(".card, .chart-card, .risk-card, section") || wrap.parentElement || wrap;

    if (!sectionCard.querySelector(".matrix-zoom-bar")) {
      const bar = document.createElement("div");
      bar.className = "matrix-zoom-bar";
      bar.innerHTML =
        '<button type="button" class="matrix-zoom-btn" data-zm="dense" title="ซูมขยายช่วงที่จุดเกาะกลุ่มกันอัตโนมัติ">🔍 ซูมขยายกลุ่มจุด</button>' +
        '<button type="button" class="matrix-zoom-btn" data-zm="reset" style="display:none">🔄 ดูสเกลเต็ม (0–100%)</button>';
      if (wrap === sectionCard) {
        wrap.insertBefore(bar, canvas);
      } else if (wrap.parentElement) {
        wrap.parentElement.insertBefore(bar, wrap);
      }

      bar.querySelector('[data-zm="dense"]').addEventListener("click", () => {
        const ch = liveChart(canvas) || chart;
        if (ch._activeZoomMode === "dense") resetChartZoom(ch);
        else zoomChartToPoints(ch, collectAllPoints(ch), "dense");
      });
      bar.querySelector('[data-zm="reset"]').addEventListener("click", () => {
        resetChartZoom(liveChart(canvas) || chart);
      });
    }

    const qKeywords = ["เร่งด่วน", "เฝ้าระวัง", "เสี่ยงสูง", "ติดตามโรค", "ปลอดภัย", "ผ่านเกณฑ์", "อันตราย", "เสี่ยงเงียบ"];
    sectionCard.querySelectorAll("div, button, span").forEach(el => {
      if (el.contains(canvas) || el.closest(".matrix-zoom-bar") || el.dataset.zmBound) return;
      if (el.children.length > 4) return;
      const txt = (el.textContent || "").trim();
      if (txt.length > 80 || !qKeywords.some(k => txt.includes(k))) return;
      if (el.parentElement && qKeywords.some(k => (el.parentElement.textContent || "").trim() === txt)) return;

      el.dataset.zmBound = "1";
      el.classList.add("matrix-qcard-clickable");
      if (!el.title) el.title = "คลิกเพื่อซูมโฟกัสกลุ่มนี้ (คลิกซ้ำเพื่อรีเซ็ต)";
      el.addEventListener("click", () => {
        setTimeout(() => {
          const ch = liveChart(canvas) || chart;
          const key = "q:" + txt.slice(0, 20);
          if (ch._activeZoomMode === key) {
            resetChartZoom(ch);
            return;
          }
          sectionCard.querySelectorAll(".matrix-qcard-active-zoom").forEach(n => n.classList.remove("matrix-qcard-active-zoom"));
          el.classList.add("matrix-qcard-active-zoom");
          const sub = matchQuadrantPoints(collectAllPoints(ch), txt);
          if (sub.length) zoomChartToPoints(ch, sub, key);
        }, 40);
      });
    });

    bindLegendHover(sectionCard, canvas, chart);
    requestAnimationFrame(() => fixMatrixContainerLayout(canvas));
    setTimeout(() => {
      fixMatrixContainerLayout(canvas);
      bindLegendHover(sectionCard, canvas, chart);
    }, 80);

    if (!sectionCard.dataset.matrixLayoutObs && typeof MutationObserver !== "undefined") {
      sectionCard.dataset.matrixLayoutObs = "1";
      let pending = false;
      const obs = new MutationObserver(() => {
        if (layoutLock || pending) return;
        pending = true;
        requestAnimationFrame(() => {
          pending = false;
          fixMatrixContainerLayout(canvas);
          bindLegendHover(sectionCard, canvas, chart);
        });
      });
      obs.observe(sectionCard, { childList: true, subtree: true });
    }
  }

  function refreshExistingMatrixCharts(){
    try {
      const list = new Set(Object.values(Chart.instances || {}));
      ["riskMatrixChart", "immunityScatterChart"].forEach(id => {
        const el = document.getElementById(id);
        if (el) fixMatrixContainerLayout(el);
        const ch = el && typeof Chart.getChart === "function" ? Chart.getChart(el) : null;
        if (ch) list.add(ch);
      });
      list.forEach(ch => {
        if (isMatrixChart(ch)) ch.update("none");
      });
    } catch(e){}
  }

  refreshExistingMatrixCharts();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      refreshExistingMatrixCharts();
      setTimeout(refreshExistingMatrixCharts, 180);
    });
  } else {
    setTimeout(refreshExistingMatrixCharts, 150);
    setTimeout(refreshExistingMatrixCharts, 600);
  }
})();
</script>
"""


def apply_epi_frontend_fixes(html_content):
    use_crlf = '\r\n' in html_content
    txt = html_content.replace('\r\n', '\n')

    for old_v in ('v2.3.9', 'v2.3.10', 'v2.3.11', 'v2.3.12', 'v2.3.13'):
        txt = txt.replace(
            f'<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน {old_v} · อัพเดท 16 ธ.ค. 2569</div>',
            '<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน v2.3.14 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(
            f'<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน {old_v} · กำลังโหลด...</div>',
            '<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน v2.3.14 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(
            f'<div class="version-footer" id="versionFooter">EPI Dashboard เวอร์ชัน {old_v} · อัพเดทล่าสุด 16 ธ.ค. 2569</div>',
            '<div class="version-footer" id="versionFooter">EPI Dashboard เวอร์ชัน v2.3.14 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(
            f'<div class="version-footer" id="versionFooter">EPI Dashboard เวอร์ชัน {old_v} · กำลังโหลด...</div>',
            '<div class="version-footer" id="versionFooter">EPI Dashboard เวอร์ชัน v2.3.14 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(f"const APP_VERSION = '{old_v}';", "const APP_VERSION = 'v2.3.14';", 1)

    old_sub = (
        "    function renderSubtitle() {\n"
        "        const el = document.getElementById('subtitle');\n"
        "        if (!yearHasData(selectedYear)) {"
    )
    new_sub = (
        "    function renderSubtitle() {\n"
        "        const el = document.getElementById('subtitle');\n"
        "        const latestYr = latestYearWithData();\n"
        "        const syncStamp = (yearHasData(selectedYear) && EPI_DATA[selectedYear].datecom)\n"
        "            ? EPI_DATA[selectedYear].datecom\n"
        "            : (latestYr && EPI_DATA[latestYr] ? EPI_DATA[latestYr].datecom : '');\n"
        "        const vb = document.getElementById('versionBadge');\n"
        "        if (vb) vb.textContent = `🔖 เวอร์ชัน ${APP_VERSION}` + (syncStamp ? ` · ข้อมูล ณ ${syncStamp}` : '');\n"
        "        const vf = document.getElementById('versionFooter');\n"
        "        if (vf) vf.textContent = `EPI Dashboard เวอร์ชัน ${APP_VERSION}` + (syncStamp ? ` · ข้อมูล ณ ${syncStamp}` : '') + ' · รุ่นโค้ด 19 ธ.ค. 2569';\n"
        "        if (!yearHasData(selectedYear)) {"
    )
    if old_sub in txt and "EPI Dashboard เวอร์ชัน ${APP_VERSION}" not in txt:
        txt = txt.replace(old_sub, new_sub, 1)

    txt = txt.replace(
        "'<p>แดชบอร์ดนี้ดึงข้อมูลจาก HDC อัตโนมัติทุกวัน (09:30 / 11:00 / 13:00 น.) ' +",
        "'<p>แดชบอร์ดนี้ดึงข้อมูลจาก HDC อัตโนมัติทุกวัน เวลา 09:00 น. ' +",
        1
    )

    old_tambon = (
        "            const tambonFeats = (typeof KALASIN_TAMBON_BOUNDARY !== 'undefined' && KALASIN_TAMBON_BOUNDARY.features)\n"
        "                ? KALASIN_TAMBON_BOUNDARY.features.filter(f => f && f.properties && f.properties.district === selectedDistrict)\n"
        "                : [];\n"
        "\n"
        "            if (tambonFeats.length) {\n"
        "                const distFallback = distStats[selectedDistrict] || { pct: null };\n"
        "                epiTambonLayer = L.geoJSON({ type: 'FeatureCollection', features: tambonFeats }, {\n"
        "                    style: feat => {\n"
        "                        const tName = feat.properties.tambon || feat.properties.name || '';"
    )
    new_tambon = (
        "            const tambonFeats = (typeof KALASIN_TAMBON_BOUNDARY !== 'undefined' && KALASIN_TAMBON_BOUNDARY.features)\n"
        "                ? KALASIN_TAMBON_BOUNDARY.features.filter(f => f && f.properties && (f.properties.d === selectedDistrict || f.properties.district === selectedDistrict))\n"
        "                : [];\n"
        "\n"
        "            if (tambonFeats.length) {\n"
        "                const distFallback = distStats[selectedDistrict] || { pct: null };\n"
        "                epiTambonLayer = L.geoJSON({ type: 'FeatureCollection', features: tambonFeats }, {\n"
        "                    style: feat => {\n"
        "                        const tName = feat.properties.t || feat.properties.tambon || feat.properties.name || '';"
    )
    if old_tambon in txt:
        txt = txt.replace(old_tambon, new_tambon, 1)

    txt = txt.replace(
        "                    onEachFeature: (feat, layer) => {\n                        const tName = feat.properties.tambon || feat.properties.name || '';",
        "                    onEachFeature: (feat, layer) => {\n                        const tName = feat.properties.t || feat.properties.tambon || feat.properties.name || '';",
        1
    )
    txt = txt.replace("const distCell = tr.children[1];", "const distCell = tr.children[0];", 1)
    txt = txt.replace(
        "const cards = vsBox.querySelectorAll('.vs-card');",
        "const cards = vsBox.querySelectorAll('.vs-card, .vs-side-card');",
        1
    )

    old_pres = (
        "        } else if (typeof data !== 'undefined' && Array.isArray(data)) {\n"
        "            const map = {};\n"
        "            data.forEach(u => {"
    )
    new_pres = (
        "        } else if (MODE === 'epi' && typeof rscoreMode !== 'undefined' && rscoreMode && typeof rscoreAggregate === 'function') {\n"
        "            const byDist = {};\n"
        "            data.forEach(u => {\n"
        "                if (!u.district) return;\n"
        "                if (!byDist[u.district]) byDist[u.district] = [];\n"
        "                byDist[u.district].push(u);\n"
        "            });\n"
        "            rows = Object.keys(byDist).map(dName => {\n"
        "                const dRows = byDist[dName];\n"
        "                const agg = rscoreAggregate(dRows);\n"
        "                const pct = agg.percent !== null ? agg.percent : 0;\n"
        "                const lowU = dRows.filter(u => u.percent !== null && u.percent < 95).sort((a, b) => a.percent - b.percent)[0];\n"
        "                return {\n"
        "                    name: dName, target: dRows.length, count: agg.n || 0, pct, gap95: pct < 95 ? 1 : 0, isRscore: true,\n"
        "                    topTip: (pct < 95 && lowU)\n"
        "                        ? `หน่วยที่ควรเร่งยกระดับ: ${lowU.unit} (R-Score ${lowU.percent.toFixed(1)}%)`\n"
        "                        : '🌟 R-Score ภาพรวมอำเภอผ่านเกณฑ์ ≥ 95% แล้ว'\n"
        "                };\n"
        "            });\n"
        "            const provAgg = rscoreAggregate(data);\n"
        "            const provPct = provAgg.percent !== null ? provAgg.percent : 0;\n"
        "            const pass95 = rows.filter(r => r.pct >= 95).length;\n"
        "            return {\n"
        "                isVpd: false,\n"
        "                isRscore: true,\n"
        "                title: `ภาพรวมจังหวัดกาฬสินธุ์ · R-Score (${provAgg.n || 0} เข็ม)`,\n"
        "                metric: `${provPct.toFixed(2)}%`,\n"
        "                sub: `คำนวณจาก ${provAgg.n || 0} ชนิดวัคซีน · อำเภอที่ได้ ≥95% จำนวน ${pass95}/${rows.length} อำเภอ`,\n"
        "                tip: provPct < 95\n"
        "                    ? `🎯 R-Score จังหวัดยังต่ำกว่า 95% อยู่ ${(95 - provPct).toFixed(2)} จุด`\n"
        "                    : '🏅 R-Score ภาพรวมทั้งจังหวัดผ่านเกณฑ์ ≥ 95% แล้ว!',\n"
        "                dists: rows\n"
        "            };\n"
        "        } else if (typeof data !== 'undefined' && Array.isArray(data)) {\n"
        "            const map = {};\n"
        "            data.forEach(u => {"
    )
    if old_pres in txt and "isRscore: true" not in txt:
        txt = txt.replace(old_pres, new_pres, 1)

    old_pres_step = (
        "                sub: snap.isVpd\n"
        "                    ? `อัตราป่วย ${d.rate.toFixed(2)}/แสน · เสียชีวิต ${d.deaths} ราย · คลัสเตอร์ ${d.clusters} จุด`\n"
        "                    : `ฉีดแล้ว ${d.count.toLocaleString()} / ${d.target.toLocaleString()} คน · ${d.gap95 > 0 ? 'ขาดเป้า 95%: ' + d.gap95.toLocaleString() + ' คน' : '✓ ผ่านเกณฑ์ 95%'}`,\n"
    )
    new_pres_step = (
        "                sub: snap.isVpd\n"
        "                    ? `อัตราป่วย ${d.rate.toFixed(2)}/แสน · เสียชีวิต ${d.deaths} ราย · คลัสเตอร์ ${d.clusters} จุด`\n"
        "                    : (d.isRscore\n"
        "                        ? `R-Score เฉลี่ย ${d.count} เข็ม (${d.target} หน่วยบริการ) · ${d.pct < 95 ? 'ต่ำกว่า 95% อยู่ ' + (95 - d.pct).toFixed(2) + ' จุด' : '✓ ผ่านเกณฑ์ 95%'}`\n"
        "                        : `ฉีดแล้ว ${d.count.toLocaleString()} / ${d.target.toLocaleString()} คน · ${d.gap95 > 0 ? 'ขาดเป้า 95%: ' + d.gap95.toLocaleString() + ' คน' : '✓ ผ่านเกณฑ์ 95%'}`),\n"
    )
    if old_pres_step in txt:
        txt = txt.replace(old_pres_step, new_pres_step, 1)

    txt = re.sub(
        r'<style id="matrixSmartSuiteStyle">[\s\S]*?</style>\s*<script id="matrixSmartSuiteScript">[\s\S]*?</script>\n?',
        '',
        txt
    )
    if '</body>' in txt:
        txt = txt.replace('</body>', MATRIX_SMART_PATCH + '</body>', 1)

    return txt.replace('\n', '\r\n') if use_crlf else txt


def generate_year_rows(got, metadata_map):
    by_code = {}
    for report in ('r11', 'r21'):
        for item in got[report]:
            code = (item.get('a_code') or '').strip()
            if code:
                by_code.setdefault(code, {})[report] = item

    rows_data = []
    max_idx = max((v[0] for v in metadata_map.values() if isinstance(v[0], int) and v[0] < 999), default=0)
    unresolved_units = []

    for code, reports in by_code.items():
        values = []
        for q in QUARTERS:
            i11 = reports.get('r11') or {}
            i21 = reports.get('r21') or {}
            values.append(num(i11.get(f'targetq{q}')))
            for _, qkey, _ in R11_INDICATORS:
                values.append(num(i11.get(f'{qkey}q{q}')))
            values.append(num(i21.get(f'targetq{q}')))
            for _, qkey, _ in R21_INDICATORS:
                values.append(num(i21.get(f'{qkey}q{q}')))

        if code in metadata_map:
            idx, district, unit_full, agency = metadata_map[code]
        else:
            max_idx += 1
            idx = max_idx
            src = reports.get('r11') or reports.get('r21') or {}
            a_name = (src.get('a_name') or '').strip()
            unit_name_clean = a_name.split(':')[1].strip() if ':' in a_name else a_name
            unit_full = f"{code}:{unit_name_clean}"
            district = infer_district_from_item(src, unit_name_clean)
            agency = infer_agency_from_item(src)
            if not district:
                district = "ไม่ระบุอำเภอ"
                unresolved_units.append(unit_full)
            else:
                print(f"ℹ️  พบหน่วยบริการใหม่ {unit_full} -> ระบุอำเภออัตโนมัติ: {district} ({agency})")
            metadata_map[code] = (idx, district, unit_full, agency)

        cells = [str(idx), district, unit_full, agency] + [fmt_num(v) for v in values]
        rows_data.append((idx, ','.join(cells)))

    if unresolved_units:
        print(f"⚠️  พบหน่วยบริการใหม่ {len(unresolved_units)} แห่งที่ยังไม่ทราบอำเภอ (ตั้งค่าเป็น 'ไม่ระบุอำเภอ'): {', '.join(unresolved_units)}")
    rows_data.sort(key=lambda x: x[0])
    return '\n'.join(line for _, line in rows_data)


def escape_template(text):
    return text.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')


def cell_index(q, slot):
    return 4 + (q - 1) * QBLOCK + slot


def verify_year_rows(rows_text, got, year):
    problems = []
    sources = {}
    for report, indicators in (('r11', R11_INDICATORS), ('r21', R21_INDICATORS)):
        sources[report] = [it for it in got[report]
                           if (it.get('a_code') or '').strip() and has_any_value(it, indicators)]

    expected = {}
    annual = {}
    has_annual = {}
    for report, indicators in (('r11', R11_INDICATORS), ('r21', R21_INDICATORS)):
        prefixes = [('target', 'target')] + [(k, qk) for k, qk, _ in indicators]
        for key, qkey in prefixes:
            exp = 0.0
            ann = 0.0
            seen = False
            for item in sources[report]:
                for q in QUARTERS:
                    v = num(item.get(f'{qkey}q{q}'))
                    if v is not None:
                        exp += v
                whole = num(item.get(key))
                if whole is not None:
                    ann += whole
                    seen = True
            expected[(report, key)] = exp
            annual[(report, key)] = ann
            has_annual[(report, key)] = seen

    actual = {k: 0.0 for k in expected}
    actual_rows = 0
    for line in rows_text.split('\n'):
        if not line.strip():
            continue
        cols = line.split(',')
        if len(cols) != NCOLS:
            problems.append(f'แถวมี {len(cols)} คอลัมน์ (ต้อง {NCOLS}): {line[:70]}')
            continue
        actual_rows += 1
        for q in QUARTERS:
            slots = [('r11', 'target', 0)]
            slots += [('r11', k, 1 + i) for i, (k, _, _) in enumerate(R11_INDICATORS)]
            slots += [('r21', 'target', 1 + len(R11_INDICATORS))]
            slots += [('r21', k, 2 + len(R11_INDICATORS) + i) for i, (k, _, _) in enumerate(R21_INDICATORS)]
            for report, key, slot in slots:
                cell = cols[cell_index(q, slot)].strip()
                if not cell:
                    continue
                v = num(cell)
                if v is None:
                    problems.append(f'คอลัมน์ {report}/{key}q{q} ไม่ใช่ตัวเลข: {cell!r}')
                else:
                    actual[(report, key)] += v

    union_codes = set()
    for report in ('r11', 'r21'):
        union_codes |= {(it.get('a_code') or '').strip() for it in sources[report]}
    union_codes.discard('')
    if actual_rows != len(union_codes):
        problems.append(f'จำนวนแถวไม่ตรง: API มี {len(union_codes)} หน่วย แต่สร้างได้ {actual_rows} แถว')

    for key, exp in expected.items():
        if abs(actual[key] - exp) > 0.01:
            problems.append(
                f'ยอดรวม {key[0]}/{key[1]} ไม่ตรงผลรวมรายไตรมาสของ API: '
                f'API={fmt_num(exp)} แต่ในแถวที่สร้าง={fmt_num(actual[key])} '
                f'(ต่าง {fmt_num(actual[key] - exp)})')
        if has_annual[key] and abs(exp - annual[key]) > 0.01:
            print(f'⚠️  ปี {year}: ผลรวมรายไตรมาสของ {key[0]}/{key[1]} ({fmt_num(exp)}) '
                  f'ไม่ตรงกับยอดทั้งปีที่ API ให้มา ({fmt_num(annual[key])}) — ตรวจสอบข้อมูลต้นทาง')

    return problems


def render_epi_block(years):
    parts = []
    for year in sorted(years, reverse=True):
        entry = years[year]
        datecom_js = 'null' if not entry['datecom'] else json.dumps(entry['datecom'], ensure_ascii=False)
        rows_js = escape_template(entry['rows'])
        note = entry.get('note')
        note_js = '' if not note else ',\n    note: ' + json.dumps(note, ensure_ascii=False)
        parts.append(f'  "{year}": {{\n    datecom: {datecom_js},\n    rows: `{rows_js}`{note_js}\n  }}')
    return 'const EPI_DATA = {\n' + ',\n'.join(parts) + '\n};'


def update_html(years=None, vpd_ref=None):
    print("📝 แก้ไขไฟล์ EPIdashboard.html...")
    with open(HTML_PATH, 'r', encoding='utf-8', newline='') as f:
        html_content = f.read()

    new_html = apply_epi_frontend_fixes(html_content)

    if years is not None:
        new_block = render_epi_block(years)
        if '\r\n' in new_html:
            new_block = new_block.replace('\n', '\r\n')
        if not EPI_BLOCK_RE.search(new_html):
            print("❌ ไม่พบตำแหน่งสำหรับเขียนบล็อกข้อมูล")
            sys.exit(1)
        new_html = EPI_BLOCK_RE.sub(lambda m: new_block, new_html, count=1)

    if vpd_ref and EPI_VPD_REF_RE.search(new_html):
        vpd_js = 'const EPI_VPD_REF = ' + json.dumps(vpd_ref, ensure_ascii=False, separators=(',', ':')) + ';'
        new_html = EPI_VPD_REF_RE.sub(lambda m: vpd_js, new_html, count=1)
        print(f"🔗 อัปเดตข้อมูลอ้างอิง EPI_VPD_REF ({vpd_ref.get('latestYear')}) ใน EPIdashboard.html แล้ว")

    with open(HTML_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(new_html)
    print("✅ เขียนไฟล์สำเร็จ!")


def run_git(years):
    if not PUSH_TO_GITHUB:
        print("⏭️  ข้ามการ push ขึ้น GitHub (ตั้งค่า EPI_NO_PUSH=1)")
        return True
    with_data = [y for y in sorted(years, reverse=True) if years[y]['datecom']]
    latest = years[with_data[0]]['datecom'] if with_data else 'ไม่ทราบวันที่'
    year_label = '/'.join(with_data) if with_data else 'ไม่มีข้อมูล'
    print(f"🚀 กำลังส่งออกข้อมูล EPI ขึ้น GitHub ที่: {GIT_DIR}")
    commit_msg = f"Auto-update EPI from HDC API (ปีงบประมาณ {year_label} | ข้อมูล ณ วันที่ {latest})"
    ok = commit_and_push_paths(GIT_DIR, ['EPIdashboard.html'], commit_msg)
    if ok:
        print("🎉 ดันข้อมูล EPI ขึ้น GitHub Pages เรียบร้อยแล้ว!")
        print("🔗 https://zole3501-kls.github.io/MMR2/EPIdashboard.html")
    return ok


def main():
    if '--patch-ui-only' in sys.argv:
        print(f"🛠️  อัปเกรดส่วนแสดงผล EPIdashboard.html (v2.3.14) + EPI_VPD_REF ({SCRIPT_VERSION})...")
        with open(HTML_PATH, 'r', encoding='utf-8', newline='') as f:
            existing_html = f.read()
        vpd_ref = build_epi_vpd_ref(GIT_DIR, existing_html=existing_html)
        update_html(years=None, vpd_ref=vpd_ref)
        return

    print("=" * 60)
    print(f"  ระบบดึงข้อมูล HDC อัตโนมัติและอัพเดท EPI แดชบอร์ด ({SCRIPT_VERSION})")
    print("  EPI ปกติ 22 เข็มที่เหลือ · รายงาน 1.1 + 2.1")
    print("=" * 60)

    fy = current_fiscal_year()
    target_years = [y for y in (fy - i for i in range(HISTORY_YEARS)) if y >= EPI_FIRST_YEAR]
    print(f"📅 ปีงบประมาณปัจจุบัน = {fy} | จะดึงปี: {', '.join(str(y) for y in target_years)}")

    with open(HTML_PATH, 'r', encoding='utf-8') as f:
        html_content = f.read()
    metadata_map, years = parse_existing(html_content)
    load_sibling_metadata(GIT_DIR, metadata_map)

    obsolete = sorted(y for y in years if int(y) < EPI_FIRST_YEAR)
    for y in obsolete:
        del years[y]
    if obsolete:
        print(f"🗑️  ตัดปีงบประมาณ {', '.join(obsolete)} ออก (แสดงเฉพาะปี {EPI_FIRST_YEAR} เป็นต้นไป)")

    fetched_any = False
    api_failed = []
    verify_failed = []
    for year in target_years:
        datecom, got, reason = fetch_hdc_data(year)
        key = str(year)
        if reason == 'error':
            print(f"⏭️  ปี {year}: เรียก API ไม่สำเร็จ — คงข้อมูลเดิมไว้")
            api_failed.append(year)
            continue
        if not datecom:
            prev = years.get(key)
            if prev and prev['datecom']:
                print(f"⏭️  ปี {year}: HDC ตอบว่าง — คงข้อมูลเดิมที่มีไว้ ไม่เขียนทับด้วยศูนย์")
            else:
                years[key] = {'datecom': None, 'rows': '', 'note': reason}
            continue
        new_rows = generate_year_rows(got, metadata_map)
        problems = verify_year_rows(new_rows, got, year)
        if problems:
            print(f"❌ ปี {year}: cross-check ไม่ผ่าน — คงข้อมูลเดิมไว้ ไม่เผยแพร่ตัวเลขที่รู้ว่าผิด")
            for p in problems:
                print(f"   - {p}")
            verify_failed.append(year)
            continue
        years[key] = {'datecom': datecom, 'rows': new_rows, 'note': None}
        fetched_any = True
        print(f"🔎 ปี {year}: cross-check ผ่าน (จำนวนแถว/คอลัมน์/ยอดรวมตรงกับ API ทั้งสองรายงาน)")

    if not fetched_any and not any(y['datecom'] for y in years.values()) and (api_failed or verify_failed):
        print("❌ ไม่มีข้อมูลปีงบประมาณใดเลย และ API/cross-check ล้มเหลว — ยกเลิกการเขียนไฟล์")
        sys.exit(1)

    vpd_ref = build_epi_vpd_ref(GIT_DIR, existing_html=html_content)
    update_html(years, vpd_ref=vpd_ref)
    git_ok = run_git(years)

    print("=" * 60)
    for year in sorted(years, reverse=True):
        entry = years[year]
        if entry['datecom']:
            units = len([l for l in entry['rows'].split('\n') if l.strip()])
            print(f"  ปี {year}: {units} หน่วยบริการ | ข้อมูล ณ วันที่ {entry['datecom']}")
        else:
            print(f"  ปี {year}: ยังไม่มีข้อมูลใน HDC")
    if api_failed:
        print(f"  ❌ เรียก HDC API ไม่สำเร็จ: ปี {', '.join(str(y) for y in api_failed)}")
    if verify_failed:
        print(f"  ❌ cross-check ไม่ผ่าน: ปี {', '.join(str(y) for y in verify_failed)}")
    if not git_ok:
        print("  ❌ ส่งข้อมูลขึ้น GitHub ไม่สำเร็จ")
    if api_failed or verify_failed or not git_ok:
        print("  จบแบบมีข้อผิดพลาด — exit 1 (GitHub Actions จะขึ้นแดงและแจ้งเตือน)")
        print("=" * 60)
        sys.exit(1)
    print("  ดำเนินการสำเร็จเรียบร้อย!")
    print("=" * 60)


if __name__ == '__main__':
    main()
