# -*- coding: utf-8 -*-
"""
ระบบซิงก์ข้อมูลเฝ้าระวังโรคติดต่อครบทั้ง 9 กลุ่มโรค จ.กาฬสินธุ์ (DDC Tableau DVIS3) — รุ่น v2.15.13
  - ออกแบบตรงตามภาพต้นแบบทั้ง 3 ภาพ:
    1) เชื่อม portal-nav.js (v2.15.13): แถบหมวดหมู่ + ปุ่มเรียงตามยอดป่วยจริง + ช่องค้นหาโรค + ป้ายสรุปยอดรวม 9 กลุ่มโรค + การ์ดพร้อมอีโมจิโรคเด่น
    2) แผงเลือกโรคย่อย (#vpdPills): แถบควบคุมเรียงลำดับ/ย่อแผง + การ์ดแบนเนอร์รวมทุกโรคพร้อมหลอดสัดส่วนแยกสี (Stacked Bar) + การ์ดโรคย่อยแยกอีโมจิเฉพาะโรค และป้าย "✅ ปลอดโรค (0 ราย)"
    3) การ์ด KPI 4 ใบโทนสีพาสเทล (ชมพู/เขียว/ฟ้า/เหลือง) พร้อมหลอดสัดส่วน IPD:OPD, ชาย:หญิง และป้ายสถานะครบถ้วน
"""

import os, re, sys, io, json, gzip, ssl, time, shutil, statistics
import urllib.request, urllib.error, urllib.parse, http.cookiejar, subprocess
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from hdc_http import resolve_git_exe, clean_git_desktop_ini, commit_and_push_paths

if os.name == "nt":
    try:
        import ctypes
        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    except Exception:
        pass
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
elif hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)

SCRIPT_VERSION = "v2.15.47"
ASSET_VERSION = "2.15.47"
VPD_APP_VERSION = "v2.5.29"
NEW_GROUP_VERSION = "v1.0.15"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BANGKOK = timezone(timedelta(hours=7))

BASE = "https://dvis3.ddc.moph.go.th"
VQ29 = BASE + "/vizql/t/DDC_CENTER_DOE/w/_17806397830560/v/sheet29"
VQ1 = BASE + "/vizql/t/DDC_CENTER_DOE/w/_17806397830560/v/1"
DS29 = "sqlproxy.04yz6q100wpiat17be6fh1s8owuw"
DS1 = "sqlproxy.1evn2z71per9k81eudx3z0lq1hmv"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
QS = "%3Aembed=y&%3AisGuestRedirectFromVizportal=y&%3Aredirect=auth"

DEFAULT_KALASIN_POP = 959983
THAI_MONTHS = ["", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
THAI_SHORT_MONTHS = ["", "ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
NULLS = (None, "", "%null%", "Null")
KALASIN_DISTRICTS = {"กมลาไสย", "กุฉินารายณ์", "เขาวง", "คำม่วง", "ฆ้องชัย", "ดอนจาน", "ท่าคันโท", "นาคู", "นามน", "เมืองกาฬสินธุ์", "ยางตลาด", "ร่องคำ", "สมเด็จ", "สหัสขันธ์", "สามชัย", "หนองกุงศรี", "ห้วยผึ้ง", "ห้วยเม็ก"}

VPD_GROUP_DISEASES = ["Congenital rubella syndrome", "Diphtheria", "Japanese B encephalitis, J.E.", "Measles", "Measles with complication", "Mumps", "Neonatal Tetanus", "Pertussis", "Poliomyelitis", "Rubella,  Rubella without complication", "Tetanus", "Varicella, Chickenpox"]
EXTRA_DISEASES = ["Influenza, (Flu)", "Acute hepatitis B Virus", "Acute hepatitis A Virus"]

THAI_DISEASE_DICT = {
    "Congenital rubella syndrome": ["หัดเยอรมันแต่กำเนิด (CRS)", "กลุ่มอาการหัดเยอรมันแต่กำเนิด (CRS)"],
    "Diphtheria": ["คอตีบ", "โรคคอตีบ (Diphtheria)"],
    "Japanese B encephalitis, J.E.": ["ไข้สมองอักเสบ JE", "โรคไข้สมองอักเสบเจอี (JE)"],
    "Measles": ["หัด (Measles)", "โรคหัด (Measles)"],
    "Measles with complication": ["หัดแทรกซ้อน", "โรคหัดที่มีภาวะแทรกซ้อน"],
    "Mumps": ["คางทูม", "โรคคางทูม (Mumps)"],
    "Neonatal Tetanus": ["บาดทะยักทารกแรกเกิด", "โรคบาดทะยักในทารกแรกเกิด"],
    "Pertussis": ["ไอกรน", "โรคไอกรน (Pertussis)"],
    "Poliomyelitis": ["โปลิโอ", "โรคโปลิโอ (Poliomyelitis)"],
    "Rubella,  Rubella without complication": ["หัดเยอรมัน", "โรคหัดเยอรมัน (Rubella)"],
    "Tetanus": ["บาดทะยัก", "โรคบาดทะยัก (Tetanus)"],
    "Varicella, Chickenpox": ["สุกใส / อีสุกอีใส", "โรคสุกใส / อีสุกอีใส (Chickenpox)"],
    "Dengue fever": ["ไข้เด็งกี (DF)", "โรคไข้เด็งกี (Dengue fever · DF)"],
    "Dengue haemorrhagic fever (DHF)": ["ไข้เลือดออก (DHF)", "โรคไข้เลือดออก (Dengue haemorrhagic fever · DHF)"],
    "Dengue hemorrhagic fever": ["ไข้เลือดออก (DHF)", "โรคไข้เลือดออก (DHF)"],
    "Dengue shock syndrome (DSS)": ["ไข้เลือดออกช็อก (DSS)", "โรคไข้เลือดออกช็อก (Dengue shock syndrome · DSS)"],
    "Chikungunya fever": ["ชิคุนกุนยา", "โรคไข้ปวดข้อยุงลาย (Chikungunya fever)"],
    "Zika virus disease": ["ไวรัสซิกา (Zika)", "โรคติดเชื้อไวรัสซิกา (Zika virus disease)"],
    "Malaria": ["มาลาเรีย", "โรคมาลาเรีย / ไข้ป่า (Malaria)"],
    "Scrub Typhus": ["สครับไทฟัส", "โรคสครับไทฟัส / ไข้รากสาดใหญ่ (Scrub Typhus)"],
    "Lymphatic Filariais": ["โรคเท้าช้าง", "โรคเท้าช้าง (Lymphatic Filariasis)"],
    "Leishmaniasis": ["โรคลิชมาเนีย", "โรคลิชมาเนีย (Leishmaniasis)"],
    "Leptospirosis, Wei's disease": ["ฉี่หนู (Leptospirosis)", "โรคเลปโตสไปโรซิส / โรคฉี่หนู"],
    "Leptospirosis": ["ฉี่หนู (Leptospirosis)", "โรคเลปโตสไปโรซิส / โรคฉี่หนู"],
    "Streptococcus suis infection": ["ไข้หูดับ (S. suis)", "โรคไข้หูดับ (Streptococcus suis)"],
    "Rabies, Hydrophobia": ["พิษสุนัขบ้า", "โรคพิษสุนัขบ้า (Rabies)"],
    "Anthrax": ["แอนแทรกซ์", "โรคแอนแทรกซ์ (Anthrax)"],
    "Brucellosis": ["บรูเซลโลสิส", "โรคบรูเซลโลสิส (Brucellosis)"],
    "Trichinosis, Trichinellosis, Trichiniasis": ["ทริคิโนสิส", "โรคทริคิโนสิส (Trichinosis)"],
    "Cholera": ["อหิวาตกโรค", "อหิวาตกโรค (Cholera)"],
    "Food poisoning": ["อาหารเป็นพิษ", "โรคอาหารเป็นพิษ (Food poisoning)"],
    "Shigellosis dysentery, Bacillary dysentery": ["บิดชิเกลลา", "โรคบิดไม่มีตัว / บิดชิเกลลา"],
    "Amoebic Dysentery, Amoebiasis": ["บิดอะมีบา", "โรคบิดมีตัว / บิดอะมีบา"],
    "Typhoid fever": ["ไข้ไทฟอยด์", "โรคไข้ไทฟอยด์ / ไข้รากสาดน้อย"],
    "Paratyphoid fever": ["ไข้พาราไทฟอยด์", "โรคไข้พาราไทฟอยด์"],
    "Liver fluke": ["พยาธิใบไม้ตับ", "โรคพยาธิใบไม้ตับ (Opisthorchiasis)"],
    "Mushroom poisoning": ["พิษจากเห็ด", "โรคพิษจากการรับประทานเห็ด"],
    "Acute hepatitis A Virus": ["ตับอักเสบเอ (HAV)", "โรคไวรัสตับอักเสบเอเฉียบพลัน (HAV)"],
    "Acute hepatitis E virus": ["ตับอักเสบอี (HEV)", "โรคไวรัสตับอักเสบอีเฉียบพลัน (HEV)"],
    "Influenza, (Flu)": ["ไข้หวัดใหญ่", "โรคไข้หวัดใหญ่ (Influenza)"],
    "Pneumonia": ["ปอดอักเสบ / ปอดบวม", "โรคปอดอักเสบ / ปอดบวม (Pneumonia)"],
    "Coronavirus disease 2019 (COVID-19),MISC from COVID-19": ["โควิด-19 / MIS-C", "โรคโควิด-19 และภาวะ MIS-C"],
    "Respiratory Syncytial Virus (RSV)": ["ไวรัส RSV", "โรคติดเชื้อไวรัส RSV"],
    "Scarlet fever": ["ไข้ดำแดง", "โรคไข้ดำแดง (Scarlet fever)"],
    "Legionnaires": ["โรคลีเจียนแนร์", "โรคลีเจียนแนร์ (Legionnaires)"],
    "Hand foot and mouth disease": ["มือ เท้า ปาก (HFMD)", "โรคมือ เท้า ปาก (HFMD)"],
    "Melioidosis": ["เมลิออยโดสิส (ไข้ดิน)", "โรคเมลิออยโดสิส / ไข้ดิน (Melioidosis)"],
    "Enterovirus Fever": ["ไข้เอนเทอโรไวรัส", "โรคไข้เอนเทอโรไวรัส (Enterovirus Fever)"],
    "Leprosy": ["โรคเรื้อน", "โรคเรื้อน (Leprosy)"],
    "Syphilis, Congenital syphilis": ["ซิฟิลิส", "โรคซิฟิลิสและซิฟิลิสแต่กำเนิด"],
    "Gonorrhea": ["หนองใน", "โรคหนองใน (Gonorrhea)"],
    "Non-Gonococcal urethritis (NGU)": ["หนองในเทียม (NGU)", "โรคหนองในเทียม (NGU)"],
    "Condyloma Acuminata /Venereal Warts": ["หูดหงอนไก่", "โรคหูดหงอนไก่ (Condyloma Acuminata)"],
    "Anogenital Herpes": ["เริมอวัยวะเพศ", "โรคเริมที่อวัยวะเพศและทวารหนัก"],
    "Chancroid": ["แผลริมอ่อน", "โรคแผลริมอ่อน (Chancroid)"],
    "Lymphogranuloma Venereum/Granuloma Inguinale": ["ฝีมะม่วง (LGV)", "กามโรคของต่อมและท่อน้ำเหลือง (LGV)"],
    "Acute hepatitis B Virus": ["ตับอักเสบบี (HBV)", "โรคไวรัสตับอักเสบบีเฉียบพลัน (HBV)"],
    "Acute hepatitis C Virus": ["ตับอักเสบซี (HCV)", "โรคไวรัสตับอักเสบซีเฉียบพลัน (HCV)"],
    "Acute hepatitis D virus": ["ตับอักเสบดี (HDV)", "โรคไวรัสตับอักเสบดีเฉียบพลัน (HDV)"],
    "Meningococcal meningitis": ["ไข้กาฬหลังแอ่น", "โรคไข้กาฬหลังแอ่น (Meningococcal meningitis)"],
    "Encephalitis": ["ไข้สมองอักเสบ", "โรคไข้สมองอักเสบ (Encephalitis)"],
    "Unspecified meningitis": ["เยื่อหุ้มสมองอักเสบ", "โรคเยื่อหุ้มสมองอักเสบ (Meningitis)"],
    "Acute diarrhea": ["อุจจาระร่วงเฉียบพลัน", "โรคอุจจาระร่วงเฉียบพลัน (Acute diarrhea)"],
    "Viral conjunctivitis": ["ตาแดงจากไวรัส", "โรคตาแดงจากเชื้อไวรัส (Viral conjunctivitis)"],
    "Fever of unknown origin (FUO)": ["ไข้ไม่ทราบสาเหตุ (FUO)", "กลุ่มอาการไข้ไม่ทราบสาเหตุ (FUO)"],
}

SURVEILLANCE_GROUPS = [
    {"id": "vpd", "order": 1, "mark": "VPD", "icon": "🩺", "href": "VPDdashboard.html", "version": VPD_APP_VERSION, "title": "โรคติดต่อที่ป้องกันได้ด้วยวัคซีน", "shortTitle": "โรคป้องกันด้วยวัคซีน (VPD)", "allLabel": "รวม 12 โรค VPD", "ddcGroups": ["กลุ่มโรคติดเชื้อที่ป้องกันได้ด้วยวัคซีน"], "seedDiseases": VPD_GROUP_DISEASES, "extraDiseases": EXTRA_DISEASES, "hasVaccineRef": True, "defaultVacKey": "mmr2", "vacKeyMap": {"all_vpd": "mmr2", "Measles": "mmr2", "Measles with complication": "mmr2", "Mumps": "mmr2", "Rubella,  Rubella without complication": "mmr", "Congenital rubella syndrome": "mmr", "Pertussis": "dtp4", "Diphtheria": "dtp4", "Tetanus": "dtp4", "Neonatal Tetanus": "dtp4", "Poliomyelitis": "opv4", "Japanese B encephalitis, J.E.": "je2", "Acute hepatitis B Virus": "hbv3", "Influenza, (Flu)": "flu"}, "controlAction": "เร่งรัดความครอบคลุมวัคซีนพื้นฐาน ≥95% ควบคู่การสอบสวนโรคและฉีดวัคซีนเก็บตกในพื้นที่เสี่ยง", "theme": {"primary": "#4f46e5", "dark": "#4338ca", "deep": "#312e81", "mid": "#6366f1", "soft": "#eef2ff", "border": "#c7d2fe"}, "palette": ["#4f46e5", "#6366f1", "#7c3aed", "#2563eb", "#0891b2", "#e11d48", "#d97706", "#059669"]},
    {"id": "vector", "order": 2, "mark": "VEC", "icon": "🦟", "href": "Vectordashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคติดเชื้อที่นำโดยแมลง", "shortTitle": "โรคติดต่อนำโดยแมลง", "allLabel": "รวมทุกโรคนำโดยแมลง", "ddcGroups": ["กลุ่มโรคติดเชื้อที่นำโดยแมลง"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Dengue fever", "Dengue haemorrhagic fever (DHF)", "Dengue shock syndrome (DSS)", "Chikungunya fever", "Zika virus disease", "Malaria", "Scrub Typhus", "Lymphatic Filariais", "Leishmaniasis"], "controlAction": "สำรวจดัชนีลูกน้ำยุงลาย (HI/CI) มาตรการ 3 เก็บทุกสัปดาห์ และพ่นสารเคมีกำจัดยุงตัวเต็มวัยรัศมี 100 ม. ภายใน 24 ชม.", "theme": {"primary": "#ea580c", "dark": "#c2410c", "deep": "#7c2d12", "mid": "#f97316", "soft": "#fff7ed", "border": "#fed7aa"}, "palette": ["#ea580c", "#f97316", "#d97706", "#ef4444", "#f59e0b", "#b45309", "#dc2626", "#fb923c"]},
    {"id": "zoonosis", "order": 3, "mark": "ZOO", "icon": "🐾", "href": "Zoonosisdashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคติดต่อจากสัตว์สู่คน", "shortTitle": "โรคติดต่อจากสัตว์สู่คน", "allLabel": "รวมทุกโรคสัตว์สู่คน", "ddcGroups": ["กลุ่มโรคติดต่อจากสัตว์สู่คน"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Leptospirosis, Wei's disease", "Streptococcus suis infection", "Rabies, Hydrophobia", "Anthrax", "Brucellosis", "Trichinosis, Trichinellosis, Trichiniasis"], "controlAction": "บูรณาการ One Health สวมรองเท้าบูตลุยน้ำ/นา งดกินหมูดิบ/ลาบเลือด และเฝ้าระวังสัตว์ป่วยตายร่วมกับปศุสัตว์", "theme": {"primary": "#059669", "dark": "#047857", "deep": "#064e3b", "mid": "#10b981", "soft": "#ecfdf5", "border": "#a7f3d0"}, "palette": ["#059669", "#10b981", "#0d9488", "#16a34a", "#047857", "#14b8a6", "#65a30d", "#0f766e"]},
    {"id": "food", "order": 4, "mark": "FWD", "icon": "💧", "href": "FoodWaterdashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคระบบทางเดินอาหารและน้ำ", "shortTitle": "โรคทางเดินอาหารและน้ำ", "allLabel": "รวมทุกโรคทางเดินอาหารและน้ำ", "ddcGroups": ["กลุ่มโรคระบบทางเดินอาหารและน้ำ"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Food poisoning", "Cholera", "Shigellosis dysentery, Bacillary dysentery", "Amoebic Dysentery, Amoebiasis", "Typhoid fever", "Paratyphoid fever", "Liver fluke", "Mushroom poisoning", "Acute hepatitis A Virus", "Acute hepatitis E virus"], "controlAction": "สุขาภิบาลอาหารและน้ำดื่ม กินร้อน-ช้อนกลาง-ล้างมือ เติมคลอรีนประปาหมู่บ้าน งดปลาน้ำจืดดิบ และเลี่ยงเห็ดป่าไม่ทราบชนิด", "theme": {"primary": "#0891b2", "dark": "#0e7490", "deep": "#164e63", "mid": "#06b6d4", "soft": "#ecfeff", "border": "#a5f3fc"}, "palette": ["#0891b2", "#06b6d4", "#0284c7", "#0e7490", "#0ea5e9", "#2563eb", "#14b8a6", "#38bdf8"]},
    {"id": "resp", "order": 5, "mark": "RSP", "icon": "😷", "href": "Respdashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคติดเชื้อระบบทางเดินหายใจ", "shortTitle": "โรคระบบทางเดินหายใจ", "allLabel": "รวมทุกโรคทางเดินหายใจ", "ddcGroups": ["กลุ่มโรคติดเชื้อระบบทางเดินหายใจ"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Influenza, (Flu)", "Pneumonia", "Coronavirus disease 2019 (COVID-19),MISC from COVID-19", "Respiratory Syncytial Virus (RSV)", "Scarlet fever", "Legionnaires"], "controlAction": "คัดกรองอาการทางเดินหายใจในโรงเรียน/ศูนย์เด็กเล็ก/หอผู้ป่วย สวมหน้ากากอนามัย แยกผู้ป่วยระยะแพร่เชื้อ และดูแลกลุ่มเสี่ยง 608", "theme": {"primary": "#2563eb", "dark": "#1d4ed8", "deep": "#1e3a8a", "mid": "#3b82f6", "soft": "#eff6ff", "border": "#bfdbfe"}, "palette": ["#2563eb", "#3b82f6", "#4f46e5", "#0284c7", "#1d4ed8", "#6366f1", "#0ea5e9", "#60a5fa"]},
    {"id": "contact", "order": 6, "mark": "CNT", "icon": "🖐️", "href": "Contactdashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคติดเชื้อจากการสัมผัส", "shortTitle": "โรคติดเชื้อจากการสัมผัส", "allLabel": "รวมทุกโรคจากการสัมผัส", "ddcGroups": ["กลุ่มโรคติดเชื้อจากการสัมผัส"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Hand foot and mouth disease", "Melioidosis", "Enterovirus Fever", "Leprosy"], "controlAction": "คัดกรองเด็กเล็กทุกเช้า ทำความสะอาดของเล่นด้วยคลอรีน และหลีกเลี่ยงการย่ำดินโคลนหรือแช่น้ำด้วยเท้าเปล่า (ป้องกันไข้ดิน)", "theme": {"primary": "#b45309", "dark": "#92400e", "deep": "#78350f", "mid": "#d97706", "soft": "#fffbeb", "border": "#fde68a"}, "palette": ["#b45309", "#d97706", "#ca8a04", "#ea580c", "#f59e0b", "#92400e", "#a16207", "#eab308"]},
    {"id": "sti", "order": 7, "mark": "STI", "icon": "🎗️", "href": "STIdashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคติดต่อทางเพศสัมพันธ์", "shortTitle": "โรคติดต่อทางเพศสัมพันธ์", "allLabel": "รวมทุกโรคติดต่อทางเพศสัมพันธ์", "ddcGroups": ["กลุ่มโรคติดต่อทางเพศสัมพันธ์"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Syphilis, Congenital syphilis", "Gonorrhea", "Non-Gonococcal urethritis (NGU)", "Condyloma Acuminata /Venereal Warts", "Anogenital Herpes", "Chancroid", "Lymphogranuloma Venereum/Granuloma Inguinale", "Acute hepatitis B Virus", "Acute hepatitis C Virus", "Acute hepatitis D virus"], "controlAction": "ส่งเสริมการใช้ถุงยางอนามัย คัดกรองเชิงรุกในเยาวชนและหญิงฝากครรภ์ (ป้องกันซิฟิลิสแต่กำเนิด) และติดตามรักษาคู่สัมผัส", "theme": {"primary": "#7c3aed", "dark": "#6d28d9", "deep": "#4c1d95", "mid": "#9333ea", "soft": "#f5f3ff", "border": "#ddd6fe"}, "palette": ["#7c3aed", "#9333ea", "#a855f7", "#6d28d9", "#c026d3", "#8b5cf6", "#6366f1", "#d946ef"]},
    {"id": "cns", "order": 8, "mark": "CNS", "icon": "🧠", "href": "CNSdashboard.html", "version": NEW_GROUP_VERSION, "title": "กลุ่มโรคติดเชื้อระบบประสาทส่วนกลาง", "shortTitle": "โรคระบบประสาทส่วนกลาง", "allLabel": "รวมทุกโรคระบบประสาทส่วนกลาง", "ddcGroups": ["กลุ่มโรคติดเชื้อระบบประสาทส่วนกลาง"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Encephalitis", "Unspecified meningitis", "Meningococcal meningitis"], "controlAction": "เฝ้าระวังอาการไข้สูง ปวดศีรษะรุนแรง คอแข็ง ซึมชัก ส่งตรวจทางห้องปฏิบัติการเร็ว และให้ยาป้องกันผู้สัมผัสใกล้ชิด", "theme": {"primary": "#db2777", "dark": "#be185d", "deep": "#831843", "mid": "#ec4899", "soft": "#fdf2f8", "border": "#fbcfe8"}, "palette": ["#db2777", "#ec4899", "#e11d48", "#be185d", "#f43f5e", "#f472b6", "#9d174d", "#fb7185"]},
    {"id": "syndromic", "order": 9, "mark": "SYN", "icon": "🌡️", "href": "Syndromicdashboard.html", "version": NEW_GROUP_VERSION, "title": "การเฝ้าระวังกลุ่มอาการและโรคเฝ้าระวังอื่นๆ", "shortTitle": "กลุ่มอาการและโรคเฝ้าระวังอื่นๆ", "allLabel": "รวมทุกกลุ่มอาการเฝ้าระวัง", "ddcGroups": ["กลุ่มโรคอื่นๆ"], "extraDiseases": [], "hasVaccineRef": False, "defaultVacKey": "", "vacKeyMap": {}, "seedDiseases": ["Acute diarrhea", "Viral conjunctivitis", "Fever of unknown origin (FUO)"], "controlAction": "เฝ้าระวังเหตุการณ์ผิดปกติ (EBS) จับสัญญาณการระบาดแบบกลุ่มก้อนในชุมชน/โรงเรียน และออกสอบสวนทันที", "theme": {"primary": "#d97706", "dark": "#b45309", "deep": "#78350f", "mid": "#f59e0b", "soft": "#fffbeb", "border": "#fde68a"}, "palette": ["#d97706", "#f59e0b", "#ea580c", "#b45309", "#ca8a04", "#0891b2", "#64748b", "#eab308"]},
]


def translate_ddc_disease_pair(dis_name):
    if dis_name in THAI_DISEASE_DICT: return THAI_DISEASE_DICT[dis_name]
    low = (dis_name or "").strip().lower()
    for k, v in THAI_DISEASE_DICT.items():
        if k.lower() == low: return v
    return [dis_name, dis_name]


def translate_ddc_disease_th(dis_name):
    return translate_ddc_disease_pair(dis_name)[0]


GIT_EXE = resolve_git_exe() or "git"
GIT_DIR = SCRIPT_DIR if os.path.exists(os.path.join(SCRIPT_DIR, 'VPDdashboard.html')) else os.path.dirname(SCRIPT_DIR)
HTML_PATH = os.path.join(GIT_DIR, 'VPDdashboard.html')
PUSH_TO_GITHUB = (os.environ.get('VPD_NO_PUSH') != '1') and ('--no-push' not in sys.argv)


def num(val):
    if val in NULLS: return None
    try: return float(str(val).replace(",", "").strip())
    except (TypeError, ValueError): return None


def _find_balanced_delim_end(text, open_idx):
    n = len(text)
    if open_idx < 0 or open_idx >= n or text[open_idx] not in ('{', '['): return -1
    oc, cc = text[open_idx], ('}' if text[open_idx] == '{' else ']')
    depth, in_str, esc, i = 0, None, False, open_idx
    while i < n:
        ch = text[i]
        if in_str:
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == in_str: in_str = None
            i += 1; continue
        if ch in ('"', "'", '`'): in_str = ch; i += 1; continue
        if ch == '/' and i + 1 < n and text[i + 1] in ('/', '*'):
            i = (n if text.find('\n', i + 2) < 0 else text.find('\n', i + 2) + 1) if text[i + 1] == '/' else (n if text.find('*/', i + 2) < 0 else text.find('*/', i + 2) + 2)
            continue
        if ch == oc: depth += 1
        elif ch == cc:
            depth -= 1
            if depth == 0: return i
        i += 1
    return -1


def _extract_js_var_span(text, var_name):
    m = re.search(rf'(^[ \t]*(?:const|let|var)\s+{re.escape(var_name)}\s*=\s*)\{{', text, re.M)
    if not m: return None
    b_start = m.end() - 1
    b_end = _find_balanced_delim_end(text, b_start)
    if b_end < 0: return None
    ep = b_end + 1
    while ep < len(text) and text[ep] in ' \t': ep += 1
    if ep < len(text) and text[ep] == ';': ep += 1
    return (m.start(), ep, text[b_start:b_end + 1])


def load_kalasin_pop_total(git_dir, default=DEFAULT_KALASIN_POP):
    p = os.path.join(git_dir, 'assets', 'geo', 'kalasin-geo.js')
    if os.path.exists(p):
        try:
            m = re.search(r'KALASIN_POP\s*=\s*\{([\s\S]*?)\};', open(p, encoding='utf-8').read())
            if m:
                vals = [int(v) for v in re.findall(r':\s*(\d{4,7})\b', m.group(1))]
                if len(vals) >= 18: return sum(vals)
        except Exception: pass
    return default


def load_kalasin_tambons_from_geo(git_dir):
    bd = {d: set() for d in KALASIN_DISTRICTS}
    p = os.path.join(git_dir, 'assets', 'geo', 'kalasin-geo.js')
    if os.path.exists(p):
        for m in re.finditer(r'"properties"\s*:\s*\{([^{}]+)\}', open(p, encoding='utf-8').read()):
            md = re.search(r'"(?:d|district)"\s*:\s*"([^"]+)"', m.group(1))
            mt = re.search(r'"(?:t|tambon|name)"\s*:\s*"([^"]+)"', m.group(1))
            if md and mt and md.group(1) in KALASIN_DISTRICTS: bd[md.group(1)].add(mt.group(1))
    return bd


HDC_YEAR_ENTRY_RE = re.compile(r'"(25\d\d)"\s*:\s*\{\s*datecom:\s*(null|"(?:[^"\\]|\\.)*")\s*,\s*rows:\s*`([\s\S]*?)`(?:\s*,\s*note:\s*(?:null|"(?:[^"\\]|\\.)*"))?\s*\}')


def _parse_hdc_years(txt):
    out = {}
    for m in HDC_YEAR_ENTRY_RE.finditer(txt):
        if m.group(2) != 'null' and m.group(3).strip():
            try: dc = json.loads(m.group(2))
            except Exception: dc = m.group(2).strip('"')
            if dc: out[m.group(1)] = (dc, m.group(3))
    return out


def _parse_datecom_ym(dc_str, now_dt):
    s = str(dc_str or "").strip()
    for arr in (THAI_MONTHS, THAI_SHORT_MONTHS):
        for idx, m_th in enumerate(arr[1:], 1):
            if m_th in s:
                ym = re.search(r'(25\d\d|20\d\d)', s)
                y = int(ym.group(1)) if ym else (now_dt.year + 543)
                return idx, (y + 543 if y < 2400 else y)
    m_iso = re.search(r'(20\d\d|25\d\d)[-/](\d{1,2})[-/](\d{1,2})', s)
    if m_iso:
        y, mo = int(m_iso.group(1)), int(m_iso.group(2))
        return mo, (y + 543 if y < 2400 else y)
    return now_dt.month, now_dt.year + 543


def _finalize_vac_year_entry(base_name, fy_str, dc_str, dist_q_map, now_dt):
    fy_int, cur_fy = int(fy_str), now_dt.year + 543 + (1 if now_dt.month >= 10 else 0)
    dc_m, dc_y_be = _parse_datecom_ym(dc_str, now_dt)
    dc_fy = dc_y_be + (1 if dc_m >= 10 else 0)
    if fy_int < cur_fy and fy_int < dc_fy: qs, q_lbl = [1, 2, 3, 4], "ครบ 4 ไตรมาส"
    else:
        rm = dc_m if dc_fy == fy_int else now_dt.month
        qs, q_lbl = ([1], "ไตรมาส 1 (Q1)") if rm >= 10 else (([1, 2], "ไตรมาส 1–2 (Q1–Q2)") if rm <= 3 else (([1, 2, 3], "ไตรมาส 1–3 (Q1–Q3)") if rm <= 6 else ([1, 2, 3, 4], "ครบ 4 ไตรมาส (Q1–Q4)")))
    if sum(dist_q_map[d][q][0] for d in dist_q_map for q in qs) <= 0:
        nz = [q for q in (1, 2, 3, 4) if sum(dist_q_map[d][q][0] for d in dist_q_map) > 0 and sum(dist_q_map[d][q][1] for d in dist_q_map) > 0]
        qs, q_lbl = (nz or [1, 2, 3, 4]), ("ครบ 4 ไตรมาส" if (nz or [1, 2, 3, 4]) == [1, 2, 3, 4] else f"Q1–Q{max(nz or [4])}")
    dists_pct, tot_t, tot_v = {}, 0, 0
    for d in sorted(dist_q_map.keys()):
        if not d or d == "ไม่ระบุอำเภอ": continue
        t, v = sum(dist_q_map[d][q][0] for q in qs), sum(dist_q_map[d][q][1] for q in qs)
        if t <= 0:
            ta, va = sum(dist_q_map[d][q][0] for q in (1, 2, 3, 4)), sum(dist_q_map[d][q][1] for q in (1, 2, 3, 4))
            dists_pct[d] = round(va / ta * 100, 2) if (ta > 0 and va > 0) else 0.0
        else:
            dists_pct[d] = round(v / t * 100, 2); tot_t += t; tot_v += v
    return {"label": f"{base_name} (ปีงบฯ {fy_str} · {q_lbl})", "baseName": base_name, "fiscalYear": fy_str, "qLabel": q_lbl, "quarters": qs, "datecom": dc_str, "provPct": round(tot_v / tot_t * 100, 2) if tot_t > 0 else 0.0, "districts": dists_pct}


def extract_vaccine_coverage_ref(git_dir, preferred_year=None):
    now_dt = datetime.now(BANGKOK)
    if not preferred_year and os.path.exists(HTML_PATH):
        yrs = re.findall(r'"(25\d\d)"\s*:\s*\{\s*"diseases"', open(HTML_PATH, encoding='utf-8').read())
        preferred_year = max(yrs, key=int) if yrs else str(now_dt.year + 543)
    out = {}

    def reg(key, href, by_yr):
        if not by_yr: return
        ys = sorted(by_yr.keys(), key=int)
        pick = str(preferred_year) if (preferred_year and str(preferred_year) in by_yr) else ([y for y in ys if preferred_year and int(y) <= int(preferred_year)][-1] if [y for y in ys if preferred_year and int(y) <= int(preferred_year)] else ys[-1])
        c = dict(by_yr[pick]); c["href"], c["byYear"] = href, by_yr; out[key] = c

    mmr_p = os.path.join(git_dir, 'dashboard.html')
    if os.path.exists(mmr_p):
        m_map = {}
        for yr, (dc, rtxt) in sorted(_parse_hdc_years(open(mmr_p, encoding='utf-8').read()).items()):
            dq = defaultdict(lambda: {q: [0, 0] for q in (1, 2, 3, 4)})
            for ln in rtxt.strip().splitlines():
                c = ln.split(",")
                if len(c) >= 12:
                    for q in (1, 2, 3, 4): dq[c[1].strip()][q][0] += int(float(c[4 + (q - 1) * 2] or 0)); dq[c[1].strip()][q][1] += int(float(c[5 + (q - 1) * 2] or 0))
            if sum(dq[d][q][0] for d in dq for q in (1, 2, 3, 4)) > 0: m_map[yr] = _finalize_vac_year_entry("MMR2", yr, dc, dq, now_dt)
        reg("mmr2", "dashboard.html", m_map)

    pcv_p = os.path.join(git_dir, 'PCVdashboard.html')
    if os.path.exists(pcv_p):
        p_map = {}
        for yr, (dc, rtxt) in sorted(_parse_hdc_years(open(pcv_p, encoding='utf-8').read()).items()):
            dq = defaultdict(lambda: {q: [0, 0] for q in (1, 2, 3, 4)})
            for ln in rtxt.strip().splitlines():
                c = ln.split(",")
                if len(c) >= 16:
                    for q in (1, 2, 3, 4):
                        bs = 4 + (q - 1) * 3
                        dq[c[1].strip()][q][0] += int(float(c[bs] or 0))
                        dq[c[1].strip()][q][1] += int(float(c[bs + 1] or 0))
            if sum(dq[d][q][0] for d in dq for q in (1, 2, 3, 4)) > 0:
                p_map[yr] = _finalize_vac_year_entry("PCV (2 เดือน)", yr, dc, dq, now_dt)
        reg("pcv", "PCVdashboard.html", p_map)

    epi_p = os.path.join(git_dir, 'EPIdashboard.html')
    if os.path.exists(epi_p):
        txt = open(epi_p, encoding='utf-8').read()
        r11 = re.findall(r"\[\s*'([^']+)'", re.search(r"const R11\s*=\s*\[(.*?)\];", txt, re.S).group(1)) if re.search(r"const R11\s*=\s*\[(.*?)\];", txt, re.S) else []
        r21 = re.findall(r"\[\s*'([^']+)'", re.search(r"const R21\s*=\s*\[(.*?)\];", txt, re.S).group(1)) if re.search(r"const R21\s*=\s*\[(.*?)\];", txt, re.S) else []
        tgs = {k: (lb, 0, 1 + r11.index(k)) for k, lb in (("mmr", "MMR 9 เดือน"), ("hbv3", "HBV 6 เดือน")) if k in r11}
        b21 = 1 + len(r11)
        for k, lb in (("dtp4", "DTP 1 ปี 6 เดือน"), ("opv4", "OPV 1 ปี 6 เดือน"), ("je2", "LAJE/JE 1 ปี")):
            if k in r21: tgs[k] = (lb, b21, b21 + 1 + r21.index(k))
        qb, emap = 2 + len(r11) + len(r21), {k: {} for k in tgs}
        for yr, (dc, rtxt) in sorted(_parse_hdc_years(txt).items()):
            ag = {k: defaultdict(lambda: {q: [0, 0] for q in (1, 2, 3, 4)}) for k in tgs}
            for ln in rtxt.strip().splitlines():
                c = ln.split(",")
                if len(c) >= 4 + 4 * qb:
                    for q in (1, 2, 3, 4):
                        bs = 4 + (q - 1) * qb
                        for k, (_, ts, vs) in tgs.items(): ag[k][c[1].strip()][q][0] += int(float(c[bs + ts] or 0)); ag[k][c[1].strip()][q][1] += int(float(c[bs + vs] or 0))
            for k, (lb, _, _) in tgs.items():
                if sum(ag[k][d][q][0] for d in ag[k] for q in (1, 2, 3, 4)) > 0: emap[k][yr] = _finalize_vac_year_entry(lb, yr, dc, ag[k], now_dt)
        for k in tgs: reg(k, "EPIdashboard.html", emap[k])

    flu_p = os.path.join(git_dir, 'Fludashboard.html')
    if os.path.exists(flu_p):
        raw = open(flu_p, encoding='utf-8').read()
        m_dc, m_rows = re.search(r'datecom:\s*"([^"]*)"', raw), re.search(r'const FLU_DATA\s*=\s*\{[\s\S]*?rows:\s*`(\[[\s\S]*?\])`', raw)
        if m_rows:
            dc = m_dc.group(1) if m_dc else ""
            _, fy = _parse_datecom_ym(dc, now_dt)
            agg = defaultdict(lambda: [0, 0])
            for r in json.loads(m_rows.group(1)):
                d = (r.get("district") or "").strip()
                if d: agg[d][0] += int(float(r.get("v11t", 0) or 0) + float(r.get("v12t", 0) or 0)); agg[d][1] += int(float(r.get("v11v", 0) or 0) + float(r.get("v12v", 0) or 0))
            tt, tv = sum(t for t, _ in agg.values()), sum(v for _, v in agg.values())
            reg("flu", "Fludashboard.html", {str(fy): {"label": f"วัคซีนไข้หวัดใหญ่ สปสช. (ปี {fy})", "baseName": "วัคซีนไข้หวัดใหญ่ (สปสช.)", "fiscalYear": str(fy), "qLabel": "ตามฤดูกาล", "quarters": [1, 2, 3, 4], "datecom": dc, "provPct": round(tv / tt * 100, 2) if tt > 0 else 0.0, "districts": {d: round(v / t * 100, 2) if t > 0 else 0.0 for d, (t, v) in sorted(agg.items())}}})
    return out


def build_adapter_header_js():
    return f"window.__THAI_DIS_PAIR_MAP = {json.dumps(THAI_DISEASE_DICT, ensure_ascii=False, separators=(',', ':'))};\n" + r"""
window.__resolveDiseaseNames = function(dk, cfg) {
  if (dk === "all_vpd") return { short: cfg.allLabel || `รวมทุกโรค · ${cfg.shortTitle}`, label: `${cfg.allLabel || cfg.shortTitle} (DDC DVIS3)`, desc: `ภาพรวมผู้ป่วย${cfg.title}ทุกชนิดโรครวมกัน ทั้ง 18 อำเภอ 134 ตำบล จ.กาฬสินธุ์ · ${cfg.controlAction || ""}` };
  const fb = window.__THAI_DIS_PAIR_MAP[dk], cm = (cfg.diseasesMeta || {})[dk] || {};
  return { short: fb ? fb[0] : (cm.short || cm.th || dk), label: fb ? fb[1] : (cm.label || cm.th || dk), desc: `เฝ้าระวังสถานการณ์ ${fb ? fb[1] : dk} จ.กาฬสินธุ์ · ${cfg.controlAction || ("สังกัด" + cfg.title)}` };
};
window.__adaptSurvMetaVar = function(varName, origVal) {
  try {
    const cfg = window.SURV_GROUP_CONFIG;
    if (!cfg || cfg.id === "vpd" || !origVal) return origVal;
    if (["DISEASE_VAC_MAP", "DIS_TO_VAC_KEY", "DEFAULT_VAC_MAP"].includes(varName)) return {};
    const discoveredSet = new Set(cfg.mainDiseases || []);
    if (typeof VPD_DATA !== "undefined" && VPD_DATA.years) Object.values(VPD_DATA.years).forEach(y => Object.keys((y && y.diseases) || {}).forEach(k => { if (k !== "all_vpd" && !(cfg.extraDiseases || []).includes(k)) discoveredSet.add(k); }));
    const mainList = Array.from(discoveredSet), extraList = cfg.extraDiseases || [], allList = mainList.concat(extraList);
    if (typeof origVal === "object" && !Array.isArray(origVal)) {
      const sv = origVal[["Measles", "Varicella, Chickenpox"].find(k => k in origVal) || Object.keys(origVal)[0]];
      if (typeof sv === "object" && sv !== null) {
        const out = {};
        ["all_vpd"].concat(allList).forEach((dk, idx) => { const nm = window.__resolveDiseaseNames(dk, cfg), c = Object.assign({}, sv); c.label = nm.label; c.short = nm.short; c.group = extraList.includes(dk) ? "extra" : "vpd"; c.desc = nm.desc; c.vacName = "แผนที่ Spot Map"; c.vacHref = "#vpdSpotMap"; if (cfg.palette) c.color = cfg.palette[idx % cfg.palette.length]; out[dk] = c; });
        return out;
      }
      if (typeof sv === "string") { const out = { "all_vpd": cfg.allLabel || cfg.shortTitle }; allList.forEach(dk => { out[dk] = window.__resolveDiseaseNames(dk, cfg).short; }); return out; }
    }
  } catch (err) {}
  return origVal;
};
"""

SURVEILLANCE_UPGRADE_SUITE_JS = r"""
// ============================================================================
// Kalasin Surveillance Mockup-Exact UI (Images 2 & 3), Emoji Cards & Mobile Suite (v2.15.13)
// ============================================================================
(function(){
  const cfg = window.SURV_GROUP_CONFIG || { id: "vpd", mark: "VPD", icon: "🩺", shortTitle: "โรค VPD", allLabel: "รวม 12 โรค VPD", hasVaccineRef: true, theme: { primary: "#e11d48", dark: "#be123c", deep: "#881337", mid: "#db2777", soft: "#fff1f2", border: "#fecdd3" } };
  const isVpd = cfg.id === "vpd", thm = cfg.theme || { primary: "#e11d48", dark: "#be123c", deep: "#881337", mid: "#db2777", soft: "#fff1f2", border: "#fecdd3" };
  const getLockedYearStyle = yr => { const y = String(yr || "").trim(); return y === "2569" ? { line: "#e11d48", fill: "rgba(225,29,72,.10)" } : (y === "2568" ? { line: "#0284c7", fill: "rgba(2,132,199,.10)" } : (y === "2567" ? { line: "#7c3aed", fill: "rgba(124,58,237,.08)" } : { line: "#d97706", fill: "rgba(217,119,6,.10)" })); };

  const LOCAL_DIS_EMOJI = {
    "all_vpd": "📊", "Influenza, (Flu)": "🤧", "Pneumonia": "🫁", "Coronavirus disease 2019 (COVID-19),MISC from COVID-19": "🦠",
    "Respiratory Syncytial Virus (RSV)": "🍼", "Scarlet fever": "🤒", "Legionnaires": "🚿", "Dengue fever": "🦟",
    "Dengue haemorrhagic fever (DHF)": "🩸", "Dengue hemorrhagic fever": "🩸", "Dengue shock syndrome (DSS)": "🚨",
    "Chikungunya fever": "🦴", "Zika virus disease": "🤰", "Malaria": "🌿", "Scrub Typhus": "🕷️", "Lymphatic Filariais": "🦵",
    "Leishmaniasis": "🪰", "Leptospirosis, Wei's disease": "🐀", "Leptospirosis": "🐀", "Streptococcus suis infection": "🐷",
    "Rabies, Hydrophobia": "🐕", "Anthrax": "🐄", "Brucellosis": "🐐", "Trichinosis, Trichinellosis, Trichiniasis": "🥩",
    "Food poisoning": "🍱", "Cholera": "🚰", "Shigellosis dysentery, Bacillary dysentery": "🧻", "Amoebic Dysentery, Amoebiasis": "🔬",
    "Typhoid fever": "🍲", "Paratyphoid fever": "🥣", "Liver fluke": "🐟", "Mushroom poisoning": "🍄",
    "Acute hepatitis A Virus": "🅰️", "Acute hepatitis E virus": "🧫", "Hand foot and mouth disease": "🖐️",
    "Melioidosis": "🌱", "Enterovirus Fever": "🥵", "Leprosy": "🩹", "Hookworm": "🪱", "Viral conjunctivitis": "👁️",
    "Syphilis, Congenital syphilis": "🎗️", "Gonorrhea": "🔬", "Non-Gonococcal urethritis (NGU)": "🧫",
    "Condyloma Acuminata /Venereal Warts": "🌸", "Anogenital Herpes": "🔥", "Chancroid": "🩹",
    "Lymphogranuloma Venereum/Granuloma Inguinale": "🧬", "Acute hepatitis B Virus": "🅱️", "Acute hepatitis C Virus": "🧪",
    "Acute hepatitis D virus": "💉", "Meningococcal meningitis": "⚡", "Encephalitis": "🧠", "Unspecified meningitis": "🤕",
    "Varicella, Chickenpox": "🫧", "Mumps": "🥴", "Measles": "🔴", "Measles with complication": "🚨",
    "Rubella,  Rubella without complication": "🌺", "Congenital rubella syndrome": "👶", "Pertussis": "😮‍💨",
    "Diphtheria": "🧣", "Tetanus": "🛡️", "Neonatal Tetanus": "👶", "Poliomyelitis": "🚶",
    "Japanese B encephalitis, J.E.": "🦟", "Acute diarrhea": "🚽", "Fever of unknown origin (FUO)": "🌡️"
  };

  function resolveDisEmoji(dk, nm){
    if (LOCAL_DIS_EMOJI[dk]) return LOCAL_DIS_EMOJI[dk];
    if (typeof window.getDiseaseEmoji === "function") return window.getDiseaseEmoji(nm || dk, cfg.icon || "🦠");
    return cfg.icon || "🦠";
  }

  if (!document.getElementById("survUpgradeV21515Style")) {
    const st = document.createElement("style");
    st.id = "survUpgradeV21515Style";
    st.textContent =
      /* ===== Clean Light Canvas & Legacy Header Removal (v2.15.15) ===== */
      "body{background:#f7f9fc !important;padding:0 0 32px !important}" +
      "body::before{display:none !important}" +
      ".dashboard-container{max-width:1380px !important;padding:0 24px !important;margin:0 auto !important}" +
      ".dashboard-container > .header{display:none !important}" +
      ".scope-bar{background:#ffffff !important;border:1px solid #e5e7eb !important;border-radius:16px !important;box-shadow:0 2px 10px rgba(15,23,42,.04) !important;padding:16px 20px !important;margin-bottom:16px !important}" +
      ".scope-bar::before{height:3px !important}" +
      ".scope-group.kls-year-hidden{display:none !important}" +
      "#diseaseGroup{border-top:none !important;padding-top:0 !important;margin-top:0 !important}" +
      "#diseaseGroup > .scope-label,#diseaseGroup > .disease-sublabel:first-of-type{display:none !important}" +
      ".tool-pill-btn{border-radius:999px !important;padding:7px 15px !important;font-size:12.6px !important;font-weight:800 !important;border-width:1.8px !important;border-style:solid !important;box-shadow:0 4px 12px -4px rgba(15,23,42,.16) !important;transition:transform .16s ease,box-shadow .16s ease !important}" +
      ".tool-pill-btn:hover{transform:translateY(-2px) !important;box-shadow:0 8px 18px -6px rgba(15,23,42,.24) !important}" +
      ".scope-group:has(.tool-pill-btn),.scope-group.tools-group{display:flex !important;flex-wrap:wrap !important;align-items:center !important;justify-content:center !important;gap:8px 10px !important;width:100% !important;padding-top:10px !important;margin-top:6px !important;border-top:1px dashed #e2e8f0 !important}" +
      ".scope-group:has(.tool-pill-btn) .scope-pills,.scope-group.tools-group .scope-pills{display:inline-flex !important;flex-wrap:wrap !important;align-items:center !important;justify-content:center !important;gap:8px !important}" +
      ".scope-group:has(.tool-pill-btn) .scope-label,.scope-group.tools-group .scope-label{background:transparent !important;border:none !important;box-shadow:none !important;color:#334155 !important;font-size:12.5px !important;font-weight:800 !important;padding:0 4px !important}" +
      ".tool-pill-btn:nth-of-type(1){background:linear-gradient(145deg,#e0e7ff,#eef2ff) !important;border-color:#6366f1 !important;color:#3730a3 !important}" +
      ".tool-pill-btn:nth-of-type(2){background:linear-gradient(145deg,#ffe4e6,#fff1f2) !important;border-color:#fb7185 !important;color:#9f1239 !important}" +
      ".tool-pill-btn:nth-of-type(3){background:linear-gradient(145deg,#e0f2fe,#f0f9ff) !important;border-color:#38bdf8 !important;color:#0369a1 !important}" +
      ".tool-pill-btn:nth-of-type(1):hover{background:linear-gradient(135deg,#4f46e5,#6366f1) !important;color:#ffffff !important}" +
      ".tool-pill-btn:nth-of-type(2):hover{background:linear-gradient(135deg,#e11d48,#fb7185) !important;color:#ffffff !important}" +
      ".tool-pill-btn:nth-of-type(3):hover{background:linear-gradient(135deg,#0284c7,#38bdf8) !important;color:#ffffff !important}" +
      ".kpi-container .kpi-card:nth-child(2){cursor:pointer !important;transition:transform .18s cubic-bezier(.22,1,.36,1),box-shadow .18s ease,border-color .18s ease !important}" +
      ".kpi-container .kpi-card:nth-child(2):hover{transform:translateY(-3px) !important;box-shadow:0 12px 24px -8px rgba(5,150,105,.25) !important;border-color:#10b981 !important}" +
      ".kpi-container .kpi-card:nth-child(2):focus-visible{outline:2.5px solid #059669 !important;outline-offset:2px !important}" +
      ".kpi-container .kpi-card:nth-child(2) .kls-kpi-pill{cursor:pointer !important;transition:filter .15s ease !important}" +
      ".kpi-container .kpi-card:nth-child(2):hover .kls-kpi-pill{filter:brightness(1.06)}" +
      ".qs-fab{opacity:0;pointer-events:none;transition:opacity .2s ease,transform .2s ease}" +
      "body.kls-scrolled .qs-fab{opacity:1;pointer-events:auto}" +
      "@media (max-width:768px){.dashboard-container{padding:0 12px !important}}" +
      /* ===== แผงการ์ดเลือกโรคย่อย สไตล์ Soft Pastel Tint 4/5 คอลัมน์ ไร้แถบซ้ายแข็ง (v2.15.17) ===== */
      "@keyframes klsSubWiggle{0%,100%{transform:rotate(0deg)}25%{transform:rotate(-8deg) scale(1.06)}60%{transform:rotate(7deg) scale(1.06)}}" +
      "@keyframes klsSubFloat{0%,100%{transform:translateY(0px)}50%{transform:translateY(-3px)}}" +
      ".kls-subdis-toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:2px 0 12px}" +
      ".kls-subdis-tleft{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap}" +
      ".kls-subdis-badge{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:999px;background:linear-gradient(135deg," + thm.soft + " 0%,#ffffff 100%);border:1.5px solid " + thm.border + ";color:" + thm.deep + ";font-size:12.5px;font-weight:800;box-shadow:0 2px 8px -3px rgba(15,23,42,.08)}" +
      ".kls-subdis-mascot-chip{display:inline-flex;align-items:center;gap:6px;padding:3px 12px 3px 5px;border-radius:999px;background:linear-gradient(135deg,#fff1f2 0%,#ffffff 100%);border:1.5px solid #fbcfe8;color:#be185d;font-size:11.2px;font-weight:700;box-shadow:0 3px 10px -4px rgba(236,72,153,.22)}" +
      ".kls-subdis-mascot-chip img{width:26px;height:26px;border-radius:999px;object-fit:cover;background:#fff;border:1px solid #fce7f3;animation:klsSubFloat 3s ease-in-out infinite}" +
      ".kls-subdis-ctrls{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}" +
      ".kls-subdis-btn{border:1.5px solid #dbe2ea;background:#ffffff;color:#334155;border-radius:999px;padding:5.5px 12px;font-size:11.3px;font-weight:700;font-family:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:4px;transition:all .16s ease;box-shadow:0 2px 6px rgba(15,23,42,.04)}" +
      ".kls-subdis-btn:hover{border-color:" + thm.primary + ";color:" + thm.dark + ";transform:translateY(-1px)}" +
      ".kls-subdis-btn.hot{background:linear-gradient(135deg,#fb923c 0%,#f43f5e 100%);color:#fff;border-color:transparent;box-shadow:0 4px 12px -2px rgba(244,63,94,.32)}" +
      "#vpdPills.collapsed-subdis > .kls-dis-card:not(.is-all){display:none !important}" +
      "#vpdPills,#extraPills{display:grid !important;grid-template-columns:repeat(var(--sub-cols,4),minmax(0,1fr)) !important;gap:12px !important;width:100% !important;align-items:stretch !important}" +
      /* การ์ดสรุปรวมทุกโรค (Soft Pastel Tint ไร้แถบซ้ายแข็ง + น้องพยาบาลแอบโผล่) */
      "#vpdPills > .kls-dis-card.is-all{position:relative !important;overflow:hidden !important;grid-column:span var(--all-span,2) !important;display:flex !important;flex-direction:column !important;justify-content:space-between !important;gap:10px !important;padding:14px 16px !important;border-radius:18px !important;border:1.5px solid color-mix(in srgb," + thm.primary + " 34%,#dbe2ea) !important;background:linear-gradient(145deg,color-mix(in srgb," + thm.primary + " 11%,#ffffff) 0%,color-mix(in srgb," + thm.primary + " 4%,#ffffff) 58%,#ffffff 100%) !important;color:#0f172a !important;cursor:pointer !important;text-align:left !important;font-family:inherit !important;box-shadow:0 6px 18px -6px color-mix(in srgb," + thm.primary + " 24%,rgba(15,23,42,.10)),0 1px 3px rgba(15,23,42,.04) !important;transition:transform .18s cubic-bezier(.22,1,.36,1),box-shadow .18s ease,border-color .16s ease !important;min-height:142px !important;box-sizing:border-box !important}" +
      "#vpdPills.collapsed-subdis > .kls-dis-card.is-all{grid-column:1 / -1 !important}" +
      "#vpdPills > .kls-dis-card.is-all:hover{transform:translateY(-2px) !important;border-color:" + thm.primary + " !important;box-shadow:0 12px 24px -8px color-mix(in srgb," + thm.primary + " 30%,rgba(15,23,42,.14)) !important}" +
      "#vpdPills > .kls-dis-card.is-all:hover .kdc-all-ico{animation:klsSubWiggle .55s ease}" +
      "#vpdPills > .kls-dis-card.is-all.active{border-width:2px !important;border-color:" + thm.primary + " !important;background:linear-gradient(145deg,color-mix(in srgb," + thm.primary + " 14%,#ffffff) 0%,color-mix(in srgb," + thm.primary + " 6%,#ffffff) 62%,#ffffff 100%) !important;box-shadow:0 0 0 3px color-mix(in srgb," + thm.primary + " 18%,transparent),0 12px 26px -8px color-mix(in srgb," + thm.primary + " 28%,rgba(15,23,42,.16)) !important}" +
      ".kdc-all-top{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;width:100%;position:relative;z-index:2}" +
      ".kdc-all-left{display:flex;align-items:center;gap:10px;min-width:0;flex:1 1 auto}" +
      ".kdc-all-ico{width:42px;height:42px;border-radius:13px;background:#ffffff;border:1px solid color-mix(in srgb," + thm.primary + " 22%,#e2e8f0);display:inline-flex;align-items:center;justify-content:center;font-size:22px;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif;box-shadow:0 4px 10px -3px color-mix(in srgb," + thm.primary + " 24%,rgba(15,23,42,.10));flex-shrink:0}" +
      ".kdc-all-title{font-size:15px;font-weight:800;color:#0f172a;line-height:1.25}" +
      ".kdc-all-tag{display:inline-flex;align-items:center;gap:4px;font-size:10.8px;font-weight:700;padding:2px 9px;border-radius:999px;background:rgba(255,255,255,.92);color:" + thm.dark + ";border:1px solid color-mix(in srgb," + thm.primary + " 26%,#e2e8f0);margin-top:3px}" +
      ".kdc-all-right{text-align:right;display:flex;flex-direction:column;align-items:flex-end;gap:4px;flex-shrink:0}" +
      ".kdc-all-cases{font-size:25px;font-weight:800;color:" + thm.primary + ";line-height:1;font-variant-numeric:tabular-nums;white-space:nowrap}" +
      ".kdc-all-cases small{font-size:12.5px;font-weight:700;margin-left:3px;color:" + thm.dark + "}" +
      ".kdc-all-rate{font-size:11px;font-weight:700;color:#334155;background:#ffffff;padding:2.5px 9px;border-radius:999px;border:1px solid #e2e8f0;white-space:nowrap;box-shadow:0 1px 3px rgba(15,23,42,.04)}" +
      ".kdc-all-mid{display:flex;flex-direction:column;gap:6px;width:100%;position:relative;z-index:2;padding-right:52px}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-mid{padding-right:42px}" +
      ".kdc-stack-bar{display:flex;height:7px;width:100%;border-radius:999px;overflow:hidden;background:rgba(148,163,184,.18);gap:1.5px}" +
      ".kdc-stack-seg{height:100%;transition:width .35s ease;border-radius:999px}" +
      ".kdc-stack-dots{display:flex;align-items:center;gap:5px 9px;flex-wrap:wrap;font-size:10.6px;font-weight:600;color:#475569}" +
      ".kdc-sdot{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}" +
      ".kdc-sdot i{width:7px;height:7px;border-radius:999px;display:inline-block;flex-shrink:0}" +
      ".kdc-all-mascot{position:absolute;right:6px;bottom:2px;width:54px;height:54px;object-fit:contain;pointer-events:none;z-index:1;filter:drop-shadow(0 4px 8px rgba(15,23,42,.12));transition:transform .25s ease}" +
      "#vpdPills > .kls-dis-card.is-all:hover .kdc-all-mascot{transform:translateY(-3px) rotate(4deg)}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-top{flex-direction:column;gap:5px}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-left{gap:8px;width:100%}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-ico{width:36px;height:36px;border-radius:11px;font-size:19px}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-title{font-size:13.2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-tag{font-size:9.8px;padding:1.5px 7px;white-space:nowrap}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-right{flex-direction:row;align-items:center;justify-content:space-between;width:100%}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-cases{font-size:20px}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-rate{font-size:10.2px;padding:2px 7px}" +
      ".kls-dis-card.is-all.span-1 .kdc-stack-dots{flex-direction:column;align-items:flex-start;gap:2px;font-size:9.8px}" +
      ".kls-dis-card.is-all.span-1 .kdc-sdot{max-width:100%;overflow:hidden;text-overflow:ellipsis}" +
      ".kls-dis-card.is-all.span-1 .kdc-all-mascot{width:44px;height:44px;right:4px;bottom:0}" +
      ".kls-dis-card.is-all.span-1{gap:6px !important;padding:12px 13px !important}" +
      ".kdc-active-chip{display:inline-flex;align-items:center;gap:3px;font-size:10px;font-weight:800;padding:1.5px 7px;border-radius:999px;background:var(--dc-col," + thm.primary + ");color:#fff;white-space:nowrap}" +
      /* การ์ดโรคย่อยแต่ละใบ (Soft Pastel Tint Surface + 4/5 คอลัมน์ ~2:1 ไร้แถบซ้ายแข็ง) */
      ".kls-dis-card:not(.is-all){position:relative !important;overflow:hidden !important;display:flex !important;flex-direction:column !important;align-items:stretch !important;justify-content:space-between !important;gap:9px !important;padding:13px 14px !important;border-radius:18px !important;border:1.5px solid color-mix(in srgb,var(--dc-col," + thm.primary + ") 26%,#e2e8f0) !important;background:linear-gradient(155deg,color-mix(in srgb,var(--dc-col," + thm.primary + ") 9%,#ffffff) 0%,color-mix(in srgb,var(--dc-col," + thm.primary + ") 4%,#ffffff) 58%,#ffffff 100%) !important;color:#0f172a !important;cursor:pointer !important;text-align:left !important;font-family:inherit !important;transition:transform .18s cubic-bezier(.22,1,.36,1),box-shadow .18s ease,border-color .16s ease,background .18s ease !important;min-width:0 !important;min-height:142px !important;box-sizing:border-box !important;box-shadow:0 4px 14px -5px color-mix(in srgb,var(--dc-col," + thm.primary + ") 22%,rgba(15,23,42,.08)),0 1px 2px rgba(15,23,42,.04) !important}" +
      ".kls-dis-card:not(.is-all)::after{content:'';position:absolute;right:-20px;top:-20px;width:72px;height:72px;border-radius:999px;background:radial-gradient(circle,color-mix(in srgb,var(--dc-col," + thm.primary + ") 14%,transparent) 0%,transparent 70%);pointer-events:none}" +
      ".kls-dis-card:not(.is-all):hover{transform:translateY(-3px) !important;border-color:color-mix(in srgb,var(--dc-col," + thm.primary + ") 62%,#ffffff) !important;background:linear-gradient(155deg,color-mix(in srgb,var(--dc-col," + thm.primary + ") 13%,#ffffff) 0%,color-mix(in srgb,var(--dc-col," + thm.primary + ") 5%,#ffffff) 62%,#ffffff 100%) !important;box-shadow:0 12px 24px -8px color-mix(in srgb,var(--dc-col," + thm.primary + ") 30%,rgba(15,23,42,.14)) !important}" +
      ".kls-dis-card:not(.is-all):hover .kdc-ico{animation:klsSubWiggle .55s ease}" +
      ".kls-dis-card:not(.is-all).active{background:linear-gradient(145deg,color-mix(in srgb,var(--dc-col," + thm.primary + ") 30%,#ffffff) 0%,color-mix(in srgb,var(--dc-col," + thm.primary + ") 16%,#ffffff) 58%,color-mix(in srgb,var(--dc-col," + thm.primary + ") 8%,#ffffff) 100%) !important;border-width:3px !important;border-color:var(--dc-col," + thm.primary + ") !important;box-shadow:0 0 0 4px color-mix(in srgb,var(--dc-col," + thm.primary + ") 24%,transparent),0 14px 28px -8px color-mix(in srgb,var(--dc-col," + thm.primary + ") 42%,rgba(15,23,42,.20)) !important;transform:translateY(-2px) !important}" +
      ".kls-dis-card.zero-case{background:linear-gradient(155deg,#f0fdf4 0%,#f7fef9 55%,#ffffff 100%) !important;border-color:#bbf7d0 !important;box-shadow:0 4px 12px -5px rgba(16,185,129,.18),0 1px 2px rgba(15,23,42,.03) !important}" +
      ".kls-dis-card.zero-case:hover{border-color:#34d399 !important;box-shadow:0 10px 22px -8px rgba(16,185,129,.26) !important}" +
      ".kls-dis-card.zero-case.active{border-color:#059669 !important;box-shadow:0 0 0 3px rgba(16,185,129,.20),0 10px 22px -8px rgba(16,185,129,.26) !important}" +
      ".kdc-top{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;width:100%;min-width:0;position:relative;z-index:1}" +
      ".kdc-tleft{display:flex;align-items:center;gap:9px;min-width:0;flex:1 1 auto}" +
      ".kdc-ico{width:38px;height:38px;border-radius:12px;background:#ffffff;border:1px solid color-mix(in srgb,var(--dc-col," + thm.primary + ") 22%,#e2e8f0);box-shadow:0 4px 10px -3px color-mix(in srgb,var(--dc-col," + thm.primary + ") 26%,rgba(15,23,42,.10));display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;font-size:20px;line-height:1;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}" +
      ".kls-dis-card.zero-case .kdc-ico{background:#ffffff;border-color:#bbf7d0;box-shadow:0 4px 10px -3px rgba(16,185,129,.20)}" +
      ".kdc-name{font-size:13.2px;font-weight:800;line-height:1.25;color:#0f172a;min-width:0;word-break:break-word;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}" +
      ".kdc-rank{flex-shrink:0;font-size:10.3px;font-weight:800;padding:2px 7.5px;border-radius:999px;background:#ffffff;color:var(--dc-col," + thm.primary + ");border:1px solid color-mix(in srgb,var(--dc-col," + thm.primary + ") 28%,#e2e8f0);box-shadow:0 1px 4px rgba(15,23,42,.05);white-space:nowrap}" +
      ".kdc-rank.is-top{background:linear-gradient(135deg,color-mix(in srgb,var(--dc-col," + thm.primary + ") 16%,#ffffff) 0%,#ffffff 100%)}" +
      ".kdc-rank.is-zero{color:#047857;border-color:#86efac;background:#dcfce7}" +
      ".kdc-mid{display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;position:relative;z-index:1;margin-top:2px}" +
      ".kdc-bigval{font-size:22px;font-weight:800;color:var(--dc-col," + thm.primary + ");line-height:1;white-space:nowrap;font-variant-numeric:tabular-nums;letter-spacing:-0.02em}" +
      ".kls-dis-card.zero-case .kdc-bigval{color:#059669;font-size:20px}" +
      ".kdc-bigval small{font-size:11.5px;font-weight:700;margin-left:3px;color:#475569}" +
      ".kdc-rate{font-size:10.8px;font-weight:700;color:#334155;background:#ffffff;border:1px solid #e2e8f0;padding:2.5px 8px;border-radius:999px;white-space:nowrap;box-shadow:0 1px 3px rgba(15,23,42,.04)}" +
      ".kdc-rate b{color:#0f172a;font-weight:800}" +
      ".kdc-bar{height:5.5px;width:100%;background:color-mix(in srgb,var(--dc-col," + thm.primary + ") 12%,#eef2f7);border-radius:999px;overflow:hidden;position:relative;z-index:1}" +
      ".kls-dis-card.zero-case .kdc-bar{background:#dcfce7}" +
      ".kdc-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,var(--dc-col," + thm.primary + ") 0%,color-mix(in srgb,var(--dc-col," + thm.primary + ") 72%,#ffffff) 100%);transition:width .35s ease}" +
      ".kdc-foot{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:10.8px;font-weight:600;color:#475569;position:relative;z-index:1}" +
      ".kdc-foot b{color:#0f172a;font-weight:700}" +
      ".kdc-zero-pill{display:inline-flex;align-items:center;gap:4px;padding:2px 9px;border-radius:999px;background:#dcfce7;color:#047857;border:1px solid #86efac;font-size:10.5px;font-weight:800}" +
      /* ===== การ์ด KPI 4 ใบโทนสีพาสเทลตามต้นแบบภาพที่ 2 ===== */
      ".kpi-container .kpi-card:nth-child(1){background:linear-gradient(145deg,#fff1f2 0%,#ffe4e6 100%) !important;border:1.5px solid #fecdd3 !important;color:#881337 !important}" +
      ".kpi-container .kpi-card:nth-child(1) .kpi-title,.kpi-container .kpi-card:nth-child(1) .kpi-sub{color:#9f1239 !important}" +
      ".kpi-container .kpi-card:nth-child(1) .kpi-value{color:#be123c !important}" +
      ".kpi-container .kpi-card:nth-child(2){background:linear-gradient(145deg,#ecfdf5 0%,#d1fae5 100%) !important;border:1.5px solid #a7f3d0 !important;color:#065f46 !important}" +
      ".kpi-container .kpi-card:nth-child(2) .kpi-title,.kpi-container .kpi-card:nth-child(2) .kpi-sub{color:#047857 !important}" +
      ".kpi-container .kpi-card:nth-child(2) .kpi-value{color:#059669 !important}" +
      ".kpi-container .kpi-card:nth-child(3){background:linear-gradient(145deg,#f0f9ff 0%,#e0f2fe 100%) !important;border:1.5px solid #bae6fd !important;color:#0c4a6e !important}" +
      ".kpi-container .kpi-card:nth-child(3) .kpi-title,.kpi-container .kpi-card:nth-child(3) .kpi-sub{color:#0369a1 !important}" +
      ".kpi-container .kpi-card:nth-child(3) .kpi-value{color:#0284c7 !important}" +
      ".kpi-container .kpi-card:nth-child(4){background:linear-gradient(145deg,#fffbeb 0%,#fef3c7 100%) !important;border:1.5px solid #fde68a !important;color:#78350f !important}" +
      ".kpi-container .kpi-card:nth-child(4) .kpi-title,.kpi-container .kpi-card:nth-child(4) .kpi-sub{color:#b45309 !important}" +
      ".kpi-container .kpi-card:nth-child(4) .kpi-value{color:#d97706 !important}" +
      ".kls-kpi-mini-bar{display:flex;height:6px;width:100%;border-radius:999px;overflow:hidden;background:rgba(255,255,255,.75);margin:5px 0 4px;border:1px solid rgba(15,23,42,.06)}" +
      ".kls-kpi-pill{display:inline-flex;align-items:center;gap:4px;padding:2px 9px;border-radius:999px;font-size:10.5px;font-weight:700;margin-top:4px}" +
      ".kls-kpi-pill.safe{background:#059669;color:#ffffff}.kls-kpi-pill.warn{background:#e11d48;color:#ffffff}.kls-kpi-pill.yoy{background:rgba(255,255,255,.85);color:#881337;border:1px solid #fda4af}" +
      "#districtGrid,#gapGrid{display:grid !important;grid-template-columns:repeat(6,minmax(0,1fr)) !important;gap:10px !important;align-items:stretch !important}" +
      "#gapGrid.single-card-grid{grid-template-columns:minmax(260px,360px) !important}" +
      "@media (max-width:1180px){#vpdPills,#extraPills{grid-template-columns:repeat(3,minmax(0,1fr)) !important}#vpdPills > .kls-dis-card.is-all{grid-column:1 / -1 !important}.kdc-all-mid{padding-right:54px !important}#districtGrid,#gapGrid{grid-template-columns:repeat(3,minmax(0,1fr)) !important}}" +
      "#districtGrid.district-grid .district-card.kls-dc-v2{display:flex !important;flex-direction:column !important;align-items:stretch !important;justify-content:space-between !important;gap:6px !important;padding:10px 12px !important;height:auto !important;min-height:80px !important;border-radius:14px !important;box-sizing:border-box !important}" +
      "#districtGrid.district-grid .district-card.kls-dc-v2.active{background:linear-gradient(135deg," + thm.deep + "," + thm.primary + ") !important;border-color:transparent !important;color:#fff !important}" +
      "#districtGrid.district-grid .district-card.kls-dc-v2.active .dc-name,#districtGrid.district-grid .district-card.kls-dc-v2.active .kls-dc-mid,#districtGrid.district-grid .district-card.kls-dc-v2.active .kls-dc-rate,#districtGrid.district-grid .district-card.kls-dc-v2.active small{color:#ffffff !important}" +
      "#districtGrid.district-grid .district-card.kls-dc-v2.active .kls-dc-tam{background:rgba(255,255,255,.22) !important;color:#fff !important;border-color:rgba(255,255,255,.38) !important}" +
      ".kls-dc-top{display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%}.kls-dc-top .dc-name{font-weight:700 !important;font-size:13px !important;color:#0f172a;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important;min-width:0 !important}.kls-dc-top .dc-pct{font-size:11.2px !important;font-weight:700 !important;padding:2px 8px !important;border-radius:999px !important;white-space:nowrap !important;flex-shrink:0 !important}" +
      ".kls-dc-mid{display:flex;align-items:center;justify-content:space-between;gap:4px;font-size:11px;color:#334155;font-weight:600;white-space:nowrap !important}.kls-dc-rate{color:#0f172a;font-weight:700}.kls-dc-tam{font-size:10.2px;color:#475569;background:rgba(255,255,255,.8);padding:1px 6px;border-radius:999px;border:1px solid rgba(148,163,184,.3)}" +
      ".kls-dc-bar{height:4.5px;width:100%;background:rgba(148,163,184,.2);border-radius:999px;overflow:hidden}.kls-dc-fill{height:100%;border-radius:999px}" +
      "#gapGrid .gap-chip.kls-gc-v3{display:flex !important;flex-direction:column !important;align-items:stretch !important;justify-content:space-between !important;gap:6px !important;padding:10px 12px !important;border-radius:14px !important;border-width:1.5px !important;border-style:solid !important;border-left-width:4.5px !important;cursor:pointer !important;min-height:88px !important;box-sizing:border-box !important}" +
      ".kls-gc-tier-crit{background:linear-gradient(180deg,#fff1f2,#ffe4e6) !important;border-color:#fda4af !important;border-left-color:#e11d48 !important}.kls-gc-tier-warn{background:linear-gradient(180deg,#fffbeb,#fef3c7) !important;border-color:#fcd34d !important;border-left-color:#d97706 !important}.kls-gc-tier-low{background:linear-gradient(180deg,#ecfdf5,#d1fae5) !important;border-color:#86efac !important;border-left-color:#059669 !important}.kls-gc-tier-zero{background:linear-gradient(180deg,#f8fafc,#f1f5f9) !important;border-color:#cbd5e1 !important;border-left-color:#64748b !important}" +
      ".kls-gc-row1,.kls-gc-row2{display:flex;align-items:center;justify-content:space-between;gap:5px;width:100%;white-space:nowrap !important}.kls-gc-dist{font-size:13.2px;font-weight:700;color:#0f172a;overflow:hidden;text-overflow:ellipsis;min-width:0}.kls-gc-yoy{font-size:10px;font-weight:700;padding:1.5px 6px;border-radius:999px;flex-shrink:0}.kls-gc-yoy.up{background:#fee2e2;color:#be123c}.kls-gc-yoy.down{background:#dcfce7;color:#047857}.kls-gc-yoy.flat{background:#e2e8f0;color:#475569}" +
      ".kls-gc-cases{font-size:13px;font-weight:700;color:#1e293b}.kls-gc-rate{font-size:11px;font-weight:600;color:#475569}.kls-gc-pill{width:100%;text-align:center;padding:3.5px 6px;border-radius:999px;font-size:11px;font-weight:700;white-space:nowrap !important;overflow:hidden;text-overflow:ellipsis}" +
      ".kls-gc-tier-crit .kls-gc-pill{background:#e11d48;color:#fff}.kls-gc-tier-warn .kls-gc-pill{background:#d97706;color:#fff}.kls-gc-tier-low .kls-gc-pill{background:#059669;color:#fff}.kls-gc-tier-zero .kls-gc-pill{background:#e2e8f0;color:#334155}" +
      ".kls-ev-sev-wrap{display:flex;flex-direction:column;gap:6px;width:100%;padding-top:4px}.kls-ev-sev-bar{display:flex;height:8px;width:100%;border-radius:999px;overflow:hidden;background:#e2e8f0}.kls-ev-sev-ipd{background:linear-gradient(90deg,#e11d48,#f43f5e);height:100%}.kls-ev-sev-opd{background:linear-gradient(90deg,#0ea5e9,#38bdf8);height:100%}.kls-ev-sev-chips{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:space-between;font-size:11px;font-weight:600;color:#334155}" +
      "#vpdExecPosterCapture{background:linear-gradient(165deg,#ffffff 0%," + thm.soft + " 100%) !important;border:2px solid " + thm.border + " !important;border-radius:20px !important;padding:20px !important}#vpdExecModal .vpd-modal-head{background:linear-gradient(125deg," + thm.deep + " 0%," + thm.dark + " 58%," + thm.primary + " 100%) !important}" +
      ".vph-click-trigger{cursor:pointer !important}.vph-more-btn{display:inline-flex;align-items:center;justify-content:center;gap:4px;padding:4px 11px;border-radius:999px;font-size:11.5px;font-weight:700;background:linear-gradient(135deg," + thm.primary + "," + thm.dark + ");color:#fff !important;border:none;cursor:pointer;font-family:inherit}" +
      ".kls-ex-backdrop{position:fixed;inset:0;background:rgba(15,23,42,.52);backdrop-filter:blur(4px);z-index:9998;display:none;align-items:center;justify-content:center;padding:14px}.kls-ex-backdrop.open{display:flex}" +
      ".kls-ex-modal{background:#fff;border-radius:22px;max-width:880px;width:100%;max-height:88vh;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 24px 64px rgba(15,23,42,.28);border:2px solid #e2e8f0}" +
      ".kls-ex-head{padding:15px 20px;color:#fff;display:flex;align-items:flex-start;justify-content:space-between;gap:12px;background:linear-gradient(135deg," + thm.dark + "," + thm.primary + ")}.kls-ex-head h3{margin:0;font-size:16.5px;font-weight:700}.kls-ex-head p{margin:3px 0 0;font-size:12px;opacity:.92}.kls-ex-close{background:rgba(255,255,255,.22);border:none;color:#fff;width:32px;height:32px;border-radius:999px;font-size:16px;cursor:pointer;flex-shrink:0}" +
      ".kls-ex-kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding:10px 18px;background:#fff;border-bottom:1px solid #e2e8f0}.kls-ex-kpi{background:#f8fafc;border:1.5px solid #e2e8f0;border-radius:12px;padding:8px 11px}.kls-ex-kpi .k{font-size:11px;font-weight:600;color:#64748b}.kls-ex-kpi .v{font-size:15px;font-weight:800;color:#0f172a}.kls-ex-kpi .s{font-size:10.5px;color:#475569;font-weight:600}" +
      ".kls-ex-bar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:10px 18px;background:#f8fafc;border-bottom:1px solid #e2e8f0}.kls-ex-input{padding:6px 12px;border-radius:999px;border:1.5px solid #cbd5e1;font-family:inherit;font-size:12.5px;background:#fff}.kls-ex-chips{display:flex;flex-wrap:wrap;gap:5px;width:100%}" +
      ".kls-ex-body{padding:14px 18px;overflow-y:auto;display:flex;flex-direction:column;gap:8px}.kls-ex-row{display:grid;grid-template-columns:54px 1.6fr auto auto;align-items:center;gap:10px;padding:10px 13px;border-radius:14px;background:#f8fafc;border:1px solid #e2e8f0}.kls-ex-rank{min-width:44px;height:30px;padding:0 6px;border-radius:999px;background:#fee2e2;color:#be123c;font-weight:700;font-size:11.5px;display:flex;align-items:center;justify-content:center;white-space:nowrap}.kls-ex-act{border:none;border-radius:999px;padding:5px 11px;font-size:11.5px;font-weight:700;cursor:pointer;font-family:inherit;background:#0f172a;color:#fff;white-space:nowrap}.kls-ex-act.line{background:#06c755}" +
      ".kls-mob-sort-bar{display:none}" +
      "@media (max-width:768px){" +
        "#vpdPills,#extraPills,#districtGrid,#gapGrid{grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:8px !important}" +
        "#vpdPills > .kls-dis-card.is-all{grid-column:1 / -1 !important;min-height:112px !important;padding:12px 13px !important;gap:8px !important}" +
        ".kdc-all-top,.kls-dis-card.is-all.span-1 .kdc-all-top{flex-direction:column !important;align-items:stretch !important;gap:7px !important}" +
        ".kdc-all-right,.kls-dis-card.is-all.span-1 .kdc-all-right{flex-direction:row !important;align-items:center !important;justify-content:space-between !important;width:100% !important}" +
        ".kls-dis-card.is-all.span-1 .kdc-stack-dots{flex-direction:row !important;flex-wrap:wrap !important;gap:4px 8px !important}" +
        ".kdc-all-tag{white-space:nowrap !important;font-size:10px !important}" +
        ".kdc-all-mid{padding-right:42px !important}.kdc-all-mascot{width:42px !important;height:42px !important;right:4px !important;bottom:2px !important}" +
        "#gapGrid.single-card-grid{grid-template-columns:1fr !important}" +
        ".kpi-container{display:grid !important;grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:8px !important}" +
        ".kpi-container .kpi-card,.kpi-container .kpi-card.kpi-hero,.kpi-container .kpi-card:last-child{grid-column:auto !important;order:0 !important;padding:12px 10px !important;min-height:92px !important;border-radius:15px !important}" +
        ".kpi-container .kpi-card .kpi-value,.kpi-container .kpi-card.kpi-hero .kpi-value{font-size:20px !important;line-height:1.2 !important}" +
        ".kpi-container .kpi-card .kpi-title{font-size:11.2px !important}" +
        ".kpi-container .kpi-card .kpi-sub{font-size:10px !important}" +
        ".kls-subdis-toolbar{flex-direction:column;align-items:stretch;gap:7px}" +
        ".kls-subdis-tleft{justify-content:flex-start;width:100%;gap:6px}" +
        ".kls-subdis-badge{font-size:11.4px;padding:5px 11px}" +
        ".kls-subdis-mascot-chip{font-size:10.4px;padding:2px 9px 2px 4px}.kls-subdis-mascot-chip img{width:22px;height:22px}" +
        ".kls-subdis-ctrls{display:grid;grid-template-columns:1fr 1fr;gap:5px;width:100%}" +
        ".kls-subdis-btn{justify-content:center;padding:6px 6px;font-size:10.6px;white-space:nowrap}" +
        "#klsSubToggle{grid-column:1 / -1}" +
        ".kdc-all-title{font-size:13.2px;white-space:normal !important}.kdc-all-cases{font-size:19px !important}" +
        ".kls-dis-card:not(.is-all){padding:10px 10px !important;gap:6px !important;border-radius:15px !important;min-height:130px !important}" +
        ".kdc-top{position:relative !important;flex-direction:column !important;align-items:stretch !important;gap:5px !important}" +
        ".kdc-tleft{flex-direction:column !important;align-items:flex-start !important;gap:5px !important;width:100% !important}" +
        ".kdc-rank{position:absolute !important;top:0 !important;right:0 !important;font-size:9.5px !important;padding:1.5px 6px !important}" +
        ".kdc-ico{width:30px !important;height:30px !important;border-radius:10px !important;font-size:16px !important}" +
        ".kdc-name{font-size:11.8px !important;line-height:1.25 !important;width:100% !important}" +
        ".kdc-mid{flex-direction:row;align-items:center;justify-content:space-between;gap:4px}" +
        ".kdc-bigval{font-size:16.5px !important}.kdc-bigval small{font-size:10px !important}.kdc-rate{font-size:9.3px !important;padding:1.5px 5.5px !important}" +
        ".kdc-foot{font-size:9.8px !important;white-space:nowrap !important}.kdc-foot .kdc-go{display:none !important}" +
        ".kdc-zero-pill{font-size:9.5px !important;padding:1.5px 6.5px !important}" +
        ".district-grid-overview .district-card{height:auto !important;min-height:50px !important;flex-wrap:wrap !important;padding:9px 12px !important;gap:6px !important}" +
        "#districtGrid.district-grid .district-card.kls-dc-v2{padding:8px 9px !important;min-height:70px !important;gap:5px !important}.kls-dc-top .dc-name{font-size:12px !important}.kls-dc-top .dc-pct{font-size:10.5px !important;padding:2px 6px !important}.kls-dc-mid{font-size:10px !important}" +
        "#gapGrid .gap-chip.kls-gc-v3{padding:8px 9px !important;min-height:80px !important}.kls-gc-dist{font-size:12px !important}.kls-gc-cases{font-size:11.8px !important}.kls-gc-rate,.kls-gc-pill{font-size:10px !important}" +
        ".vph-header,.vph-card-head{flex-direction:column !important;align-items:flex-start !important;gap:5px !important}.vph-badge{white-space:normal !important;max-width:100% !important}.vph-more-btn{width:100% !important;padding:7.5px 10px !important;margin-top:4px !important}" +
        ".vpd-card-head-row{flex-direction:column !important;align-items:stretch !important;gap:6px !important}" +
        ".vpd-seg-toggle{width:100% !important;display:grid !important;grid-template-columns:1fr 1fr !important}" +
        ".vpd-seg-btn{width:100% !important;text-align:center !important;padding:6px 8px !important;font-size:11.5px !important}" +
        ".vpd-donut-body{display:grid !important;grid-template-columns:116px minmax(0,1fr) !important;gap:12px !important;align-items:center !important}" +
        ".vpd-donut-canvas-wrap{width:112px !important;height:112px !important}.vpd-donut-center strong{font-size:15.5px !important}.vpd-donut-center span{font-size:9.8px !important}" +
        ".vpd-dl-row{padding:7px 9px !important;font-size:11.8px !important}" +
        ".kls-rm-group-chips{display:grid !important;grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:6px !important}" +
        ".kls-rm-chip{width:100% !important;justify-content:flex-start !important;overflow:hidden !important}" +
        ".map-mode-group{grid-template-columns:repeat(2,minmax(0,1fr)) !important}#medianAlertPill{display:block !important;width:100% !important;white-space:normal !important;text-align:center !important}" +
        ".kls-mob-sort-bar{display:grid !important;grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:6px !important;margin:0 0 10px !important}" +
        ".kls-mob-sort-btn{border:1.5px solid #cbd5e1;background:#f8fafc;color:#334155;border-radius:10px;padding:6px 8px;font-family:inherit;font-size:11.2px;font-weight:700;cursor:pointer;text-align:center}" +
        ".kls-mob-sort-btn.active{background:" + thm.primary + ";color:#ffffff;border-color:" + thm.primary + "}" +
        "#dataTable tr.mu{background:#ffffff !important;border:1.5px solid #e2e8f0 !important;border-left:4px solid " + thm.primary + " !important;border-radius:13px !important;margin-bottom:7px !important;padding:10px 11px !important;box-shadow:0 2px 6px rgba(15,23,42,.04) !important}" +
        "#dataTable tr.sr.show{display:grid !important;grid-template-columns:1fr auto auto !important;gap:5px 8px !important;background:#f8fafc !important;border:1px solid #e2e8f0 !important;border-radius:11px !important;margin:-3px 0 6px 10px !important;padding:8px 10px !important}" +
        "#dataTable tr.sr.show td:nth-child(2){grid-column:1 / -1 !important;grid-row:1 !important}" +
        "#dataTable tr.sr.show td:nth-child(4){grid-column:1 !important;grid-row:2 !important;justify-self:start !important}" +
        "#dataTable tr.sr.show td:nth-child(5){grid-column:2 !important;grid-row:2 !important}" +
        "#dataTable tr.sr.show td:nth-child(6){grid-column:3 !important;grid-row:2 !important;justify-self:end !important}" +
        ".tbl-vil-wrap{display:flex !important;flex-wrap:wrap !important;gap:5px !important;margin-top:5px !important;width:100% !important}" +
        ".tbl-vil-chip{padding:4px 9px !important;font-size:11px !important}" +
        "#vpdExecModal .vpd-modal-head > div:first-child{padding-right:38px !important}#vpdExecModal .vpd-modal-body{padding:8px !important}#vpdExecPosterCapture{padding:12px !important}.vpd-ev-card{padding:10px !important}.vpd-ev-map-box{height:205px !important}.vpd-ev-canvas-box{height:195px !important}" +
      "}" +
      "@media (max-width:640px){" +
        ".kls-ex-backdrop{padding:8px !important;align-items:flex-end !important}.kls-ex-modal{max-height:92dvh !important;border-radius:18px 18px 12px 12px !important}.kls-ex-kpis{grid-template-columns:1fr !important;gap:6px !important;padding:8px 12px !important}" +
        ".kls-ex-bar{padding:8px 12px !important}.kls-ex-input,.kls-ex-bar > .kls-ex-act.line{width:100% !important;text-align:center !important}" +
        ".kls-ex-row{grid-template-columns:42px minmax(0,1fr) auto !important;gap:7px 8px !important;padding:10px !important}" +
        ".kls-ex-row > :nth-child(1){grid-column:1 !important;grid-row:1 !important}.kls-ex-row > :nth-child(2){grid-column:2 / 4 !important;grid-row:1 !important;min-width:0 !important}.kls-ex-row > :nth-child(3){grid-column:1 / 3 !important;grid-row:2 !important;justify-self:start !important}.kls-ex-row > :nth-child(4){grid-column:3 !important;grid-row:2 !important;justify-self:end !important}" +
        ".vpd-vm-backdrop{padding:8px !important}.vpd-vm-kpis{gap:6px !important}.vpd-vm-kpi b{font-size:16px !important}#vpdVmMiniMap{height:185px !important}.vpd-vm-foot{display:grid !important;grid-template-columns:1fr 1fr !important;gap:6px !important}.vpd-vm-btn-map{grid-column:1 / -1 !important}" +
      "}" +
      "#dataTable thead th{position:sticky;top:0;z-index:2;background:linear-gradient(180deg," + thm.soft + " 0%,color-mix(in srgb," + thm.primary + " 14%,#ffffff) 100%) !important;color:" + thm.deep + " !important;font-size:11.5px !important;font-weight:800 !important;padding:8px 10px !important;border-bottom:2px solid color-mix(in srgb," + thm.primary + " 40%,#cbd5e1) !important;white-space:nowrap !important;letter-spacing:-0.01em}" +
      "#dataTable thead th.active{color:" + thm.dark + " !important;background:linear-gradient(180deg,color-mix(in srgb," + thm.primary + " 14%,#ffffff) 0%,color-mix(in srgb," + thm.primary + " 22%,#ffffff) 100%) !important}" +
      "#dataTable thead th .sort-icon{color:" + thm.primary + " !important;opacity:.75}" +
      ".vpd-quick-bar{background:#f8fafc !important;border:1px solid #e2e8f0 !important;border-radius:14px !important;padding:7px 10px !important;margin-bottom:10px !important;gap:8px !important;box-shadow:none !important}" +
      ".vpd-qf-group{background:#eef2f7 !important;padding:3px !important;border-radius:999px !important;gap:3px !important}" +
      ".vpd-qf-pill{border:none !important;background:transparent !important;color:#475569 !important;font-size:11.2px !important;font-weight:700 !important;padding:4.5px 11px !important;border-radius:999px !important;box-shadow:none !important;transition:all .15s ease !important}" +
      ".vpd-qf-pill:hover{background:rgba(255,255,255,.75) !important;color:#0f172a !important}" +
      ".vpd-qf-pill.active{background:linear-gradient(135deg," + thm.primary + " 0%," + thm.dark + " 100%) !important;color:#ffffff !important;box-shadow:0 3px 9px -2px color-mix(in srgb," + thm.primary + " 45%,transparent) !important}" +
      ".kls-qf-cnt{font-size:10px;font-weight:800;padding:0.5px 5.5px;border-radius:999px;background:rgba(15,23,42,.08);color:#334155;margin-left:3px;font-variant-numeric:tabular-nums}" +
      ".vpd-qf-pill.active .kls-qf-cnt{background:rgba(255,255,255,.26);color:#fff}" +
      ".vpd-qf-act{border:1px solid #dbe2ea !important;background:#ffffff !important;color:#334155 !important;font-size:11px !important;font-weight:700 !important;padding:4.5px 10px !important;border-radius:999px !important;box-shadow:0 1px 3px rgba(15,23,42,.04) !important}" +
      ".vpd-qf-act:hover{border-color:" + thm.primary + " !important;color:" + thm.dark + " !important}" +
      ".table-wrapper,.vpd-pastel-table-wrap{max-height:none !important;overflow-y:visible !important;overflow-x:auto !important;border-radius:14px !important;border:1px solid color-mix(in srgb," + thm.primary + " 20%,#e2e8f0) !important;box-shadow:0 4px 16px -8px rgba(15,23,42,.10) !important}" +
      "#dataTable.kls-heat-table{border-collapse:separate !important;border-spacing:0 !important;width:100% !important;background:#fff !important}" +
      "#dataTable.kls-heat-table tbody tr.mu{background:#ffffff !important;transition:background .12s ease !important}" +
      "#dataTable.kls-heat-table tbody tr.mu:nth-child(even of tr.mu){background:#fafcff !important}" +
      "#dataTable.kls-heat-table tbody tr.mu:hover{background:color-mix(in srgb," + thm.primary + " 8%,#ffffff) !important}" +
      "#dataTable.kls-heat-table tbody tr.mu.is-open{background:color-mix(in srgb," + thm.primary + " 9%,#ffffff) !important}" +
      "#dataTable.kls-heat-table tbody tr.mu td{padding:4.5px 9px !important;border-bottom:1px solid #eef2f6 !important;vertical-align:middle !important;font-size:12.4px !important;line-height:1.25 !important;height:35px !important;box-sizing:border-box !important}" +
      "#dataTable.kls-heat-table tbody tr.mu td:nth-child(1){width:36px !important;text-align:center !important;padding:4px 4px 4px 8px !important}" +
      "#dataTable.kls-heat-table .eb{width:21px !important;height:21px !important;min-width:21px !important;border-radius:6px !important;border:1px solid color-mix(in srgb," + thm.primary + " 35%,#cbd5e1) !important;background:" + thm.soft + " !important;color:" + thm.dark + " !important;font-size:13px !important;font-weight:800 !important;line-height:1 !important;display:inline-flex !important;align-items:center !important;justify-content:center !important;padding:0 !important;box-shadow:none !important;transition:all .14s ease !important}" +
      "#dataTable.kls-heat-table .eb:hover,#dataTable.kls-heat-table .eb.ex{background:" + thm.primary + " !important;color:#fff !important;border-color:" + thm.primary + " !important}" +
      ".kls-hc-dcell{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0;width:100%}" +
      ".kls-hc-dleft{display:inline-flex;align-items:center;gap:6px;min-width:0}" +
      ".kls-hc-rank{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:20px;padding:0 5px;border-radius:999px;font-size:10px;font-weight:800;font-variant-numeric:tabular-nums;background:#f1f5f9;color:#475569;flex-shrink:0}" +
      ".kls-hc-rank.r1{background:linear-gradient(135deg,#fef3c7,#fde68a);color:#92400e;border:1px solid #f59e0b55}" +
      ".kls-hc-rank.r2{background:linear-gradient(135deg,#f1f5f9,#e2e8f0);color:#334155;border:1px solid #94a3b855}" +
      ".kls-hc-rank.r3{background:linear-gradient(135deg,#ffedd5,#fed7aa);color:#9a3412;border:1px solid #fb923c55}" +
      ".kls-hc-dname{display:inline-flex;align-items:center;gap:4px;font-weight:700;color:" + thm.deep + ";font-size:12.6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:transparent;border:none;font-family:inherit;padding:2px 6px;margin:-2px 0;border-radius:7px;cursor:pointer;transition:all .14s ease;text-align:left;text-decoration:underline;text-decoration-style:dotted;text-decoration-color:color-mix(in srgb," + thm.primary + " 45%,transparent);text-underline-offset:3px}" +
      ".kls-hc-dname:hover{color:" + thm.primary + ";background:" + thm.soft + ";text-decoration-style:solid;text-decoration-color:" + thm.primary + "}" +
      ".kls-hc-dname:focus-visible{outline:2px solid " + thm.primary + ";outline-offset:1px}" +
      ".kls-hc-dname .kls-hc-hint{font-size:9.5px;opacity:.48;transition:opacity .14s ease}" +
      ".kls-hc-dname:hover .kls-hc-hint{opacity:1}" +
      ".kls-hc-tname{display:inline-flex;align-items:center;gap:4px;font-weight:700;color:" + thm.deep + ";font-size:11.8px;background:transparent;border:none;font-family:inherit;padding:1.5px 5px;margin:-1.5px 0;border-radius:6px;cursor:pointer;transition:all .14s ease;text-align:left;text-decoration:underline;text-decoration-style:dotted;text-decoration-color:color-mix(in srgb," + thm.primary + " 42%,transparent);text-underline-offset:2px}" +
      ".kls-hc-tname:hover{color:" + thm.primary + ";background:" + thm.soft + ";text-decoration-style:solid}" +
      ".kls-hc-tname .kls-hc-hint{font-size:9px;opacity:.45;transition:opacity .14s ease}" +
      ".kls-hc-tname:hover .kls-hc-hint{opacity:1}" +
      ".kls-hc-acts{display:inline-flex;align-items:center;gap:4px;flex-shrink:0;opacity:.76;transition:opacity .15s ease}" +
      "#dataTable.kls-heat-table tbody tr.mu:hover .kls-hc-acts{opacity:1}" +
      "#dataTable.kls-heat-table .tbl-map-jump,#dataTable.kls-heat-table .vpd-dist-line-btn{font-size:10px !important;font-weight:700 !important;padding:2px 6.5px !important;border-radius:999px !important;margin:0 !important;line-height:1.25 !important;white-space:nowrap !important;box-shadow:none !important;transition:all .14s ease !important}" +
      "#dataTable.kls-heat-table .tbl-map-jump{background:#f0f9ff !important;color:#0369a1 !important;border:1px solid #bae6fd !important}" +
      "#dataTable.kls-heat-table .tbl-map-jump:hover{background:#0284c7 !important;color:#fff !important;border-color:#0284c7 !important}" +
      "#dataTable.kls-heat-table .vpd-dist-line-btn{background:#f0fdf4 !important;color:#047857 !important;border:1px solid #bbf7d0 !important}" +
      "#dataTable.kls-heat-table .vpd-dist-line-btn:hover{background:#059669 !important;color:#fff !important;border-color:#059669 !important}" +
      ".kls-hc-tbox{display:inline-flex;align-items:center;gap:6px;white-space:nowrap;font-variant-numeric:tabular-nums;font-weight:600;color:#334155;font-size:11.8px}" +
      ".kls-hc-tbar{width:34px;height:5px;border-radius:999px;background:#e2e8f0;overflow:hidden;display:inline-block;flex-shrink:0}" +
      ".kls-hc-tbar i{display:block;height:100%;border-radius:999px}" +
      "#dataTable.kls-heat-table tbody tr.mu td.kls-heat-cell{text-align:right !important;font-variant-numeric:tabular-nums !important;font-weight:800 !important;border-left:1px solid #f1f5f9 !important;padding:4px 10px !important;position:relative !important}" +
      ".kls-heat-num{font-size:12.6px;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-0.01em}" +
      ".kls-heat-num small{font-size:10px;font-weight:600;opacity:.75;margin-left:2px}" +
      ".kls-heat-rwrap{display:flex;flex-direction:column;align-items:flex-end;gap:2px;width:100%}" +
      ".kls-heat-rbar{width:100%;max-width:96px;height:3.5px;border-radius:999px;background:rgba(15,23,42,.08);overflow:hidden}" +
      ".kls-heat-rbar i{display:block;height:100%;border-radius:999px}" +
      ".kls-heat-share{display:inline-flex;align-items:center;justify-content:flex-end;gap:5px;font-variant-numeric:tabular-nums;font-size:11.6px;font-weight:700;color:#334155;width:100%}" +
      ".kls-heat-sbar{width:32px;height:4px;border-radius:999px;background:#e2e8f0;overflow:hidden;flex-shrink:0}" +
      ".kls-heat-sbar i{display:block;height:100%;border-radius:999px;background:" + thm.primary + "}" +
      ".kls-heat-dzero{color:#cbd5e1;font-weight:700;font-size:12px}" +
      ".kls-heat-dalert{display:inline-flex;align-items:center;gap:3px;padding:1.5px 7px;border-radius:999px;background:#ffe4e6;color:#be123c;border:1px solid #fda4af;font-size:11px;font-weight:800;font-variant-numeric:tabular-nums}" +
      ".kls-heat-zero-pill{display:inline-flex;align-items:center;gap:3px;padding:1.5px 7px;border-radius:999px;background:#dcfce7;color:#047857;border:1px solid #86efac;font-size:10.5px;font-weight:700}" +
      "#dataTable.kls-heat-table tbody tr.sr.show td{padding:4.5px 9px !important;font-size:11.5px !important;background:color-mix(in srgb," + thm.primary + " 3.5%,#ffffff) !important;border-bottom:1px dashed #e2e8f0 !important}" +
      "#dataTable.kls-heat-table tfoot td{background:linear-gradient(180deg," + thm.soft + " 0%,color-mix(in srgb," + thm.primary + " 12%,#ffffff) 100%) !important;border-top:2px solid color-mix(in srgb," + thm.primary + " 40%,#cbd5e1) !important;padding:7px 10px !important;font-size:12px !important;font-weight:800 !important;color:" + thm.deep + " !important;font-variant-numeric:tabular-nums !important;white-space:nowrap !important}" +
      "#dataTable.kls-heat-table thead th:nth-child(4),#dataTable.kls-heat-table thead th:nth-child(5),#dataTable.kls-heat-table thead th:nth-child(6),#dataTable.kls-heat-table thead th:nth-child(7),#dataTable.kls-heat-table tfoot td:nth-child(4),#dataTable.kls-heat-table tfoot td:nth-child(5),#dataTable.kls-heat-table tfoot td:nth-child(6),#dataTable.kls-heat-table tfoot td:nth-child(7){text-align:right !important}" +
      "#dataTable.kls-heat-table thead th:nth-child(7),#dataTable.kls-heat-table tbody tr.mu td:nth-child(7),#dataTable.kls-heat-table tfoot td:nth-child(7){text-align:center !important}" +
      "#dataTable.kls-heat-table tbody tr.vpd-filter-hidden{display:none !important}" +
      "@media (max-width:768px){" +
        "#dataTable.kls-heat-table thead{display:none !important}" +
        "#dataTable.kls-heat-table tfoot{display:none !important}" +
        "#dataTable.kls-heat-table tbody tr.mu td{height:auto !important;padding:2px 0 !important;border-bottom:none !important;border-left:none !important;background:transparent !important}" +
        "#dataTable.kls-heat-table tbody tr.mu td.kls-heat-cell{text-align:left !important;border-radius:8px !important;padding:3px 7px !important}" +
        ".kls-hc-dcell{flex-wrap:wrap;gap:5px}" +
        ".kls-hc-acts{opacity:1 !important}" +
        ".kls-heat-rwrap{align-items:flex-start !important}" +
        ".vpd-qf-group{border-radius:14px !important;flex-wrap:wrap !important;width:100% !important}" +
      "}" +
      "@media (max-width:340px){#vpdPills,#districtGrid,#gapGrid{grid-template-columns:1fr !important}}" +
      "#klsExecPrintSheet{display:none}" +
      "@media print{@page{size:A4 portrait;margin:7mm 8mm}*{-webkit-print-color-adjust:exact !important;print-color-adjust:exact !important}html,body.printing-kls-exec{background:#fff !important;margin:0 !important;padding:0 !important;height:auto !important;overflow:visible !important}body.printing-kls-exec::before,body.printing-kls-exec > *:not(#klsExecPrintSheet){display:none !important}body.printing-kls-exec > #klsExecPrintSheet{display:flex !important;flex-direction:column;gap:8px;width:100%;font-family:'Prompt',sans-serif;color:#0f172a}.kpr-banner{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 16px;border-radius:14px;color:#fff !important;background:linear-gradient(125deg," + thm.deep + "," + thm.primary + ") !important}.kpr-banner-left{display:flex;align-items:center;gap:10px}.kpr-mark{background:rgba(255,255,255,.2);border:1.5px solid rgba(255,255,255,.45);border-radius:10px;padding:5px 10px;font-size:14px;font-weight:800;color:#fff}.kpr-title{font-size:15px;font-weight:800;margin:0;color:#fff}.kpr-sub{font-size:10px;opacity:.95;color:#fff}.kpr-org{text-align:right;font-size:10px;font-weight:700;background:rgba(255,255,255,.16);padding:6px 10px;border-radius:10px}.kpr-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.kpr-kpi{border-radius:12px;padding:8px 10px;border:1.5px solid #e2e8f0;display:flex;flex-direction:column}.kpr-kpi.c1{background:#fff1f2;border-color:#fda4af}.kpr-kpi.c2{background:#fffbeb;border-color:#fcd34d}.kpr-kpi.c3{background:#f0f9ff;border-color:#7dd3fc}.kpr-kpi.c4{background:#ecfdf5;border-color:#6ee7b7}.kpr-kpi .lbl{font-size:10px;font-weight:700;color:#475569}.kpr-kpi .val{font-size:17px;font-weight:800;color:#0f172a}.kpr-kpi .meta{font-size:9.5px;color:#334155}.kpr-charts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.kpr-chart-card{border:1.5px solid " + thm.border + ";border-radius:12px;padding:8px 10px;background:#fff;page-break-inside:avoid}.kpr-ch-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:4px}.kpr-ch-title{font-size:11px;font-weight:700;color:" + thm.deep + "}.kpr-ch-badge{font-size:9.5px;font-weight:700;padding:2px 8px;border-radius:999px;background:" + thm.soft + ";color:" + thm.dark + "}.kpr-img-wrap{height:150px;width:100%;display:flex;align-items:center;justify-content:center}.kpr-img-wrap img{max-width:100%;max-height:100%;object-fit:contain}.kpr-bottom{display:grid;grid-template-columns:1.05fr .95fr;gap:8px}.kpr-box{border:1.5px solid #cbd5e1;border-radius:12px;padding:9px 11px;background:#f8fafc}.kpr-box h4{margin:0 0 5px;font-size:11px;font-weight:800;color:" + thm.deep + "}.kpr-tbl{width:100%;border-collapse:collapse;font-size:10px}.kpr-tbl th,.kpr-tbl td{padding:3px 4px;border-bottom:1px dashed #e2e8f0}.kpr-list{margin:0;padding-left:14px;font-size:10px;line-height:1.45}.kpr-foot{display:flex;justify-content:space-between;padding-top:5px;border-top:1.5px dashed " + thm.border + ";font-size:9.5px;color:#475569}}";
    document.head.appendChild(st);
  }

  const DEFAULT_VPD_VAC_MAP = { "all_vpd": "mmr2", "Measles": "mmr2", "Measles with complication": "mmr2", "Mumps": "mmr2", "Rubella,  Rubella without complication": "mmr", "Congenital rubella syndrome": "mmr", "Pertussis": "dtp4", "Diphtheria": "dtp4", "Tetanus": "dtp4", "Neonatal Tetanus": "dtp4", "Poliomyelitis": "opv4", "Japanese B encephalitis, J.E.": "je2", "Acute hepatitis B Virus": "hbv3", "Influenza, (Flu)": "flu" };
  const WEEK_MONTH_TH = ["ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.","ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."];
  const weekApproxMonth = w => WEEK_MONTH_TH[Math.min(11, Math.max(0, Math.floor((w - 1) / 4.345)))];
  const getTotPop = () => Object.values(KALASIN_POP || {}).reduce((s, v) => s + Number(v || 0), 0) || 957901;

  // ===== [ภาพที่ 3] แผงการ์ดเลือกชนิดโรคย่อยพร้อมหลอดสัดส่วนรวม (Stacked Bar) และอีโมจิเฉพาะโรค =====
  let subDisSortMode = "desc"; // desc | asc | alpha
  let subDisCollapsed = false;

  function renderSubDiseaseDataCards(){
    const yd = (yearObj() && yearObj().diseases) || {};
    const totPop = getTotPop(), scopePop = selectedDistrict === "ทั้งหมด" ? totPop : (Number((KALASIN_POP && KALASIN_POP[selectedDistrict]) || 53332));
    const getDisCases = dk => {
      const obj = yd[dk]; if (!obj) return 0;
      return selectedDistrict === "ทั้งหมด" ? Number(obj.cases || 0) : Number(obj.districts?.[selectedDistrict]?.cases || 0);
    };
    const allCases = getDisCases("all_vpd"), allRate = scopePop > 0 ? (allCases / scopePop * 100000) : 0;
    const mainKeys = Object.keys(yd).filter(k => k !== "all_vpd" && !(cfg.extraDiseases || []).includes(k));
    const maxSub = Math.max(1, ...mainKeys.map(getDisCases));

    const byDesc = [...mainKeys].sort((a, b) => getDisCases(b) - getDisCases(a));
    if (subDisSortMode === "desc") mainKeys.sort((a, b) => getDisCases(b) - getDisCases(a));
    else if (subDisSortMode === "asc") mainKeys.sort((a, b) => getDisCases(a) - getDisCases(b));
    else mainKeys.sort((a, b) => ((DISEASE_META[a]?.short || a)).localeCompare((DISEASE_META[b]?.short || b), "th"));

    const box = document.getElementById("vpdPills");
    if (box) {
      let tb = document.getElementById("klsSubDisToolbar");
      if (!tb) {
        tb = document.createElement("div");
        tb.id = "klsSubDisToolbar";
        tb.className = "kls-subdis-toolbar";
        box.parentElement.insertBefore(tb, box);
      }
      const sortLbl = subDisSortMode === "desc" ? "⇅ เรียงผู้ป่วยมาก → น้อย" : (subDisSortMode === "asc" ? "⇅ เรียงผู้ป่วยน้อย → มาก" : "🔤 เรียงชื่อ ก → ฮ");
      tb.innerHTML =
        `<div class="kls-subdis-tleft">` +
          `<span class="kls-subdis-badge">${cfg.icon || "🦠"} เลือกชนิดโรคย่อยใน${cfg.shortTitle || cfg.title}</span>` +
          `<span class="kls-subdis-mascot-chip"><img src="assets/mascot-vial.png" alt="" width="24" height="27" decoding="async" onerror="this.style.display='none'">คลิกการ์ดเพื่อกรองข้อมูลด้านล่างค่ะ ✨</span>` +
        `</div>` +
        `<div class="kls-subdis-ctrls">` +
          `<button type="button" class="kls-subdis-btn${subDisSortMode !== "alpha" ? " hot" : ""}" id="klsSubSortHot">🔥 เรียงตามยอดป่วยจริง</button>` +
          `<button type="button" class="kls-subdis-btn" id="klsSubSortDir">${sortLbl}</button>` +
          `<button type="button" class="kls-subdis-btn" id="klsSubToggle">${subDisCollapsed ? `📲 แสดงครบ ${mainKeys.length} โรค ▼` : "⊟ แสดงผลแบบย่อ"}</button>` +
        `</div>`;
      tb.querySelector("#klsSubSortHot").onclick = () => { subDisSortMode = "desc"; subDisCollapsed = false; renderSubDiseaseDataCards(); };
      tb.querySelector("#klsSubSortDir").onclick = () => { subDisSortMode = subDisSortMode === "desc" ? "asc" : (subDisSortMode === "asc" ? "alpha" : "desc"); subDisCollapsed = false; renderSubDiseaseDataCards(); };
      tb.querySelector("#klsSubToggle").onclick = () => { subDisCollapsed = !subDisCollapsed; renderSubDiseaseDataCards(); };

      // คำนวณกริด 4/5 คอลัมน์อัจฉริยะให้เต็มแถว 100% ไม่เหลือช่องว่าง
      const nSub = mainKeys.length;
      const gridSpec = ({
        1: [2, 1], 2: [3, 1], 3: [4, 1], 4: [5, 1], 5: [5, 5],
        6: [4, 2], 7: [4, 1], 8: [5, 2], 9: [5, 1], 10: [4, 2],
        11: [4, 1], 12: [5, 3]
      })[nSub] || [5, ((5 - (nSub % 5)) % 5) || 5];
      box.style.setProperty("--sub-cols", String(gridSpec[0]));
      box.style.setProperty("--all-span", String(gridSpec[1]));
      box.classList.toggle("collapsed-subdis", subDisCollapsed);
      box.innerHTML = "";

      // ชุดสีพาสเทลแยกโทนชัดประจำการ์ด (ใบแรกอิงสีกลุ่ม ถัดไปแยกสีชัดเจนเพื่อสแกนง่าย)
      const baseDistinct = [thm.primary, "#0891b2", "#7c3aed", "#d97706", "#db2777", "#059669", "#ea580c", "#4f46e5", "#0284c7", "#ca8a04", "#e11d48", "#0d9488"];
      const segColors = baseDistinct.filter((c, i, a) => i === 0 || c.toLowerCase() !== a[0].toLowerCase());
      const activeTop = byDesc.filter(k => getDisCases(k) > 0);
      const totSum = Math.max(1, allCases);
      const segHtml = activeTop.length
        ? activeTop.map((k, idx) => `<div class="kdc-stack-seg" style="width:${Math.max(2, (getDisCases(k) / totSum * 100)).toFixed(1)}%;background:${segColors[idx % segColors.length]}"></div>`).join("")
        : `<div class="kdc-stack-seg" style="width:100%;background:#10b981"></div>`;
      const legendMax = gridSpec[1] === 1 ? 2 : 4;
      const legendDotsHtml = activeTop.length
        ? activeTop.slice(0, legendMax).map((k, idx) => `<span class="kdc-sdot"><i style="background:${segColors[idx % segColors.length]}"></i>${(DISEASE_META[k]?.short || k)} <b>${(getDisCases(k) / totSum * 100).toFixed(1)}%</b></span>`).join("")
        : `<span class="kdc-sdot">🌿 ไม่พบรายงานผู้ป่วยในทุกโรคย่อย</span>`;

      const allBtn = document.createElement("button");
      allBtn.type = "button";
      allBtn.className = "kls-dis-card is-all" + (gridSpec[1] === 1 ? " span-1" : "") + (selectedDisease === "all_vpd" ? " active" : "");
      const allTagTxt = gridSpec[1] === 1
        ? (selectedDisease === "all_vpd" ? `✓ กำลังดู · ${activeTop.length}/${mainKeys.length} โรค` : `📊 พบ ${activeTop.length}/${mainKeys.length} โรค`)
        : (selectedDisease === "all_vpd" ? `✓ กำลังดูรวม · พบผู้ป่วย ${activeTop.length}/${mainKeys.length} โรค` : `📊 พบผู้ป่วย ${activeTop.length}/${mainKeys.length} โรค`);
      allBtn.innerHTML =
        `<div class="kdc-all-top">` +
          `<div class="kdc-all-left"><span class="kdc-all-ico">${cfg.icon || "📊"}</span><div style="min-width:0"><div class="kdc-all-title">${(DISEASE_META["all_vpd"] && DISEASE_META["all_vpd"].short) || cfg.allLabel}</div><span class="kdc-all-tag">${allTagTxt}</span></div></div>` +
          `<div class="kdc-all-right"><span class="kdc-all-cases">${allCases.toLocaleString()}<small>ราย</small></span><span class="kdc-all-rate">อัตรา <b>${allRate.toFixed(1)}</b> /แสน</span></div>` +
        `</div>` +
        `<div class="kdc-all-mid">` +
          `<div class="kdc-stack-bar">${segHtml}</div>` +
          `<div class="kdc-stack-dots">${legendDotsHtml}</div>` +
        `</div>` +
        `<img src="assets/mascot-nurse.png" alt="" class="kdc-all-mascot" width="54" height="89" decoding="async" onerror="this.style.display='none'">`;
      allBtn.onclick = () => selectDisease("all_vpd");
      box.appendChild(allBtn);

      // การ์ดโรคย่อยแต่ละใบ (Soft Pastel Tint 4/5 คอลัมน์ ~2:1)
      mainKeys.forEach((dk, idx) => {
        const c = getDisCases(dk), rate = scopePop > 0 ? (c / scopePop * 100000) : 0;
        const nm = (DISEASE_META[dk] && DISEASE_META[dk].short) || dk;
        const emo = resolveDisEmoji(dk, nm);
        const rankIdx = byDesc.indexOf(dk);
        const col = c > 0 ? segColors[rankIdx % segColors.length] : "#10b981";
        const barW = c > 0 ? Math.max(7, Math.round(c / maxSub * 100)) : 0;
        const sharePct = allCases > 0 ? (c / allCases * 100).toFixed(1) : "0.0";
        const isAct = dk === selectedDisease;
        const medal = rankIdx === 0 ? "🥇 #1" : (rankIdx === 1 ? "🥈 #2" : (rankIdx === 2 ? "🥉 #3" : `#${rankIdx + 1}`));
        const rankBadge = c > 0
          ? `<span class="kdc-rank${rankIdx < 3 ? " is-top" : ""}">${medal}</span>`
          : `<span class="kdc-rank is-zero">🌿 ปลอดโรค</span>`;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "kls-dis-card" + (isAct ? " active" : "") + (c === 0 ? " zero-case" : "");
        btn.style.setProperty("--dc-col", col);
        btn.innerHTML =
          `<div class="kdc-top"><div class="kdc-tleft"><span class="kdc-ico">${emo}</span><span class="kdc-name">${nm}</span></div>${rankBadge}</div>` +
          `<div class="kdc-mid"><div class="kdc-bigval">${c.toLocaleString()}<small>ราย</small></div><div class="kdc-rate"><b>${rate.toFixed(1)}</b> /แสน</div></div>` +
          `<div class="kdc-bar"><div class="kdc-fill" style="width:${barW}%"></div></div>` +
          `<div class="kdc-foot">${c > 0 ? `<span>สัดส่วน <b>${sharePct}%</b></span>${isAct ? `<span class="kdc-active-chip">✓ กำลังดู</span>` : `<span class="kdc-go">ดูข้อมูล →</span>`}` : `<span class="kdc-zero-pill">✅ ปลอดโรค</span>${isAct ? `<span class="kdc-active-chip">✓ กำลังดู</span>` : `<span>0.0%</span>`}`}</div>`;
        btn.onclick = () => selectDisease(dk);
        box.appendChild(btn);
      });
    }

    const exBox = document.getElementById("extraPills");
    const exList = (cfg.extraDiseases || []).filter(k => k in yd);
    if (exBox && exList.length) {
      exBox.style.setProperty("--sub-cols", String(Math.min(5, Math.max(3, exList.length))));
      exBox.innerHTML = "";
      const exPalette = ["#2563eb", "#7c3aed", "#0891b2", "#ea580c"];
      exList.sort((a, b) => getDisCases(b) - getDisCases(a)).forEach((dk, idx) => {
        const c = getDisCases(dk), rate = scopePop > 0 ? (c / scopePop * 100000) : 0, nm = (DISEASE_META[dk] && DISEASE_META[dk].short) || dk;
        const isAct = dk === selectedDisease;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "kls-dis-card" + (isAct ? " active" : "") + (c === 0 ? " zero-case" : "");
        btn.style.setProperty("--dc-col", c > 0 ? exPalette[idx % exPalette.length] : "#10b981");
        btn.innerHTML =
          `<div class="kdc-top"><div class="kdc-tleft"><span class="kdc-ico">${resolveDisEmoji(dk, nm)}</span><span class="kdc-name">${nm}</span></div><span class="kdc-rank${c === 0 ? " is-zero" : ""}">${c === 0 ? "🌿 ปลอดโรค" : "เทียบเคียง"}</span></div>` +
          `<div class="kdc-mid"><div class="kdc-bigval">${c.toLocaleString()}<small>ราย</small></div><div class="kdc-rate"><b>${rate.toFixed(1)}</b> /แสน</div></div>` +
          `<div class="kdc-foot"><span>${c > 0 ? "โรคเฝ้าระวังเปรียบเทียบ" : "ไม่พบรายงานผู้ป่วย"}</span>${isAct ? `<span class="kdc-active-chip">✓ กำลังดู</span>` : `<span>ดูข้อมูล →</span>`}</div>`;
        btn.onclick = () => selectDisease(dk);
        exBox.appendChild(btn);
      });
    }
  }

  // ===== [Trial C v2.15.18] Compact Heat-Cell Table (18 อำเภอครบในจอเดียว + ไล่เฉด Heatmap + แถวสรุปรวม) =====
  let isHeatUpgrading = false;
  let heatObserver = null;

  function heatRamp(ratio){
    const t = Math.max(0, Math.min(1, Number(ratio || 0)));
    if (t <= 0) return { bg: "#f0fdf4", fg: "#047857", bar: "#10b981" };
    if (t < 0.20) return { bg: "rgba(254, 249, 195, 0.55)", fg: "#854d0e", bar: "#eab308" };
    if (t < 0.45) return { bg: "rgba(254, 215, 170, 0.55)", fg: "#9a3412", bar: "#f97316" };
    if (t < 0.72) return { bg: "rgba(254, 202, 202, 0.58)", fg: "#991b1b", bar: "#ef4444" };
    return { bg: "rgba(251, 113, 133, 0.28)", fg: "#881337", bar: "#e11d48" };
  }

  function updateQuickBarCounts(tbl){
    const bar = document.getElementById("vpdTableQuickBar");
    if (!bar || !tbl) return;
    const rows = Array.from(tbl.querySelectorAll("tbody tr.mu"));
    const distRates = rows.map(r => Number(r.dataset.klsRate || 0)).filter(v => v > 0).sort((a, b) => a - b);
    const highTh = distRates.length ? distRates[Math.floor(distRates.length * 0.6)] : 10;
    const cnt = {
      all: rows.length,
      cluster: rows.filter(r => r.dataset.vpdCluster === "1").length,
      highrate: rows.filter(r => Number(r.dataset.klsCases || 0) > 0 && Number(r.dataset.klsRate || 0) >= highTh).length,
      zero: rows.filter(r => Number(r.dataset.klsCases || 0) === 0).length
    };
    bar.querySelectorAll(".vpd-qf-pill").forEach(btn => {
      const k = btn.dataset.qf;
      if (!(k in cnt)) return;
      let sp = btn.querySelector(".kls-qf-cnt");
      if (!sp) { sp = document.createElement("span"); sp.className = "kls-qf-cnt"; btn.appendChild(sp); }
      sp.textContent = String(cnt[k]);
    });
  }

  function upgradeCompactHeatTable(){
    if (isHeatUpgrading) return;
    const tbl = document.getElementById("dataTable");
    const tb = document.getElementById("tableBody");
    if (!tbl || !tb) return;
    isHeatUpgrading = true;
    try {
      // ตกแต่งไอคอนหัวตาราง (#dataTable thead th) ด้วยอิโมจิตรงความหมาย (ไม่ซ้ำ)
      const thEmojiMap = {
        district: "📍", tambonCount: "🏘️", cases: "🤒", rate: "📈", share: "🥧", deaths: "🕊️"
      };
      tbl.querySelectorAll("thead th[data-col]").forEach(th => {
        if (th.dataset.klsEmo === "1") return;
        const em = thEmojiMap[th.getAttribute("data-col")];
        if (!em) return;
        const txt = (th.textContent || "").trim();
        if (!/^[\u2600-\u27BF\u{1F300}-\u{1FAFF}]/u.test(txt)) {
          th.insertAdjacentHTML("afterbegin", `<span style="margin-right:3px;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif">${em}</span>`);
        }
        th.dataset.klsEmo = "1";
      });
      // อัปเกรดไอคอน KPI ใบแรกให้ตรงกับหัวตาราง (🤒 ผู้ป่วยสะสม)
      const kpi1Ico = document.querySelector(".kpi-container .kpi-card:nth-child(1) .kpi-icon");
      if (kpi1Ico && (kpi1Ico.textContent || "").trim() === "🩺") kpi1Ico.textContent = "🤒";

      tbl.classList.add("kls-heat-table");
      const muRows = Array.from(tb.querySelectorAll("tr.mu"));
      if (!muRows.length) {
        const oldFt = tbl.querySelector("#klsHeatFoot");
        if (oldFt) oldFt.remove();
        return;
      }

      // เก็บข้อมูลจริงจากแถวทั้งหมดก่อนจัดสี Heatmap
      const parsed = muRows.map((tr, i) => {
        const cTxt = (tr.cells[3]?.textContent || "0").replace(/[^\d]/g, "");
        const rTxt = (tr.cells[4]?.textContent || "0").replace(/,/g, "").match(/[\d.]+/);
        const sTxt = (tr.cells[5]?.textContent || "0").match(/[\d.]+/);
        const dTxt = (tr.cells[6]?.textContent || "0").replace(/[^\d]/g, "");
        const tMatch = (tr.cells[2]?.textContent || "").match(/(\d+)\s*\/\s*(\d+)/);
        return {
          tr, idx: i,
          cases: Number(cTxt || 0),
          rate: rTxt ? Number(rTxt[0]) : 0,
          share: sTxt ? Number(sTxt[0]) : 0,
          deaths: Number(dTxt || 0),
          actT: tMatch ? Number(tMatch[1]) : 0,
          totT: tMatch ? Number(tMatch[2]) : 0
        };
      });

      const maxCases = Math.max(1, ...parsed.map(p => p.cases));
      const maxRate = Math.max(1, ...parsed.map(p => p.rate));
      let sumCases = 0, sumDeaths = 0, sumActT = 0, sumTotT = 0;

      parsed.forEach(p => {
        sumCases += p.cases;
        sumDeaths += p.deaths;
        sumActT += p.actT;
        sumTotT += p.totT;
        const { tr } = p;
        tr.dataset.klsCases = String(p.cases);
        tr.dataset.klsRate = String(p.rate);
        // คลิกตรงไหนของแถวอำเภอก็เด้ง popup รายละเอียด (ยกเว้นปุ่ม +, แผนที่, LINE)
        const _rowDistKey = (tr.querySelector(".tbl-dist-cell span")?.textContent || tr.querySelector(".kls-hc-dname")?.textContent || "").replace(/🔍/g, "").replace(/^อ\./, "").trim();
        if (_rowDistKey) {
          tr.style.cursor = "pointer";
          tr.title = `คลิกเพื่อเปิดหน้าต่างรายละเอียด อ.${_rowDistKey}`;
          tr.onclick = ev => {
            if (ev.target && ev.target.closest && ev.target.closest(".eb, .tbl-map-jump, .vpd-dist-line-btn, button, a")) return;
            ev.stopPropagation();
            window.openDistrictDetailModal(_rowDistKey);
          };
        }

        // Col 2: อันดับ + ชื่ออำเภอ + ปุ่ม แผนที่ / LINE ชิดขวาแบบกะทัดรัด
        const tdName = tr.cells[1];
        if (tdName && !tdName.querySelector(".kls-hc-dcell")) {
          const dSpan = tdName.querySelector(".tbl-dist-cell");
          const rawDistEl = dSpan ? dSpan.querySelector("span") : null;
          const distLabel = (rawDistEl ? rawDistEl.textContent : tdName.textContent.replace(/ดูแผนที่|ส่ง LINE|LINE/g, "")).trim();
          const mapBtn = tdName.querySelector(".tbl-map-jump");
          const lineBtn = tdName.querySelector(".vpd-dist-line-btn");

          const wrap = document.createElement("div");
          wrap.className = "kls-hc-dcell";
          const left = document.createElement("div");
          left.className = "kls-hc-dleft";
          const rk = document.createElement("span");
          const rNum = p.idx + 1;
          rk.className = "kls-hc-rank" + (rNum === 1 ? " r1" : (rNum === 2 ? " r2" : (rNum === 3 ? " r3" : "")));
          rk.textContent = rNum === 1 ? "🥇1" : (rNum === 2 ? "🥈2" : (rNum === 3 ? "🥉3" : `#${rNum}`));
          const distKeyClean = distLabel.replace(/^อ\./, "").trim();
          const nm = document.createElement("button");
          nm.type = "button";
          nm.className = "kls-hc-dname";
          nm.title = `คลิกเพื่อดูรายละเอียด อ.${distKeyClean}`;
          nm.innerHTML = `${distLabel}<span class="kls-hc-hint">🔍</span>`;
          nm.onclick = ev => { ev.stopPropagation(); window.openDistrictDetailModal(distKeyClean); };
          left.appendChild(rk);
          left.appendChild(nm);

          const acts = document.createElement("div");
          acts.className = "kls-hc-acts";
          if (mapBtn) { mapBtn.textContent = "🗺️ แผนที่"; acts.appendChild(mapBtn); }
          if (lineBtn) {
            lineBtn.textContent = "📋 LINE";
            acts.appendChild(lineBtn);
          } else if (distKeyClean && distKeyClean !== "ไม่ระบุ") {
            const nl = document.createElement("button");
            nl.type = "button";
            nl.className = "vpd-dist-line-btn";
            nl.textContent = "📋 LINE";
            nl.title = `คัดลอกสรุปรายตำบล อ.${distKeyClean} ส่ง LINE`;
            nl.onclick = ev => { ev.stopPropagation(); copyKlsDistLine(distKeyClean, nl); };
            acts.appendChild(nl);
          }
          wrap.appendChild(left);
          wrap.appendChild(acts);
          tdName.innerHTML = "";
          tdName.appendChild(wrap);
        } else if (tdName) {
          // ย้ายปุ่ม LINE ที่ enhanceVpdTable() เพิ่งแทรกเข้ามาทีหลังเข้ากลุ่มขวา (กันซ้ำ)
          const acts = tdName.querySelector(".kls-hc-acts");
          const looseLine = Array.from(tdName.children).find(el => el.classList && el.classList.contains("vpd-dist-line-btn"));
          if (acts && looseLine) {
            if (acts.querySelector(".vpd-dist-line-btn")) looseLine.remove();
            else { looseLine.textContent = "📋 LINE"; acts.appendChild(looseLine); }
          }
          const rk = tdName.querySelector(".kls-hc-rank");
          if (rk) {
            const rNum = p.idx + 1;
            rk.className = "kls-hc-rank" + (rNum === 1 ? " r1" : (rNum === 2 ? " r2" : (rNum === 3 ? " r3" : "")));
            rk.textContent = rNum === 1 ? "🥇1" : (rNum === 2 ? "🥈2" : (rNum === 3 ? "🥉3" : `#${rNum}`));
          }
        }
        // คำนวณคลัสเตอร์สำรองจาก VPD_DATA โดยตรง เผื่อ enhanceVpdTable() ยังไม่ติด attribute
        if (typeof VPD_DATA !== "undefined" && typeof selectedYear !== "undefined" && typeof selectedDisease !== "undefined") {
          const dKey = (tr.querySelector(".kls-hc-dname")?.textContent || "").replace(/🔍/g, "").replace(/^อ\./, "").trim();
          const dObj = VPD_DATA.years?.[String(selectedYear)]?.diseases?.[selectedDisease]?.districts?.[dKey];
          if (dObj) {
            tr.dataset.vpdDist = dKey;
            const hasCl = (dObj.tambons || []).some(t => Object.entries(t.villages || {}).some(([m, c]) => m !== "0" && Number(c) >= 2));
            tr.dataset.vpdCluster = hasCl ? "1" : "0";
          }
        }

        // Col 3: ตำบลที่พบ + หลอดความครอบคลุมพื้นที่จิ๋ว
        const tdTam = tr.cells[2];
        if (tdTam && p.totT > 0) {
          const pct = Math.round((p.actT / p.totT) * 100);
          const col = pct === 0 ? "#10b981" : (pct >= 90 ? "#e11d48" : (pct >= 50 ? "#f59e0b" : "#0284c7"));
          tdTam.innerHTML = `<span class="kls-hc-tbox"><span>${p.actT}/${p.totT} ต.</span><span class="kls-hc-tbar" title="พบผู้ป่วย ${pct}% ของตำบลทั้งหมด"><i style="width:${pct}%;background:${col}"></i></span></span>`;
        }

        // Col 4: ผู้ป่วย (ราย) — Heat-Cell แท้
        const tdCases = tr.cells[3];
        if (tdCases) {
          tdCases.classList.add("kls-heat-cell");
          const hr = heatRamp(p.cases === 0 ? 0 : (p.cases / maxCases));
          tdCases.style.background = hr.bg;
          tdCases.style.color = hr.fg;
          tdCases.innerHTML = p.cases === 0
            ? `<span class="kls-heat-zero-pill">🌿 ปลอดโรค</span>`
            : `<span class="kls-heat-num">${p.cases.toLocaleString()}<small>ราย</small></span>`;
        }

        // Col 5: อัตราป่วย/แสน — ลูกน้ำหลักพัน + Heat-Cell + หลอดบางสีตามเกณฑ์
        const tdRate = tr.cells[4];
        if (tdRate) {
          tdRate.classList.add("kls-heat-cell");
          const ratio = p.rate === 0 ? 0 : (p.rate / maxRate);
          const hr = heatRamp(ratio);
          tdRate.style.background = hr.bg;
          tdRate.style.color = hr.fg;
          const fmtRate = p.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
          tdRate.innerHTML = p.rate === 0
            ? `<span class="kls-heat-dzero">0.0</span>`
            : `<div class="kls-heat-rwrap"><span class="kls-heat-num">${fmtRate}</span><div class="kls-heat-rbar"><i style="width:${Math.max(4, Math.round(ratio * 100))}%;background:${hr.bar}"></i></div></div>`;
        }

        // Col 6: สัดส่วนจังหวัด + แถบสัดส่วนจิ๋ว
        const tdShare = tr.cells[5];
        if (tdShare) {
          tdShare.classList.add("kls-heat-cell");
          const sp = Math.min(100, Math.max(0, p.share));
          tdShare.innerHTML = `<span class="kls-heat-share"><span>${sp.toFixed(1)}%</span><span class="kls-heat-sbar"><i style="width:${p.cases > 0 ? Math.max(3, Math.round(sp * 2.5)) : 0}%"></i></span></span>`;
        }

        // Col 7: เสียชีวิต — ซ่อน 0 ด้วย — เพื่อให้รายจริงเด้งชัดเจน
        const tdDeath = tr.cells[6];
        if (tdDeath) {
          tdDeath.innerHTML = p.deaths > 0
            ? `<span class="kls-heat-dalert">🚨 ${p.deaths.toLocaleString()}</span>`
            : `<span class="kls-heat-dzero">—</span>`;
        }
      });

      // จัดลูกน้ำหลักพันให้ค่าอัตราป่วย + ทำให้ชื่อตำบลในแถวย่อย (.sr) คลิกเปิด #survExplorerModal ได้
      let lastParentDist = "";
      Array.from(tb.querySelectorAll("tr")).forEach(row => {
        if (row.classList.contains("mu")) {
          lastParentDist = row.dataset.vpdDist || (row.querySelector(".kls-hc-dname")?.textContent || "").replace(/🔍/g, "").replace(/^อ\./, "").trim();
          return;
        }
        if (!row.classList.contains("sr")) return;
        const rv = row.querySelector(".rate-val");
        if (rv) {
          const v = Number((rv.textContent || "").replace(/,/g, "").trim());
          if (!isNaN(v)) rv.textContent = v.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
        }
        const tdT = row.cells[1];
        if (!tdT) return;
        // ลบป้ายเดิมที่ซ้ำซ้อนบนแถว ต.ไม่ระบุ (ถ้ามี)
        if ((tdT.textContent || "").includes("ไม่ระบุ")) {
          tdT.querySelectorAll(".vpd-tambon-pill, .vpd-moo-meta, .tbl-zero-badge").forEach(el => el.remove());
        }
        const curD = row.dataset.vpdDist || lastParentDist;
        const firstDiv = tdT.querySelector("div:first-child");
        if (firstDiv && !firstDiv.querySelector(".kls-hc-tname") && curD) {
          const rawT = (firstDiv.textContent || "").replace(/^[↳\s]+/, "").replace(/^ต\./, "").replace(/🔍/g, "").trim();
          if (rawT) {
            const tbBtn = document.createElement("button");
            tbBtn.type = "button";
            tbBtn.className = "kls-hc-tname";
            tbBtn.title = `คลิกดูรายละเอียด ต.${rawT} อ.${curD}`;
            tbBtn.innerHTML = `↳ ต.${rawT}<span class="kls-hc-hint">🔍</span>`;
            tbBtn.onclick = ev => { ev.stopPropagation(); window.openTambonDetailModal(curD, rawT); };
            firstDiv.innerHTML = "";
            firstDiv.appendChild(tbBtn);
            row.dataset.klsTdist = curD;
            row.dataset.klsTname = rawT;
            row.onclick = ev => {
              if (ev.target && ev.target.closest && ev.target.closest("button, a, .tbl-vil-chip")) return;
              ev.stopPropagation();
              window.openTambonDetailModal(curD, rawT);
            };
          }
        }
      });

      // แถวสรุปรวมท้ายตาราง (tfoot)
      let tf = tbl.querySelector("#klsHeatFoot");
      if (!tf) {
        tf = document.createElement("tfoot");
        tf.id = "klsHeatFoot";
        tbl.appendChild(tf);
      }
        const totPop = typeof getTotPop === "function" ? getTotPop() : 957901;
      const scopePop = parsed.length === 1 && typeof KALASIN_POP !== "undefined"
        ? (Number(KALASIN_POP[parsed[0].tr.dataset.vpdDist || (parsed[0].tr.querySelector(".kls-hc-dname")?.textContent || "").replace(/🔍/g, "").replace(/^อ\./, "").trim()]) || totPop)
        : totPop;
      const avgRate = scopePop > 0 ? (sumCases / scopePop * 100000) : 0;
      const totPct = sumTotT > 0 ? Math.round((sumActT / sumTotT) * 100) : 0;
      tf.innerHTML =
        `<tr>` +
          `<td>📊</td>` +
          `<td>รวม ${parsed.length} อำเภอ</td>` +
          `<td>${sumActT}/${sumTotT} ต. (${totPct}%)</td>` +
          `<td>${sumCases.toLocaleString()} ราย</td>` +
          `<td>${avgRate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}</td>` +
          `<td>100.0%</td>` +
          `<td>${sumDeaths > 0 ? `<span class="kls-heat-dalert">🚨 ${sumDeaths.toLocaleString()}</span>` : "0"}</td>` +
        `</tr>`;

      updateQuickBarCounts(tbl);

      if (!heatObserver) {
        heatObserver = new MutationObserver(() => {
          if (isHeatUpgrading) return;
          window.requestAnimationFrame(() => upgradeCompactHeatTable());
        });
        heatObserver.observe(tb, { childList: true });
      }
      // ซิงก์ปุ่ม LINE และตัวนับคลัสเตอร์อีกครั้งหลัง enhanceVpdTable() ทำงานเสร็จ
      setTimeout(() => {
        if (isHeatUpgrading) return;
        isHeatUpgrading = true;
        try {
          tb.querySelectorAll("tr.mu").forEach(tr => {
            const td = tr.cells[1]; if (!td) return;
            const acts = td.querySelector(".kls-hc-acts");
            const looseLine = Array.from(td.children).find(el => el.classList && el.classList.contains("vpd-dist-line-btn"));
            if (acts && looseLine) { looseLine.textContent = "📋 LINE"; acts.appendChild(looseLine); }
          });
          updateQuickBarCounts(tbl);
        } finally { isHeatUpgrading = false; }
      }, 280);
    } catch (_) {} finally {
      isHeatUpgrading = false;
    }
  }
  window.upgradeCompactHeatTable = upgradeCompactHeatTable;
  setTimeout(upgradeCompactHeatTable, 120);
  setTimeout(upgradeCompactHeatTable, 450);

  // ===== [ภาพที่ 2] อัปเกรดการ์ด KPI ทั้ง 4 ใบให้มีหลอดสัดส่วน IPD/OPD, ชาย/หญิง และป้ายสถานะ =====
  function enhanceKpiCardsVisuals(){
    try {
      const cards = document.querySelectorAll(".kpi-container .kpi-card");
      if (cards.length < 4) return;
      const dis = diseaseObj() || {}, isAll = selectedDistrict === "ทั้งหมด";
      const prevYr = String(Number(selectedYear) - 1), prevDis = VPD_DATA.years?.[prevYr]?.diseases?.[selectedDisease];
      const curCases = isAll ? Number(dis.cases || 0) : Number(dis.districts?.[selectedDistrict]?.cases || 0);
      const prevCases = prevDis ? (isAll ? Number(prevDis.cases || 0) : Number(prevDis.districts?.[selectedDistrict]?.cases || 0)) : null;
      const curDeaths = isAll ? Number(dis.deaths || 0) : Number(dis.districts?.[selectedDistrict]?.deaths || 0);
      const ipd = Number(dis.ipd || 0), opd = Number(dis.opd || 0), totCare = ipd + opd, ipdPct = totCare > 0 ? (ipd / totCare * 100) : 0;
      const male = Number(dis.male || 0), female = Number(dis.female || 0), totSex = male + female, mPct = totSex > 0 ? (male / totSex * 100) : 50;

      // KPI 1: ป้ายเทียบปีก่อน
      const sub1 = cards[0].querySelector(".kpi-sub");
      if (sub1 && prevCases !== null && prevCases > 0) {
        const diffPct = ((curCases - prevCases) / prevCases * 100).toFixed(1);
        const sign = curCases >= prevCases ? `▲ +${diffPct}%` : `▼ ${diffPct}%`;
        if (!sub1.querySelector(".kls-kpi-pill")) sub1.insertAdjacentHTML("beforeend", `<br><span class="kls-kpi-pill yoy">${sign} เทียบปี ${prevYr} (${prevCases.toLocaleString()} ราย)</span>`);
      }
      // KPI 2: ป้ายปลอดภัย / เฝ้าระวังเสียชีวิต (คลิกดูรายละเอียดได้)
      const deathCard = cards[1];
      deathCard.setAttribute("role", "button");
      deathCard.setAttribute("tabindex", "0");
      deathCard.title = "คลิกเพื่อดูรายละเอียดผู้เสียชีวิตรายอำเภอ ตำบล รายโรค และเทียบรายปี";
      deathCard.onclick = () => window.openDeathsDetailModal();
      deathCard.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); window.openDeathsDetailModal(); } };
      const sub2 = deathCard.querySelector(".kpi-sub");
      if (sub2) {
        const oldPill = sub2.querySelector(".kls-kpi-pill");
        if (oldPill) oldPill.remove();
        sub2.innerHTML = (sub2.innerHTML || "").replace(/(?:<br\s*\/?>\s*)+$/i, "") +
          `<br><span class="kls-kpi-pill ${curDeaths === 0 ? "safe" : "warn"}">${curDeaths === 0 ? "✅ ปลอดภัย (0 ราย) · ดูรายละเอียด →" : `🚨 เสียชีวิต ${curDeaths.toLocaleString()} ราย · คลิกดูรายละเอียด →`}</span>`;
      }
      // KPI 3: หลอดสัดส่วน IPD / OPD
      const sub3 = cards[2].querySelector(".kpi-sub");
      if (sub3) {
        sub3.innerHTML = `<div class="kls-kpi-mini-bar"><div style="width:${ipdPct.toFixed(1)}%;background:#e11d48;height:100%"></div><div style="width:${totCare > 0 ? (100 - ipdPct).toFixed(1) : 0}%;background:#0284c7;height:100%"></div></div>สัดส่วน IPD <b>${ipdPct.toFixed(1)}%</b> (IPD ${ipd.toLocaleString()} | OPD ${opd.toLocaleString()})`;
      }
      // KPI 4: หลอดสัดส่วน ชาย : หญิง
      const sub4 = cards[3].querySelector(".kpi-sub");
      if (sub4) {
        sub4.innerHTML = `<div class="kls-kpi-mini-bar"><div style="width:${totSex > 0 ? mPct.toFixed(1) : 50}%;background:#2563eb;height:100%"></div><div style="width:${totSex > 0 ? (100 - mPct).toFixed(1) : 50}%;background:#ec4899;height:100%"></div></div>ชาย <b>${male.toLocaleString()}</b> (${totSex > 0 ? mPct.toFixed(1) : "0.0"}%) · หญิง <b>${female.toLocaleString()}</b> (${totSex > 0 ? (100 - mPct).toFixed(1) : "0.0"}%)`;
      }
    } catch (e) {}
  }

  function ensureMobileTableSortBar(){
    const tw = document.querySelector(".table-wrapper");
    if (!tw || document.getElementById("klsMobileTableSortBar")) return;
    const bar = document.createElement("div");
    bar.id = "klsMobileTableSortBar";
    bar.className = "kls-mob-sort-bar";
    const items = [
      { col: "cases", label: "🔥 เรียงผู้ป่วยมากสุด" },
      { col: "rate", label: "📈 เรียงอัตราป่วย/แสน" },
      { col: "tambonCount", label: "🏘️ เรียงตำบลที่พบ" },
      { col: "district", label: "🔤 เรียงชื่อ ก–ฮ" }
    ];
    bar.innerHTML = items.map(it => `<button type="button" class="kls-mob-sort-btn${currentSortCol === it.col ? " active" : ""}" data-msc="${it.col}">${it.label}</button>`).join("");
    tw.parentElement.insertBefore(bar, tw);
    bar.querySelectorAll("[data-msc]").forEach(btn => {
      btn.onclick = () => {
        const col = btn.getAttribute("data-msc");
        currentSortCol = col;
        currentSortDir = col === "district" ? "asc" : "desc";
        bar.querySelectorAll(".kls-mob-sort-btn").forEach(b => b.classList.toggle("active", b.getAttribute("data-msc") === col));
        if (typeof renderTable === "function") renderTable();
      };
    });
  }

  window.syncVacRefToYear = function(yrStr){
    if (!isVpd || typeof VPD_VAC_REF === "undefined" || !VPD_VAC_REF || !yrStr) return;
    const t = String(yrStr).trim();
    Object.keys(VPD_VAC_REF).forEach(k => {
      const it = VPD_VAC_REF[k]; if (!it || !it.byYear) return;
      const ys = Object.keys(it.byYear).sort((a,b) => Number(a) - Number(b)); if (!ys.length) return;
      const le = ys.filter(y => Number(y) <= Number(t)), src = it.byYear[it.byYear[t] ? t : (le.length ? le[le.length - 1] : ys[0])];
      if (src) Object.assign(it, { label: src.label, baseName: src.baseName || k.toUpperCase(), fiscalYear: src.fiscalYear || t, qLabel: src.qLabel || "ครบ 4 ไตรมาส", datecom: src.datecom || it.datecom || "", provPct: src.provPct, districts: Object.assign({}, src.districts || {}) });
    });
  };

  const parseAgeStartNum = k => /^<\s*1|ต่ำกว่า\s*1|แรกเกิด/.test(String(k || "").trim()) ? 0 : ((String(k || "").match(/(\d+)/) ? Number(String(k).match(/(\d+)/)[1]) + (String(k).trim().startsWith("0") ? 0.1 : 0) : 999));
  function getDynamicAgeEntries(ageObj){
    const raw = ageObj || {}, keys = Object.keys(raw).filter(k => k && !["รวม", "Total", "ไม่ระบุ", "null", "%null%"].includes(k.trim()));
    if (!keys.length) return ["<1", "1-4", "5-9", "10-14", "15-19", "20-29", "30-39", "40-49", "50-59", "60+"].map(k => ({ key: k, shortLbl: k, label: k + " ปี", cnt: 0, startAge: parseAgeStartNum(k) }));
    return keys.sort((a, b) => parseAgeStartNum(a) - parseAgeStartNum(b)).map(k => ({ key: k, shortLbl: k.trim().replace(/\s*ปี$/, ""), label: /ปี$/.test(k.trim()) ? k.trim() : (k.trim() + " ปี"), cnt: Number(raw[k] || 0), startAge: parseAgeStartNum(k) }));
  }

  function getCompleteWeeklySeries(dis, yrStr, disKey){
    const curY = String(yrStr), wCurRaw = (dis && Array.isArray(dis.weekly)) ? dis.weekly : [];
    let compYr = String(Number(curY) - 1), wPrevRaw = (dis && Array.isArray(dis.prevYearWeekly) && dis.prevYearWeekly.some(v => v > 0)) ? dis.prevYearWeekly : [];
    if (!wPrevRaw.length && VPD_DATA.years?.[compYr]?.diseases?.[disKey]?.weekly) wPrevRaw = VPD_DATA.years[compYr].diseases[disKey].weekly;
    if (!wPrevRaw.length && curY === "2568" && VPD_DATA.years?.["2569"]?.diseases?.[disKey]?.weekly) { compYr = "2569"; wPrevRaw = VPD_DATA.years["2569"].diseases[disKey].weekly; }
    let wMedRaw = (dis && Array.isArray(dis.median5) && dis.median5.some(v => v > 0)) ? dis.median5 : [];
    if (!wMedRaw.length && VPD_DATA.years) {
      const hy = Object.keys(VPD_DATA.years).filter(y => y !== curY);
      if (hy.length) wMedRaw = Array.from({ length: 52 }, (_, wi) => { const vs = hy.map(y => Number(VPD_DATA.years[y]?.diseases?.[disKey]?.weekly?.[wi] ?? 0)).sort((a, b) => a - b), m = Math.floor(vs.length / 2); return vs.length % 2 ? vs[m] : Number(((vs[m - 1] + vs[m]) / 2).toFixed(1)); });
    }
    return { wCurRaw, wPrevRaw, wMedRaw, prevYr: compYr };
  }

  function computeSpatialRows(){
    const yr = String(selectedYear), prevYr = String(Number(yr) - 1), curDis = diseaseObj() || { cases: 0, districts: {} }, prevDis = VPD_DATA.years?.[prevYr]?.diseases?.[selectedDisease] || null;
    const dists = getDistrictSummary(curDis).filter(d => d.district !== "ไม่ระบุ"), clusters = getVpdClusters(curDis);
    const rawRows = dists.map(d => {
      const fullT = getFullDistrictTambons(d.district, d.tambons), totT = Math.max(1, fullT.length), actList = fullT.filter(t => (t.cases || 0) > 0).sort((a, b) => b.cases - a.cases), actT = actList.length;
      const pop = (typeof KALASIN_POP !== "undefined" && KALASIN_POP[d.district]) ? Number(KALASIN_POP[d.district]) : 53332;
      return { district: d.district, cases: d.cases || 0, deaths: d.deaths || 0, pop, totT, actT, freePct: Number((((totT - actT) / totT) * 100).toFixed(1)), spreadPct: Number(((actT / totT) * 100).toFixed(1)), rate: pop > 0 ? Number(((d.cases / pop) * 100000).toFixed(2)) : 0, prevCases: prevDis?.districts?.[d.district]?.cases ?? null, prevYr, clCnt: clusters.filter(c => c.district === d.district).length, topTambons: actList.slice(0, 3).map(t => `ต.${t.name} (${t.cases})`).join(", ") };
    });
    const nz = rawRows.filter(r => r.rate > 0), avgRate = nz.length ? (nz.reduce((a, b) => a + b.rate, 0) / nz.length) : 5;
    rawRows.forEach(r => { r.tier = r.cases === 0 ? "zero" : ((r.rate >= avgRate * 1.15 && (r.spreadPct >= 60 || r.clCnt >= 2)) ? "crit" : ((r.rate >= avgRate * 0.65 || r.spreadPct >= 50 || r.clCnt >= 1) ? "warn" : "low")); r.avgRate = avgRate; });
    return rawRows;
  }

  let execRankMode = "auto";
  window.renderExecRankChartFixed = function(mode){
    try {
      if (mode) execRankMode = mode;
      const canvas = document.getElementById("vpdExecRankCanvas"); if (!canvas || typeof Chart === "undefined") return;
      const suite = document.getElementById("vpdExecVisualSuite");
      if (suite) {
        suite.querySelectorAll(".vpd-ev-pill").forEach(p => {
          const txt = p.textContent || "";
          const pm = txt.includes("อัตโนมัติ") ? "auto" : (txt.includes("รายโรค") ? "disease" : (txt.includes("รายพื้นที่") ? "area" : ""));
          if (pm) { p.classList.toggle("active", pm === execRankMode); p.onclick = e => { e.preventDefault(); e.stopImmediatePropagation(); window.renderExecRankChartFixed(pm); }; }
        });
      }
      const dis = diseaseObj() || {}, isAllDist = selectedDistrict === "ทั้งหมด", yd = (yearObj() && yearObj().diseases) || {};
      const totPop = getTotPop(), scopePop = isAllDist ? totPop : Number((KALASIN_POP && KALASIN_POP[selectedDistrict]) || 53332);
      const effMode = execRankMode === "auto" ? (!isAllDist ? "area" : (selectedDisease === "all_vpd" ? "disease" : "area")) : execRankMode;
      let items = [], titleTxt = "";

      if (effMode === "disease") {
        titleTxt = `🦠 จัดอันดับโรคย่อยสูงสุด · ${isAllDist ? "ทั้งจังหวัด" : "อ." + selectedDistrict}`;
        items = Object.keys(yd).filter(k => k !== "all_vpd" && !(cfg.extraDiseases || []).includes(k)).map(dk => {
          const c = isAllDist ? Number(yd[dk]?.cases || 0) : Number(yd[dk]?.districts?.[selectedDistrict]?.cases || 0);
          return { label: (DISEASE_META[dk] && DISEASE_META[dk].short) || dk, cases: c, rate: scopePop > 0 ? (c / scopePop * 100000) : 0 };
        }).filter(x => x.cases > 0).sort((a, b) => b.cases - a.cases).slice(0, 10);
      } else if (!isAllDist) {
        titleTxt = `📍 ตำบลที่พบผู้ป่วยสูงสุด · อ.${selectedDistrict}`;
        const dObj = getDistrictSummary(dis).find(x => x.district === selectedDistrict) || { tambons: [] };
        const fullT = getFullDistrictTambons(selectedDistrict, dObj.tambons || []);
        const avgTPop = Math.max(1500, Math.round(scopePop / Math.max(1, fullT.length)));
        items = fullT.map(t => {
          const tPop = (typeof KALASIN_TAMBON_POP !== "undefined" && (KALASIN_TAMBON_POP[selectedDistrict + "|" + t.name] || KALASIN_TAMBON_POP[t.name])) || avgTPop;
          return { label: "ต." + t.name, cases: Number(t.cases || 0), rate: tPop > 0 ? (Number(t.cases || 0) / tPop * 100000) : 0 };
        }).filter(x => x.cases > 0).sort((a, b) => b.cases - a.cases).slice(0, 10);
      } else {
        titleTxt = `📍 อำเภอที่พบผู้ป่วยสูงสุด · ${(DISEASE_META[selectedDisease] || { short: cfg.shortTitle }).short}`;
        items = computeSpatialRows().filter(r => r.cases > 0).sort((a, b) => b.cases - a.cases).slice(0, 10).map(r => ({ label: "อ." + r.district, cases: r.cases, rate: r.rate }));
      }

      const rkTitle = document.getElementById("vpdExecRankTitle"); if (rkTitle) rkTitle.textContent = titleTxt;
      const prev = Chart.getChart ? Chart.getChart(canvas) : null; if (prev) prev.destroy();
      const box = canvas.parentElement;
      const oldEmpty = box && box.querySelector(".kls-rank-empty"); if (oldEmpty) oldEmpty.remove();
      if (!items.length) {
        canvas.style.display = "none";
        if (box) box.insertAdjacentHTML("beforeend", `<div class="kls-rank-empty" style="height:100%;display:flex;align-items:center;justify-content:center;color:#059669;font-weight:700;font-size:13px;background:#ecfdf5;border-radius:12px;border:1.5px dashed #6ee7b7">✅ ไม่พบรายงานผู้ป่วยในขอบเขตที่เลือก (0 ราย)</div>`);
        return;
      }
      canvas.style.display = "block";
      const vals = items.map(x => x.cases), maxV = Math.max(1, ...vals);
      const valLabelPlugin = {
        id: "execRankRightLbl",
        afterDatasetsDraw(chart) {
          const ctx = chart.ctx, meta = chart.getDatasetMeta(0); if (!meta || !meta.data) return;
          ctx.save(); ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.font = "700 10px Prompt, sans-serif";
          meta.data.forEach((bar, i) => { ctx.fillStyle = i === 0 ? thm.deep : "#334155"; ctx.fillText(`${items[i].cases.toLocaleString()} ราย (${items[i].rate.toFixed(1)}/แสน)`, bar.x + 6, bar.y); });
          ctx.restore();
        }
      };
      new Chart(canvas.getContext("2d"), {
        type: "bar",
        data: { labels: items.map(x => x.label), datasets: [{ data: vals, backgroundColor: items.map((_, i) => i === 0 ? thm.primary : (i < 3 ? thm.mid : "#64748b")), borderRadius: 6, maxBarThickness: 20 }] },
        plugins: [valLabelPlugin],
        options: { indexAxis: "y", animation: false, responsive: true, maintainAspectRatio: false, layout: { padding: { right: 112 } }, plugins: { datalabels: { display: false }, legend: { display: false } }, scales: { x: { beginAtZero: true, suggestedMax: maxV * 1.15, ticks: { precision: 0, font: { size: 9 } }, grid: { color: "rgba(226,232,240,.6)" } }, y: { ticks: { font: { size: 10, weight: "600", family: "Prompt, sans-serif" }, color: "#1e293b" }, grid: { display: false } } } }
      });
    } catch (e) {}
  };

  function ensureExplorerModal(){
    let bd = document.getElementById("survExplorerModal"); if (bd) return bd;
    bd = document.createElement("div"); bd.id = "survExplorerModal"; bd.className = "kls-ex-backdrop";
    bd.innerHTML = '<div class="kls-ex-modal" role="dialog" aria-modal="true"><div class="kls-ex-head"><div><h3 id="survExTitle"></h3><p id="survExSub"></p></div><button type="button" class="kls-ex-close" id="survExClose">✕</button></div><div class="kls-ex-kpis" id="survExKpis" style="display:none"></div><div class="kls-ex-bar" id="survExToolbar"></div><div class="kls-ex-body" id="survExBody"></div></div>';
    document.body.appendChild(bd);
    const close = () => bd.classList.remove("open");
    bd.querySelector("#survExClose").onclick = close;
    bd.addEventListener("click", e => { if (e.target === bd) close(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape" && bd.classList.contains("open")) close(); });
    return bd;
  }

  function copyKlsDistLine(distName, btn){
    try {
      const dis = diseaseObj() || {}, meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
      const dObj = dis.districts?.[distName] || { cases: 0, deaths: 0, tambons: [] };
      const pop = (typeof KALASIN_POP !== "undefined" && KALASIN_POP[distName]) ? Number(KALASIN_POP[distName]) : 0;
      const rate = pop > 0 ? (Number(dObj.cases || 0) / pop * 100000) : 0;
      const fullT = getFullDistrictTambons(distName, dObj.tambons || []).filter(t => Number(t.cases || 0) > 0).sort((a, b) => b.cases - a.cases);
      const lines = [
        `📍 สรุปสถานการณ์ อ.${distName} · ${meta.short} (ปี พ.ศ. ${selectedYear})`,
        `• ผู้ป่วยสะสม: ${Number(dObj.cases || 0).toLocaleString()} ราย (อัตรา ${rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน)`,
        `• ผู้เสียชีวิต: ${Number(dObj.deaths || 0).toLocaleString()} ราย`,
        `• ตำบลที่พบผู้ป่วย: ${fullT.length} ตำบล`
      ];
      if (fullT.length) fullT.slice(0, 10).forEach((t, i) => lines.push(`${i + 1}. ต.${t.name}: ${t.cases.toLocaleString()} ราย${t.deaths ? ` (ตาย ${t.deaths})` : ""}`));
      else lines.push("✅ ไม่พบรายงานผู้ป่วยในพื้นที่");
      if (VPD_DATA.datecom) lines.push(`ข้อมูล ณ ${VPD_DATA.datecom}`);
      navigator.clipboard?.writeText(lines.join("\n"));
      if (btn) {
        const prev = btn.textContent;
        btn.textContent = "✅ คัดลอก";
        setTimeout(() => { btn.textContent = prev; }, 1400);
      }
      if (typeof showVpdToast === "function") showVpdToast(`✅ คัดลอกสรุป อ.${distName} ส่ง LINE แล้ว`);
    } catch (_) {}
  }

  window.openDistrictDetailModal = function(distName, initialTab){
    const dKey = String(distName || "").replace(/^อ\./, "").trim();
    if (!dKey) return;
    const bd = ensureExplorerModal(), dis = diseaseObj() || {}, yd = yearObj()?.diseases || {};
    const meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    const provCases = Number(dis.cases || 0);
    const dRaw = dis.districts?.[dKey] || { cases: 0, deaths: 0, tambons: [] };
    const curCases = Number(dRaw.cases || 0), curDeaths = Number(dRaw.deaths || 0);
    const pop = (typeof KALASIN_POP !== "undefined" && KALASIN_POP[dKey]) ? Number(KALASIN_POP[dKey]) : 0;
    const curRate = pop > 0 ? (curCases / pop * 100000) : 0;
    const curCfr = curCases > 0 ? (curDeaths / curCases * 100) : 0;
    const curShare = provCases > 0 ? (curCases / provCases * 100) : 0;

    const prevYr = String(Number(selectedYear) - 1);
    const prevDis = VPD_DATA.years?.[prevYr]?.diseases?.[selectedDisease];
    const prevCases = prevDis ? Number(prevDis.districts?.[dKey]?.cases ?? 0) : null;
    const yoyTxt = prevCases === null ? "ไม่มีข้อมูลปีก่อน" : (prevCases === 0 ? (curCases > 0 ? `▲ เพิ่มจาก 0 ราย (${prevYr})` : `เท่ากับปี ${prevYr} (0 ราย)`) : `${curCases >= prevCases ? "▲ +" : "▼ "}${(((curCases - prevCases) / prevCases) * 100).toFixed(1)}% เทียบปี ${prevYr} (${prevCases.toLocaleString()} ราย)`);

    // 1. Tambon & Village breakdown
    const fullT = getFullDistrictTambons(dKey, dRaw.tambons || []).sort((a, b) => (b.cases - a.cases) || a.name.localeCompare(b.name, "th"));
    const actT = fullT.filter(t => Number(t.cases || 0) > 0).length;
    const maxTC = Math.max(1, ...fullT.map(t => Number(t.cases || 0)));

    // 2. Sub-disease breakdown inside this district
    const disRows = Object.keys(yd).filter(k => k !== "all_vpd" && !(cfg.extraDiseases || []).includes(k)).map(dk => {
      const o = yd[dk] || {};
      const dc = Number(o.districts?.[dKey]?.cases || 0);
      const dd = Number(o.districts?.[dKey]?.deaths || 0);
      const nm = (DISEASE_META[dk] && DISEASE_META[dk].short) || dk;
      const dr = pop > 0 ? (dc / pop * 100000) : 0;
      return { key: dk, short: nm, emoji: resolveDisEmoji(dk, nm), cases: dc, deaths: dd, rate: dr, share: curCases > 0 ? (dc / curCases * 100) : 0 };
    }).sort((a, b) => (b.cases - a.cases) || (b.deaths - a.deaths));
    const actDisCnt = disRows.filter(x => x.cases > 0).length;

    // 3. Multi-year comparison for this district
    const yrRows = Object.keys(VPD_DATA.years || {}).sort((a, b) => Number(b) - Number(a)).map(yk => {
      const o = VPD_DATA.years?.[yk]?.diseases?.[selectedDisease]?.districts?.[dKey] || {};
      const yc = Number(o.cases || 0), ydth = Number(o.deaths || 0);
      const yrRate = pop > 0 ? (yc / pop * 100000) : 0;
      return { year: yk, cases: yc, deaths: ydth, rate: yrRate, cfr: yc > 0 ? (ydth / yc * 100) : 0 };
    });

    bd.querySelector("#survExTitle").textContent = `📍 รายละเอียดสถานการณ์ อ.${dKey} · ${meta.short}`;
    bd.querySelector("#survExSub").textContent = `ปี พ.ศ. ${selectedYear} · ประชากร ${pop ? pop.toLocaleString() + " คน" : "—"} · ${VPD_DATA.datecom || ""}`;

    const kpiBox = bd.querySelector("#survExKpis");
    kpiBox.style.display = "grid";
    kpiBox.innerHTML =
      `<div class="kls-ex-kpi"><div class="k">ผู้ป่วยสะสม (ปี ${selectedYear})</div><div class="v" style="color:${curCases > 0 ? thm.primary : '#059669'}">${curCases.toLocaleString()} ราย</div><div class="s">อัตรา ${curRate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · ${yoyTxt}</div></div>` +
      `<div class="kls-ex-kpi"><div class="k">ผู้เสียชีวิตสะสม (CFR)</div><div class="v" style="color:${curDeaths > 0 ? '#be123c' : '#059669'}">${curDeaths > 0 ? `🚨 ${curDeaths.toLocaleString()} ราย` : "0 ราย"}</div><div class="s">${curDeaths > 0 ? `อัตราป่วยตาย ${curCfr.toFixed(2)}%` : "✅ ปลอดภัย (อัตราป่วยตาย 0.00%)"}</div></div>` +
      `<div class="kls-ex-kpi"><div class="k">การกระจายพื้นที่</div><div class="v" style="color:#0284c7">${actT} / ${fullT.length} ตำบล</div><div class="s">สัดส่วน ${curShare.toFixed(1)}% ของจังหวัด · พบ ${actDisCnt}/${disRows.length} โรค</div></div>`;

    let tab = initialTab || "tambon";
    const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody");
    bar.innerHTML =
      `<div style="display:flex;gap:5px;flex-wrap:wrap">` +
        `<button type="button" class="kls-ex-act" data-ddt="tambon">🏘️ รายตำบล / หมู่บ้าน (${fullT.length})</button>` +
        `<button type="button" class="kls-ex-act" data-ddt="disease">🦠 จำแนกรายโรค (${actDisCnt})</button>` +
        `<button type="button" class="kls-ex-act" data-ddt="year">📅 เทียบรายปี (${yrRows.length})</button>` +
      `</div>` +
      `<div style="display:flex;gap:5px;flex-wrap:wrap">` +
        `<button type="button" class="kls-ex-act" id="distJumpMapBtn" style="background:#0284c7">🗺️ ดูบนแผนที่</button>` +
        `<button type="button" class="kls-ex-act line" id="distCopyLineBtn">📋 คัดลอกส่ง LINE</button>` +
      `</div>`;

    function renderRows(){
      bar.querySelectorAll("[data-ddt]").forEach(b => { b.style.background = b.dataset.ddt === tab ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.ddt === tab ? "#fff" : "#1e293b"; });
      if (tab === "disease") {
        const maxDC = Math.max(1, ...disRows.map(d => d.cases));
        body.innerHTML = disRows.map((d, i) =>
          `<div class="kls-ex-row">` +
            `<div class="kls-ex-rank" style="${d.cases > 0 ? '' : 'background:#dcfce7;color:#047857'}">#${i + 1}</div>` +
            `<div><strong style="font-size:13.2px">${d.emoji} ${d.short}</strong> · <b style="color:${d.cases > 0 ? thm.dark : '#059669'}">${d.cases.toLocaleString()} ราย</b>${d.deaths > 0 ? ` <span class="kls-heat-dalert">🚨 ตาย ${d.deaths}</span>` : ""}<div style="height:5px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${d.cases > 0 ? Math.max(5, Math.round(d.cases / maxDC * 100)) : 0}%;background:${d.cases > 0 ? thm.primary : '#10b981'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">อัตรา ${d.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · สัดส่วน ${d.share.toFixed(1)}% ของอำเภอ</div></div>` +
            `<span class="vph-badge ${d.cases === 0 ? 'ok' : ''}">${d.cases === 0 ? "🌿 ปลอดโรค" : `${d.share.toFixed(1)}%`}</span>` +
            `<button type="button" class="kls-ex-act" data-dd-dis="${d.key.replace(/"/g, '&quot;')}">🔎 เลือกโรค</button>` +
          `</div>`
        ).join("");
        body.querySelectorAll("[data-dd-dis]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); selectDisease(btn.getAttribute("data-dd-dis")); }; });
        return;
      }
      if (tab === "year") {
        const maxYC = Math.max(1, ...yrRows.map(y => y.cases));
        body.innerHTML = yrRows.map(y =>
          `<div class="kls-ex-row">` +
            `<div class="kls-ex-rank" style="${y.year === String(selectedYear) ? '' : 'background:#eff6ff;color:#1d4ed8'}">${y.year}</div>` +
            `<div><strong style="font-size:13.2px">ปี พ.ศ. ${y.year}</strong> · <b style="color:${y.cases > 0 ? thm.dark : '#059669'}">ป่วย ${y.cases.toLocaleString()} ราย</b>${y.deaths > 0 ? ` · <b style="color:#be123c">เสียชีวิต ${y.deaths} ราย</b>` : ""}<div style="height:6px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${y.cases > 0 ? Math.max(6, Math.round(y.cases / maxYC * 100)) : 0}%;background:${y.year === String(selectedYear) ? '#e11d48' : '#0284c7'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">อัตรา ${y.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · CFR ${y.cfr.toFixed(2)}%</div></div>` +
            `<span class="vph-badge ${y.deaths === 0 ? 'ok' : ''}">${y.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน</span>` +
            `<button type="button" class="kls-ex-act" data-dd-yr="${y.year}">📅 ดูปี ${y.year}</button>` +
          `</div>`
        ).join("");
        body.querySelectorAll("[data-dd-yr]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); if (typeof window.klsSelectYear === "function") window.klsSelectYear(btn.getAttribute("data-dd-yr")); }; });
        return;
      }
      body.innerHTML = fullT.length
        ? fullT.map((t, i) => {
            const tp = (typeof KALASIN_TAMBON_POP !== "undefined" && KALASIN_TAMBON_POP[`${dKey}|${t.name}`]) ? Number(KALASIN_TAMBON_POP[`${dKey}|${t.name}`]) : 0;
            const tr = tp > 0 ? (Number(t.cases || 0) / tp * 100000) : 0;
            const ts = curCases > 0 ? (Number(t.cases || 0) / curCases * 100) : 0;
            const vEntries = Object.entries(t.villages || {}).filter(([m, c]) => Number(m) > 0 && Number(c) > 0).sort((a, b) => Number(b[1]) - Number(a[1]));
            const vilHtml = vEntries.length
              ? `<div class="tbl-vil-wrap" style="margin-top:4px">${vEntries.slice(0, 8).map(([mStr, c]) => {
                  const coord = typeof resolveVillageCoord === "function" ? resolveVillageCoord(dKey, t.name, mStr) : { lat: 16.43, lon: 103.50, vname: "" };
                  const vn = coord.vname ? (coord.vname.startsWith("บ้าน") ? coord.vname : `บ้าน${coord.vname}`) : `หมู่ ${mStr}`;
                  const lbl = `${vn} ม.${mStr} ต.${t.name} อ.${dKey}`.replace(/'/g, "");
                  const isCl = Number(c) >= 2;
                  return `<button type="button" class="tbl-vil-chip${isCl ? " is-cluster" : ""}" data-zm-lat="${coord.lat}" data-zm-lon="${coord.lon}" data-zm-lbl="${lbl}" data-zm-c="${c}">${isCl ? "🎯 " : ""}ม.${mStr} (${c})</button>`;
                }).join("")}${vEntries.length > 8 ? `<span style="font-size:10.5px;color:#94a3b8">+${vEntries.length - 8} หมู่</span>` : ""}</div>`
              : "";
            return `<div class="kls-ex-row">` +
              `<div class="kls-ex-rank" style="${t.cases > 0 ? '' : 'background:#dcfce7;color:#047857'}">#${i + 1}</div>` +
              `<div><strong style="font-size:13.2px">ต.${t.name}</strong> · <b style="color:${t.cases > 0 ? thm.dark : '#059669'}">${Number(t.cases || 0).toLocaleString()} ราย</b>${t.deaths > 0 ? ` <span class="kls-heat-dalert">🚨 ตาย ${t.deaths}</span>` : ""}<div style="height:5px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${t.cases > 0 ? Math.max(5, Math.round(t.cases / maxTC * 100)) : 0}%;background:${t.cases > 0 ? thm.primary : '#10b981'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">${tp ? `ประชากร ${tp.toLocaleString()} คน · ` : ""}อัตรา ${tr.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · สัดส่วน ${ts.toFixed(1)}% ของอำเภอ</div>${vilHtml}</div>` +
              `<span class="vph-badge ${t.cases === 0 ? 'ok' : ''}">${t.cases === 0 ? "🌿 ปลอดโรค" : `${Number(t.cases).toLocaleString()} ราย`}</span>` +
              `<button type="button" class="kls-ex-act" data-dd-tam="${String(t.name).replace(/"/g, '&quot;')}">🔎 ดูตำบล</button>` +
            `</div>`;
          }).join("")
        : `<div style="text-align:center;padding:26px;color:#047857;background:#ecfdf5;border:1.5px dashed #86efac;border-radius:14px;font-weight:700">✅ ไม่พบข้อมูลรายตำบลใน อ.${dKey}</div>`;
      body.querySelectorAll("[data-dd-tam]").forEach(btn => {
        btn.onclick = () => window.openTambonDetailModal(dKey, btn.getAttribute("data-dd-tam"));
      });
      body.querySelectorAll("[data-zm-lat]").forEach(btn => {
        btn.onclick = () => {
          bd.classList.remove("open");
          if (typeof zoomToVpdCluster === "function") zoomToVpdCluster(Number(btn.getAttribute("data-zm-lat")), Number(btn.getAttribute("data-zm-lon")), dKey, btn.getAttribute("data-zm-lbl"), Number(btn.getAttribute("data-zm-c")));
        };
      });
    }
    bar.querySelectorAll("[data-ddt]").forEach(b => { b.onclick = () => { tab = b.dataset.ddt; renderRows(); }; });
    bar.querySelector("#distJumpMapBtn").onclick = () => { bd.classList.remove("open"); selectDistrict(dKey); document.getElementById("vpdSpotMap")?.scrollIntoView({ behavior: "smooth" }); };
    bar.querySelector("#distCopyLineBtn").onclick = function(){ copyKlsDistLine(dKey, this); };
    renderRows();
    bd.classList.add("open");
  };

  window.openTambonDetailModal = function(distName, tambonName, initialTab){
    const dKey = String(distName || "").replace(/^อ\./, "").trim();
    const tKey = String(tambonName || "").replace(/^[↳\s]+/, "").replace(/^ต\./, "").replace(/🔍/g, "").trim();
    if (!dKey || !tKey) return;
    const bd = ensureExplorerModal(), dis = diseaseObj() || {}, yd = yearObj()?.diseases || {};
    const meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    const dRaw = dis.districts?.[dKey] || { cases: 0, deaths: 0, tambons: [] };
    const fullT = getFullDistrictTambons(dKey, dRaw.tambons || []);
    const tObj = fullT.find(t => t.name === tKey) || { name: tKey, cases: 0, deaths: 0, villages: {} };
    const curCases = Number(tObj.cases || 0), curDeaths = Number(tObj.deaths || 0);
    const distCases = Number(dRaw.cases || 0);
    const tPop = (typeof KALASIN_TAMBON_POP !== "undefined" && KALASIN_TAMBON_POP[`${dKey}|${tKey}`]) ? Number(KALASIN_TAMBON_POP[`${dKey}|${tKey}`]) : 0;
    const curRate = tPop > 0 ? (curCases / tPop * 100000) : 0;
    const curCfr = curCases > 0 ? (curDeaths / curCases * 100) : 0;
    const distShare = distCases > 0 ? (curCases / distCases * 100) : 0;

    const prevYr = String(Number(selectedYear) - 1);
    const prevTObj = (VPD_DATA.years?.[prevYr]?.diseases?.[selectedDisease]?.districts?.[dKey]?.tambons || []).find(t => t.name === tKey);
    const prevCases = VPD_DATA.years?.[prevYr] ? Number(prevTObj?.cases || 0) : null;
    const yoyTxt = prevCases === null ? "ไม่มีข้อมูลปีก่อน" : (prevCases === 0 ? (curCases > 0 ? `▲ เพิ่มจาก 0 ราย (${prevYr})` : `เท่ากับปี ${prevYr} (0 ราย)`) : `${curCases >= prevCases ? "▲ +" : "▼ "}${(((curCases - prevCases) / prevCases) * 100).toFixed(1)}% เทียบปี ${prevYr} (${prevCases.toLocaleString()} ราย)`);

    // 1. Villages breakdown
    const vRows = Object.entries(tObj.villages || {})
      .filter(([m, c]) => Number(m) > 0 && Number(c) > 0)
      .map(([mStr, c]) => {
        const coord = typeof resolveVillageCoord === "function" ? resolveVillageCoord(dKey, tKey, mStr) : { lat: 16.43, lon: 103.50, vname: "" };
        const vn = coord.vname ? (coord.vname.startsWith("บ้าน") ? coord.vname : `บ้าน${coord.vname}`) : `หมู่ที่ ${mStr}`;
        return { moo: mStr, name: vn, cases: Number(c), lat: coord.lat, lon: coord.lon, isCl: Number(c) >= 2 };
      }).sort((a, b) => (b.cases - a.cases) || (Number(a.moo) - Number(b.moo)));
    const maxVC = Math.max(1, ...vRows.map(v => v.cases));
    const clCnt = vRows.filter(v => v.isCl).length;

    // 2. Sub-disease breakdown inside this tambon
    const disRows = Object.keys(yd).filter(k => k !== "all_vpd" && !(cfg.extraDiseases || []).includes(k)).map(dk => {
      const o = yd[dk] || {};
      const dt = (o.districts?.[dKey]?.tambons || []).find(t => t.name === tKey);
      const dc = Number(dt?.cases || 0), dd = Number(dt?.deaths || 0);
      const nm = (DISEASE_META[dk] && DISEASE_META[dk].short) || dk;
      const dr = tPop > 0 ? (dc / tPop * 100000) : 0;
      return { key: dk, short: nm, emoji: resolveDisEmoji(dk, nm), cases: dc, deaths: dd, rate: dr, share: curCases > 0 ? (dc / curCases * 100) : 0 };
    }).sort((a, b) => (b.cases - a.cases) || (b.deaths - a.deaths));
    const actDisCnt = disRows.filter(x => x.cases > 0).length;

    // 3. Multi-year comparison for this tambon
    const yrRows = Object.keys(VPD_DATA.years || {}).sort((a, b) => Number(b) - Number(a)).map(yk => {
      const ot = (VPD_DATA.years?.[yk]?.diseases?.[selectedDisease]?.districts?.[dKey]?.tambons || []).find(t => t.name === tKey);
      const yc = Number(ot?.cases || 0), ydth = Number(ot?.deaths || 0);
      const yrRate = tPop > 0 ? (yc / tPop * 100000) : 0;
      return { year: yk, cases: yc, deaths: ydth, rate: yrRate, cfr: yc > 0 ? (ydth / yc * 100) : 0 };
    });

    bd.querySelector("#survExTitle").textContent = `🏘️ รายละเอียดสถานการณ์ ต.${tKey} · อ.${dKey}`;
    bd.querySelector("#survExSub").textContent = `${meta.short} · ปี พ.ศ. ${selectedYear} · ประชากร ${tPop ? tPop.toLocaleString() + " คน" : "—"} · ${VPD_DATA.datecom || ""}`;

    const kpiBox = bd.querySelector("#survExKpis");
    kpiBox.style.display = "grid";
    kpiBox.innerHTML =
      `<div class="kls-ex-kpi"><div class="k">ผู้ป่วยสะสม (ปี ${selectedYear})</div><div class="v" style="color:${curCases > 0 ? thm.primary : '#059669'}">${curCases.toLocaleString()} ราย</div><div class="s">อัตรา ${curRate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · ${yoyTxt}</div></div>` +
      `<div class="kls-ex-kpi"><div class="k">ผู้เสียชีวิตสะสม (CFR)</div><div class="v" style="color:${curDeaths > 0 ? '#be123c' : '#059669'}">${curDeaths > 0 ? `🚨 ${curDeaths.toLocaleString()} ราย` : "0 ราย"}</div><div class="s">${curDeaths > 0 ? `อัตราป่วยตาย ${curCfr.toFixed(2)}%` : "✅ ปลอดภัย (อัตราป่วยตาย 0.00%)"}</div></div>` +
      `<div class="kls-ex-kpi"><div class="k">การกระจายหมู่บ้าน</div><div class="v" style="color:#0284c7">${vRows.length} หมู่บ้าน</div><div class="s">คลัสเตอร์ ≥2 ราย: ${clCnt} หมู่ · ${distShare.toFixed(1)}% ของ อ.${dKey}</div></div>`;

    let tab = initialTab || "village";
    const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody");
    bar.innerHTML =
      `<div style="display:flex;gap:5px;flex-wrap:wrap">` +
        `<button type="button" class="kls-ex-act" data-tdt="village">🏠 รายหมู่บ้าน (${vRows.length})</button>` +
        `<button type="button" class="kls-ex-act" data-tdt="disease">🦠 จำแนกรายโรค (${actDisCnt})</button>` +
        `<button type="button" class="kls-ex-act" data-tdt="year">📅 เทียบรายปี (${yrRows.length})</button>` +
      `</div>` +
      `<div style="display:flex;gap:5px;flex-wrap:wrap">` +
        `<button type="button" class="kls-ex-act" id="tamBackDistBtn" style="background:#475569">⬅️ อ.${dKey}</button>` +
        `<button type="button" class="kls-ex-act" id="tamJumpMapBtn" style="background:#0284c7">🗺️ แผนที่</button>` +
        `<button type="button" class="kls-ex-act line" id="tamCopyLineBtn">📋 LINE</button>` +
      `</div>`;

    function renderRows(){
      bar.querySelectorAll("[data-tdt]").forEach(b => { b.style.background = b.dataset.tdt === tab ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.tdt === tab ? "#fff" : "#1e293b"; });
      if (tab === "disease") {
        const maxDC = Math.max(1, ...disRows.map(d => d.cases));
        body.innerHTML = disRows.map((d, i) =>
          `<div class="kls-ex-row">` +
            `<div class="kls-ex-rank" style="${d.cases > 0 ? '' : 'background:#dcfce7;color:#047857'}">#${i + 1}</div>` +
            `<div><strong style="font-size:13.2px">${d.emoji} ${d.short}</strong> · <b style="color:${d.cases > 0 ? thm.dark : '#059669'}">${d.cases.toLocaleString()} ราย</b>${d.deaths > 0 ? ` <span class="kls-heat-dalert">🚨 ตาย ${d.deaths}</span>` : ""}<div style="height:5px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${d.cases > 0 ? Math.max(5, Math.round(d.cases / maxDC * 100)) : 0}%;background:${d.cases > 0 ? thm.primary : '#10b981'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">อัตรา ${d.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · สัดส่วน ${d.share.toFixed(1)}% ของตำบล</div></div>` +
            `<span class="vph-badge ${d.cases === 0 ? 'ok' : ''}">${d.cases === 0 ? "🌿 ปลอดโรค" : `${d.share.toFixed(1)}%`}</span>` +
            `<button type="button" class="kls-ex-act" data-td-dis="${d.key.replace(/"/g, '&quot;')}">🔎 เลือกโรค</button>` +
          `</div>`
        ).join("");
        body.querySelectorAll("[data-td-dis]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); selectDisease(btn.getAttribute("data-td-dis")); }; });
        return;
      }
      if (tab === "year") {
        const maxYC = Math.max(1, ...yrRows.map(y => y.cases));
        body.innerHTML = yrRows.map(y =>
          `<div class="kls-ex-row">` +
            `<div class="kls-ex-rank" style="${y.year === String(selectedYear) ? '' : 'background:#eff6ff;color:#1d4ed8'}">${y.year}</div>` +
            `<div><strong style="font-size:13.2px">ปี พ.ศ. ${y.year}</strong> · <b style="color:${y.cases > 0 ? thm.dark : '#059669'}">ป่วย ${y.cases.toLocaleString()} ราย</b>${y.deaths > 0 ? ` · <b style="color:#be123c">เสียชีวิต ${y.deaths} ราย</b>` : ""}<div style="height:6px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${y.cases > 0 ? Math.max(6, Math.round(y.cases / maxYC * 100)) : 0}%;background:${y.year === String(selectedYear) ? '#e11d48' : '#0284c7'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">อัตรา ${y.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน · CFR ${y.cfr.toFixed(2)}%</div></div>` +
            `<span class="vph-badge ${y.deaths === 0 ? 'ok' : ''}">${y.rate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน</span>` +
            `<button type="button" class="kls-ex-act" data-td-yr="${y.year}">📅 ดูปี ${y.year}</button>` +
          `</div>`
        ).join("");
        body.querySelectorAll("[data-td-yr]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); if (typeof window.klsSelectYear === "function") window.klsSelectYear(btn.getAttribute("data-td-yr")); }; });
        return;
      }
      body.innerHTML = vRows.length
        ? vRows.map((v, i) => {
            const lbl = `${v.name} ม.${v.moo} ต.${tKey} อ.${dKey}`.replace(/'/g, "");
            return `<div class="kls-ex-row">` +
              `<div class="kls-ex-rank" style="${v.isCl ? '' : 'background:#eff6ff;color:#1d4ed8'}">ม.${v.moo}</div>` +
              `<div><strong style="font-size:13.2px">${v.isCl ? "🎯 " : ""}${v.name} (หมู่ ${v.moo})</strong> · <b style="color:${thm.dark}">${v.cases.toLocaleString()} ราย</b><div style="height:5px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${Math.max(6, Math.round(v.cases / maxVC * 100))}%;background:${v.isCl ? '#e11d48' : thm.primary};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">สัดส่วน ${curCases > 0 ? ((v.cases / curCases) * 100).toFixed(1) : "0.0"}% ของตำบล${v.isCl ? " · เฝ้าระวังคลัสเตอร์ (≥2 ราย)" : ""}</div></div>` +
              `<span class="vph-badge ${v.isCl ? '' : 'ok'}">${v.isCl ? `🎯 คลัสเตอร์` : `${v.cases} ราย`}</span>` +
              `<button type="button" class="kls-ex-act" style="background:#0284c7" data-tvm-lat="${v.lat}" data-tvm-lon="${v.lon}" data-tvm-lbl="${lbl}" data-tvm-c="${v.cases}">🗺️ ซูมพิกัด</button>` +
            `</div>`;
          }).join("")
        : `<div style="text-align:center;padding:28px 18px;color:#047857;background:#ecfdf5;border:1.5px dashed #86efac;border-radius:14px;font-weight:700">${curCases === 0 ? "🌿 ปลอดโรค (ไม่พบรายงานผู้ป่วยในตำบลนี้)" : "ไม่พบข้อมูลแยกหมู่บ้านในรายงานนี้"}<div style="font-size:12px;font-weight:500;color:#475569;margin-top:6px">สามารถกดแท็บ "จำแนกรายโรค" หรือ "เทียบรายปี" ด้านบนได้</div></div>`;
      body.querySelectorAll("[data-tvm-lat]").forEach(btn => {
        btn.onclick = () => {
          bd.classList.remove("open");
          if (typeof zoomToVpdCluster === "function") zoomToVpdCluster(Number(btn.getAttribute("data-tvm-lat")), Number(btn.getAttribute("data-tvm-lon")), dKey, btn.getAttribute("data-tvm-lbl"), Number(btn.getAttribute("data-tvm-c")));
        };
      });
    }
    bar.querySelectorAll("[data-tdt]").forEach(b => { b.onclick = () => { tab = b.dataset.tdt; renderRows(); }; });
    bar.querySelector("#tamBackDistBtn").onclick = () => window.openDistrictDetailModal(dKey);
    bar.querySelector("#tamJumpMapBtn").onclick = () => { bd.classList.remove("open"); selectDistrict(dKey); document.getElementById("vpdSpotMap")?.scrollIntoView({ behavior: "smooth" }); };
    bar.querySelector("#tamCopyLineBtn").onclick = function(){
      const lines = [
        `🏘️ สรุปสถานการณ์ ต.${tKey} อ.${dKey} · ${meta.short} (ปี พ.ศ. ${selectedYear})`,
        `• ผู้ป่วยสะสม: ${curCases.toLocaleString()} ราย (อัตรา ${curRate.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} /แสน)`,
        `• ผู้เสียชีวิต: ${curDeaths.toLocaleString()} ราย (CFR ${curCfr.toFixed(2)}%)`,
        `• พบใน ${vRows.length} หมู่บ้าน (คลัสเตอร์ ≥2 ราย: ${clCnt} หมู่)`
      ];
      vRows.slice(0, 10).forEach((v, i) => lines.push(`${i + 1}. ${v.name} ม.${v.moo}: ${v.cases} ราย`));
      if (VPD_DATA.datecom) lines.push(`ข้อมูล ณ ${VPD_DATA.datecom}`);
      navigator.clipboard?.writeText(lines.join("\n"));
      this.textContent = "✅ คัดลอกแล้ว";
      setTimeout(() => { this.textContent = "📋 LINE"; }, 1400);
      if (typeof showVpdToast === "function") showVpdToast(`✅ คัดลอกสรุป ต.${tKey} ส่ง LINE แล้ว`);
    };
    renderRows();
    bd.classList.add("open");
  };

  window.openDeathsDetailModal = function(initialTab){
    const bd = ensureExplorerModal(), dis = diseaseObj() || {}, yd = yearObj()?.diseases || {}, meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    const isAllDist = selectedDistrict === "ทั้งหมด", prevYr = String(Number(selectedYear) - 1), prevDis = VPD_DATA.years?.[prevYr]?.diseases?.[selectedDisease] || null;
    const curDeaths = isAllDist ? Number(dis.deaths || 0) : Number(dis.districts?.[selectedDistrict]?.deaths || 0);
    const curCases = isAllDist ? Number(dis.cases || 0) : Number(dis.districts?.[selectedDistrict]?.cases || 0);
    const prevDeaths = prevDis ? (isAllDist ? Number(prevDis.deaths || 0) : Number(prevDis.districts?.[selectedDistrict]?.deaths || 0)) : null;
    const curCfr = curCases > 0 ? (curDeaths / curCases * 100) : 0;

    // 1. District & Tambon breakdown
    const allDistRows = getDistrictSummary(dis).filter(d => d.district !== "ไม่ระบุ" && (isAllDist || d.district === selectedDistrict));
    const distDeaths = allDistRows.filter(d => Number(d.deaths || 0) > 0).map(d => {
      const fullT = getFullDistrictTambons(d.district, d.tambons || []);
      const dTams = fullT.filter(t => Number(t.deaths || 0) > 0).map(t => ({ name: t.name, deaths: Number(t.deaths || 0), cases: Number(t.cases || 0) })).sort((a, b) => b.deaths - a.deaths || b.cases - a.cases);
      return { district: d.district, deaths: Number(d.deaths || 0), cases: Number(d.cases || 0), cfr: d.cases > 0 ? (d.deaths / d.cases * 100) : 0, tambons: dTams };
    }).sort((a, b) => b.deaths - a.deaths || b.cases - a.cases);
    const totalDeadTambons = distDeaths.reduce((s, r) => s + r.tambons.length, 0);

    // 2. Sub-disease breakdown (current year, current district scope)
    const disRows = Object.keys(yd).filter(k => k !== "all_vpd" && !(cfg.extraDiseases || []).includes(k)).map(dk => {
      const o = yd[dk] || {};
      const dc = isAllDist ? Number(o.cases || 0) : Number(o.districts?.[selectedDistrict]?.cases || 0);
      const dd = isAllDist ? Number(o.deaths || 0) : Number(o.districts?.[selectedDistrict]?.deaths || 0);
      const nm = (DISEASE_META[dk] && DISEASE_META[dk].short) || dk;
      return { key: dk, short: nm, emoji: resolveDisEmoji(dk, nm), deaths: dd, cases: dc, cfr: dc > 0 ? (dd / dc * 100) : 0 };
    }).sort((a, b) => b.deaths - a.deaths || b.cases - a.cases);
    const deadDisCnt = disRows.filter(x => x.deaths > 0).length;

    // 3. Multi-year comparison for current disease & district scope
    const yrRows = Object.keys(VPD_DATA.years || {}).sort((a, b) => Number(b) - Number(a)).map(yk => {
      const o = VPD_DATA.years?.[yk]?.diseases?.[selectedDisease] || {};
      const yc = isAllDist ? Number(o.cases || 0) : Number(o.districts?.[selectedDistrict]?.cases || 0);
      const ydth = isAllDist ? Number(o.deaths || 0) : Number(o.districts?.[selectedDistrict]?.deaths || 0);
      return { year: yk, deaths: ydth, cases: yc, cfr: yc > 0 ? (ydth / yc * 100) : 0 };
    });

    bd.querySelector("#survExTitle").textContent = `🕊️ รายละเอียดผู้เสียชีวิต · ${meta.short}`;
    bd.querySelector("#survExSub").textContent = `${isAllDist ? "ทั้งจังหวัดกาฬสินธุ์ (18 อำเภอ)" : "อำเภอ" + selectedDistrict} · ปี พ.ศ. ${selectedYear} · ${VPD_DATA.datecom || ""}`;

    const deltaTxt = prevDeaths === null ? "ไม่มีข้อมูลปีก่อน" : (curDeaths > prevDeaths ? `▲ +${(curDeaths - prevDeaths).toLocaleString()} จากปี ${prevYr} (${prevDeaths} ราย)` : (curDeaths < prevDeaths ? `▼ ${(curDeaths - prevDeaths).toLocaleString()} จากปี ${prevYr} (${prevDeaths} ราย)` : `เท่ากับปี ${prevYr} (${prevDeaths} ราย)`));
    const kpiBox = bd.querySelector("#survExKpis");
    kpiBox.style.display = "grid";
    kpiBox.innerHTML =
      `<div class="kls-ex-kpi"><div class="k">ผู้เสียชีวิตสะสม (ปี ${selectedYear})</div><div class="v" style="color:${curDeaths > 0 ? '#be123c' : '#059669'}">${curDeaths.toLocaleString()} ราย</div><div class="s">${deltaTxt}</div></div>` +
      `<div class="kls-ex-kpi"><div class="k">อัตราป่วยตาย (CFR)</div><div class="v" style="color:${curCfr > 0 ? '#d97706' : '#059669'}">${curCfr.toFixed(2)}%</div><div class="s">จากผู้ป่วยสะสม ${curCases.toLocaleString()} ราย</div></div>` +
      `<div class="kls-ex-kpi"><div class="k">พื้นที่พบผู้เสียชีวิต</div><div class="v" style="color:#0284c7">${distDeaths.length} / ${isAllDist ? 18 : 1} อำเภอ</div><div class="s">${totalDeadTambons} ตำบล · ${deadDisCnt} ชนิดโรค</div></div>`;

    let tab = initialTab || "area";
    const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody");
    bar.innerHTML =
      `<div style="display:flex;gap:5px;flex-wrap:wrap">` +
        `<button type="button" class="kls-ex-act" data-dt="area">📍 รายอำเภอ / ตำบล (${distDeaths.length})</button>` +
        `<button type="button" class="kls-ex-act" data-dt="disease">🦠 จำแนกรายโรค (${deadDisCnt})</button>` +
        `<button type="button" class="kls-ex-act" data-dt="year">📅 เทียบรายปี (${yrRows.length})</button>` +
      `</div>` +
      `<button type="button" class="kls-ex-act line" id="dthCopyLineBtn">📋 คัดลอกสรุปส่ง LINE</button>`;

    function renderRows(){
      bar.querySelectorAll("[data-dt]").forEach(b => { b.style.background = b.dataset.dt === tab ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.dt === tab ? "#fff" : "#1e293b"; });
      if (tab === "disease") {
        body.innerHTML = disRows.map((d, i) => `<div class="kls-ex-row"><div class="kls-ex-rank" style="${d.deaths > 0 ? '' : 'background:#dcfce7;color:#047857'}">#${i + 1}</div><div><strong style="font-size:13.2px">${d.emoji} ${d.short}</strong> · <b style="color:${d.deaths > 0 ? '#be123c' : '#059669'}">เสียชีวิต ${d.deaths.toLocaleString()} ราย</b><div style="font-size:11px;color:#64748b">ผู้ป่วย ${d.cases.toLocaleString()} ราย · CFR ${d.cfr.toFixed(2)}%</div></div><span class="vph-badge ${d.deaths === 0 ? 'ok' : ''}">${d.deaths === 0 ? "✅ 0 ราย" : `🚨 ${d.deaths} ราย`}</span><button type="button" class="kls-ex-act" data-dth-dis="${d.key.replace(/"/g, '&quot;')}">🔎 เลือกโรค</button></div>`).join("");
        body.querySelectorAll("[data-dth-dis]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); selectDisease(btn.getAttribute("data-dth-dis")); }; });
        return;
      }
      if (tab === "year") {
        const maxD = Math.max(1, ...yrRows.map(y => y.deaths));
        body.innerHTML = yrRows.map(y => `<div class="kls-ex-row"><div class="kls-ex-rank" style="${y.year === String(selectedYear) ? '' : 'background:#eff6ff;color:#1d4ed8'}">${y.year}</div><div><strong style="font-size:13.2px">ปี พ.ศ. ${y.year}</strong> · <b style="color:${y.deaths > 0 ? '#be123c' : '#059669'}">เสียชีวิต ${y.deaths.toLocaleString()} ราย</b><div style="height:6px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${y.deaths > 0 ? Math.max(6, Math.round(y.deaths / maxD * 100)) : 0}%;background:${y.deaths > 0 ? '#e11d48' : '#10b981'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">ผู้ป่วยสะสม ${y.cases.toLocaleString()} ราย · CFR ${y.cfr.toFixed(2)}%</div></div><span class="vph-badge ${y.deaths === 0 ? 'ok' : ''}">${y.cfr.toFixed(2)}%</span><button type="button" class="kls-ex-act" data-dth-yr="${y.year}">📅 ดูปี ${y.year}</button></div>`).join("");
        body.querySelectorAll("[data-dth-yr]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); if (typeof window.klsSelectYear === "function") window.klsSelectYear(btn.getAttribute("data-dth-yr")); }; });
        return;
      }
      body.innerHTML = distDeaths.length
        ? distDeaths.map((r, i) => `<div class="kls-ex-row"><div class="kls-ex-rank">#${i + 1}</div><div><strong style="font-size:13.5px">อ.${r.district}</strong> · <b style="color:#be123c">เสียชีวิต ${r.deaths.toLocaleString()} ราย</b> <span style="font-size:11.2px;color:#475569">(ป่วย ${r.cases.toLocaleString()} · CFR ${r.cfr.toFixed(2)}%)</span><div style="font-size:11.2px;color:#64748b;margin-top:2px">${r.tambons.length ? "ตำบลที่พบ: " + r.tambons.map(t => `ต.${t.name} (${t.deaths} ราย)`).join(", ") : "ไม่ระบุตำบล"}</div></div><span class="vph-badge">🚨 ${r.deaths} ราย</span><button type="button" class="kls-ex-act" data-dth-dist="${r.district}">🔎 เจาะพื้นที่</button></div>`).join("")
        : `<div style="text-align:center;padding:28px 18px;color:#047857;background:#ecfdf5;border:1.5px dashed #86efac;border-radius:14px;font-weight:700">✅ ไม่พบรายงานผู้เสียชีวิต (0 ราย · อัตราป่วยตาย 0.00%)<div style="font-size:12px;font-weight:500;color:#475569;margin-top:6px">สามารถกดแท็บ "จำแนกรายโรค" หรือ "เทียบรายปี" ด้านบนเพื่อดูข้อมูลเปรียบเทียบเพิ่มเติมได้</div></div>`;
      body.querySelectorAll("[data-dth-dist]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); selectDistrict(btn.getAttribute("data-dth-dist")); }; });
    }
    bar.querySelectorAll("[data-dt]").forEach(b => { b.onclick = () => { tab = b.dataset.dt; renderRows(); }; });
    bar.querySelector("#dthCopyLineBtn").onclick = function(){
      const lines = [`🕊️ สรุปผู้เสียชีวิต · ${meta.short} (ปี พ.ศ. ${selectedYear})`, `• พื้นที่: ${isAllDist ? "ทั้งจังหวัดกาฬสินธุ์" : "อ." + selectedDistrict}`, `• เสียชีวิตสะสม: ${curDeaths.toLocaleString()} ราย (ป่วย ${curCases.toLocaleString()} ราย · CFR ${curCfr.toFixed(2)}%)`, `• เทียบปีก่อน: ${deltaTxt}`];
      if (distDeaths.length) distDeaths.forEach((r, i) => lines.push(`${i + 1}. อ.${r.district}: ${r.deaths} ราย${r.tambons.length ? " [" + r.tambons.map(t => `ต.${t.name} ${t.deaths}`).join(", ") + "]" : ""}`));
      else lines.push("✅ ปลอดผู้เสียชีวิตในขอบเขตที่เลือก");
      navigator.clipboard?.writeText(lines.join("\n"));
      this.textContent = "✅ คัดลอกแล้ว!";
      setTimeout(() => { this.textContent = "📋 คัดลอกสรุปส่ง LINE"; }, 1500);
    };
    renderRows();
    bd.classList.add("open");
  };

  window.openOutbreakWatchModal = function(initialTab){
    const bd = ensureExplorerModal(), dis = diseaseObj() || {}, meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    const { wCurRaw, wPrevRaw, wMedRaw, prevYr } = getCompleteWeeklySeries(dis, selectedYear, selectedDisease), len = Math.max(wCurRaw.length, wMedRaw.length, wPrevRaw.length, 52);
    const curStyle = getLockedYearStyle(selectedYear), compStyle = getLockedYearStyle(prevYr), weeks = [];
    let lastW = -1, peakW = 1, peakVal = 0;
    for (let i = 0; i < len; i++) { const cur = Number(wCurRaw[i] || 0), prev = Number(wPrevRaw[i] || 0), med = Number(wMedRaw[i] || 0); if (cur > 0) lastW = i; if (cur > peakVal) { peakVal = cur; peakW = i + 1; } weeks.push({ wk: i + 1, mo: weekApproxMonth(i + 1), cur, prev, med, diffMed: Number((cur - med).toFixed(1)), isOver: cur > 0 && med > 0 && cur > med }); }
    const rep = lastW >= 0 ? weeks.slice(0, lastW + 1) : weeks, overW = rep.filter(w => w.isOver).sort((a, b) => b.diffMed - a.diffMed || b.wk - a.wk), yd = yearObj()?.diseases || {};
    const subS = Object.keys(yd).filter(dk => dk !== "all_vpd").map(dk => { const dObj = yd[dk] || {}, s = getCompleteWeeklySeries(dObj, selectedYear, dk); let lw = -1, ov = 0, pV = 0, pW = 1; for (let i = 0; i < s.wCurRaw.length; i++) { const v = Number(s.wCurRaw[i] || 0); if (v > 0) lw = i; if (v > pV) { pV = v; pW = i + 1; } if (v > 0 && Number(s.wMedRaw[i] || 0) > 0 && v > Number(s.wMedRaw[i] || 0)) ov++; } const cL = lw >= 0 ? Number(s.wCurRaw[lw] || 0) : 0, mL = lw >= 0 ? Number(s.wMedRaw[lw] || 0) : 0; return { key: dk, short: (DISEASE_META[dk] || { short: dk }).short, cases: Number(dObj.cases || 0), lastWk: lw >= 0 ? lw + 1 : 0, curLast: cL, medLast: mL, diffLast: Number((cL - mL).toFixed(1)), overLast: lw >= 0 && mL > 0 && cL > mL, ovCnt: ov, pkW: pW, pkV: pV }; }).sort((a, b) => (Number(b.overLast) - Number(a.overLast)) || b.diffLast - a.diffLast || b.cases - a.cases);
    bd.querySelector("#survExTitle").textContent = `🚨 เตือนภัยเกินค่ามัธยฐาน 5 ปี · ${meta.short}`;
    bd.querySelector("#survExSub").textContent = `ปี พ.ศ. ${selectedYear} เทียบปี ${prevYr} และค่ามัธยฐาน 5 ปีย้อนหลัง`;
    const kpiBox = bd.querySelector("#survExKpis"), lastObj = lastW >= 0 ? weeks[lastW] : { wk: 1, cur: 0, med: 0, diffMed: 0 };
    kpiBox.style.display = "grid";
    kpiBox.innerHTML = `<div class="kls-ex-kpi"><div class="k">สัปดาห์ล่าสุด (W${lastObj.wk})</div><div class="v" style="color:${lastObj.diffMed > 0 ? '#e11d48' : '#059669'}">${lastObj.cur.toLocaleString()} ราย</div><div class="s">มัธยฐาน: ${lastObj.med.toFixed(1)} (${lastObj.diffMed >= 0 ? '+' : ''}${lastObj.diffMed})</div></div><div class="kls-ex-kpi"><div class="k">เกินมัธยฐานปีนี้</div><div class="v" style="color:${overW.length > 0 ? '#be123c' : '#059669'}">${overW.length} / ${Math.max(1, lastW + 1)} สัปดาห์</div><div class="s">คิดเป็น ${((overW.length / Math.max(1, lastW + 1)) * 100).toFixed(0)}%</div></div><div class="kls-ex-kpi"><div class="k">พีคสูงสุด (Peak)</div><div class="v" style="color:${curStyle.line}">W${peakW} (${weekApproxMonth(peakW)}) · ${peakVal.toLocaleString()}</div><div class="s">สะสม ${(dis.cases || 0).toLocaleString()} ราย</div></div>`;
    let tab = initialTab || (overW.length ? "over" : "all");
    const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody");
    bar.innerHTML = `<div style="display:flex;gap:5px;flex-wrap:wrap"><button type="button" class="kls-ex-act" data-obt="over">🚨 เกินเกณฑ์ (${overW.length})</button><button type="button" class="kls-ex-act" data-obt="all">📅 ทุกสัปดาห์</button><button type="button" class="kls-ex-act" data-obt="diseases">🦠 เทียบทุกโรคย่อย (${subS.length})</button></div><button type="button" class="kls-ex-act line" id="obCopyLineBtn">📋 คัดลอกส่ง LINE</button>`;
    const maxW = Math.max(1, ...weeks.map(w => Math.max(w.cur, w.med, w.prev)));
    function renderRows(){
      bar.querySelectorAll("[data-obt]").forEach(b => { b.style.background = b.dataset.obt === tab ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.obt === tab ? "#fff" : "#1e293b"; });
      if (tab === "diseases") {
        body.innerHTML = subS.map((s, i) => `<div class="kls-ex-row"><div class="kls-ex-rank">#${i + 1}</div><div><strong style="font-size:13.2px">${resolveDisEmoji(s.key, s.short)} ${s.short}</strong> · <b style="color:${curStyle.line}">${s.cases.toLocaleString()} ราย</b><div style="font-size:11px;color:#64748b">${s.lastWk > 0 ? `W${s.lastWk}: ${s.curLast} (มัธยฐาน ${s.medLast.toFixed(1)}) · เกิน ${s.ovCnt} สัปดาห์` : "0 ราย"}</div></div><span class="vph-badge ${s.overLast ? '' : 'ok'}">${s.overLast ? `🚨 +${s.diffLast}` : "ปกติ"}</span><button type="button" class="kls-ex-act" data-go-dis="${s.key.replace(/"/g, '&quot;')}">🔎 เลือก</button></div>`).join("");
        body.querySelectorAll("[data-go-dis]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); selectDisease(btn.getAttribute("data-go-dis")); }; });
        return;
      }
      const list = tab === "over" ? overW : [...rep].reverse();
      body.innerHTML = list.length ? list.map(w => `<div class="kls-ex-row"><div class="kls-ex-rank" style="${w.isOver ? '' : 'background:#e2e8f0;color:#334155'}">W${w.wk}</div><div><div style="display:flex;gap:7px;flex-wrap:wrap;font-size:12px"><b>W${w.wk} (${w.mo})</b><span style="font-weight:800;color:${curStyle.line}">ปี ${selectedYear}: ${w.cur}</span><span style="font-weight:700;color:${compStyle.line}">ปี ${prevYr}: ${w.prev}</span><span style="color:#475569">มัธยฐาน: ${w.med.toFixed(1)}</span></div><div style="position:relative;height:6px;background:#e2e8f0;border-radius:999px;margin-top:5px;overflow:hidden"><div style="height:100%;width:${Math.round(w.cur / maxW * 100)}%;background:${curStyle.line}"></div><div style="position:absolute;top:0;bottom:0;left:${Math.round(w.med / maxW * 100)}%;width:2px;background:#0f172a"></div></div></div><span class="vph-badge ${w.isOver ? '' : 'ok'}">${w.isOver ? `🚨 +${w.diffMed}` : "✅ ปกติ"}</span><button type="button" class="kls-ex-act" onclick="document.getElementById('survExplorerModal').classList.remove('open');document.getElementById('weeklyChart')?.scrollIntoView({behavior:'smooth',block:'center'})">📈 กราฟ</button></div>`).join("") : '<div style="text-align:center;padding:24px;color:#059669;font-weight:700">✅ ไม่มีสัปดาห์ใดเกินมัธยฐาน 5 ปี</div>';
    }
    bar.querySelectorAll("[data-obt]").forEach(b => { b.onclick = () => { tab = b.dataset.obt; renderRows(); }; });
    bar.querySelector("#obCopyLineBtn").onclick = function(){ navigator.clipboard?.writeText([`🚨 เฝ้าระวังเกินค่ามัธยฐาน 5 ปี · ${meta.short} (ปี ${selectedYear})`, `• W${lastObj.wk}: ${lastObj.cur} ราย (มัธยฐาน ${lastObj.med.toFixed(1)}) | เกิน ${overW.length} สัปดาห์`].concat(overW.slice(0, 12).map((w, i) => `${i + 1}. W${w.wk} (${w.mo}): ${w.cur} ราย (+${w.diffMed})`)).join("\n")); this.textContent = "✅ คัดลอกแล้ว!"; setTimeout(() => { this.textContent = "📋 คัดลอกส่ง LINE"; }, 1500); };
    renderRows(); bd.classList.add("open");
  };

  window.openAgeAlertModal = function(){
    const bd = ensureExplorerModal(), dis = diseaseObj() || {}, meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle }, totPop = getTotPop();
    const share = { "<1": 0.009, "1-4": 0.036, "5-9": 0.054, "10-14": 0.058, "15-19": 0.062, "20-29": 0.135, "30-39": 0.142, "40-49": 0.152, "50-59": 0.156, "60+": 0.232 };
    const chrono = getDynamicAgeEntries(dis.age).map(e => Object.assign({}, e, { ageRate: e.cnt / Math.max(1000, Math.round(totPop * (share[e.shortLbl] || 0.1))) * 100000, groupTag: e.startAge < 5 ? "เด็กเล็ก" : (e.startAge < 15 ? "วัยเรียน" : (e.startAge >= 60 ? "ผู้สูงอายุ 608" : "วัยทำงาน")), advice: e.startAge < 5 ? "คัดกรอง ศพด. ทำความสะอาดของเล่น" : (e.startAge < 15 ? "คัดกรองโรงเรียนและเฝ้าระวังคลัสเตอร์" : (e.startAge >= 60 ? "เฝ้าระวังภาวะแทรกซ้อน IPD กลุ่ม 608" : "สุขอนามัยส่วนบุคคลและสถานที่ทำงาน")) }));
    const totAge = chrono.reduce((s, x) => s + x.cnt, 0), child = chrono.filter(x => x.startAge < 15).reduce((s, x) => s + x.cnt, 0), work = chrono.filter(x => x.startAge >= 15 && x.startAge < 60).reduce((s, x) => s + x.cnt, 0), elder = chrono.filter(x => x.startAge >= 60).reduce((s, x) => s + x.cnt, 0);
    const ps = c => totAge > 0 ? (c / totAge * 100).toFixed(1) + "%" : "0.0%";
    bd.querySelector("#survExTitle").textContent = `👶 ผู้ป่วยจำแนกตามกลุ่มอายุครบทุกช่วงวัย · ${meta.short}`;
    bd.querySelector("#survExSub").textContent = `ปี พ.ศ. ${selectedYear} · รวม ${totAge.toLocaleString()} ราย`;
    const kpiBox = bd.querySelector("#survExKpis"); kpiBox.style.display = "grid";
    kpiBox.innerHTML = `<div class="kls-ex-kpi"><div class="k">👶 เด็ก 0–14 ปี</div><div class="v" style="color:#e11d48">${child.toLocaleString()} ราย (${ps(child)})</div></div><div class="kls-ex-kpi"><div class="k">🧑 วัยทำงาน 15–59 ปี</div><div class="v" style="color:#0284c7">${work.toLocaleString()} ราย (${ps(work)})</div></div><div class="kls-ex-kpi"><div class="k">🧓 ผู้สูงอายุ 60+ ปี</div><div class="v" style="color:#d97706">${elder.toLocaleString()} ราย (${ps(elder)})</div></div>`;
    let sortMode = "desc"; const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody"), maxCnt = Math.max(1, ...chrono.map(x => x.cnt));
    bar.innerHTML = `<div style="display:flex;gap:5px;flex-wrap:wrap"><button type="button" class="kls-ex-act" data-ags="desc">🔥 ผู้ป่วยสูงสุด</button><button type="button" class="kls-ex-act" data-ags="chrono">📊 เรียงตามวัย</button></div><button type="button" class="kls-ex-act line" id="agCopyLineBtn">📋 คัดลอกส่ง LINE</button>`;
    function renderRows(){
      bar.querySelectorAll("[data-ags]").forEach(b => { b.style.background = b.dataset.ags === sortMode ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.ags === sortMode ? "#fff" : "#1e293b"; });
      const list = sortMode === "desc" ? [...chrono].sort((a, b) => b.cnt - a.cnt || a.startAge - b.startAge) : chrono;
      body.innerHTML = list.map((x, i) => `<div class="kls-ex-row"><div class="kls-ex-rank" style="${x.cnt === maxCnt && x.cnt > 0 ? '' : 'background:#eff6ff;color:#1d4ed8'}">${sortMode === "desc" ? "#" + (i + 1) : x.shortLbl}</div><div><div style="display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap"><strong style="font-size:13.2px">อายุ ${x.label} <small style="color:#64748b">(${x.groupTag})</small></strong><span style="font-size:11.2px;font-weight:700">~${x.ageRate.toFixed(1)} /แสน</span></div><div style="height:6px;background:#e2e8f0;border-radius:999px;margin:4px 0"><div style="height:100%;width:${x.cnt > 0 ? Math.max(4, Math.round(x.cnt / maxCnt * 100)) : 0}%;background:${x.cnt === maxCnt ? '#e11d48' : '#0284c7'};border-radius:999px"></div></div><div style="font-size:11px;color:#64748b">💡 ${x.advice}</div></div><span class="vph-badge ${x.cnt === 0 ? 'ok' : ''}">${x.cnt.toLocaleString()} ราย (${totAge > 0 ? (x.cnt / totAge * 100).toFixed(1) : "0.0"}%)</span><button type="button" class="kls-ex-act" onclick="document.getElementById('survExplorerModal').classList.remove('open');document.getElementById('ageChart')?.scrollIntoView({behavior:'smooth',block:'center'})">📊 กราฟ</button></div>`).join("");
    }
    bar.querySelectorAll("[data-ags]").forEach(b => { b.onclick = () => { sortMode = b.dataset.ags; renderRows(); }; });
    bar.querySelector("#agCopyLineBtn").onclick = function(){ navigator.clipboard?.writeText([`👶 สรุปกลุ่มอายุ · ${meta.short} (ปี ${selectedYear})`, `• เด็ก 0–14 ปี: ${child} (${ps(child)}) | วัยทำงาน: ${work} (${ps(work)}) | 60+ ปี: ${elder} (${ps(elder)})`].concat([...chrono].sort((a, b) => b.cnt - a.cnt).map((x, i) => `${i + 1}. อายุ ${x.label}: ${x.cnt} ราย (${totAge > 0 ? (x.cnt / totAge * 100).toFixed(1) : "0.0"}%)`)).join("\n")); this.textContent = "✅ คัดลอกแล้ว!"; setTimeout(() => { this.textContent = "📋 คัดลอกส่ง LINE"; }, 1500); };
    renderRows(); bd.classList.add("open");
  };

  window.openAllClustersModal = function(){
    const bd = ensureExplorerModal(), dis = diseaseObj() || {}, meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    bd.querySelector("#survExKpis").style.display = "none";
    const allC = getVpdClusters(dis), byD = {};
    allC.forEach(c => { byD[c.district] = (byD[c.district] || 0) + 1; });
    const distsSorted = Object.keys(byD).sort((a, b) => byD[b] - byD[a] || a.localeCompare(b, "th"));
    bd.querySelector("#survExTitle").textContent = `🎯 จุดคลัสเตอร์ต้องสอบสวนโรคทั้งหมด (${allC.length} จุด)`;
    bd.querySelector("#survExSub").textContent = `${meta.short} · ปี พ.ศ. ${selectedYear} · รวม ${allC.reduce((s, c) => s + c.cases, 0).toLocaleString()} ราย`;
    let activeDist = "";
    const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody");
    bar.innerHTML = `<div class="kls-ex-chips"><button type="button" class="kls-ex-act" data-cd="">📍 ทุกอำเภอ (${allC.length})</button>${distsSorted.map(d => `<button type="button" class="kls-ex-act" data-cd="${d}">อ.${d} (${byD[d]})</button>`).join("")}</div><input type="text" class="kls-ex-input" id="clSearchInput" placeholder="🔍 ค้นหาหมู่บ้าน / ตำบล..." style="flex:1;min-width:160px"><button type="button" class="kls-ex-act line" id="clCopyLineBtn">📋 คัดลอกส่ง LINE</button>`;
    function renderList(){
      bar.querySelectorAll("[data-cd]").forEach(b => { b.style.background = b.dataset.cd === activeDist ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.cd === activeDist ? "#fff" : "#1e293b"; });
      const q = (bar.querySelector("#clSearchInput").value || "").trim().toLowerCase();
      const filtered = allC.filter(c => (!activeDist || c.district === activeDist) && (!q || (c.label + " " + c.district + " " + c.tambon).toLowerCase().includes(q)));
      body.innerHTML = filtered.length ? filtered.map((c, idx) => `<div class="kls-ex-row"><div class="kls-ex-rank">#${idx + 1}</div><div><strong style="font-size:13.2px">${c.label}</strong><div style="font-size:11.2px;color:#64748b">ต.${c.tambon} · อ.${c.district}</div></div><span class="vph-badge">🚨 ${c.cases.toLocaleString()} ราย</span><button type="button" class="kls-ex-act" data-ci="${allC.indexOf(c)}">🗺️ ชี้จุด</button></div>`).join("") : '<div style="text-align:center;padding:24px;color:#64748b">ไม่พบจุดคลัสเตอร์</div>';
      body.querySelectorAll("[data-ci]").forEach(btn => { btn.onclick = () => { const it = allC[Number(btn.dataset.ci)]; bd.classList.remove("open"); if (it && typeof zoomToVpdCluster === "function") zoomToVpdCluster(it.lat, it.lon, it.district, it.label, it.cases); }; });
    }
    bar.querySelectorAll("[data-cd]").forEach(b => { b.onclick = () => { activeDist = b.dataset.cd; renderList(); }; });
    bar.querySelector("#clSearchInput").oninput = renderList;
    bar.querySelector("#clCopyLineBtn").onclick = function(){ navigator.clipboard?.writeText([`🎯 คลัสเตอร์ ${meta.short} ปี ${selectedYear} (${allC.length} จุด)`].concat(allC.slice(0, 40).map((c, i) => `${i + 1}. ${c.label}: ${c.cases} ราย`)).join("\n")); this.textContent = "✅ คัดลอกแล้ว!"; setTimeout(() => { this.textContent = "📋 คัดลอกส่ง LINE"; }, 1500); };
    renderList(); bd.classList.add("open");
  };

  window.openSpatialSpreadModal = function(initialTab){
    const bd = ensureExplorerModal(), meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    bd.querySelector("#survExKpis").style.display = "none";
    const rows = computeSpatialRows().sort((a, b) => b.cases - a.cases || b.spreadPct - a.spreadPct), priority = rows.filter(r => r.tier === "crit" || r.tier === "warn"), withCases = rows.filter(r => r.cases > 0);
    let tab = initialTab || (priority.length ? "priority" : "all");
    bd.querySelector("#survExTitle").textContent = `🗺️ การกระจายโรคเชิงพื้นที่รายอำเภอ · ${meta.short}`;
    bd.querySelector("#survExSub").textContent = `ปี พ.ศ. ${selectedYear} · เป้าหมายควบคุม ${priority.length} อำเภอ · พบผู้ป่วย ${withCases.length}/18 อำเภอ`;
    const bar = bd.querySelector("#survExToolbar"), body = bd.querySelector("#survExBody");
    bar.innerHTML = `<div style="display:flex;gap:5px;flex-wrap:wrap"><button type="button" class="kls-ex-act" data-st="priority">🚨 เป้าหมาย (${priority.length})</button><button type="button" class="kls-ex-act" data-st="cases">📍 พบโรค (${withCases.length})</button><button type="button" class="kls-ex-act" data-st="all">🏘️ ครบ 18 อำเภอ</button></div><button type="button" class="kls-ex-act line" id="spCopyLineBtn">📋 คัดลอกส่ง LINE</button>`;
    function renderRows(){
      bar.querySelectorAll("[data-st]").forEach(b => { b.style.background = b.dataset.st === tab ? thm.primary : "#e2e8f0"; b.style.color = b.dataset.st === tab ? "#fff" : "#1e293b"; });
      const list = tab === "priority" ? priority : (tab === "cases" ? withCases : rows);
      body.innerHTML = list.length ? list.map((r, i) => `<div class="kls-ex-row"><div class="kls-ex-rank">#${i + 1}</div><div><strong style="font-size:13.5px">อ.${r.district}</strong> · <b style="color:#be123c">${r.cases.toLocaleString()} ราย</b> <span style="font-size:11.5px;color:#334155">(${r.rate.toFixed(2)} /แสน)</span><div style="font-size:11px;color:#64748b">${r.topTambons ? "ตำบลสูงสุด: " + r.topTambons : "ปลอดโรคครบทุกตำบล"}</div></div><span class="vph-badge ${r.cases === 0 ? 'ok' : ''}">พบ ${r.actT}/${r.totT} ต. (${r.spreadPct.toFixed(0)}%)</span><button type="button" class="kls-ex-act" data-gd="${r.district}">🔎 เจาะลึก</button></div>`).join("") : '<div style="text-align:center;padding:24px;color:#059669">✅ ไม่มีอำเภอในหมวดนี้</div>';
      body.querySelectorAll("[data-gd]").forEach(btn => { btn.onclick = () => { bd.classList.remove("open"); selectDistrict(btn.dataset.gd); document.getElementById("vpdSpotMap")?.scrollIntoView({ behavior: "smooth", block: "center" }); }; });
    }
    bar.querySelectorAll("[data-st]").forEach(b => { b.onclick = () => { tab = b.dataset.st; renderRows(); }; });
    bar.querySelector("#spCopyLineBtn").onclick = function(){ navigator.clipboard?.writeText([`🗺️ การกระจายโรค ${meta.short} ปี ${selectedYear}`].concat((priority.length ? priority : withCases).map((r, i) => `${i + 1}. อ.${r.district}: ${r.cases} ราย (${r.rate.toFixed(2)}/แสน · พบ ${r.actT}/${r.totT} ต.)`)).join("\n")); this.textContent = "✅ คัดลอกแล้ว!"; setTimeout(() => { this.textContent = "📋 คัดลอกส่ง LINE"; }, 1500); };
    renderRows(); bd.classList.add("open");
  };

  function collectExecIntel(){
    const dis = diseaseObj() || {}, meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle, label: cfg.title }, isAll = selectedDistrict === "ทั้งหมด";
    const spRows = computeSpatialRows().sort((a, b) => b.cases - a.cases || b.rate - a.rate), totPop = getTotPop(), prevYr = String(Number(selectedYear) - 1);
    let cases = Number(dis.cases || 0), deaths = Number(dis.deaths || 0), pop = totPop, prevCases = VPD_DATA.years?.[prevYr]?.diseases?.[selectedDisease]?.cases ?? null;
    if (!isAll) { const f = spRows.find(r => r.district === selectedDistrict); cases = f ? f.cases : 0; deaths = f ? f.deaths : 0; pop = f ? f.pop : 53332; prevCases = f ? f.prevCases : null; }
    const rate = pop > 0 ? (cases / pop * 100000) : Number(dis.rate || 0), cfr = cases > 0 ? (deaths / cases * 100) : 0, ipd = Number(dis.ipd || 0), opd = Number(dis.opd || 0), ipdPct = (ipd + opd) > 0 ? (ipd / (ipd + opd) * 100) : 0;
    const affectedDists = spRows.filter(r => r.cases > 0), zeroDists = spRows.filter(r => r.cases === 0), clusters = getVpdClusters(dis), ageE = getDynamicAgeEntries(dis.age), totAge = ageE.reduce((s, x) => s + x.cnt, 0);
    const ageTop = ageE.filter(x => x.cnt > 0).sort((a, b) => b.cnt - a.cnt).slice(0, 3).map(x => ({ label: x.label, cnt: x.cnt, pct: totAge > 0 ? (x.cnt / totAge * 100).toFixed(1) : "0.0" }));
    const { wCurRaw: wCur, wMedRaw: wMed } = getCompleteWeeklySeries(dis, selectedYear, selectedDisease);
    let lastW = -1, peakW = 0, peakVal = 0; for (let i = 0; i < wCur.length; i++) { const v = Number(wCur[i] || 0); if (v > 0) lastW = i; if (v > peakVal) { peakVal = v; peakW = i + 1; } }
    let wkTrendTxt = peakVal > 0 ? `สูงสุด W${peakW} (${peakVal} ราย)` : "ไม่พบผู้ป่วยรายสัปดาห์";
    if (lastW >= 0 && wMed.some(v => v > 0)) { const cv = wCur[lastW] || 0, mv = wMed[lastW] || 0, df = cv - mv; wkTrendTxt = df > 0 ? `🚨 W${lastW + 1} สูงกว่ามัธยฐาน (${cv} vs ${mv.toFixed(0)} · +${df.toFixed(0)})` : `✅ W${lastW + 1} ไม่เกินมัธยฐาน (${cv} vs ${mv.toFixed(0)})`; }
    let actionLine = cfg.controlAction || "เฝ้าระวังเชิงรุก สอบสวนเร็ว และควบคุมแหล่งแพร่โรค";
    if (isVpd) { const vk = DEFAULT_VPD_VAC_MAP[selectedDisease], vI = vk && typeof VPD_VAC_REF !== "undefined" ? VPD_VAC_REF[vk] : null; if (vI) actionLine = `วัคซีน ${vI.baseName || vI.label} (ปีงบฯ ${vI.fiscalYear}): เฉลี่ย ${Number(vI.provPct || 0).toFixed(1)}% (ต่ำกว่า 95% จำนวน ${Object.values(vI.districts || {}).map(Number).filter(v => v < 95).length}/18 อำเภอ)`; }
    return { dis, meta, isAll, scopeName: isAll ? "ทั้งจังหวัดกาฬสินธุ์ (18 อำเภอ)" : `อำเภอ${selectedDistrict}`, spRows, cases, deaths, rate, cfr, prevCases, prevYr, ipd, opd, ipdPct, male: Number(dis.male || 0), female: Number(dis.female || 0), affectedDists, zeroDists, actTambons: spRows.reduce((s, r) => s + r.actT, 0), totTambons: spRows.reduce((s, r) => s + r.totT, 0) || 134, clusters, ageTop, wkTrendTxt, actionLine, curFile: (window.location.pathname || "").split("/").pop() || cfg.href };
  }

  window.copyLineSummary = async function(btn){
    const d = collectExecIntel(), lines = [`📑 สรุปผู้บริหาร: ${d.meta.label}`, `📌 ${d.scopeName} | ปี พ.ศ. ${selectedYear}`, `🕒 ${VPD_DATA.datecom || ""}`, `• ผู้ป่วยสะสม: ${d.cases.toLocaleString()} ราย (${d.rate.toFixed(2)} /แสน) | เสียชีวิต ${d.deaths} ราย (CFR ${d.cfr.toFixed(2)}%)`, `• IPD ${d.ipd.toLocaleString()} (${d.ipdPct.toFixed(1)}%) : OPD ${d.opd.toLocaleString()} | พบโรค ${d.affectedDists.length}/18 อำเภอ (${d.actTambons}/${d.totTambons} ต.)`, `• แนวโน้ม: ${d.wkTrendTxt} | คลัสเตอร์ ${d.clusters.length} จุด`, d.ageTop.length ? `• กลุ่มอายุเสี่ยง: ${d.ageTop.map(a => `${a.label} ${a.cnt} ราย (${a.pct}%)`).join(", ")}` : null, d.affectedDists.length ? `🚨 Top 5: ${d.affectedDists.slice(0, 5).map(r => `อ.${r.district} ${r.cases} (${r.rate.toFixed(1)}/แสน)`).join(", ")}` : "✅ ปลอดโรคทั้ง 18 อำเภอ", `🛡️ ${d.actionLine}`, `🔗 https://zole3501-kls.github.io/MMR2/${d.curFile}?v=dino2`].filter(Boolean);
    try { await navigator.clipboard.writeText(lines.join("\n")); } catch (_) {}
    if (typeof showVpdToast === "function") showVpdToast("✅ คัดลอกสรุปผู้บริหารสำหรับส่ง LINE แล้ว");
    if (btn && btn.tagName) { const o = btn.textContent; btn.textContent = "✅ คัดลอกแล้ว!"; setTimeout(() => { btn.textContent = o; }, 1600); }
  };

  window.renderExecEpiCurveLocked = function(){
    try {
      const c = document.getElementById("vpdExecEpiCanvas"); if (!c || typeof Chart === "undefined") return;
      const dis = diseaseObj() || {}, { wCurRaw, wPrevRaw, wMedRaw, prevYr } = getCompleteWeeklySeries(dis, selectedYear, selectedDisease), curTh = String(new Date().getFullYear() + 543);
      let lz = -1; for (let i = wCurRaw.length - 1; i >= 0; i--) { if ((wCurRaw[i] || 0) > 0) { lz = i; break; } }
      const stopAt = (String(selectedYear) === curTh && lz >= 0) ? lz : -1, len = Math.max(wCurRaw.length, wMedRaw.length, wPrevRaw.length, 52), pad = a => Array.from({ length: len }, (_, i) => Number(a[i] || 0));
      const curP = pad(wCurRaw), prvP = pad(wPrevRaw), medP = pad(wMedRaw), cs = getLockedYearStyle(selectedYear), ps = getLockedYearStyle(prevYr);
      const prevI = Chart.getChart ? Chart.getChart(c) : null; if (prevI) prevI.destroy();
      new Chart(c.getContext("2d"), { type: "line", data: { labels: Array.from({ length: len }, (_, i) => "W" + (i + 1)), datasets: [{ label: `ปี พ.ศ. ${selectedYear}`, data: curP.map((v, i) => (stopAt >= 0 && i > stopAt) ? null : v), borderColor: cs.line, backgroundColor: cs.fill, borderWidth: 2.6, pointRadius: 1.6, fill: false, tension: 0.25, datalabels: { display: false } }, { label: `ปี พ.ศ. ${prevYr}`, data: prvP, borderColor: ps.line, borderWidth: 2, pointRadius: 0, fill: false, tension: 0.25, datalabels: { display: false } }, { label: "มัธยฐาน 5 ปี", data: medP, borderColor: "#64748b", backgroundColor: "rgba(100,116,139,.16)", borderDash: [5, 4], borderWidth: 1.8, pointRadius: 0, fill: true, tension: 0.2, datalabels: { display: false } }] }, options: { animation: false, responsive: true, maintainAspectRatio: false, plugins: { datalabels: { display: false }, legend: { position: "bottom", labels: { boxWidth: 11, font: { size: 9.5, family: "Prompt, sans-serif" } } } }, scales: { y: { beginAtZero: true, ticks: { precision: 0, font: { size: 9 } } }, x: { ticks: { maxTicksLimit: 11, font: { size: 8.8 } }, grid: { display: false } } } } });
    } catch (e) {}
  };

  window.renderExecAgeChartAndSeverity = function(){
    try {
      const poster = document.getElementById("vpdExecPosterCapture"), suite = document.getElementById("vpdExecVisualSuite"), twoBox = poster && poster.querySelector(".vpd-exec-two");
      if (poster && suite && suite.parentElement !== poster) { if (twoBox) poster.insertBefore(suite, twoBox); else poster.appendChild(suite); }
      window.renderExecEpiCurveLocked();
      window.renderExecRankChartFixed(execRankMode);
      const canvas = document.getElementById("vpdExecAgeCanvas"), strip = document.getElementById("vpdExecSeverityStrip"), badge = document.getElementById("vpdExecAgeBadge");
      if (!canvas || typeof Chart === "undefined") return;
      const dis = diseaseObj() || {}, entries = getDynamicAgeEntries(dis.age), isMob = window.innerWidth <= 640, vals = entries.map(e => e.cnt), tot = vals.reduce((s, v) => s + v, 0), maxV = Math.max(0, ...vals), topIdx = vals.indexOf(maxV);
      if (badge) { badge.textContent = (maxV > 0 && tot > 0) ? `สูงสุด: ${entries[topIdx].shortLbl} ปี · ${maxV.toLocaleString()} ราย (${(maxV / tot * 100).toFixed(1)}%)` : "0 ราย"; badge.className = "vpd-ev-badge" + (maxV > 0 ? "" : " ok"); }
      const prevC = Chart.getChart ? Chart.getChart(canvas) : null; if (prevC) prevC.destroy();
      new Chart(canvas.getContext("2d"), { type: "bar", data: { labels: entries.map(e => isMob ? e.shortLbl : (e.shortLbl + " ปี")), datasets: [{ data: vals, backgroundColor: vals.map((v, i) => (v > 0 && i === topIdx) ? thm.primary : (v > 0 ? "#3b82f6" : "#e2e8f0")), borderRadius: 6, maxBarThickness: 28 }] }, options: { animation: false, responsive: true, maintainAspectRatio: false, plugins: { datalabels: { anchor: "end", align: "top", color: "#1e293b", font: { size: isMob ? 8.5 : 10, weight: 700 }, formatter: v => v > 0 ? v.toLocaleString() : "" }, legend: { display: false } }, scales: { x: { ticks: { font: { size: isMob ? 8.5 : 10 }, maxRotation: isMob ? 40 : 25 }, grid: { display: false } }, y: { beginAtZero: true, suggestedMax: Math.max(3, maxV * 1.28), ticks: { precision: 0, font: { size: 9 } } } } } });
      if (strip) {
        const ipd = Number(dis.ipd || 0), opd = Number(dis.opd || 0), ipdP = (ipd + opd) > 0 ? (ipd / (ipd + opd) * 100) : 0;
        strip.innerHTML = `<div class="kls-ev-sev-wrap"><div class="kls-ev-sev-bar"><div class="kls-ev-sev-ipd" style="width:${ipdP.toFixed(1)}%"></div><div class="kls-ev-sev-opd" style="width:${(ipd + opd) > 0 ? (100 - ipdP).toFixed(1) : 0}%"></div></div><div class="kls-ev-sev-chips"><span class="vpd-ev-chip"><b style="color:#e11d48">IPD: ${ipd.toLocaleString()} (${ipdP.toFixed(1)}%)</b> · <b style="color:#0284c7">OPD: ${opd.toLocaleString()}</b></span><span class="vpd-ev-chip">ชาย ${Number(dis.male || 0).toLocaleString()} : หญิง ${Number(dis.female || 0).toLocaleString()}</span></div></div>`;
      }
    } catch (err) {}
  };

  window.openVpdExecSummary = function(){
    const d = collectExecIntel(), metaEl = document.getElementById("vpdExecMeta"), bodyEl = document.getElementById("vpdExecBody");
    if (metaEl) metaEl.textContent = `${d.scopeName} · ${d.meta.label} · ปี พ.ศ. ${selectedYear} · ${VPD_DATA.datecom || ""}`;
    if (bodyEl) {
      const yoySub = d.prevCases !== null ? (d.cases > d.prevCases ? `▲ +${(d.cases - d.prevCases).toLocaleString()} จากปี ${d.prevYr}` : (d.cases < d.prevCases ? `▼ ${(d.cases - d.prevCases).toLocaleString()} จากปี ${d.prevYr}` : `เท่ากับปี ${d.prevYr}`)) : `อัตรา ${d.rate.toFixed(2)} /แสน`;
      bodyEl.innerHTML = `<div class="vpd-exec-poster" id="vpdExecPosterCapture"><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;padding:12px 15px;border-radius:14px;color:#fff;background:linear-gradient(125deg,${thm.deep},${thm.primary});"><div><div style="font-size:15.5px;font-weight:800">สรุปสถานการณ์ผู้บริหาร: ${d.meta.label}</div><div style="font-size:11.8px;opacity:.92">พื้นที่: ${d.scopeName} · ปี พ.ศ. ${selectedYear} · ${VPD_DATA.datecom || ''}</div></div><span style="background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.4);padding:4px 12px;border-radius:999px;font-size:11px;font-weight:700">สสจ.กาฬสินธุ์ · ${cfg.mark}</span></div><div class="vpd-exec-kpi-grid"><div class="vpd-ekpi"><div class="k">ผู้ป่วยสะสม (${d.rate.toFixed(2)}/แสน)</div><div class="v" style="color:${thm.deep}">${d.cases.toLocaleString()} ราย</div><div class="s">${yoySub}</div></div><div class="vpd-ekpi"><div class="k">ผู้เสียชีวิต (CFR)</div><div class="v" style="color:${d.deaths > 0 ? '#dc2626' : '#059669'}">${d.deaths.toLocaleString()} ราย</div><div class="s">อัตราป่วยตาย ${d.cfr.toFixed(2)}%</div></div><div class="vpd-ekpi"><div class="k">IPD / OPD</div><div class="v" style="color:#0284c7">${d.ipd.toLocaleString()} / ${d.opd.toLocaleString()}</div><div class="s">IPD ${d.ipdPct.toFixed(1)}%</div></div><div class="vpd-ekpi"><div class="k">ขอบเขตพื้นที่</div><div class="v" style="color:${thm.dark}">${d.affectedDists.length} / 18 อำเภอ</div><div class="s">พบ ${d.actTambons}/${d.totTambons} ตำบล</div></div></div><div id="vpdExecVisualAnchor"></div><div class="vpd-exec-two"><div class="vpd-ebox"><h4 style="color:${thm.deep}">🚨 Top 5 อำเภอสูงสุด</h4><ul>${d.affectedDists.length ? d.affectedDists.slice(0, 5).map(r => `<li><b>อ.${r.district}</b>: ${r.cases.toLocaleString()} ราย (${r.rate.toFixed(2)}/แสน · พบ ${r.actT}/${r.totT} ต.)</li>`).join('') : '<li>✅ ไม่พบผู้ป่วยในทุกอำเภอ</li>'}</ul></div><div class="vpd-ebox"><h4 style="color:${thm.deep}">🎯 สาระสำคัญ & มาตรการ</h4><ul><li><b>แนวโน้ม</b>: ${d.wkTrendTxt}</li><li><b>คลัสเตอร์</b>: พบ ${d.clusters.length} จุด</li><li><b>กลุ่มอายุเสี่ยง</b>: ${d.ageTop.length ? d.ageTop.map(a => `${a.label} (${a.cnt} · ${a.pct}%)`).join(', ') : '-'}</li><li><b>มาตรการหลัก</b>: ${d.actionLine}</li></ul></div></div><div class="vpd-exec-foot"><span>🏥 กลุ่มงานควบคุมโรคติดต่อ · สสจ.กาฬสินธุ์</span><span>${VPD_DATA.datecom || ''} · DDC DVIS3</span></div></div>`;
    }
    execRankMode = "auto";
    document.getElementById("vpdExecModal")?.classList.add("open");
    setTimeout(window.renderExecAgeChartAndSeverity, 70);
    setTimeout(window.renderExecAgeChartAndSeverity, 260);
  };

  async function captureFullExecPosterBlob(){
    const poster = document.getElementById("vpdExecPosterCapture"); if (!poster || typeof html2canvas === "undefined") return null;
    window.renderExecAgeChartAndSeverity(); await new Promise(r => setTimeout(r, 90));
    const snaps = Array.from(poster.querySelectorAll("canvas")).map(c => { try { return { id: c.id, url: c.toDataURL("image/png") }; } catch(e) { return null; } });
    const rendered = await html2canvas(poster, { scale: 2, backgroundColor: "#ffffff", useCORS: true, logging: false, scrollX: 0, scrollY: 0, windowWidth: 1140, onclone: doc => { doc.querySelectorAll(".vpd-modal-backdrop,.vpd-modal-dialog,.vpd-modal-body,#vpdExecBody,#vpdExecPosterCapture").forEach(el => { el.style.maxHeight = "none"; el.style.height = "auto"; el.style.overflow = "visible"; }); const cp = doc.getElementById("vpdExecPosterCapture"); if (cp) { cp.style.width = "1060px"; cp.style.padding = "20px"; } snaps.forEach(s => { const cc = s && doc.getElementById(s.id); if (cc && cc.parentNode) { const im = doc.createElement("img"); im.src = s.url; im.style.cssText = "width:100%;height:100%;object-fit:contain;display:block"; cc.parentNode.replaceChild(im, cc); } }); } });
    return await new Promise(res => rendered.toBlob(b => res(b), "image/png", 1.0));
  }
  window.copyVpdExecPoster = async function(){ const btn = document.getElementById("btnCopyVpdPoster"), o = btn ? btn.textContent : ""; if (btn) { btn.disabled = true; btn.textContent = "⏳ สร้างภาพ..."; } try { const b = await captureFullExecPosterBlob(); if (b && navigator.clipboard?.write && typeof ClipboardItem === "function") { await navigator.clipboard.write([new ClipboardItem({ "image/png": b })]); if (typeof showVpdToast === "function") showVpdToast("🖼️ คัดลอกโปสเตอร์ครบทั้งหน้าแล้ว!"); } else await window.downloadVpdExecPoster(); } catch (e) { await window.downloadVpdExecPoster(); } if (btn) { btn.textContent = o; btn.disabled = false; } };
  window.downloadVpdExecPoster = async function(btn){ const b = await captureFullExecPosterBlob(); if (!b) return; const u = URL.createObjectURL(b), a = document.createElement("a"); a.href = u; a.download = `${cfg.mark}_ExecSummary_${selectedYear}.png`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 1500); };

  window.printVpdExecSummary = async function(){
    window.renderExecAgeChartAndSeverity(); await new Promise(r => setTimeout(r, 80));
    const d = collectExecIntel(), g = id => { const c = document.getElementById(id); try { return c ? c.toDataURL("image/png") : ""; } catch(e) { return ""; } };
    let sheet = document.getElementById("klsExecPrintSheet"); if (!sheet) { sheet = document.createElement("div"); sheet.id = "klsExecPrintSheet"; document.body.appendChild(sheet); }
    sheet.innerHTML = `<div class="kpr-banner"><div class="kpr-banner-left"><div class="kpr-mark">${cfg.mark}</div><div><h1 class="kpr-title">รายงานสรุปผู้บริหาร · ${d.meta.label}</h1><div class="kpr-sub">${d.scopeName} · ปี พ.ศ. ${selectedYear} · ${VPD_DATA.datecom || ""}</div></div></div><div class="kpr-org">สำนักงานสาธารณสุขจังหวัดกาฬสินธุ์</div></div><div class="kpr-kpis"><div class="kpr-kpi c1"><span class="lbl">ผู้ป่วยสะสม</span><span class="val" style="color:#be123c">${d.cases.toLocaleString()} ราย</span><span class="meta">${d.rate.toFixed(2)} /แสน</span></div><div class="kpr-kpi c2"><span class="lbl">เสียชีวิต (CFR)</span><span class="val">${d.deaths} ราย</span><span class="meta">CFR ${d.cfr.toFixed(2)}%</span></div><div class="kpr-kpi c3"><span class="lbl">IPD / OPD</span><span class="val" style="color:#0369a1">${d.ipd} / ${d.opd}</span><span class="meta">IPD ${d.ipdPct.toFixed(1)}%</span></div><div class="kpr-kpi c4"><span class="lbl">ขอบเขต & คลัสเตอร์</span><span class="val" style="color:#047857">${d.affectedDists.length}/18 อำเภอ</span><span class="meta">${d.actTambons}/${d.totTambons} ต. · ${d.clusters.length} จุด</span></div></div><div class="kpr-charts"><div class="kpr-chart-card"><div class="kpr-ch-head"><span class="kpr-ch-title">แผนที่การกระจายโรค</span></div><div class="kpr-img-wrap"><img src="${g('vpdExecMapCanvas')}"></div></div><div class="kpr-chart-card"><div class="kpr-ch-head"><span class="kpr-ch-title">แนวโน้มรายสัปดาห์ (ปี 69 แดง / ปี 68 ฟ้า)</span></div><div class="kpr-img-wrap"><img src="${g('vpdExecEpiCanvas')}"></div></div><div class="kpr-chart-card"><div class="kpr-ch-head"><span class="kpr-ch-title">${document.getElementById("vpdExecRankTitle")?.textContent || "จัดอันดับสูงสุด"}</span></div><div class="kpr-img-wrap"><img src="${g('vpdExecRankCanvas')}"></div></div><div class="kpr-chart-card"><div class="kpr-ch-head"><span class="kpr-ch-title">ผู้ป่วยตามกลุ่มอายุ 10 ช่วงวัย</span></div><div class="kpr-img-wrap"><img src="${g('vpdExecAgeCanvas')}"></div></div></div><div class="kpr-bottom"><div class="kpr-box"><h4>Top 6 อำเภอสูงสุด</h4><table class="kpr-tbl"><tbody>${d.affectedDists.slice(0, 6).map((r, i) => `<tr><td>#${i + 1} อ.${r.district}</td><td style="text-align:right">${r.cases} ราย</td><td style="text-align:right">${r.rate.toFixed(1)}/แสน</td></tr>`).join("")}</tbody></table></div><div class="kpr-box"><h4>สาระสำคัญ & มาตรการ</h4><ul class="kpr-list"><li>${d.wkTrendTxt}</li><li>คลัสเตอร์ ${d.clusters.length} จุด</li><li>${d.actionLine}</li></ul></div></div><div class="kpr-foot"><span>กลุ่มงานควบคุมโรคติดต่อ สสจ.กาฬสินธุ์</span><span>พิมพ์เมื่อ ${new Date().toLocaleString("th-TH", { dateStyle: "medium", timeStyle: "short" })}</span></div>`;
    document.body.classList.add("printing-kls-exec");
    const cl = () => { document.body.classList.remove("printing-kls-exec"); window.removeEventListener("afterprint", cl); };
    window.addEventListener("afterprint", cl); setTimeout(() => { window.print(); setTimeout(cl, 1200); }, 120);
  };

  window.renderDistrictGrid = function(){
    const dis = diseaseObj() || { cases: 0 }, dists = getDistrictSummary(dis).filter(d => d.district !== "ไม่ระบุ"), totPop = getTotPop(), provCases = Number(dis.cases || 0);
    const provRate = (typeof dis.rate === "number" && dis.rate > 0) ? dis.rate : (provCases / totPop * 100000), provBadge = document.getElementById("provCaseBadge");
    if (provBadge) { provBadge.innerHTML = `${provCases.toLocaleString()} ราย · <span style="font-weight:600;opacity:.92">${provRate.toFixed(2)} /แสน</span>`; provBadge.className = "dc-pct " + getCaseClass(provCases); }
    document.getElementById("dg-ทั้งหมด")?.classList.toggle("active", selectedDistrict === "ทั้งหมด");
    const enriched = dists.map(d => { const pop = Number((KALASIN_POP && KALASIN_POP[d.district]) || 53332), fullT = getFullDistrictTambons(d.district, d.tambons); return Object.assign({}, d, { pop, rate: pop > 0 ? (d.cases / pop * 100000) : 0, actT: fullT.filter(t => (t.cases || 0) > 0).length, totT: Math.max(1, fullT.length) }); }).sort((a, b) => b.cases - a.cases || b.rate - a.rate || a.district.localeCompare(b.district, "th"));
    const maxR = Math.max(1, ...enriched.map(x => x.rate)), grid = document.getElementById("districtGrid"); if (!grid) return;
    grid.innerHTML = enriched.map(d => `<div class="district-card kls-dc-v2 ${d.cases === 0 ? "tier-zero" : d.cases <= 10 ? "tier-low" : d.cases <= 30 ? "tier-med" : "tier-high"}${d.district === selectedDistrict ? " active" : ""}" id="dg-${d.district}" onclick="selectDistrict('${d.district}')" onmouseenter="highlightVpdMapDistrict('${d.district}')" onmouseleave="highlightVpdMapDistrict(null)"><div class="kls-dc-top"><span class="dc-name">${d.district}</span><span class="dc-pct ${getCaseClass(d.cases)}">${d.cases.toLocaleString()} ราย</span></div><div class="kls-dc-mid"><span class="kls-dc-rate">${d.rate.toFixed(1)} <small>/แสน</small></span><span class="kls-dc-tam">${d.cases > 0 ? `${d.actT}/${d.totT} ต.` : "ปลอดโรค"}</span></div><div class="kls-dc-bar"><div class="kls-dc-fill" style="width:${d.cases > 0 ? Math.max(8, Math.round(d.rate / maxR * 100)) : 0}%;background:${d.cases === 0 ? '#10b981' : d.cases <= 10 ? '#f59e0b' : d.cases <= 30 ? '#ea580c' : '#e11d48'}"></div></div></div>`).join("");
  };

  window.renderImmunityGap = function(){
    const wrap = document.getElementById("immunityGapWrap"), grid = document.getElementById("gapGrid"), sub = document.getElementById("gapSub"), title = document.getElementById("gapTitle"), link = document.getElementById("gapDashLink");
    if (!wrap || !grid) return;
    const meta = DISEASE_META[selectedDisease] || DISEASE_META["all_vpd"] || { short: cfg.shortTitle };
    let rows = computeSpatialRows(); if (selectedDistrict !== "ทั้งหมด") rows = rows.filter(r => r.district === selectedDistrict);
    grid.classList.toggle("single-card-grid", rows.length === 1);
    const vk = isVpd ? DEFAULT_VPD_VAC_MAP[selectedDisease] : null, vI = (vk && typeof VPD_VAC_REF !== "undefined") ? VPD_VAC_REF[vk] : null;
    if (isVpd && vI) {
      rows.sort((a, b) => b.cases - a.cases || (Number(vI.districts?.[a.district] ?? 100) - Number(vI.districts?.[b.district] ?? 100)));
      const thr = 95, lowC = rows.filter(r => Number(vI.districts?.[r.district] ?? 100) < thr).length;
      if (title) title.textContent = `🛡️ เชื่อมโยงโรคกับความครอบคลุม ${vI.baseName || vI.label}`;
      if (link) { link.style.display = ""; link.href = vI.href || "dashboard.html"; link.textContent = "เปิดแดชบอร์ดวัคซีน ↗"; link.onclick = null; }
      if (sub) sub.innerHTML = `ปีงบฯ ${vI.fiscalYear || selectedYear} (${vI.qLabel || "ครบ 4 ไตรมาส"}) · ต่ำกว่า 95% จำนวน <strong>${lowC}/${rows.length} อำเภอ</strong>`;
      grid.innerHTML = rows.map(r => { const pct = Number(vI.districts?.[r.district] ?? 0), diff = r.prevCases !== null ? (r.cases - r.prevCases) : null; return `<div class="gap-chip kls-gc-v3 kls-gc-tier-${pct < 85 ? 'crit' : (pct < thr ? 'warn' : 'low')}" onclick="selectDistrict('${r.district}')"><div class="kls-gc-row1"><span class="kls-gc-dist">อ.${r.district}</span><span class="kls-gc-yoy ${diff > 0 ? 'up' : (diff < 0 ? 'down' : 'flat')}">${diff === null ? '—' : (diff > 0 ? '▲+' + diff : (diff < 0 ? '▼' + diff : 'คงที่'))}</span></div><div class="kls-gc-row2"><span class="kls-gc-cases">${r.cases.toLocaleString()} ราย</span><span class="kls-gc-rate">${r.rate.toFixed(1)} /แสน</span></div><div class="kls-gc-pill">${pct < thr ? "⚠️" : "✅"} วัคซีน ${pct.toFixed(1)}%</div></div>`; }).join("");
      return;
    }
    rows.sort((a, b) => b.cases - a.cases || b.rate - a.rate || a.district.localeCompare(b.district, "th"));
    if (link) { link.style.display = ""; link.href = "#"; link.textContent = "📋 ดูครบ 18 อำเภอ ↗"; link.onclick = e => { e.preventDefault(); window.openSpatialSpreadModal("all"); }; }
    if (title) title.textContent = `📡 ดัชนีการกระจายโรคระดับตำบล · ${meta.short}`;
    if (sub) sub.innerHTML = `ควบคุมพิเศษ <strong style="color:#e11d48">${rows.filter(r => r.tier === "crit").length}</strong> · เฝ้าระวัง <strong style="color:#d97706">${rows.filter(r => r.tier === "warn").length}</strong> · ปลอดโรค <strong style="color:#059669">${rows.filter(r => r.cases === 0).length}</strong> อำเภอ`;
    grid.innerHTML = rows.map(r => { const diff = r.prevCases !== null ? (r.cases - r.prevCases) : null; return `<div class="gap-chip kls-gc-v3 kls-gc-tier-${r.tier}" onclick="selectDistrict('${r.district}')"><div class="kls-gc-row1"><span class="kls-gc-dist">อ.${r.district}</span><span class="kls-gc-yoy ${diff > 0 ? 'up' : (diff < 0 ? 'down' : 'flat')}">${diff === null ? '—' : (diff > 0 ? '▲+' + diff : (diff < 0 ? '▼' + diff : 'คงที่'))}</span></div><div class="kls-gc-row2"><span class="kls-gc-cases">${r.cases.toLocaleString()} ราย</span><span class="kls-gc-rate">${r.rate.toFixed(1)} /แสน</span></div><div class="kls-gc-pill">${r.cases === 0 ? `🌿 ปลอดโรค (${r.totT} ต.)` : `พบ ${r.actT}/${r.totT} ต. (${r.spreadPct.toFixed(0)}%)`}</div></div>`; }).join("");
  };

  window.renderWeeklyChart = function(){
    const dis = diseaseObj() || {}, canvas = document.getElementById("weeklyChart"); if (!canvas) return;
    if (weeklyChartInst) { weeklyChartInst.destroy(); weeklyChartInst = null; }
    const { wCurRaw, wPrevRaw, wMedRaw, prevYr } = getCompleteWeeklySeries(dis, selectedYear, selectedDisease), curTh = String(new Date().getFullYear() + 543);
    let lz = -1; for (let i = wCurRaw.length - 1; i >= 0; i--) { if ((wCurRaw[i] || 0) > 0) { lz = i; break; } }
    const toC = (a, st = -1) => { let acc = 0; return a.map((v, i) => (st >= 0 && i > st) ? null : (acc += Number(v) || 0)); }, isC = (typeof weeklyMode !== "undefined" && weeklyMode === "cumulative");
    const stopAt = (String(selectedYear) === curTh && lz >= 0) ? lz : -1, len = Math.max(wCurRaw.length, wMedRaw.length, wPrevRaw.length, 52), pad = a => Array.from({ length: len }, (_, i) => Number(a[i] || 0));
    const cP = pad(wCurRaw), pP = pad(wPrevRaw), mP = pad(wMedRaw), cs = getLockedYearStyle(selectedYear), ps = getLockedYearStyle(prevYr), meta = DISEASE_META[selectedDisease] || { short: cfg.shortTitle };
    const aEl = document.getElementById("medianAlertPill");
    if (aEl && lz >= 0 && mP.some(v => v > 0)) { const df = cP[lz] - mP[lz]; aEl.className = df > 0 ? "median-alert-pill alert-high" : "median-alert-pill alert-ok"; aEl.textContent = df > 0 ? `🚨 W${lz + 1} สูงกว่ามัธยฐาน (+${df.toFixed(0)} ราย)` : `✅ W${lz + 1} ไม่เกินมัธยฐาน (${cP[lz]} vs ${mP[lz].toFixed(0)})`; }
    weeklyChartInst = new Chart(canvas.getContext("2d"), { type: "line", data: { labels: Array.from({ length: len }, (_, i) => "W" + (i + 1)), datasets: [{ label: `ปี พ.ศ. ${selectedYear} (${meta.short})`, data: isC ? toC(cP, stopAt) : cP.map((v, i) => (stopAt >= 0 && i > stopAt) ? null : v), borderColor: cs.line, backgroundColor: cs.line, borderWidth: 2.8, pointRadius: 2.2, fill: false, tension: 0.25, datalabels: { display: false } }, { label: `ปี พ.ศ. ${prevYr}`, data: isC ? toC(pP) : pP, borderColor: ps.line, backgroundColor: ps.line, borderWidth: 2, pointRadius: 0, fill: false, tension: 0.25, datalabels: { display: false } }, { label: "มัธยฐาน 5 ปีย้อนหลัง", data: isC ? toC(mP) : mP, borderColor: "#64748b", backgroundColor: "rgba(100,116,139,.20)", borderDash: [6, 4], borderWidth: 1.8, pointRadius: 0, fill: true, tension: 0.2, datalabels: { display: false } }] }, options: { responsive: true, maintainAspectRatio: false, interaction: { mode: "index", intersect: false }, plugins: { legend: { position: "bottom", labels: { font: { family: "'Prompt'", size: 11, weight: 600 } } }, datalabels: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } }, x: { ticks: { maxTicksLimit: 12 }, grid: { display: false } } } } });
  };

  window.renderProactiveSurveillanceHub = function(){
    const hub = document.getElementById("proactiveSurveillanceHub"); if (!hub) return;
    const dis = diseaseObj() || {}, meta = DISEASE_META[selectedDisease] || { short: cfg.shortTitle };
    const lbl = document.getElementById("vphScopeLabel"); if (lbl) lbl.textContent = `${selectedDistrict === "ทั้งหมด" ? "ทั้งจังหวัดกาฬสินธุ์" : "อำเภอ" + selectedDistrict} · ${meta.short} · ปี พ.ศ. ${selectedYear}`;
    const { wCurRaw: wC, wMedRaw: wM } = getCompleteWeeklySeries(dis, selectedYear, selectedDisease);
    let lw = -1, pW = 0, pV = 0, ov = 0; for (let i = 0; i < wC.length; i++) { const v = Number(wC[i] || 0); if (v > 0) lw = i; if (v > pV) { pV = v; pW = i + 1; } if (v > 0 && (wM[i] || 0) > 0 && v > wM[i]) ov++; }
    const obB = document.getElementById("vphOutbreakBadge"), obH = document.getElementById("vphOutbreakHeadline"), obC = document.getElementById("vphOutbreakChips");
    if (obB) { obB.className = ((lw >= 0 && wC[lw] > (wM[lw] || 0)) ? "vph-badge" : "vph-badge ok") + " vph-click-trigger"; obB.textContent = (lw >= 0 && wC[lw] > (wM[lw] || 0)) ? `🚨 เกินมัธยฐาน (${ov} สัปดาห์ · คลิกดู)` : `✅ ไม่เกินมัธยฐาน (คลิกดู)`; obB.onclick = () => window.openOutbreakWatchModal(); }
    if (obH) { obH.className = "vph-big-row vph-click-trigger"; obH.onclick = () => window.openOutbreakWatchModal(); obH.innerHTML = lw >= 0 ? `W${lw + 1}: ${wC[lw].toLocaleString()} ราย <span style="font-size:12px;color:#64748b">(มัธยฐาน ${(wM[lw] || 0).toFixed(0)} | พีค W${pW}: ${pV})</span>` : `สะสม ${(dis.cases || 0).toLocaleString()} ราย`; }
    if (obC) obC.innerHTML = `<button type="button" class="vph-more-btn" onclick="openOutbreakWatchModal('${ov > 0 ? "over" : "diseases"}')">📋 ดูรายละเอียดรายสัปดาห์ / เทียบทุกโรค →</button>`;

    const cl = getVpdClusters(dis), clB = document.getElementById("vphClusterBadge"), clH = document.getElementById("vphClusterHeadline"), clC = document.getElementById("vphClusterChips");
    if (clB) { clB.className = (cl.length ? "vph-badge" : "vph-badge ok") + " vph-click-trigger"; clB.textContent = `🎯 ${cl.length} จุดคลัสเตอร์ (คลิกดู)`; clB.onclick = () => window.openAllClustersModal(); }
    if (clH) { clH.className = "vph-big-row vph-click-trigger"; clH.onclick = () => window.openAllClustersModal(); clH.innerHTML = cl.length ? `<span style="color:#be123c">พบ ${cl.length} หมู่บ้าน</span> <span style="font-size:12px;color:#64748b">(รวม ${cl.reduce((s, c) => s + c.cases, 0).toLocaleString()} ราย)</span>` : `<span style="color:#059669">✅ ไม่พบคลัสเตอร์ ≥2 ราย</span>`; }
    if (clC) clC.innerHTML = (cl.length ? cl.slice(0, 4).map(c => `<span class="vph-chip" onclick="zoomToVpdCluster(${c.lat},${c.lon},'${c.district}','${c.label.replace(/'/g, "\\'")}',${c.cases})">📍 ${c.label} <b>${c.cases}</b></span>`).join("") : "") + ` <button type="button" class="vph-more-btn" onclick="openAllClustersModal()">📋 ดูครบทั้ง ${cl.length} จุดคลัสเตอร์ →</button>`;

    const allA = getDynamicAgeEntries(dis.age), aE = allA.filter(x => x.cnt > 0).sort((a, b) => b.cnt - a.cnt), totA = aE.reduce((s, x) => s + x.cnt, 0);
    const aB = document.getElementById("vphAgeBadge"), aBars = document.getElementById("vphAgeBars"), aS = document.getElementById("vphAgeSub");
    if (aB) { aB.className = "vph-badge vph-click-trigger" + (totA > 0 ? "" : " ok"); aB.textContent = aE.length ? `👶 สูงสุด ${aE[0].label} (${(aE[0].cnt / totA * 100).toFixed(1)}% · คลิกดู)` : "0 ราย"; aB.onclick = () => window.openAgeAlertModal(); }
    if (aBars) { aBars.className = "vph-click-trigger"; aBars.onclick = () => window.openAgeAlertModal(); aBars.innerHTML = aE.length ? aE.slice(0, 3).map((x, i) => `<div class="vph-age-row"><div class="vph-age-head"><span>ช่วงอายุ ${x.label}</span><span style="color:${["#be123c","#ea580c","#d97706"][i]}">${x.cnt.toLocaleString()} ราย (${(x.cnt / totA * 100).toFixed(1)}%)</span></div><div class="vph-age-bg"><div class="vph-age-fill" style="width:${Math.min(100, x.cnt / totA * 100)}%;background:${["#be123c","#ea580c","#d97706"][i]}"></div></div></div>`).join("") : '<div style="font-size:12px;color:#059669">🌿 ไม่พบผู้ป่วย</div>'; }
    if (aS) aS.innerHTML = `<button type="button" class="vph-more-btn" onclick="openAgeAlertModal()">📋 ดูรายละเอียดครบทั้ง ${allA.length} ช่วงวัย →</button>`;

    const gB = document.getElementById("vphGapBadge"), gH = document.getElementById("vphGapHeadline"), gC = document.getElementById("vphGapChips"), rows = computeSpatialRows(), pr = rows.filter(r => r.tier === "crit" || r.tier === "warn").sort((a, b) => b.cases - a.cases);
    if (gB && gH && gC && !isVpd) {
      gB.className = (pr.length ? "vph-badge" : "vph-badge ok") + " vph-click-trigger"; gB.textContent = `🎯 เป้าหมาย ${pr.length} อำเภอ (คลิกดู)`; gB.onclick = () => window.openSpatialSpreadModal(pr.length ? "priority" : "all");
      gH.className = "vph-big-row vph-click-trigger"; gH.onclick = () => window.openSpatialSpreadModal(pr.length ? "priority" : "all"); gH.innerHTML = pr.length ? `<span style="color:${thm.dark}">${pr.length} อำเภอต้องเฝ้าระวัง/ควบคุม</span>` : `<span style="color:#059669">✅ ควบคุมจำกัดวงได้</span>`;
      gC.innerHTML = pr.slice(0, 4).map(r => `<span class="vph-chip" onclick="selectDistrict('${r.district}')">📍 อ.${r.district} <b>${r.cases} (${r.rate.toFixed(1)}/แสน)</b></span>`).join("") + ` <button type="button" class="vph-more-btn" onclick="openSpatialSpreadModal('all')">📋 ดูครบ 18 อำเภอ →</button>`;
    }
  };

  document.addEventListener("click", function(ev){
    const btn = ev.target && ev.target.closest ? ev.target.closest("button, a, .scope-btn, .year-btn, .pill") : null; if (!btn) return;
    const t = String(btn.textContent || "").trim(), m = t.match(/^(?:ปี\s*|พ\.ศ\.\s*)?(25\d\d)/);
    if (m && isVpd && VPD_DATA.years?.[m[1]]) window.syncVacRefToYear(m[1]);
    if (btn.closest("#vpdExecModal")) {
      if (t.includes("คัดลอก LINE")) { ev.preventDefault(); ev.stopImmediatePropagation(); window.copyLineSummary(btn); return; }
      if (t.includes("โปสเตอร์")) { ev.preventDefault(); ev.stopImmediatePropagation(); window.copyVpdExecPoster(); return; }
      if (t.includes("PNG")) { ev.preventDefault(); ev.stopImmediatePropagation(); window.downloadVpdExecPoster(btn); return; }
      if (t.includes("พิมพ์")) { ev.preventDefault(); ev.stopImmediatePropagation(); window.printVpdExecSummary(); return; }
    } else if (t.includes("พิมพ์รายงาน")) { ev.preventDefault(); ev.stopImmediatePropagation(); window.openVpdExecSummary(); setTimeout(() => window.printVpdExecSummary(), 320); return; }
    else if (t.includes("สรุปข้อมูลผู้บริหาร")) { setTimeout(window.renderExecAgeChartAndSeverity, 80); setTimeout(window.renderExecAgeChartAndSeverity, 260); }
  }, true);

  window.klsSelectYear = function(yrStr){
    const y = String(yrStr || "").trim();
    const btns = Array.from(document.querySelectorAll("#yearPills .scope-btn"));
    const match = btns.find(b => (b.textContent || "").includes(y));
    if (match) { match.click(); return; }
    try {
      if (typeof selectedYear !== "undefined") {
        selectedYear = y;
        if (typeof renderAll === "function") renderAll();
      }
    } catch(_){}
  };

  window.addEventListener("scroll", function(){
    document.body.classList.toggle("kls-scrolled", window.scrollY > 360);
  }, { passive: true });

  const baseRenderAll = window.renderAll;
  if (typeof baseRenderAll === "function") {
    window.renderAll = function(){
      if (isVpd) window.syncVacRefToYear(selectedYear);
      const r = baseRenderAll.apply(this, arguments);
      renderSubDiseaseDataCards();
      enhanceKpiCardsVisuals();
      ensureMobileTableSortBar();
      upgradeCompactHeatTable();
      const ypGrp = document.getElementById("yearPills")?.closest(".scope-group");
      if (ypGrp && document.getElementById("klsGlobalTopHeader")) ypGrp.classList.add("kls-year-hidden");
      try {
        window.dispatchEvent(new CustomEvent("kls-year-changed", {
          detail: {
            year: String(selectedYear),
            years: typeof yearKeys === "function" ? yearKeys() : ["2568", "2569", "2570"],
            hasDataMap: (typeof yearKeys === "function" && typeof yearHasData === "function")
              ? Object.fromEntries(yearKeys().map(y => [y, !!yearHasData(y)]))
              : { "2568": true, "2569": true, "2570": false },
            datecom: (typeof VPD_DATA !== "undefined" && VPD_DATA.datecom) || ""
          }
        }));
        const curMeta = (typeof DISEASE_META !== "undefined" && DISEASE_META[selectedDisease]) || {};
        window.dispatchEvent(new CustomEvent("kls-dashboard-updated", {
          detail: {
            year: String(selectedYear),
            disease: selectedDisease,
            diseaseShort: curMeta.short || cfg.shortTitle || "",
            district: selectedDistrict,
            subtitle: document.getElementById("subtitle")?.textContent || "",
            datecom: (typeof VPD_DATA !== "undefined" && VPD_DATA.datecom) || "",
            version: typeof APP_VERSION !== "undefined" ? APP_VERSION : ""
          }
        }));
      } catch(_){}
      if (window.innerWidth <= 768) {
        [typeof diseaseChartInst !== "undefined" ? diseaseChartInst : null, typeof areaChartInst !== "undefined" ? areaChartInst : null].forEach(ch => {
          if (ch && ch.options && ch.options.scales && ch.options.scales.x) {
            const ds = ch.data?.datasets?.[0]?.data || [];
            const mv = Math.max(...ds.map(Number), 5);
            ch.options.scales.x.suggestedMax = mv * 1.42;
            ch.update("none");
          }
        });
      }
      if (!isVpd) {
        const ex = document.getElementById("extraPills"); if (ex && (!cfg.extraDiseases || !cfg.extraDiseases.length)) { ex.style.display = "none"; if (ex.previousElementSibling) ex.previousElementSibling.style.display = "none"; }
        const vl = document.getElementById("vacCrosslink"); if (vl) { vl.href = "#vpdSpotMap"; vl.textContent = "🗺️ ดูแผนที่ Spot Map ↓"; vl.onclick = e => { e.preventDefault(); document.getElementById("vpdSpotMap")?.scrollIntoView({ behavior: "smooth" }); }; }
      }
      return r;
    };
    window.renderAll();
  }
})();
"""


class VizQLClient:
    def __init__(self, vq_base, referer_path):
        self.vq, self.referer = vq_base, BASE + referer_path
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
        self.op.addheaders = [("User-Agent", UA)]
        self.sid = self.sheet_id = None

    def post(self, suffix, form=None, headers=None, empty=False, max_retries=3, timeout=45):
        h = {"Accept": "*/*", "X-Requested-With": "XMLHttpRequest", "Origin": BASE, "Referer": self.referer}; h.update(headers or {})
        data = b"" if empty else urllib.parse.urlencode(form or {}).encode()
        if not empty: h["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
        for attempt in range(1, max_retries + 1):
            try:
                with self.op.open(urllib.request.Request(self.vq + suffix, data=data, headers=h, method="POST"), timeout=timeout) as resp:
                    b = resp.read()
                    return gzip.GzipFile(fileobj=io.BytesIO(b)).read() if resp.headers.get("Content-Encoding") == "gzip" else b
            except Exception:
                if attempt == max_retries: raise
                time.sleep(attempt * 2)

    def start(self):
        j = json.loads(self.post("/startSession/viewing?" + QS, empty=True, headers={"Accept": "application/json"}))
        self.sid, self.sheet_id = j["sessionid"], urllib.parse.unquote(j["sheetId"])
        self.post("/bootstrapSession/sessions/" + self.sid, {"sheet_id": self.sheet_id}, {"X-Tsi-Session-Id": self.sid})
        self.post("/sessions/" + self.sid + "/commands/tabsrv/ensure-layout-for-sheet", {"target-sheet": self.sheet_id}, {"X-Tsi-Session-Id": self.sid})

    def set_filter(self, ws, ds, field, values):
        self.post("/sessions/" + self.sid + "/commands/tabdoc/categorical-filter", {"visualIdPresModel": json.dumps({"worksheet": ws, "dashboard": self.sheet_id}, ensure_ascii=False), "globalFieldName": f"[{ds}].[{field}]", "membershipTarget": "filter", "filterValues": json.dumps(values, ensure_ascii=False), "filterUpdateType": "filter-replace"}, {"X-Tsi-Session-Id": self.sid})

    def set_filter_all(self, ws, ds, field):
        self.post("/sessions/" + self.sid + "/commands/tabdoc/categorical-filter", {"visualIdPresModel": json.dumps({"worksheet": ws, "dashboard": self.sheet_id}, ensure_ascii=False), "globalFieldName": f"[{ds}].[{field}]", "membershipTarget": "filter", "filterValues": "[]", "filterUpdateType": "filter-all"}, {"X-Tsi-Session-Id": self.sid})

    def set_param(self, param_name, val_str):
        self.post("/sessions/" + self.sid + "/commands/tabdoc/set-parameter-value", {"globalFieldName": param_name, "valueString": val_str, "useUsLocale": "false"}, {"X-Tsi-Session-Id": self.sid})

    def get_summary(self, ws):
        rj = json.loads(self.post("/sessions/" + self.sid + "/commands/tabdoc/api-get-worksheet-summary-logical-table-data", {"max-rows": "0", "ignore-aliases": "false", "ignore-selection": "true", "visual-id-pres-model": json.dumps({"worksheet": ws, "dashboard": self.sheet_id}, ensure_ascii=False), "version-name": "1.0"}, {"X-Tsi-Session-Id": self.sid}))
        cr = rj["vqlCmdResponse"]["cmdResultList"][0]["commandReturn"]
        if "dataTablePresModel" not in cr: return [], []
        dt = cr["dataTablePresModel"]
        cap = {c["uniqueName"]: c["fieldCaption"] for c in dt["showDataTableColumnPresModels"]}
        tbl = json.loads(dt["showDataFormattedTable"])["table"]
        return [cap.get(s, s) for s in tbl["schema"]], tbl["tuples"]


def enrich_from_v1_or_s29(c1, c29, yr_ad, yr_th, disease_list):
    for ws in ("ตารางลำดับผู้ป่วย รายพื้นที่", "กราฟจำนวนผู้ป่วย (2)"):
        try: c1.set_filter_all(ws, DS1, "none:disease_gr:nk"); break
        except Exception: pass
    c1.set_filter("ตารางลำดับผู้ป่วย รายพื้นที่", DS1, "none:disease:nk", ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย"] + disease_list)
    rate = None
    for r in c1.get_summary("ตารางลำดับผู้ป่วย รายพื้นที่")[1]:
        if (r[0] or "").strip().startswith("อัตราป่วยต่อ"): rate = round(num(r[-1]) or num(r[3] if len(r) > 3 else None) or 0.0, 2)
    median5, prev_wk, hist, pk, ck = [0.0] * 52, [0] * 52, {}, f"ปี พ.ศ. {int(yr_th) - 1}", f"ปี พ.ศ. {int(yr_th)}"
    for r in c1.get_summary("กราฟจำนวนผู้ป่วย (2)")[1]:
        if len(r) < 3: continue
        mn, wk, val = str(r[0] or "").strip(), int(num(r[1]) or 0), num(r[-1])
        if not (1 <= wk <= 52) or val is None: continue
        if "มัธยฐาน" in mn or "median" in mn.lower(): median5[wk - 1] = round(val, 1)
        elif mn.startswith("ปี พ.ศ."):
            if mn != ck: hist.setdefault(wk, []).append(val)
            if mn == pk: prev_wk[wk - 1] = int(round(val))
    if not any(v > 0 for v in median5) and hist:
        for wk in range(1, 53):
            if hist.get(wk): median5[wk - 1] = round(statistics.median(hist[wk]), 1)
    return rate, median5, prev_wk


def extract_sheet29_snapshot(c29, base_districts):
    _, p_rows = c29.get_summary("ผู้ป่วยตำบล")
    _, d_rows = c29.get_summary("ผู้เสียชีวิตตำบล")
    cases, deaths = (int(round(num(p_rows[0][0]) or 0)) if p_rows else 0), (int(round(num(d_rows[0][0]) or 0)) if d_rows else 0)
    if cases == 0:
        return {"cases": 0, "deaths": 0, "rate": 0.0, "ipd": 0, "opd": 0, "male": 0, "female": 0, "age": {}, "weekly": [0] * 52, "median5": [0] * 52, "prevYearWeekly": [], "districts": {d: {"cases": 0, "deaths": 0, "tambons": [{"name": t, "cases": 0, "deaths": 0, "villages": {}} for t in sorted(ts)]} for d, ts in sorted(base_districts.items())}}
    ipd = opd = male = female = 0
    for r in c29.get_summary("แผนกการรักษาระดับตำบล")[1]:
        v = int(round(num(r[2]) or num(r[1]) or 0))
        if (r[0] or "").strip().upper() == "IPD": ipd = v
        elif (r[0] or "").strip().upper() == "OPD": opd = v
    for r in c29.get_summary("เพศระดับตำบล")[1]:
        v = int(round(num(r[2]) or num(r[1]) or 0))
        if (r[0] or "").strip() == "ชาย": male = v
        elif (r[0] or "").strip() == "หญิง": female = v
    age_map = {(r[0] or "").strip(): int(round(num(r[1]) or 0)) for r in c29.get_summary("กลุ่มอายุระดับตำบล")[1]}
    weekly = [0] * 53
    for r in c29.get_summary("กราฟจำนวนผู้ป่วยระดับตำบล")[1]:
        if (r[0] or "").strip().startswith("รวมผู้ป่วย"):
            wk = int(num(r[1]) or 0)
            if 1 <= wk <= 53: weekly[wk - 1] = int(round(num(r[3]) or 0))
    while len(weekly) > 52 and weekly[-1] == 0: weekly.pop()
    dist_map = {d: {t: {"cases": 0, "deaths": 0, "villages": {}} for t in ts} for d, ts in base_districts.items()}
    for r in c29.get_summary("ตำบล")[1]:
        mn, tn, dn, val = (r[0] or "").strip(), (r[2] or "").strip() or "ไม่ระบุ", (r[3] or "").strip() or "ไม่ระบุ", int(round(num(r[4]) or 0))
        te = dist_map.setdefault(dn, {}).setdefault(tn, {"cases": 0, "deaths": 0, "villages": {}})
        if mn.startswith("รวมผู้ป่วย"): te["cases"] = val
        elif mn.startswith("รวมผู้เสียชีวิต"): te["deaths"] = val
        elif mn.startswith("หมู่ ") and val > 0: te["villages"][mn.replace("หมู่ ", "").strip()] = val
    districts_out = {}
    for dn in sorted(dist_map.keys()):
        tambons = []
        for tn, tv in sorted(dist_map[dn].items()):
            vm = dict(tv["villages"])
            if tv["cases"] > sum(vm.values()): vm["0"] = tv["cases"] - sum(vm.values())
            tambons.append({"name": tn, "cases": tv["cases"], "deaths": tv["deaths"], "villages": vm})
        districts_out[dn] = {"cases": sum(x["cases"] for x in tambons), "deaths": sum(x["deaths"] for x in tambons), "tambons": tambons}
    return {"cases": cases, "deaths": deaths, "rate": None, "ipd": ipd, "opd": opd, "male": male, "female": female, "age": age_map, "weekly": weekly, "median5": [], "prevYearWeekly": [], "districts": districts_out}


def build_group_theme_css(grp):
    th = grp["theme"]
    if grp["id"] == "vpd":
        return f'<style id="surveillanceThemeOverrides">\n:root{{--t-deep:#312e81;--t-dom:#4f46e5;--t-dom2:#4338ca;--t-acc:#818cf8;--t-acc2:#6366f1;--t-line:#c7d2fe;--t-tint1:#eef2ff;--t-tint1b:#c7d2fe;--t-strip:linear-gradient(90deg,#4338ca 0%,#4f46e5 55%,#818cf8 100%);--t-head:linear-gradient(125deg,#312e81 0%,#4338ca 52%,#6366f1 100%);}}\n.header,header,.hero-header,.top-header,.vpd-header{{background:linear-gradient(125deg,#312e81 0%,#4338ca 52%,#6366f1 100%) !important;}}\n#yearPills .active,.scope-btn.active,.year-btn.active,.pill.active,.mode-btn.active,.vpd-ev-pill.active,.matrix-zoom-btn.active,.vpd-qf-pill.active,.qs-fab{{background:linear-gradient(135deg,#4f46e5,#4338ca) !important;color:#fff !important;border-color:transparent !important;}}\n.vpd-vm-head,#vpdExecModal .modal-head,#vpdVsModal .modal-head,#vpdQsModal .modal-head{{background:linear-gradient(135deg,#4338ca 0%,#4f46e5 60%,#6366f1 100%) !important;color:#fff !important;}}\n</style>\n'
    return f'<style id="surveillanceThemeOverrides">\n:root{{--primary:{th["primary"]} !important;--primary-dark:{th["dark"]} !important;--primary-light:{th["soft"]} !important;--accent:{th["mid"]} !important;--t-deep:{th["deep"]};--t-dom:{th["primary"]};--t-dom2:{th["dark"]};--t-acc:{th["mid"]};--t-acc2:{th["primary"]};--t-line:{th["border"]};--t-tint1:{th["soft"]};--t-tint1b:{th["border"]};--t-strip:linear-gradient(90deg,{th["dark"]} 0%,{th["primary"]} 55%,{th["mid"]} 100%);--t-head:linear-gradient(125deg,{th["deep"]} 0%,{th["dark"]} 52%,{th["mid"]} 100%);}}\n.header,header,.hero-header,.top-header,.vpd-header{{background:linear-gradient(125deg,{th["deep"]} 0%,{th["dark"]} 52%,{th["mid"]} 100%) !important;}}\n#yearPills .active,.scope-btn.active,.year-btn.active,.pill.active,.mode-btn.active,.vpd-ev-pill.active,.matrix-zoom-btn.active,.vpd-qf-pill.active,.qs-fab{{background:linear-gradient(135deg,{th["primary"]},{th["dark"]}) !important;color:#fff !important;border-color:transparent !important;}}\n.vpd-vm-head,#vpdExecModal .modal-head,#vpdVsModal .modal-head,#vpdQsModal .modal-head{{background:linear-gradient(135deg,{th["dark"]} 0%,{th["primary"]} 60%,{th["mid"]} 100%) !important;color:#fff !important;}}\n</style>\n'


def build_surv_group_config_obj(grp, active_diseases=None):
    main_list, extra_list = (list(active_diseases) if active_diseases else list(grp["seedDiseases"])), list(grp.get("extraDiseases") or [])
    meta = {dk: {"th": translate_ddc_disease_pair(dk)[0], "short": translate_ddc_disease_pair(dk)[0], "label": translate_ddc_disease_pair(dk)[1], "desc": f"เฝ้าระวัง {translate_ddc_disease_pair(dk)[1]} จ.กาฬสินธุ์", "icon": grp["icon"]} for dk in main_list + extra_list}
    return {"id": grp["id"], "mark": grp["mark"], "icon": grp["icon"], "title": grp["title"], "shortTitle": grp["shortTitle"], "allLabel": grp["allLabel"], "controlAction": grp.get("controlAction", ""), "mainDiseases": main_list, "extraDiseases": extra_list, "diseasesMeta": meta, "hasVaccineRef": grp["hasVaccineRef"], "defaultVacKey": grp["defaultVacKey"], "vacKeyMap": grp["vacKeyMap"], "theme": grp["theme"], "palette": grp["palette"]}


def rebuild_surveillance_engine_js(git_dir):
    js_path = os.path.join(git_dir, 'assets', 'js', 'surveillance-engine.js')
    if os.path.exists(js_path):
        cur_js = open(js_path, 'r', encoding='utf-8').read()
        cs = cur_js.find("try { Chart.register(ChartDataLabels);")
        if cs < 0: cs = cur_js.find("const DISEASE_META")
        ce = -1
        for mk in ("// ============================================================================\n// Multi-Group", "// ============================================================================\n// Kalasin Surveillance"):
            idx = cur_js.find(mk)
            if idx > cs: ce = idx; break
        if cs >= 0:
            cm = cur_js[cs:(ce if ce > cs else len(cur_js))].strip()
            cm = cm.replace('execCharts.age = new Chart(canvas.getContext("2d"), {\n      type: "bar",\n      data: { labels, datasets: [dsObj] },', 'execCharts.age = new Chart(canvas.getContext("2d"), {\n      type: "bar",\n      data: { labels: keys, datasets: [dsObj] },')
            cm = cm.replace('modal.querySelector("#vpdExecBody, #execBody, #vpdExecPoster, #execPoster, .exec-body, .modal-body")', 'modal.querySelector("#vpdExecPosterCapture, #vpdExecBody, #execBody, .modal-body")')
            # Remove auto-scroll to Spot Map when selecting a disease card
            cm = cm.replace("    const mapCard = document.querySelector('.map-card');\n    if (mapCard) mapCard.scrollIntoView({ behavior: 'smooth', block: 'start' });", "")
            cm = cm.replace("const mapCard = document.querySelector('.map-card');\n    if (mapCard) mapCard.scrollIntoView({ behavior: 'smooth', block: 'start' });", "")
            open(js_path, 'w', encoding='utf-8', newline='\n').write(build_adapter_header_js().strip() + "\n\n" + cm + "\n\n" + SURVEILLANCE_UPGRADE_SUITE_JS.strip() + "\n")
            print(f"[OK] อัปเกรด assets/js/surveillance-engine.js ({ASSET_VERSION}) สำเร็จ!")


def render_group_dashboard_html(template_html, grp, years_out, datecom, vac_ref, main_diseases):
    txt = re.sub(r'\?v=[0-9.]+', f'?v={ASSET_VERSION}', re.sub(r'<style id="surveillanceThemeOverrides">[\s\S]*?</style>\n?', '', template_html.replace('\r\n', '\n')))
    txt = re.sub(r'<meta\s+name="viewport"\s+content="[^"]*"\s*/?>', '<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, viewport-fit=cover">', txt, count=1)
    if 'preconnect" href="https://cdn.jsdelivr.net"' not in txt:
        txt = txt.replace(
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n    <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>\n    <link rel="dns-prefetch" href="https://cdn.jsdelivr.net">',
            1
        )
    if 'property="og:image"' not in txt:
        txt = txt.replace(
            '<link rel="icon" type="image/png" href="icon-192.png">',
            '<link rel="apple-touch-icon" href="icon-192.png?v=dino1">\n    <link rel="icon" type="image/png" href="icon-192.png?v=dino1">\n    <meta property="og:image" content="https://zole3501-kls.github.io/MMR2/icon-512.png?v=dino1">\n    <meta property="og:image:width" content="512">\n    <meta property="og:image:height" content="512">',
            1
        )
    tc = build_group_theme_css(grp)
    if tc and '</head>' in txt: txt = txt.replace('</head>', tc + '</head>', 1)
    if grp["id"] != "vpd":
        txt = re.sub(r'<title>[\s\S]*?</title>', f'<title>สถานการณ์{grp["title"]} จ.กาฬสินธุ์ | สสจ.กาฬสินธุ์</title>', txt, count=1)
        txt = re.sub(r'(>\s*)VPD(\s*<)', rf'\g<1>{grp["mark"]}\g<2>', txt, count=1)
        txt = txt.replace('<span class="header-icon" aria-hidden="true">🩺</span>สถานการณ์โรคติดต่อที่ป้องกันได้ด้วยวัคซีน', f'<span class="header-icon" aria-hidden="true">{grp["icon"]}</span>สถานการณ์{grp["title"]}')
        txt = txt.replace('🩺สถานการณ์โรคติดต่อที่ป้องกันได้ด้วยวัคซีน', f'{grp["icon"]} สถานการณ์{grp["title"]}').replace('🩺 สถานการณ์โรคติดต่อที่ป้องกันได้ด้วยวัคซีน', f'{grp["icon"]} สถานการณ์{grp["title"]}')
        txt = txt.replace('ชนิดโรคติดต่อที่ป้องกันได้ด้วยวัคซีน (เฉพาะ จ.กาฬสินธุ์)', f'เลือกชนิดโรคย่อยใน{grp["title"]} (การ์ดข้อมูลจริงพร้อมอัตราป่วยต่อแสน)')
        txt = txt.replace('กลุ่มโรคที่ป้องกันได้ด้วยวัคซีน (นิยามกองระบาดวิทยา กรมควบคุมโรค):', f'แตะการ์ดเลือกดูภาพรวมกลุ่มโรค หรือเจาะดูรายโรคย่อย ({len(main_diseases)} โรค · เรียงตามยอดผู้ป่วย):')
        txt = txt.replace('Proactive Surveillance Hub · VPD', f'Proactive Surveillance Hub · {grp["mark"]}').replace('🛡️ ดัชนีช่องว่างภูมิคุ้มกัน (Immunity Gap)', '🗺️ ดัชนีการกระจายโรคเชิงพื้นที่ (Spatial Spread)').replace('สรุปข้อมูลสำหรับผู้บริหาร · สถานการณ์โรค VPD', f'สรุปข้อมูลสำหรับผู้บริหาร · {grp["shortTitle"]}')
    ds = f'<script id="surveillanceDataBlock">\nwindow.SURV_GROUP_CONFIG = {json.dumps(build_surv_group_config_obj(grp, active_diseases=main_diseases), ensure_ascii=False, separators=(",", ":"))};\nconst APP_VERSION = \'{grp["version"]}\';\nconst VPD_DATA = {{\n  datecom: {json.dumps(datecom, ensure_ascii=False)},\n  years: {json.dumps(years_out, ensure_ascii=False, separators=(",", ":"))}\n}};\nconst VPD_VAC_REF = {json.dumps(vac_ref if grp["id"] == "vpd" else {}, ensure_ascii=False, separators=(",", ":"))};\n</script>'
    return re.sub(r'<script id="surveillanceDataBlock">[\s\S]*?</script>', lambda _: ds, txt, count=1)


def build_portal_summary_js(git_dir):
    all_years_seen = set(["2568", "2569", "2570"])
    latest_datecom = ""
    summary = {"version": ASSET_VERSION, "generatedAt": datetime.now(BANGKOK).strftime("%d/%m/%Y %H:%M"), "latestYear": "2569", "datecom": "", "years": [], "surveillance": {}, "vaccine": {}}
    for grp in SURVEILLANCE_GROUPS:
        fpath = os.path.join(git_dir, grp["href"])
        it = {"id": grp["id"], "href": grp["href"], "exists": os.path.exists(fpath), "version": grp["version"], "year": "", "datecom": "", "cases": 0, "deaths": 0, "rate": 0.0, "diseaseCount": len(grp["seedDiseases"]), "activeCount": 0, "topDisease": "-", "byYear": {}}
        if os.path.exists(fpath):
            try:
                sp = _extract_js_var_span(open(fpath, encoding='utf-8').read(), 'VPD_DATA')
                if sp:
                    mdc, myr = re.search(r'datecom:\s*"([^"]*)"', sp[2]), re.search(r'years:\s*(\{[\s\S]*\})\s*\}$', sp[2])
                    if mdc:
                        it["datecom"] = mdc.group(1).replace("ข้อมูล ณ วันที่ ", "").strip()
                        if it["datecom"] and not latest_datecom: latest_datecom = it["datecom"]
                    if myr:
                        yobj = json.loads(myr.group(1))
                        if yobj:
                            for yk in sorted(yobj.keys(), key=int):
                                all_years_seen.add(yk)
                                dmap = yobj[yk].get("diseases", {}); ae = dmap.get("all_vpd", {})
                                sub = [(k, int(v.get("cases", 0) or 0)) for k, v in dmap.items() if k != "all_vpd" and k not in (grp.get("extraDiseases") or [])]
                                top_d = "-"
                                if sub:
                                    tk, tc = max(sub, key=lambda x: x[1])
                                    if tc > 0: top_d = f"{translate_ddc_disease_th(tk)} ({tc:,})"
                                it["byYear"][yk] = {
                                    "cases": int(ae.get("cases", 0) or 0),
                                    "deaths": int(ae.get("deaths", 0) or 0),
                                    "rate": float(ae.get("rate", 0.0) or 0.0),
                                    "diseaseCount": len(sub) if sub else len(grp["seedDiseases"]),
                                    "activeCount": sum(1 for _, c in sub if c > 0) if sub else 0,
                                    "topDisease": top_d,
                                }
                            lyr = max(yobj.keys(), key=int); it["year"] = lyr
                            summary["latestYear"] = lyr
                            cur_snap = it["byYear"].get(lyr, {})
                            it["cases"] = cur_snap.get("cases", 0)
                            it["deaths"] = cur_snap.get("deaths", 0)
                            it["rate"] = cur_snap.get("rate", 0.0)
                            it["diseaseCount"] = cur_snap.get("diseaseCount", len(grp["seedDiseases"]))
                            it["activeCount"] = cur_snap.get("activeCount", 0)
                            it["topDisease"] = cur_snap.get("topDisease", "-")
            except Exception: pass
        summary["surveillance"][grp["id"]] = it
    summary["years"] = sorted(all_years_seen, key=int)
    summary["datecom"] = latest_datecom
    vref = extract_vaccine_coverage_ref(git_dir)
    for vk in ("mmr2", "pcv", "flu", "dtp4"):
        if vk in vref:
            by_y = {}
            for yk, yv in (vref[vk].get("byYear") or {}).items():
                by_y[yk] = {"fiscalYear": yv.get("fiscalYear", yk), "qLabel": yv.get("qLabel", ""), "provPct": yv.get("provPct", 0.0), "datecom": yv.get("datecom", "")}
            summary["vaccine"][vk] = {"fiscalYear": vref[vk].get("fiscalYear", ""), "qLabel": vref[vk].get("qLabel", ""), "provPct": vref[vk].get("provPct", 0.0), "datecom": vref[vk].get("datecom", ""), "byYear": by_y}
    return f"window.KALASIN_PORTAL_SUMMARY = {json.dumps(summary, ensure_ascii=False, separators=(',', ':'))};\n" + r"""(function(){const S=window.KALASIN_PORTAL_SUMMARY;if(!S||!S.surveillance)return;document.querySelectorAll("[data-surv-card]").forEach(c=>{const i=S.surveillance[c.getAttribute("data-surv-card")];if(!i)return;const bc=c.querySelector("[data-surv-count]");if(bc)bc.textContent=i.diseaseCount+" โรค";const kb=c.querySelector("[data-surv-kpi]");if(kb&&i.exists&&!i.datecom.includes("รอซิงก์"))kb.innerHTML=`<b>ปี ${i.year}: ${Number(i.cases).toLocaleString()} ราย</b> · อัตรา ${Number(i.rate).toFixed(1)}/แสน`+(i.topDisease!=="-"?`<br><small>โรคเด่น: ${i.topDisease}</small>`:`<br><small>พบโรค ${i.activeCount}/${i.diseaseCount} ชนิด</small>`);const ve=c.querySelector("[data-surv-ver]");if(ve)ve.textContent=`📡 กรมควบคุมโรค (DDC) · ${i.version}`+(i.datecom?` · ${i.datecom.split(" เวลา")[0]}`:"");if(i.exists)delete c.dataset.missingFile;});document.querySelectorAll("[data-vac-kpi]").forEach(el=>{const v=S.vaccine&&S.vaccine[el.getAttribute("data-vac-kpi")];if(v&&typeof v.provPct==="number")el.innerHTML=`ความครอบคลุมจังหวัด: <b>${v.provPct.toFixed(2)}%</b> (${v.qLabel})`;});})();"""


def patch_all_existing_group_uis(git_dir):
    rebuild_surveillance_engine_js(git_dir)
    tpl_html = open(HTML_PATH, encoding='utf-8').read()
    patched = []
    for grp in SURVEILLANCE_GROUPS:
        fpath = os.path.join(git_dir, grp["href"])
        if not os.path.exists(fpath): continue
        sp = _extract_js_var_span(open(fpath, encoding='utf-8').read().replace('\r\n', '\n'), 'VPD_DATA')
        if not sp: continue
        mdc, myr = re.search(r'datecom:\s*"([^"]*)"', sp[2]), re.search(r'years:\s*(\{[\s\S]*\})\s*\}$', sp[2])
        if not myr: continue
        years_out = json.loads(myr.group(1))
        for yr in sorted(years_out.keys(), key=int):
            py = str(int(yr) - 1)
            if py in years_out:
                for dk, dobj in years_out[yr].get("diseases", {}).items():
                    pw = years_out[py].get("diseases", {}).get(dk, {}).get("weekly") or []
                    if pw and not any(v > 0 for v in (dobj.get("prevYearWeekly") or [])): dobj["prevYearWeekly"] = list(pw)
        found = []
        for yo in years_out.values():
            for dk in (yo.get("diseases") or {}).keys():
                if dk != "all_vpd" and dk not in (grp.get("extraDiseases") or []) and dk not in found: found.append(dk)
        v_ref = extract_vaccine_coverage_ref(git_dir, preferred_year=max(years_out.keys(), key=int) if years_out else None) if grp["id"] == "vpd" else {}
        open(fpath, 'w', encoding='utf-8', newline='\n').write(render_group_dashboard_html(tpl_html, grp, years_out, mdc.group(1) if mdc else "", v_ref, found or grp["seedDiseases"]))
        patched.append(grp["href"])

    sum_path = os.path.join(git_dir, 'assets', 'js', 'portal-summary.js')
    os.makedirs(os.path.dirname(sum_path), exist_ok=True)
    open(sum_path, 'w', encoding='utf-8', newline='\n').write(build_portal_summary_js(git_dir))

    for html_name in ('dashboard.html', 'PCVdashboard.html', 'EPIdashboard.html', 'Fludashboard.html', 'index.html'):
        hp = os.path.join(git_dir, html_name)
        if os.path.exists(hp):
            ht = open(hp, encoding='utf-8').read()
            ht2 = re.sub(r'(portal-(?:nav|summary)\.js)(?:\?v=[0-9.]+)?', rf'\1?v={ASSET_VERSION}', ht)
            if html_name != 'index.html':
                ht2 = re.sub(r'<meta\s+name="viewport"\s+content="[^"]*"\s*/?>', '<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, viewport-fit=cover">', ht2, count=1)
            if ht2 != ht: open(hp, 'w', encoding='utf-8', newline='\n').write(ht2)
    print(f"[OK] อัปเกรดรุ่น {SCRIPT_VERSION} ครบทั้ง {len(patched)} แดชบอร์ดโรค + 4 หน้าวัคซีน + index.html สำเร็จ!")
    return patched


def sync_all_or_group(target_ids=None):
    rebuild_surveillance_engine_js(GIT_DIR)
    pop_total, cur_ad = load_kalasin_pop_total(GIT_DIR), datetime.now(BANGKOK).year
    target_years = [(str(y), str(y + 543)) for y in range(max(2025, cur_ad - 2), cur_ad + 1)]
    c29 = VizQLClient(VQ29, "/t/DDC_CENTER_DOE/views/_17806397830560/sheet29"); c29.start()
    c29.set_filter("ผู้ป่วยตำบล", DS29, "none:chw:nk", ["กาฬสินธุ์"]); c29.set_filter_all("เพศระดับตำบล", DS29, "none:disease_gr:nk"); c29.set_filter_all("ตำบล", DS29, "none:year_onset:nk"); c29.set_filter_all("ตำบล", DS29, "none:disease:nk")
    base_districts = load_kalasin_tambons_from_geo(GIT_DIR)
    for r in c29.get_summary("ตำบล")[1]:
        if (r[3] or "").strip() in KALASIN_DISTRICTS and (r[2] or "").strip() not in NULLS: base_districts[(r[3] or "").strip()].add((r[2] or "").strip())
    c1 = VizQLClient(VQ1, "/t/DDC_CENTER_DOE/views/_17806397830560/1"); c1.start(); c1.set_filter("ตารางลำดับผู้ป่วย รายพื้นที่", DS1, "none:chw:nk", ["กาฬสินธุ์"])
    mpath = os.path.join(GIT_DIR, 'assets', 'js', 'ddc-groups-manifest.json')
    manifest = json.load(open(mpath, encoding='utf-8')) if os.path.exists(mpath) else {}
    now_bkk = datetime.now(BANGKOK)
    datecom = f"ข้อมูล ณ วันที่ {now_bkk.day} {THAI_MONTHS[now_bkk.month]} {now_bkk.year + 543} เวลา {now_bkk.strftime('%H:%M')} น."
    tpl_html = open(HTML_PATH, encoding='utf-8').read()

    for grp in SURVEILLANCE_GROUPS:
        if target_ids and grp["id"] not in target_ids: continue
        m_items = manifest.get("portalGroups", {}).get(grp["id"], {}).get("diseases") or []
        main_dis, extra_dis = ([x["en"] for x in m_items if x.get("en")] if m_items else list(grp["seedDiseases"])), list(grp.get("extraDiseases") or [])
        print(f"[{grp['order']}/9] ซิงก์ {grp['href']} ({len(main_dis)} โรค)...")
        years_out = {}
        for yr_ad, yr_th in target_years:
            c29.set_filter_all("เพศระดับตำบล", DS29, "none:disease_gr:nk"); c29.set_filter("ตำบล", DS29, "none:year_onset:nk", [yr_ad]); c1.set_param("[Parameters].[Parameter 6]", yr_th)
            c29.set_filter("ตำบล", DS29, "none:disease:nk", ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย"] + main_dis)
            active_set = {r[0].strip() for r in c29.get_summary("ชื่อโรคตำบล")[1] if r and r[0]}
            all_e = extract_sheet29_snapshot(c29, base_districts)
            rt, m5, pwk = enrich_from_v1_or_s29(c1, c29, yr_ad, yr_th, main_dis)
            all_e["rate"] = rt if (rt is not None and rt > 0) else round(all_e["cases"] / pop_total * 100000, 2); all_e["median5"], all_e["prevYearWeekly"] = m5, pwk
            dmap = {"all_vpd": all_e}
            for dn in main_dis + extra_dis:
                if dn in active_set or dn in extra_dis:
                    c29.set_filter("ตำบล", DS29, "none:disease:nk", ["เลือกทุกครั้งเพื่อแสดงอัตราป่วย", dn])
                    ent = extract_sheet29_snapshot(c29, base_districts)
                    if ent["cases"] > 0:
                        rv, mv, pv = enrich_from_v1_or_s29(c1, c29, yr_ad, yr_th, [dn])
                        ent["rate"] = rv if (rv is not None and rv > 0) else round(ent["cases"] / pop_total * 100000, 2); ent["median5"], ent["prevYearWeekly"] = mv, pv
                    dmap[dn] = ent
                else:
                    dmap[dn] = {"cases": 0, "deaths": 0, "rate": 0.0, "ipd": 0, "opd": 0, "male": 0, "female": 0, "age": {}, "weekly": [0] * 52, "median5": [0] * 52, "prevYearWeekly": [], "districts": {d: {"cases": 0, "deaths": 0, "tambons": [{"name": t, "cases": 0, "deaths": 0, "villages": {}} for t in sorted(ts)]} for d, ts in sorted(base_districts.items())}}
            if int(yr_ad) >= cur_ad and int(yr_ad) >= 2027 and all_e["cases"] == 0: continue
            py = str(int(yr_th) - 1)
            if py in years_out:
                for dk, dobj in dmap.items():
                    if not any(v > 0 for v in (dobj.get("prevYearWeekly") or [])): dobj["prevYearWeekly"] = list(years_out[py]["diseases"].get(dk, {}).get("weekly") or [])
            years_out[yr_th] = {"diseases": dmap}
        v_ref = extract_vaccine_coverage_ref(GIT_DIR, preferred_year=max(years_out.keys(), key=int)) if grp["id"] == "vpd" else {}
        open(os.path.join(GIT_DIR, grp["href"]), 'w', encoding='utf-8', newline='\n').write(render_group_dashboard_html(tpl_html, grp, years_out, datecom, v_ref, main_dis))
    patched = patch_all_existing_group_uis(GIT_DIR)
    if PUSH_TO_GITHUB:
        stage_list = list(dict.fromkeys(patched + ['assets/js/portal-summary.js', 'assets/js/surveillance-engine.js']))
        if not commit_and_push_paths(GIT_DIR, stage_list, f"Auto-update Kalasin Surveillance ({datecom})"):
            sys.exit(1)


def main():
    clean_git_desktop_ini(GIT_DIR)
    if '--patch-ui-only' in sys.argv:
        patch_all_existing_group_uis(GIT_DIR)
        return
    if '--vac-ref-only' in sys.argv or os.environ.get('VPD_VAC_REF_ONLY') == '1':
        patch_all_existing_group_uis(GIT_DIR)
        if PUSH_TO_GITHUB:
            stamp = datetime.now(BANGKOK).strftime('%Y-%m-%d %H:%M')
            if not commit_and_push_paths(
                GIT_DIR,
                ['VPDdashboard.html', 'assets/js/portal-summary.js'],
                f"Auto-update VPD vaccine reference & portal summary ({stamp})"
            ):
                sys.exit(1)
        return
    if '--group' in sys.argv:
        sync_all_or_group([sys.argv[sys.argv.index('--group') + 1].strip().lower()])
        return
    sync_all_or_group(None)


if __name__ == '__main__':
    main()
