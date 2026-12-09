# -*- coding: utf-8 -*-
"""
ระบบดึงข้อมูลสถานการณ์โรคติดต่อที่ป้องกันได้ด้วยวัคซีน (VPD) จังหวัดกาฬสินธุ์ อัตโนมัติทุกวัน
================================================================================
แหล่งข้อมูล: Workbook: รายงานสถานการณ์โรค กรมควบคุมโรค (Tableau DVIS3)
  https://dvis3.ddc.moph.go.th/t/DDC_CENTER_DOE/views/_17806397830560/1

วิธีดึง (POST ล้วน, ไม่ต้องใช้เบราว์เซอร์/VPN/login):
  1. sheet29 (รายงานสถานการณ์โรคตำบล):
     - กรอง จังหวัด = กาฬสินธุ์, กลุ่มโรค, โรค, ปี (2569, 2568)
     - ดึงยอดรวม, เสียชีวิต, IPD/OPD, เพศ, กลุ่มอายุ 10 ช่วงวัย, รายสัปดาห์
       และตารางระดับตำบลครบทั้ง 18 อำเภอของจังหวัดกาฬสินธุ์
  2. v/1 (รายงานสถานการณ์โรค1):
     - ดึงอัตราป่วยต่อประชากรแสนคน และข้อมูลย้อนหลัง 5 ปีเพื่อคำนวณค่ามัธยฐานรายสัปดาห์

วิธีใช้:
  1. รัน: python sync_vpd_ddc.py
  2. ทดสอบโดยไม่ push: VPD_NO_PUSH=1 python sync_vpd_ddc.py
"""

import os
import re
import sys
import io
import json
import gzip
import ssl
import statistics
import urllib.request
import urllib.error
import urllib.parse
import http.cookiejar
import subprocess
from datetime import datetime, timezone, timedelta

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
elif hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(line_buffering=True)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BANGKOK = timezone(timedelta(hours=7))

BASE = "https://dvis3.ddc.moph.go.th"
VQ29 = BASE + "/vizql/t/DDC_CENTER_DOE/w/_17806397830560/v/sheet29"
VQ1 = BASE + "/vizql/t/DDC_CENTER_DOE/w/_17806397830560/v/1"
DS29 = "sqlproxy.04yz6q100wpiat17be6fh1s8owuw"
DS1 = "sqlproxy.1evn2z71per9k81eudx3z0lq1hmv"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
QS = "%3Aembed=y&%3AisGuestRedirectFromVizportal=y&%3Aredirect=auth"

THAI_MONTHS = ["", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
               "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
NULLS = (None, "", "%null%", "Null")

KALASIN_DISTRICTS = {
    "กมลาไสย", "กุฉินารายณ์", "เขาวง", "คำม่วง", "ฆ้องชัย",
    "ดอนจาน", "ท่าคันโท", "นาคู", "นามน", "เมืองกาฬสินธุ์",
    "ยางตลาด", "ร่องคำ", "สมเด็จ", "สหัสขันธ์", "สามชัย",
    "หนองกุงศรี", "ห้วยผึ้ง", "ห้วยเม็ก"
}

VPD_GROUP_DISEASES = [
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
    "Varicella, Chickenpox",
]

EXTRA_DISEASES = [
    "Influenza, (Flu)",
    "Acute hepatitis B Virus",
    "Acute hepatitis A Virus",
]

ALL_GROUPS = [
    "เลือกทุกครั้งเพื่อแสดงอัตราป่วย",
    "กลุ่มโรคติดเชื้อที่ป้องกันได้ด้วยวัคซีน",
    "กลุ่มโรคติดเชื้อระบบทางเดินหายใจ",
    "กลุ่มโรคติดต่อทางเพศสัมพันธ์",
    "กลุ่มโรคระบบทางเดินอาหารและน้ำ",
]


def find_git_exe():
    import shutil
    git_path = shutil.which('git')
    if git_path:
        return git_path
    userprofile = os.environ.get('USERPROFILE', '')
    if userprofile:
        gh_dir = os.path.join(userprofile, r"AppData\Local\GitHubDesktop")
        if os.path.exists(gh_dir):
            for root, _, files in os.walk(gh_dir):
                if 'git.exe' in files:
                    return os.path.join(root, 'git.exe')
    for p in [r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files (x86)\Git\cmd\git.exe"]:
        if os.path.exists(p):
            return p
    return "git"


def find_repo_dir(repo_name):
    if os.path.isdir(os.path.join(SCRIPT_DIR, '.git')):
        return SCRIPT_DIR
    parent = os.path.dirname(SCRIPT_DIR)
    if os.path.isdir(os.path.join(parent, '.git')):
        return parent
    return None


GIT_EXE = find_git_exe()
GIT_DIR = find_repo_dir('MMR2')
if not GIT_DIR:
    print("❌ ไม่พบโฟลเดอร์ Git Repository ของ MMR2")
    sys.exit(1)

HTML_PATH = os.path.join(GIT_DIR, 'VPDdashboard.html')
PUSH_TO_GITHUB = os.environ.get('VPD_NO_PUSH') != '1'


def num(val):
    if val in NULLS:
        return None
    try:
        return float(str(val).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


class VizQLClient:
    def __init__(self, vq_base, referer_path):
        self.vq = vq_base
        self.referer = BASE + referer_path
        ctx = ssl.create_default_context()
        cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(cj),
            urllib.request.HTTPSHandler(context=ctx)
        )
        self.op.addheaders = [("User-Agent", UA)]
        self.sid = None
        self.sheet_id = None

    def post(self, suffix, form=None, headers=None, empty=False):
        h = {
            "Accept": "*/*",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": BASE,
            "Referer": self.referer
        }
        h.update(headers or {})
        data = b"" if empty else urllib.parse.urlencode(form or {}).encode()
        if not empty:
            h["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
        req = urllib.request.Request(self.vq + suffix, data=data, headers=h, method="POST")
        resp = self.op.open(req, timeout=45)
        b = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            b = gzip.GzipFile(fileobj=io.BytesIO(b)).read()
        return b

    def start(self):
        j = json.loads(self.post("/startSession/viewing?" + QS, empty=True,
                                 headers={"Accept": "application/json"}))
        if not j.get("is_guest"):
            raise ValueError("guest access disabled on DDC Tableau")
        self.sid = j["sessionid"]
        self.sheet_id = urllib.parse.unquote(j["sheetId"])
        self.post("/bootstrapSession/sessions/" + self.sid,
                  {"sheet_id": self.sheet_id}, {"X-Tsi-Session-Id": self.sid})
        self.post("/sessions/" + self.sid + "/commands/tabsrv/ensure-layout-for-sheet",
                  {"target-sheet": self.sheet_id}, {"X-Tsi-Session-Id": self.sid})

    def set_filter(self, ws, ds, field, values):
        self.post("/sessions/" + self.sid + "/commands/tabdoc/categorical-filter", {
            "visualIdPresModel": json.dumps({"worksheet": ws, "dashboard": self.sheet_id}, ensure_ascii=False),
            "globalFieldName": f"[{ds}].[{field}]",
            "membershipTarget": "filter",
            "filterValues": json.dumps(values, ensure_ascii=False),
            "filterUpdateType": "filter-replace"
        }, {"X-Tsi-Session-Id": self.sid})

    def set_param(self, param_name, val_str):
        self.post("/sessions/" + self.sid + "/commands/tabdoc/set-parameter-value", {
            "globalFieldName": param_name,
            "valueString": val_str,
            "useUsLocale": "false"
        }, {"X-Tsi-Session-Id": self.sid})

    def get_summary(self, ws):
        form = {
            "max-rows": "0",
            "ignore-aliases": "false",
            "ignore-selection": "true",
            "visual-id-pres-model": json.dumps({"worksheet": ws, "dashboard": self.sheet_id}, ensure_ascii=False),
            "version-name": "1.0"
        }
        rj = json.loads(self.post(
            "/sessions/" + self.sid + "/commands/tabdoc/api-get-worksheet-summary-logical-table-data",
            form, {"X-Tsi-Session-Id": self.sid}
        ))
        cr = rj["vqlCmdResponse"]["cmdResultList"][0]["commandReturn"]
        if "dataTablePresModel" not in cr:
            return [], []
        dt = cr["dataTablePresModel"]
        cap = {c["uniqueName"]: c["fieldCaption"] for c in dt["showDataTableColumnPresModels"]}
        tbl = json.loads(dt["showDataFormattedTable"])["table"]
        return [cap.get(s, s) for s in tbl["schema"]], tbl["tuples"]


def empty_disease_entry(base_districts):
    return {
        "cases": 0,
        "deaths": 0,
        "rate": 0.0,
        "ipd": 0,
        "opd": 0,
        "male": 0,
        "female": 0,
        "age": {},
        "weekly": [0] * 52,
        "median5": [0] * 52,
        "prevYearWeekly": [],
        "districts": {
            d: {
                "cases": 0,
                "deaths": 0,
                "tambons": [{"name": t, "cases": 0, "deaths": 0, "villages": {}} for t in sorted(ts)]
            }
            for d, ts in sorted(base_districts.items())
        }
    }


def extract_sheet29_snapshot(c29, base_districts):
    _, p_rows = c29.get_summary("ผู้ป่วยตำบล")
    _, d_rows = c29.get_summary("ผู้เสียชีวิตตำบล")
    cases = int(round(num(p_rows[0][0]) or 0)) if p_rows else 0
    deaths = int(round(num(d_rows[0][0]) or 0)) if d_rows else 0

    if cases == 0 and base_districts:
        return empty_disease_entry(base_districts)

    # IPD / OPD
    ipd = opd = 0
    _, dept_rows = c29.get_summary("แผนกการรักษาระดับตำบล")
    for r in dept_rows:
        lbl = (r[0] or "").strip().upper()
        val = int(round(num(r[2]) or num(r[1]) or 0))
        if lbl == "IPD":
            ipd = val
        elif lbl == "OPD":
            opd = val

    # Sex
    male = female = 0
    _, sex_rows = c29.get_summary("เพศระดับตำบล")
    for r in sex_rows:
        lbl = (r[0] or "").strip()
        val = int(round(num(r[2]) or num(r[1]) or 0))
        if lbl == "ชาย":
            male = val
        elif lbl == "หญิง":
            female = val

    # Age groups
    age_map = {}
    _, age_rows = c29.get_summary("กลุ่มอายุระดับตำบล")
    for r in age_rows:
        age_map[(r[0] or "").strip()] = int(round(num(r[1]) or 0))

    # Weekly counts from sheet29
    weekly = [0] * 53
    _, wk_rows = c29.get_summary("กราฟจำนวนผู้ป่วยระดับตำบล")
    for r in wk_rows:
        if not (r[0] or "").strip().startswith("รวมผู้ป่วย"):
            continue
        wk = int(num(r[1]) or 0)
        val = int(round(num(r[3]) or 0))
        if 1 <= wk <= 53:
            weekly[wk - 1] = val
    while len(weekly) > 52 and weekly[-1] == 0:
        weekly.pop()

    # Tambon, District & Village (หมู่) table
    _, t_rows = c29.get_summary("ตำบล")
    dist_map = {}
    for d, ts in base_districts.items():
        dist_map[d] = {t: {"cases": 0, "deaths": 0, "villages": {}} for t in ts}

    for r in t_rows:
        m_name = (r[0] or "").strip()
        t_name = (r[2] or "").strip()
        d_name = (r[3] or "").strip()
        val = int(round(num(r[4]) or 0))
        if d_name in NULLS:
            d_name = "ไม่ระบุ"
        if t_name in NULLS:
            t_name = "ไม่ระบุ"
        tmap = dist_map.setdefault(d_name, {})
        t_entry = tmap.setdefault(t_name, {"cases": 0, "deaths": 0, "villages": {}})
        if m_name.startswith("รวมผู้ป่วย"):
            t_entry["cases"] = val
        elif m_name.startswith("รวมผู้เสียชีวิต"):
            t_entry["deaths"] = val
        elif m_name.startswith("หมู่ ") and val > 0:
            moo_num = m_name.replace("หมู่ ", "").strip()
            t_entry["villages"][moo_num] = val

    districts_out = {}
    for d_name in sorted(dist_map.keys()):
        tambons = []
        for tn, tv in sorted(dist_map[d_name].items()):
            vmap = dict(tv["villages"])
            v_sum = sum(vmap.values())
            if tv["cases"] > v_sum:
                vmap["0"] = tv["cases"] - v_sum
            tambons.append({
                "name": tn,
                "cases": tv["cases"],
                "deaths": tv["deaths"],
                "villages": vmap
            })
        districts_out[d_name] = {
            "cases": sum(x["cases"] for x in tambons),
            "deaths": sum(x["deaths"] for x in tambons),
            "tambons": tambons
        }

    return {
        "cases": cases,
        "deaths": deaths,
        "rate": None,
        "ipd": ipd,
        "opd": opd,
        "male": male,
        "female": female,
        "age": age_map,
        "weekly": weekly,
        "median5": [],
        "prevYearWeekly": [],
        "districts": districts_out
    }


def enrich_from_v1(c1, yr_th, disease_list, group_name=None):
    """ดึงอัตราป่วยต่อแสน และค่ามัธยฐาน 5 ปีย้อนหลังรายสัปดาห์จากมุมมองหลัก v/1"""
    c1.set_filter("ตารางลำดับผู้ป่วย รายพื้นที่", DS1, "none:disease:nk",
                  ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย"] + disease_list)

    rate = None
    _, kpi_rows = c1.get_summary("ตารางลำดับผู้ป่วย รายพื้นที่")
    for r in kpi_rows:
        m = (r[0] or "").strip()
        if m.startswith("อัตราป่วยต่อ"):
            rate = round(num(r[3]) or 0.0, 2)

    median5 = [0.0] * 52
    prev_wk = [0] * 52
    _, wrows = c1.get_summary("กราฟจำนวนผู้ป่วย (2)")
    hist = {}
    prev_year_key = f"ปี พ.ศ. {int(yr_th) - 1}"
    for m_name, wk_raw, _, mv_raw in wrows:
        wk = int(num(wk_raw) or 0)
        if not (1 <= wk <= 52):
            continue
        if m_name.startswith("ปี พ.ศ."):
            val = num(mv_raw)
            if val is not None:
                hist.setdefault(wk, []).append(val)
                if m_name.strip() == prev_year_key:
                    prev_wk[wk - 1] = int(round(val))
    for wk in range(1, 53):
        vals = hist.get(wk, [])
        if vals:
            median5[wk - 1] = round(statistics.median(vals), 1)
    return rate, median5, prev_wk


EXTRA_GROUP_MAP = {
    "Influenza, (Flu)": "กลุ่มโรคติดเชื้อระบบทางเดินหายใจ",
    "Acute hepatitis B Virus": "กลุ่มโรคติดต่อทางเพศสัมพันธ์",
    "Acute hepatitis A Virus": "กลุ่มโรคระบบทางเดินอาหารและน้ำ",
}


def fetch_all_kalasin_vpd():
    print("🌐 กำลังเชื่อมต่อ DDC Tableau sheet29...", flush=True)
    c29 = VizQLClient(VQ29, "/t/DDC_CENTER_DOE/views/_17806397830560/sheet29")
    c29.start()
    c29.set_filter("ผู้ป่วยตำบล", DS29, "none:chw:nk", ["กาฬสินธุ์"])
    c29.set_filter("เพศระดับตำบล", DS29, "none:disease_gr:nk", ALL_GROUPS)

    # สร้างโครงสร้าง 18 อำเภอ + ตำบลทั้งหมดของ จ.กาฬสินธุ์ จากรอบแรก
    c29.set_filter("ตำบล", DS29, "none:year_onset:nk", ["2026"])
    c29.set_filter("ตำบล", DS29, "none:disease:nk",
                   ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย"] + VPD_GROUP_DISEASES)
    _, init_t_rows = c29.get_summary("ตำบล")
    base_districts = {}
    for r in init_t_rows:
        d_name = (r[3] or "").strip()
        t_name = (r[2] or "").strip()
        if d_name in KALASIN_DISTRICTS and t_name not in NULLS:
            base_districts.setdefault(d_name, set()).add(t_name)

    if set(base_districts.keys()) != KALASIN_DISTRICTS:
        raise ValueError(f"รายชื่ออำเภอกาฬสินธุ์ไม่ครบ 18 อำเภอ: {sorted(base_districts.keys())}")
    print(f"✅ โหลดโครงสร้างพื้นที่ จ.กาฬสินธุ์ สำเร็จ ({len(base_districts)} อำเภอ, "
          f"{sum(len(v) for v in base_districts.values())} ตำบล)", flush=True)

    print("🌐 กำลังเชื่อมต่อ DDC Tableau v/1 (สำหรับอัตราป่วยและมัธยฐาน 5 ปี)...", flush=True)
    c1 = VizQLClient(VQ1, "/t/DDC_CENTER_DOE/views/_17806397830560/1")
    c1.start()
    c1.set_filter("ตารางลำดับผู้ป่วย รายพื้นที่", DS1, "none:chw:nk", ["กาฬสินธุ์"])

    cur_ad = datetime.now(BANGKOK).year
    target_years = [(str(y), str(y + 543)) for y in sorted({2025, 2026, cur_ad})]
    years_out = {}
    for yr_ad, yr_th in target_years:
        print(f"📅 กำลังดึงข้อมูล จ.กาฬสินธุ์ ปี พ.ศ. {yr_th} ({yr_ad})...", flush=True)
        c29.set_filter("ตำบล", DS29, "none:year_onset:nk", [yr_ad])
        c1.set_param("[Parameters].[Parameter 6]", yr_th)

        # 1) รวมทุกโรค VPD ตามนิยาม DDC (12 โรค)
        c29.set_filter("ตำบล", DS29, "none:disease:nk",
                       ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย"] + VPD_GROUP_DISEASES)
        _, active_rows = c29.get_summary("ชื่อโรคตำบล")
        active_vpds = {r[0].strip() for r in active_rows if r and r[0]}

        all_vpd_entry = extract_sheet29_snapshot(c29, base_districts)
        rate, med5, prev_wk = enrich_from_v1(c1, yr_th, VPD_GROUP_DISEASES)
        all_vpd_entry["rate"] = rate if (rate is not None and (rate > 0 or all_vpd_entry["cases"] == 0)) else round(all_vpd_entry["cases"] / 959983 * 100000, 2)
        all_vpd_entry["median5"] = med5
        all_vpd_entry["prevYearWeekly"] = prev_wk
        print(f"  • all_vpd: {all_vpd_entry['cases']} ราย (อัตราป่วย {all_vpd_entry['rate']})", flush=True)

        diseases_map = {"all_vpd": all_vpd_entry}

        # 2) รายโรค VPD (ดึงเฉพาะที่มีผู้ป่วยจริงในจังหวัด, โรคที่เป็น 0 เติมโครงสร้าง 0)
        for dis_name in VPD_GROUP_DISEASES:
            if dis_name in active_vpds:
                c29.set_filter("ตำบล", DS29, "none:disease:nk",
                               ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย", dis_name])
                entry = extract_sheet29_snapshot(c29, base_districts)
                r_val, m5, pwk = enrich_from_v1(c1, yr_th, [dis_name])
                entry["rate"] = r_val if (r_val is not None and (r_val > 0 or entry["cases"] == 0)) else round(entry["cases"] / 959983 * 100000, 2)
                entry["median5"] = m5
                entry["prevYearWeekly"] = pwk
                diseases_map[dis_name] = entry
                print(f"  • {dis_name}: {entry['cases']} ราย (rate={entry['rate']}, wk_sum={sum(entry['weekly'])})", flush=True)
            else:
                diseases_map[dis_name] = empty_disease_entry(base_districts)

        # 3) โรคป้องกันได้ด้วยวัคซีนในกลุ่มอื่น (Flu, HepB, HepA)
        for dis_name in EXTRA_DISEASES:
            c29.set_filter("ตำบล", DS29, "none:disease:nk",
                           ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย", dis_name])
            entry = extract_sheet29_snapshot(c29, base_districts)
            if entry["cases"] > 0:
                r_val, m5, pwk = enrich_from_v1(c1, yr_th, [dis_name])
                entry["rate"] = r_val if (r_val is not None and (r_val > 0 or entry["cases"] == 0)) else round(entry["cases"] / 959983 * 100000, 2)
                entry["median5"] = m5
                entry["prevYearWeekly"] = pwk
            diseases_map[dis_name] = entry
            print(f"  • {dis_name}: {entry['cases']} ราย (rate={entry['rate']}, wk_sum={sum(entry['weekly'])})", flush=True)

        if int(yr_ad) >= 2027 and all_vpd_entry["cases"] == 0 and all(diseases_map[d]["cases"] == 0 for d in EXTRA_DISEASES):
            print(f"  ⚠️  ปี {yr_th}: ยังไม่มีข้อมูลในระบบ DDC — ข้ามการเพิ่มปีว่าง", flush=True)
            continue

        years_out[yr_th] = {"diseases": diseases_map}
        print(f"  ✅ เสร็จสิ้นปี {yr_th}: รวม VPD = {all_vpd_entry['cases']} ราย | โรค VPD ที่พบ = {sorted(active_vpds)}", flush=True)

    return years_out


def verify_years(years_out):
    problems = []
    for yr, yobj in years_out.items():
        diseases = yobj.get("diseases", {})
        if "all_vpd" not in diseases:
            problems.append(f"ปี {yr}: ขาดชุดข้อมูล all_vpd")
            continue
        for dis_name, info in diseases.items():
            dists = info.get("districts", {})
            keys = set(dists.keys())
            if not KALASIN_DISTRICTS.issubset(keys) or (keys - KALASIN_DISTRICTS) - {"ไม่ระบุ"}:
                problems.append(f"ปี {yr} {dis_name}: อำเภอผิดปกติ {sorted(keys - KALASIN_DISTRICTS)}")
            t_sum = sum(t["cases"] for d in dists.values() for t in d.get("tambons", []))
            if t_sum != info["cases"]:
                problems.append(f"ปี {yr} {dis_name}: ผลรวมตำบล ({t_sum}) != KPI ({info['cases']})")
    return problems


VPD_BLOCK_RE = re.compile(r'const VPD_DATA = \{[\s\S]*?\n\};')
VAC_REF_BLOCK_RE = re.compile(r'const VPD_VAC_REF = \{[\s\S]*?\};')


def extract_vaccine_coverage_ref(git_dir):
    """ดึง % ความครอบคลุมวัคซีนรายอำเภอจาก dashboard.html, EPIdashboard.html, Fludashboard.html"""
    from collections import defaultdict
    out = {}
    mmr_path = os.path.join(git_dir, 'dashboard.html')
    if os.path.exists(mmr_path):
        txt = open(mmr_path, encoding='utf-8').read()
        blocks = re.findall(r'"(25\d\d)"\s*:\s*\{\s*datecom:\s*"([^"]*)"\s*,\s*rows:\s*`(.*?)`\s*\}', txt, re.S)
        by_yr = {y: (dc, rows) for y, dc, rows in blocks}
        if by_yr:
            yr = "2569" if "2569" in by_yr else sorted(by_yr.keys())[-1]
            dc, rows_txt = by_yr[yr]
            agg = defaultdict(lambda: [0, 0])
            for ln in rows_txt.strip().splitlines():
                cols = ln.split(",")
                if len(cols) < 12:
                    continue
                dist = cols[1].strip()
                for q in range(4):
                    agg[dist][0] += int(float(cols[4 + q * 2] or 0))
                    agg[dist][1] += int(float(cols[5 + q * 2] or 0))
            out["mmr2"] = {
                "label": f"MMR2 (ปีงบฯ {yr})",
                "href": "dashboard.html",
                "datecom": dc,
                "districts": {d: round(v / t * 100, 2) if t > 0 else 0.0 for d, (t, v) in sorted(agg.items())}
            }

    epi_path = os.path.join(git_dir, 'EPIdashboard.html')
    if os.path.exists(epi_path):
        txt = open(epi_path, encoding='utf-8').read()
        blocks = re.findall(r'"(25\d\d)"\s*:\s*\{\s*datecom:\s*"([^"]*)"\s*,\s*rows:\s*`(.*?)`\s*\}', txt, re.S)
        by_yr = {y: (dc, rows) for y, dc, rows in blocks}
        r11_m = re.search(r"const R11\s*=\s*\[(.*?)\];", txt, re.S)
        r21_m = re.search(r"const R21\s*=\s*\[(.*?)\];", txt, re.S)
        if by_yr and r11_m and r21_m:
            yr = "2569" if "2569" in by_yr else sorted(by_yr.keys())[-1]
            dc, rows_txt = by_yr[yr]
            r11_keys = re.findall(r"\[\s*'([^']+)'", r11_m.group(1))
            r21_keys = re.findall(r"\[\s*'([^']+)'", r21_m.group(1))
            targets = {}
            if "mmr" in r11_keys:
                targets["mmr"] = ("MMR 9 เดือน", 0, 1 + r11_keys.index("mmr"))
            if "hbv3" in r11_keys:
                targets["hbv3"] = ("HBV 6 เดือน", 0, 1 + r11_keys.index("hbv3"))
            if "dtp4" in r21_keys:
                targets["dtp4"] = ("DTP 1 ปี 6 เดือน", 18, 19 + r21_keys.index("dtp4"))
            if "opv4" in r21_keys:
                targets["opv4"] = ("OPV 1 ปี 6 เดือน", 18, 19 + r21_keys.index("opv4"))
            if "je2" in r21_keys:
                targets["je2"] = ("LAJE/JE 1 ปี", 18, 19 + r21_keys.index("je2"))
            agg = {k: defaultdict(lambda: [0, 0]) for k in targets}
            for ln in rows_txt.strip().splitlines():
                cols = ln.split(",")
                if len(cols) < 100:
                    continue
                dist = cols[1].strip()
                for q in range(4):
                    base = 4 + q * 24
                    for k, (_, t_slot, v_slot) in targets.items():
                        agg[k][dist][0] += int(float(cols[base + t_slot] or 0))
                        agg[k][dist][1] += int(float(cols[base + v_slot] or 0))
            for k, (lbl, _, _) in targets.items():
                out[k] = {
                    "label": f"{lbl} (ปีงบฯ {yr})",
                    "href": "EPIdashboard.html",
                    "datecom": dc,
                    "districts": {d: round(v / t * 100, 2) if t > 0 else 0.0 for d, (t, v) in sorted(agg[k].items())}
                }

    flu_path = os.path.join(git_dir, 'Fludashboard.html')
    if os.path.exists(flu_path):
        raw = open(flu_path, encoding='utf-8').read()
        m_dc = re.search(r'datecom:\s*"([^"]*)"', raw)
        m_rows = re.search(r'const FLU_DATA\s*=\s*\{[\s\S]*?rows:\s*`(\[[\s\S]*?\])`', raw)
        if m_rows:
            rows = json.loads(m_rows.group(1))
            agg = defaultdict(lambda: [0, 0])
            for r in rows:
                d = (r.get("district") or "").strip()
                if d:
                    agg[d][0] += int(float(r.get("v11t", 0) or 0) + float(r.get("v12t", 0) or 0))
                    agg[d][1] += int(float(r.get("v11v", 0) or 0) + float(r.get("v12v", 0) or 0))
            out["flu"] = {
                "label": "วัคซีนไข้หวัดใหญ่ (สปสช.)",
                "href": "Fludashboard.html",
                "datecom": m_dc.group(1) if m_dc else "",
                "districts": {d: round(v / t * 100, 2) if t > 0 else 0.0 for d, (t, v) in sorted(agg.items())}
            }
    return out


def render_vpd_block(datecom, years_out):
    d_js = json.dumps(datecom, ensure_ascii=False)
    y_js = json.dumps(years_out, ensure_ascii=False, separators=(",", ":"))
    return f"const VPD_DATA = {{\n  datecom: {d_js},\n  years: {y_js}\n}};"


def update_html(new_block, vac_ref=None):
    print("📝 กำลังเขียนข้อมูลลงใน VPDdashboard.html...")
    with open(HTML_PATH, 'r', encoding='utf-8', newline='') as f:
        html_content = f.read()
    if '\r\n' in html_content:
        new_block = new_block.replace('\n', '\r\n')
    if not VPD_BLOCK_RE.search(html_content):
        print("❌ ไม่พบบล็อก VPD_DATA ใน VPDdashboard.html")
        sys.exit(1)
    new_html = VPD_BLOCK_RE.sub(lambda m: new_block, html_content, count=1)
    if vac_ref and VAC_REF_BLOCK_RE.search(new_html):
        vac_js = "const VPD_VAC_REF = " + json.dumps(vac_ref, ensure_ascii=False, separators=(",", ":")) + ";"
        new_html = VAC_REF_BLOCK_RE.sub(lambda m: vac_js, new_html, count=1)
    with open(HTML_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(new_html)
    print("✅ อัปเดต VPDdashboard.html สำเร็จ!")


def run_git(datecom):
    if not PUSH_TO_GITHUB:
        print("⏭️  ข้ามการ push ขึ้น GitHub (ตั้งค่า VPD_NO_PUSH=1)")
        return True
    if not os.path.exists(GIT_EXE):
        print(f"❌ ไม่พบ git.exe ที่ {GIT_EXE}")
        return False
    try:
        subprocess.run([GIT_EXE, 'add', 'VPDdashboard.html'], cwd=GIT_DIR, check=True,
                       capture_output=True, text=True)
        staged = subprocess.run([GIT_EXE, 'diff', '--cached', '--quiet'], cwd=GIT_DIR)
        if staged.returncode == 0:
            print("ℹ️  ไม่มีการเปลี่ยนแปลงของข้อมูล จึงไม่มี commit ใหม่")
            return True
        commit_msg = f"Auto-update Kalasin VPD from DDC Tableau ({datecom})"
        subprocess.run([GIT_EXE, 'commit', '-m', commit_msg], cwd=GIT_DIR, check=True,
                       capture_output=True, text=True)
        subprocess.run([GIT_EXE, 'pull', '--rebase', 'origin', 'main'], cwd=GIT_DIR, check=True,
                       capture_output=True, text=True)
        subprocess.run([GIT_EXE, 'push', 'origin', 'main'], cwd=GIT_DIR, check=True,
                       capture_output=True, text=True)
        print("🎉 ดันข้อมูลขึ้น GitHub Pages เรียบร้อยแล้ว!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ git {e.cmd[1]} ล้มเหลว: {e.stderr or e.stdout}")
        return False


def main():
    print("=" * 64)
    print("  ระบบดึงข้อมูลสถานการณ์โรค VPD จ.กาฬสินธุ์ อัตโนมัติ (DDC Tableau)")
    print("=" * 64)

    try:
        years_out = fetch_all_kalasin_vpd()
    except Exception as e:
        print(f"❌ ดึงข้อมูลจาก DDC Tableau ไม่สำเร็จ: {e} — คงข้อมูลเดิมไว้")
        sys.exit(1)

    problems = verify_years(years_out)
    if problems:
        print("❌ cross-check ไม่ผ่าน — คงข้อมูลเดิมไว้:")
        for p in problems:
            print(f"   - {p}")
        sys.exit(1)

    now_bkk = datetime.now(BANGKOK)
    thai_yr = now_bkk.year + 543
    datecom = f"ข้อมูล ณ วันที่ {now_bkk.day} {THAI_MONTHS[now_bkk.month]} {thai_yr} เวลา {now_bkk.strftime('%H:%M')} น."

    vac_ref = extract_vaccine_coverage_ref(GIT_DIR)
    update_html(render_vpd_block(datecom, years_out), vac_ref=vac_ref)
    git_ok = run_git(datecom)
    if not git_ok:
        sys.exit(1)

    print("=" * 64)
    print(f"  สำเร็จ! {datecom}")
    print("=" * 64)


if __name__ == '__main__':
    main()
