# -*- coding: utf-8 -*-
"""
ระบบดึงข้อมูลวัคซีนไข้หวัดใหญ่จาก สปสช. (medata) เพื่ออัพเดท Fludashboard.html อัตโนมัติทุกวัน
================================================================
แหล่งข้อมูล: แดชบอร์ดสาธารณะของ สปสช. https://medata.nhso.go.th/me/public/dashboard/41/881
ซึ่งเป็น Tableau embed บน https://bicloud.nhso.go.th เปิดให้ guest เข้าดูได้โดยไม่ต้อง login

วิธีดึง (POST ล้วน, ไม่ต้องใช้เบราว์เซอร์/JWT/คุกกี้ผู้ใช้):
  1. startSession/viewing  -> sessionid ของ guest (is_guest=true) + sheetId
  2. bootstrapSession      -> ผูก session กับชีต
  3. ensure-layout-for-sheet + api-get-worksheet-summary-logical-table-data
     ของชีต "rpt" ใน "Dashboard รายงานบริการ" -> ตารางรายหน่วยบริการทั้งประเทศ
     แล้วกรองเฉพาะ 18 เครือข่ายของกาฬสินธุ์ (เขต 7)
  4. คำสั่งเดียวกันกับชีต "Sheet 20" ในแดชบอร์ดภาพรวม -> เวลา LAST_UPDATED
  5. ซิงก์ยอดผู้ป่วยไข้หวัดใหญ่รายอำเภอ (FLU_VPD_REF) จาก VPDdashboard.html อัตโนมัติ

วิธีใช้:
  1. รันปกติ: uv run sync_nhso_flu.py
  2. อัปเกรดเฉพาะ UI + FLU_VPD_REF ในเครื่องทันที (ไม่ยิง API): uv run sync_nhso_flu.py --patch-ui-only
  3. ทดสอบโดยไม่ push: FLU_NO_PUSH=1 uv run sync_nhso_flu.py
"""

import os
import re
import sys
import io
import json
import gzip
import ssl
import time
import urllib.request
import urllib.error
import urllib.parse
import http.cookiejar
import subprocess
from datetime import datetime, timezone, timedelta
from hdc_http import commit_and_push_paths

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SCRIPT_VERSION = "v2.13.11"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

BANGKOK = timezone(timedelta(hours=7))
BASE = "https://bicloud.nhso.go.th"
VQ = BASE + "/vizql/w/v2/v/Dashboard"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
DASH_RPT = "Dashboard รายงานบริการ"
DASH_OV = "Dashboard รายงานภาพรวมการดำเนินงานวัคซีนไข้หวัดใหญ่"
KALASIN_NC = {"10709", "11077", "11078", "11079", "11080", "11081", "11082", "11083",
              "11084", "11085", "11086", "11087", "11088", "11449", "28017", "28789",
              "28790", "28791"}
THAI_MONTHS = ["", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
               "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
NULLS = (None, "", "%null%", "Null")
MAX_MISSING_SUBUNITS_WARN = 5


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

HTML_PATH = os.path.join(GIT_DIR, 'Fludashboard.html')
PUSH_TO_GITHUB = os.environ.get('FLU_NO_PUSH') != '1'

QS = ("%3Aembed=y&%3AapiID=embhost0&%3AapiInternalVersion=1.162.0&%3AapiExternalVersion=3.10.0"
      "&navType=0&navSrc=Opt&%3AdisableUrlActionsPopups=n&%3Atabs=y&%3Atoolbar=top&%3Adevice=default"
      "&mobile=n&%3AhideEditButton=n&%3AhideEditInDesktopButton=n&%3AsuppressDefaultEditBehavior=n"
      "&%3Ajsdebug=n&%3Asubscriptions=no&%3AshowAskData=false&%3AshowDataDetails=no"
      "&%3AshowAppBanner=false&%3AshowVizHome=no&%3Aredirect=auth")


def num(value):
    if value in NULLS:
        return None
    try:
        return float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None


def _fetch_nhso_once():
    ctx = ssl.create_default_context()
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj),
                                     urllib.request.HTTPSHandler(context=ctx))
    op.addheaders = [("User-Agent", UA)]

    def post(url, form=None, headers=None, empty=False, max_retries=3):
        h = {"Accept": "*/*", "X-Requested-With": "XMLHttpRequest",
             "Origin": BASE, "Referer": BASE + "/views/v2/Dashboard"}
        h.update(headers or {})
        data = b"" if empty else urllib.parse.urlencode(form or {}).encode()
        if not empty:
            h["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"

        last_err = None
        for attempt in range(1, max_retries + 1):
            try:
                r = urllib.request.Request(url, data=data, headers=h, method="POST")
                with op.open(r, timeout=180) as resp:
                    b = resp.read()
                    if resp.headers.get("Content-Encoding") == "gzip":
                        b = gzip.GzipFile(fileobj=io.BytesIO(b)).read()
                    return b
            except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as e:
                last_err = e
                if isinstance(e, urllib.error.HTTPError) and 400 <= e.code < 500 and e.code != 429:
                    raise
                if attempt < max_retries:
                    wait_s = attempt * 4
                    print(f"⚠️  [NHSO] คำขอล้มเหลว (ครั้งที่ {attempt}/{max_retries}): {e} — ลองใหม่ใน {wait_s} วินาที...")
                    time.sleep(wait_s)
                else:
                    raise last_err

    def summary(sid, worksheet, dashboard):
        post(VQ + "/sessions/" + sid + "/commands/tabsrv/ensure-layout-for-sheet",
             {"target-sheet": dashboard}, {"X-Tsi-Session-Id": sid})
        form = {"max-rows": "0", "ignore-aliases": "false", "ignore-selection": "true",
                "visual-id-pres-model": json.dumps({"worksheet": worksheet, "dashboard": dashboard},
                                                   ensure_ascii=False),
                "version-name": "1.0"}
        b = post(VQ + "/sessions/" + sid +
                 "/commands/tabdoc/api-get-worksheet-summary-logical-table-data", form,
                 {"X-Tsi-Session-Id": sid})
        j = json.loads(b)
        cr = j["vqlCmdResponse"]["cmdResultList"][0]["commandReturn"]
        if "dataTablePresModel" not in cr:
            raise ValueError("command failed: " + json.dumps(cr, ensure_ascii=False)[:300])
        dt = cr["dataTablePresModel"]
        cap = {c["uniqueName"]: c["fieldCaption"] for c in dt["showDataTableColumnPresModels"]}
        tbl = json.loads(dt["showDataFormattedTable"])["table"]
        cols = [cap.get(s, s) for s in tbl["schema"]]
        return cols, tbl["tuples"]

    j = json.loads(post(VQ + "/startSession/viewing?" + QS, empty=True,
                        headers={"Accept": "application/json"}))
    sid = j["sessionid"]
    if not j.get("is_guest"):
        raise ValueError("guest access disabled (is_guest != true)")
    post(VQ + "/bootstrapSession/sessions/" + sid, {"sheet_id": j["sheetId"]},
         {"X-Tsi-Session-Id": sid})
    cols, rows = summary(sid, "rpt", DASH_RPT)
    _, upd = summary(sid, "Sheet 20", DASH_OV)
    asof_raw = upd[0][0]
    return asof_raw, rows, cols


def fetch_nhso_data(max_session_retries=2):
    print("🌐 กำลังดึงข้อมูลจาก สปสช. medata (Tableau guest)...")
    rows = None
    cols = None
    asof_raw = None

    for attempt in range(1, max_session_retries + 1):
        try:
            asof_raw, rows, cols = _fetch_nhso_once()
            break
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, KeyError,
                IndexError, TimeoutError, OSError) as e:
            if attempt < max_session_retries:
                wait_s = attempt * 6
                print(f"⚠️  เซสชัน สปสช. medata สะดุด (รอบที่ {attempt}/{max_session_retries}): {e} — เริ่มเซสชันใหม่ใน {wait_s} วินาที...")
                time.sleep(wait_s)
            else:
                print(f"❌ เรียก สปสช. medata ไม่สำเร็จหลังลอง {max_session_retries} รอบ: {e}")
                return None, None, None

    idx = {c: i for i, c in enumerate(cols)}
    need = ["เครือข่าย", "รหัสหน่วยบริการ", "ชื่อหน่วยบริการ", "ประเภท",
            "รายาการเบิก", "ชื่อการวัดผล", "ค่าการวัดผล"]
    missing = [c for c in need if c not in idx]
    if missing:
        print(f"❌ คอลัมน์ที่ต้องการหายจาก API: {missing}")
        return None, None, None
    kal = [r for r in rows if r[idx["เครือข่าย"]] in KALASIN_NC]
    if not kal or not asof_raw:
        print("❌ API ไม่ส่งแถวของกาฬสินธุ์ หรือไม่มีเวลา LAST_UPDATED")
        return None, None, None
    print(f"✅ ดึงข้อมูลสำเร็จ: ทั้งประเทศ {len(rows)} แถว | กาฬสินธุ์ {len(kal)} แถว "
          f"| {len({r[idx['รหัสหน่วยบริการ']] for r in kal})} หน่วยบริการ | LAST_UPDATED {asof_raw}")
    return asof_raw, kal, cols


def parse_asof(asof_raw):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4}) (\d{2}:\d{2})", asof_raw.strip())
    if not m:
        raise ValueError(f"รูปแบบ LAST_UPDATED ไม่รู้จัก: {asof_raw!r}")
    d, mo, y, hm = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
    if not (1 <= mo <= 12 and 1 <= d <= 31):
        raise ValueError(f"วันที่ไม่สมเหตุสมผล: {asof_raw!r}")
    datecom = f"{d} {THAI_MONTHS[mo]} {y} เวลา {hm} น."
    asof = f"{d:02d}/{mo:02d}/{y - 543} {hm}"
    return datecom, asof


FLU_BLOCK_RE = re.compile(r'const FLU_DATA = \{[\s\S]*?\n\};')
FLU_VPD_REF_RE = re.compile(r'const FLU_VPD_REF = (\{[\s\S]*?\});')


def parse_existing(html_content):
    block = FLU_BLOCK_RE.search(html_content)
    if not block:
        print("❌ ไม่พบบล็อก FLU_DATA ใน Fludashboard.html")
        sys.exit(1)
    m = re.search(r'rows:\s*`([\s\S]*?)`', block.group(0))
    if not m:
        print("❌ บล็อก FLU_DATA ไม่มีฟิลด์ rows")
        sys.exit(1)
    nets = json.loads(m.group(1))
    print(f"✅ อ่านข้อมูลเดิมสำเร็จ ({len(nets)} เครือข่าย, "
          f"{sum(len(n['units']) for n in nets)} หน่วยบริการ)")
    return nets


def build_flu_vpd_ref(git_dir, existing_html=None):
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

    include_zeros = True
    if existing_html:
        m_old = FLU_VPD_REF_RE.search(existing_html)
        if m_old:
            try:
                old_obj = json.loads(m_old.group(1))
                for y_obj in (old_obj.get('years') or {}).values():
                    d_map = (y_obj or {}).get('districts') or {}
                    if d_map:
                        include_zeros = any(v == 0 for v in d_map.values())
                        break
            except json.JSONDecodeError:
                pass

    years_out = {}
    for y in sorted(vpd_years.keys(), reverse=True)[:3]:
        dis = (vpd_years.get(y) or {}).get('diseases', {})
        flu_obj = dis.get('Influenza, (Flu)') or {}
        total_cases = int(flu_obj.get('cases', 0) or 0)
        dists = {}
        for dname, dinfo in sorted((flu_obj.get('districts') or {}).items()):
            if dname == 'ไม่ระบุ':
                continue
            c = int((dinfo or {}).get('cases', 0) or 0)
            if include_zeros or c > 0:
                dists[dname] = c
        years_out[y] = {'total': total_cases, 'districts': dists}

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
.matrix-zoom-btn:hover{border-color:#d97706;color:#b45309;background:#fffbeb;transform:translateY(-1px)}
.matrix-zoom-btn.active{background:linear-gradient(135deg,#d97706,#ea580c);color:#fff;border-color:transparent;box-shadow:0 3px 10px rgba(217,119,6,.25)}
.matrix-qcard-clickable{cursor:pointer !important;transition:transform .14s,box-shadow .14s}
.matrix-qcard-clickable:hover{transform:translateY(-1px)}
.matrix-qcard-active-zoom{outline:2.5px solid #d97706 !important;outline-offset:1px}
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
        const bg = (el.options && el.options.backgroundColor) || "#d97706";
        const raw = node.raw || {};
        const numLbl = raw.num ?? raw.idx ?? raw.rank ?? raw.no ?? (typeof raw.i === "number" ? raw.i + 1 : (node.pi + 1));

        ctx.save();
        ctx.beginPath();
        ctx.arc(el.x, el.y, r + 5, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(217,119,6,0.2)";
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


def apply_flu_frontend_fixes(html_content):
    use_crlf = '\r\n' in html_content
    txt = html_content.replace('\r\n', '\n')

    old_h1 = (
        '            <h1>💉 ผลงานฉีดวัคซีนไข้หวัดใหญ่ตามฤดูกาล กลุ่มเสี่ยง 7 กลุ่ม + พิเศษ ปี 2569</h1>\n'
        '            <p>จังหวัดกาฬสินธุ์ · เขตสุขภาพที่ 7 &nbsp;|&nbsp; 🕒 <span id="flu-asof-head">กำลังโหลด...</span></p>\n'
        '            <div class="header-chip" id="versionBadge">🔖 เวอร์ชัน v2.3.5 · อัพเดท 16 ธ.ค. 2569</div>'
    )
    new_h1 = (
        '            <h1 id="fluMainTitle">💉 ผลงานฉีดวัคซีนไข้หวัดใหญ่ตามฤดูกาล กลุ่มเสี่ยง 7 กลุ่ม + พิเศษ ปี <span id="fluSeasonYear">2569</span></h1>\n'
        '            <p>จังหวัดกาฬสินธุ์ · เขตสุขภาพที่ 7 &nbsp;|&nbsp; 🕒 <span id="flu-asof-head">กำลังโหลด...</span></p>\n'
        '            <div class="header-chip" id="versionBadge">🔖 เวอร์ชัน v2.3.10 · กำลังโหลด...</div>'
    )
    if old_h1 in txt:
        txt = txt.replace(old_h1, new_h1, 1)

    for old_v in ('v2.3.5', 'v2.3.6', 'v2.3.7', 'v2.3.8', 'v2.3.9'):
        txt = txt.replace(
            f'<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน {old_v} · อัพเดท 16 ธ.ค. 2569</div>',
            '<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน v2.3.10 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(
            f'<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน {old_v} · กำลังโหลด...</div>',
            '<div class="header-chip" id="versionBadge">🔖 เวอร์ชัน v2.3.10 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(
            f'<div class="version-footer" id="versionFooter">Flu Dashboard เวอร์ชัน {old_v} · อัพเดทล่าสุด 16 ธ.ค. 2569</div>',
            '<div class="version-footer" id="versionFooter">Flu Dashboard เวอร์ชัน v2.3.10 · กำลังโหลด...</div>',
            1
        )
        txt = txt.replace(
            f'<div class="version-footer" id="versionFooter">Flu Dashboard เวอร์ชัน {old_v} · กำลังโหลด...</div>',
            '<div class="version-footer" id="versionFooter">Flu Dashboard เวอร์ชัน v2.3.10 · กำลังโหลด...</div>',
            1
        )

    if "const APP_VERSION = 'v2.3.5';" in txt and 'FLU_CAMPAIGN_YEAR' not in txt:
        txt = txt.replace(
            "const APP_VERSION = 'v2.3.5';",
            "const APP_VERSION = 'v2.3.10';\n"
            "const FLU_CAMPAIGN_YEAR = (() => {\n"
            "  const m = String(FLU_DATA.datecom || '').match(/(25\\d{2})/) || String(FLU_DATA.asof || '').match(/(20\\d{2})/) || [];\n"
            "  if (m[1]) return Number(m[1]) < 2400 ? String(Number(m[1]) + 543) : m[1];\n"
            "  return String(new Date().getFullYear() + 543);\n"
            "})();",
            1
        )
    else:
        for old_v in ('v2.3.6', 'v2.3.7', 'v2.3.8', 'v2.3.9'):
            txt = txt.replace(f"const APP_VERSION = '{old_v}';", "const APP_VERSION = 'v2.3.10';", 1)

    old_init = (
        "// ตั้งค่าหัวข้ออัพเดท\n"
        "(function initAsOf() {\n"
        "  const el = document.getElementById('flu-asof-head');\n"
        "  if (el) {\n"
        "    const liveDate = FLU_DATA.datecom || FLU_DATA.asof;\n"
        "    el.textContent = 'ข้อมูล ณ วันที่ ' + liveDate + ' (ดึงอัตโนมัติจาก สปสช. medata)';\n"
        "  }\n"
        "})();"
    )
    new_init = (
        "// ตั้งค่าหัวข้ออัพเดทและปี พ.ศ. ไดนามิก\n"
        "(function initAsOf() {\n"
        "  const liveDate = FLU_DATA.datecom || FLU_DATA.asof || '';\n"
        "  const el = document.getElementById('flu-asof-head');\n"
        "  if (el) el.textContent = 'ข้อมูล ณ วันที่ ' + liveDate + ' (ดึงอัตโนมัติจาก สปสช. medata)';\n"
        "  const yrEl = document.getElementById('fluSeasonYear');\n"
        "  if (yrEl) yrEl.textContent = FLU_CAMPAIGN_YEAR;\n"
        "  const vb = document.getElementById('versionBadge');\n"
        "  if (vb) vb.textContent = `🔖 เวอร์ชัน ${APP_VERSION}` + (liveDate ? ` · ข้อมูล ณ ${liveDate}` : '');\n"
        "  const vf = document.getElementById('versionFooter');\n"
        "  if (vf) vf.textContent = `Flu Dashboard เวอร์ชัน ${APP_VERSION}` + (liveDate ? ` · ข้อมูล ณ ${liveDate}` : '') + ' · รุ่นโค้ด 19 ธ.ค. 2569';\n"
        "})();"
    )
    if old_init in txt:
        txt = txt.replace(old_init, new_init, 1)

    txt = txt.replace(
        '<div class="ph-scope-pill" id="phScopeLabel">ทั้งจังหวัดกาฬสินธุ์ · วัคซีนไข้หวัดใหญ่ ปี 2569</div>',
        '<div class="ph-scope-pill" id="phScopeLabel">ทั้งจังหวัดกาฬสินธุ์ · วัคซีนไข้หวัดใหญ่</div>',
        1
    )
    txt = txt.replace(
        "if (lbl) lbl.textContent = `${isProv ? 'ทั้งจังหวัดกาฬสินธุ์' : ('อำเภอ' + selectedDistrict)} · วัคซีนไข้หวัดใหญ่ ปี 2569`;",
        "if (lbl) lbl.textContent = `${isProv ? 'ทั้งจังหวัดกาฬสินธุ์' : ('อำเภอ' + selectedDistrict)} · วัคซีนไข้หวัดใหญ่ ปี ${FLU_CAMPAIGN_YEAR}`;",
        1
    )
    txt = txt.replace(
        '<span class="award-chip">📅 ไข้หวัดใหญ่ ปี 2569 (V11+V12)</span>',
        '<span class="award-chip">📅 ไข้หวัดใหญ่ ปี ${FLU_CAMPAIGN_YEAR} (V11+V12)</span>',
        1
    )

    old_tambon = (
        "    const tambons = (KALASIN_TAMBON_BOUNDARY.features || []).filter(f => f.properties && f.properties.district === selectedDistrict);\n"
        "    if (tambons.length) {\n"
        "      const tGeo = L.geoJSON({ type: 'FeatureCollection', features: tambons }, {\n"
        "        style: f => {\n"
        "          const tName = normTambonName(f.properties.name);\n"
        "          const matched = net ? net.units.filter(u => normTambonName(u.name).includes(tName)) : [];\n"
        "          let tColor = distColor;\n"
        "          if (matched.length) {\n"
        "            const mt = matched.reduce((s, u) => s + u.tt, 0);\n"
        "            const mv = matched.reduce((s, u) => s + u.tv, 0);\n"
        "            if (mt > 0) tColor = getPerfLevel((mv / mt) * 100).color;\n"
        "          }\n"
        "          return { color: '#ffffff', weight: 1.5, fillColor: tColor, fillOpacity: 0.78 };\n"
        "        },\n"
        "        onEachFeature: (f, layer) => {\n"
        "          const tName = f.properties.name || '';"
    )
    new_tambon = (
        "    const tambons = (KALASIN_TAMBON_BOUNDARY.features || []).filter(f => f.properties && (f.properties.d === selectedDistrict || f.properties.district === selectedDistrict));\n"
        "    if (tambons.length) {\n"
        "      const tGeo = L.geoJSON({ type: 'FeatureCollection', features: tambons }, {\n"
        "        style: f => {\n"
        "          const tName = normTambonName(f.properties.t || f.properties.name || '');\n"
        "          const matched = (net && tName) ? net.units.filter(u => normTambonName(u.name).includes(tName) || tName.includes(normTambonName(u.name))) : [];\n"
        "          let tColor = distColor;\n"
        "          if (matched.length) {\n"
        "            const mt = matched.reduce((s, u) => s + u.tt, 0);\n"
        "            const mv = matched.reduce((s, u) => s + u.tv, 0);\n"
        "            if (mt > 0) tColor = getPerfLevel((mv / mt) * 100).color;\n"
        "          }\n"
        "          return { color: '#ffffff', weight: 1.5, fillColor: tColor, fillOpacity: 0.78 };\n"
        "        },\n"
        "        onEachFeature: (f, layer) => {\n"
        "          const tName = f.properties.t || f.properties.name || '';"
    )
    if old_tambon in txt:
        txt = txt.replace(old_tambon, new_tambon, 1)

    txt = re.sub(
        r'<style id="matrixSmartSuiteStyle">[\s\S]*?</style>\s*<script id="matrixSmartSuiteScript">[\s\S]*?</script>\n?',
        '',
        txt
    )
    if '</body>' in txt:
        txt = txt.replace('</body>', MATRIX_SMART_PATCH + '</body>', 1)

    return txt.replace('\n', '\r\n') if use_crlf else txt


def build_networks(kal, cols, old_nets):
    idx = {c: i for i, c in enumerate(cols)}
    units = {}
    mains = {}
    for r in kal:
        nc = r[idx["เครือข่าย"]]
        code = r[idx["รหัสหน่วยบริการ"]]
        item = r[idx["รายาการเบิก"]] or ""
        v = "v11" if item.startswith("V11") else "v12" if item.startswith("V12") else None
        if v is None:
            continue
        measure = r[idx["ชื่อการวัดผล"]]
        val = num(r[idx["ค่าการวัดผล"]]) or 0.0
        u = units.setdefault((nc, code), {"name": (r[idx["ชื่อหน่วยบริการ"]] or "").strip(),
                                          "type": (r[idx["ประเภท"]] or "").strip(),
                                          "v11t": 0.0, "v11v": 0.0, "v12t": 0.0, "v12v": 0.0})
        if measure == "ฉีด":
            u[v + "v"] += val
        elif measure == "เป้าหมาย(รายหน่วย)":
            u[v + "t"] += val
        elif measure == "เป้าหมาย(ทั้งหมด)" and code == nc:
            mains.setdefault(nc, {"v11t": 0.0, "v12t": 0.0})
            mains[nc][v + "t"] += val

    problems = []
    missing_subunits = []
    old_nc = {n["nc"] for n in old_nets}
    new_nc = {nc for nc, _ in units}
    if new_nc - old_nc:
        problems.append(f"พบเครือข่ายใหม่ที่ไม่มีอำเภอในข้อมูลเดิม: {sorted(new_nc - old_nc)}")
    if old_nc - new_nc:
        problems.append(f"เครือข่ายเดิมหายจาก API: {sorted(old_nc - new_nc)}")
    for nc in sorted(old_nc & new_nc):
        if nc not in mains:
            problems.append(f"เครือข่าย {nc} ไม่มีแถวแม่ข่าย (เป้าหมายทั้งหมด)")

    built = []
    for old in old_nets:
        nc = old["nc"]
        if nc not in new_nc or nc not in mains or (nc, nc) not in units:
            if (nc, nc) not in units and nc in new_nc:
                problems.append(f"เครือข่าย {nc} ไม่พบข้อมูลหน่วยแม่ข่าย ({nc})")
            continue
        main_name = units[(nc, nc)]["name"]
        n = {"nc": nc, "district": old["district"], "mn": main_name or old["mn"],
             "sc": 0, "v11t": mains[nc]["v11t"], "v11v": 0.0,
             "v12t": mains[nc]["v12t"], "v12v": 0.0, "tt": 0.0, "tv": 0.0, "pct": 0,
             "units": []}
        ordered = [(u["code"], u) for u in old["units"]]
        old_codes = {c for c, _ in ordered}
        for (unc, code), u in sorted(units.items()):
            if unc == nc and code not in old_codes:
                ordered.append((code, u))
        for code, u in ordered:
            if (nc, code) not in units:
                if code == nc:
                    problems.append(f"หน่วยแม่ข่าย {code} ({nc}) หายจาก API")
                else:
                    missing_subunits.append(f"{code} ({nc})")
                continue
            a = units[(nc, code)]
            tt = a["v11t"] + a["v12t"]
            tv = a["v11v"] + a["v12v"]
            n["units"].append({"code": code, "name": a["name"], "type": a["type"],
                               "v11t": a["v11t"], "v11v": a["v11v"],
                               "v12t": a["v12t"], "v12v": a["v12v"],
                               "tt": tt, "tv": tv,
                               "pct": round(tv / tt * 100, 1) if tt else 0})
            if a["type"] == "ลูกข่าย":
                n["sc"] += 1
            n["v11v"] += a["v11v"]
            n["v12v"] += a["v12v"]
        n["tt"] = n["v11t"] + n["v12t"]
        n["tv"] = n["v11v"] + n["v12v"]
        n["pct"] = round(n["tv"] / n["tt"] * 100, 1) if n["tt"] else 0
        built.append(n)

    if len(missing_subunits) > MAX_MISSING_SUBUNITS_WARN:
        problems.append(
            f"หน่วยลูกข่ายหายจาก API มากผิดปกติ ({len(missing_subunits)} แห่ง > เกณฑ์ {MAX_MISSING_SUBUNITS_WARN}): "
            + ", ".join(missing_subunits[:10])
        )
    elif missing_subunits:
        print(f"⚠️  คำเตือน: หน่วยลูกข่าย {len(missing_subunits)} แห่งไม่ปรากฏในข้อมูล API รอบนี้ "
              f"(อาจยุบรวม/ยังไม่มีรายการเบิก — ข้ามชั่วคราวโดยคงยอดรวมตรง API): {', '.join(missing_subunits)}")

    return built, problems


def verify_networks(built, kal, cols):
    idx = {c: i for i, c in enumerate(cols)}
    exp = {"v11t": 0.0, "v11v": 0.0, "v12t": 0.0, "v12v": 0.0}
    exp_unit = {"v11t": 0.0, "v12t": 0.0}
    pairs = set()
    for r in kal:
        nc = r[idx["เครือข่าย"]]
        code = r[idx["รหัสหน่วยบริการ"]]
        item = r[idx["รายาการเบิก"]] or ""
        v = "v11" if item.startswith("V11") else "v12" if item.startswith("V12") else None
        if v is None:
            continue
        pairs.add((nc, code))
        val = num(r[idx["ค่าการวัดผล"]]) or 0.0
        measure = r[idx["ชื่อการวัดผล"]]
        if measure == "ฉีด":
            exp[v + "v"] += val
        elif measure == "เป้าหมาย(ทั้งหมด)" and code == nc:
            exp[v + "t"] += val
        elif measure == "เป้าหมาย(รายหน่วย)":
            exp_unit[v + "t"] += val

    act = {"v11t": 0.0, "v11v": 0.0, "v12t": 0.0, "v12v": 0.0}
    act_unit = {"v11t": 0.0, "v12t": 0.0}
    got_pairs = set()
    problems = []
    for n in built:
        for k in act:
            act[k] += n[k]
        for u in n["units"]:
            got_pairs.add((n["nc"], u["code"]))
            act_unit["v11t"] += u["v11t"]
            act_unit["v12t"] += u["v12t"]
            if abs(u["tt"] - (u["v11t"] + u["v12t"])) > 0.01:
                problems.append(f"หน่วย {u['code']}: tt ไม่เท่า v11t+v12t")
            if abs(u["tv"] - (u["v11v"] + u["v12v"])) > 0.01:
                problems.append(f"หน่วย {u['code']}: tv ไม่เท่า v11v+v12v")
    if got_pairs != pairs:
        problems.append(f"ชุด (เครือข่าย,หน่วย) ไม่ตรง API: หาย {sorted(pairs - got_pairs)} "
                        f"เกิน {sorted(got_pairs - pairs)}")
    for k in exp:
        if abs(act[k] - exp[k]) > 0.01:
            problems.append(f"ยอดรวมเครือข่าย {k}: API={exp[k]:.0f} แต่สร้างได้={act[k]:.0f}")
    for k in exp_unit:
        if abs(act_unit[k] - exp_unit[k]) > 0.01:
            problems.append(f"ยอดรวมรายหน่วย {k}: API={exp_unit[k]:.0f} แต่สร้างได้={act_unit[k]:.0f}")
    return problems


def escape_template(text):
    return text.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')


def render_flu_block(datecom, asof, built):
    rows_js = escape_template(json.dumps(built, ensure_ascii=False, separators=(",", ":")))
    return ('const FLU_DATA = {\n'
            f'  datecom: {json.dumps(datecom, ensure_ascii=False)},\n'
            f'  asof: {json.dumps(asof, ensure_ascii=False)},\n'
            f'  rows: `{rows_js}`\n'
            '};')


def update_html(new_block=None, vpd_ref=None):
    print("📝 แก้ไขไฟล์ Fludashboard.html...")
    with open(HTML_PATH, 'r', encoding='utf-8', newline='') as f:
        html_content = f.read()

    new_html = apply_flu_frontend_fixes(html_content)

    if new_block is not None:
        if '\r\n' in new_html:
            new_block = new_block.replace('\n', '\r\n')
        if not FLU_BLOCK_RE.search(new_html):
            print("❌ ไม่พบตำแหน่งสำหรับเขียนบล็อกข้อมูล")
            sys.exit(1)
        new_html = FLU_BLOCK_RE.sub(lambda m: new_block, new_html, count=1)

    if vpd_ref and FLU_VPD_REF_RE.search(new_html):
        vpd_js = 'const FLU_VPD_REF = ' + json.dumps(vpd_ref, ensure_ascii=False, separators=(',', ':')) + ';'
        new_html = FLU_VPD_REF_RE.sub(lambda m: vpd_js, new_html, count=1)
        print(f"🔗 อัปเดตข้อมูลอ้างอิง FLU_VPD_REF ({vpd_ref.get('latestYear')}) ใน Fludashboard.html แล้ว")

    with open(HTML_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(new_html)
    print("✅ เขียนไฟล์สำเร็จ!")


def run_git(datecom):
    if not PUSH_TO_GITHUB:
        print("⏭️  ข้ามการ push ขึ้น GitHub (ตั้งค่า FLU_NO_PUSH=1)")
        return True
    print(f"🚀 กำลังส่งออกข้อมูลขึ้น GitHub ที่: {GIT_DIR}")
    commit_msg = f"Auto-update Flu from NHSO medata (ข้อมูล ณ วันที่ {datecom})"
    ok = commit_and_push_paths(GIT_DIR, ['Fludashboard.html'], commit_msg)
    if ok:
        print("🎉 ดันข้อมูลขึ้น GitHub Pages เรียบร้อยแล้ว!")
        print("🔗 https://zole3501-kls.github.io/MMR2/Fludashboard.html")
    return ok


def main():
    if '--patch-ui-only' in sys.argv:
        print(f"🛠️  อัปเกรดส่วนแสดงผล Fludashboard.html (v2.3.10) + FLU_VPD_REF ({SCRIPT_VERSION})...")
        with open(HTML_PATH, 'r', encoding='utf-8', newline='') as f:
            existing_html = f.read()
        vpd_ref = build_flu_vpd_ref(GIT_DIR, existing_html=existing_html)
        update_html(new_block=None, vpd_ref=vpd_ref)
        return

    print("=" * 60)
    print(f"  ระบบดึงข้อมูล สปสช. medata อัตโนมัติและอัพเดท Flu แดชบอร์ด ({SCRIPT_VERSION})")
    print("=" * 60)

    asof_raw, kal, cols = fetch_nhso_data()
    if kal is None:
        print("❌ เรียกแหล่งข้อมูลไม่สำเร็จ — คงข้อมูลเดิมไว้ ไม่เขียนไฟล์")
        sys.exit(1)

    try:
        datecom, asof = parse_asof(asof_raw)
    except ValueError as e:
        print(f"❌ {e} — คงข้อมูลเดิมไว้")
        sys.exit(1)

    with open(HTML_PATH, 'r', encoding='utf-8', newline='') as f:
        html_content = f.read()
    old_nets = parse_existing(html_content) if html_content else []

    built, problems = build_networks(kal, cols, old_nets)
    if problems:
        print("❌ โครงสร้างเครือข่าย/หน่วยไม่ตรงเดิม — คงข้อมูลเดิมไว้")
        for p in problems:
            print(f"   - {p}")
        sys.exit(1)

    problems = verify_networks(built, kal, cols)
    if problems:
        print("❌ cross-check ไม่ผ่าน — คงข้อมูลเดิมไว้ ไม่เผยแพร่ตัวเลขที่รู้ว่าผิด")
        for p in problems:
            print(f"   - {p}")
        sys.exit(1)
    print(f"🔎 cross-check ผ่าน ({len(built)} เครือข่าย, "
          f"{sum(len(n['units']) for n in built)} หน่วยบริการ, ยอดรวมตรง API)")

    vpd_ref = build_flu_vpd_ref(GIT_DIR, existing_html=html_content)
    update_html(render_flu_block(datecom, asof, built), vpd_ref=vpd_ref)
    git_ok = run_git(datecom)

    tv11 = sum(n["v11v"] for n in built)
    tt11 = sum(n["v11t"] for n in built)
    tv12 = sum(n["v12v"] for n in built)
    tt12 = sum(n["v12t"] for n in built)
    print("=" * 60)
    print(f"  ข้อมูล ณ วันที่ {datecom} (asof {asof})")
    print(f"  V11: ฉีด {tv11:,.0f} / เป้า {tt11:,.0f} | V12: ฉีด {tv12:,.0f} / เป้า {tt12:,.0f}")
    if not git_ok:
        print("  ❌ ส่งข้อมูลขึ้น GitHub ไม่สำเร็จ")
        print("  จบแบบมีข้อผิดพลาด — exit 1 (GitHub Actions จะขึ้นแดงและแจ้งเตือน)")
        print("=" * 60)
        sys.exit(1)
    print("  ดำเนินการสำเร็จเรียบร้อย!")
    print("=" * 60)


if __name__ == '__main__':
    main()
