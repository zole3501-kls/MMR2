# -*- coding: utf-8 -*-
"""
Shared HTTP helper for HDC and NHSO API clients.
Supports gzip/deflate decompression, automatic retries with exponential backoff,
connection reuse, and clean error handling.
"""

import gzip
import io
import json
import os
import shutil
import subprocess
import time
import urllib.request
import urllib.error
import zlib

DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'domain': 'ksn',
    'authorization': 'Bearer null',
    'referer': 'https://hdc.moph.go.th/',
    'accept': 'application/json, text/plain, */*',
    'Accept-Encoding': 'gzip, deflate',
}


def fetch_json_with_retry(url, headers=None, max_retries=3, timeout=25, label=""):
    """
    Fetches JSON from URL with retry and gzip decompression.
    Returns (data_json, error_message).
    """
    req_headers = dict(DEFAULT_HEADERS)
    if headers:
        req_headers.update(headers)

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw_bytes = resp.read()
                encoding = resp.headers.get('Content-Encoding', '').lower()
                if 'gzip' in encoding or raw_bytes[:2] == b'\x1f\x8b':
                    try:
                        raw_bytes = gzip.decompress(raw_bytes)
                    except Exception:
                        pass
                elif 'deflate' in encoding:
                    try:
                        raw_bytes = zlib.decompress(raw_bytes)
                    except zlib.error:
                        try:
                            raw_bytes = zlib.decompress(raw_bytes, -zlib.MAX_WBITS)
                        except Exception:
                            pass
                text = raw_bytes.decode('utf-8', errors='replace')
                return json.loads(text), None
        except Exception as e:
            last_err = e
            tag = f"[{label}] " if label else ""
            if attempt < max_retries:
                sleep_time = attempt * 2
                print(f"⚠️  {tag}Request failed (attempt {attempt}/{max_retries}): {e}. Retrying in {sleep_time}s...")
                time.sleep(sleep_time)
            else:
                print(f"❌ {tag}Request failed after {max_retries} attempts: {e}")
                return None, str(last_err)
    return None, str(last_err)


def resolve_git_exe():
    """Finds git executable across Linux/macOS PATH, Windows Git, and GitHub Desktop."""
    git_path = shutil.which('git')
    if git_path:
        return git_path
    userprofile = os.environ.get('USERPROFILE', '')
    if userprofile:
        ghd_dir = os.path.join(userprofile, r"AppData\Local\GitHubDesktop")
        if os.path.isdir(ghd_dir):
            for root, _, files in os.walk(ghd_dir):
                if 'git.exe' in files and root.lower().endswith(r'cmd'):
                    return os.path.join(root, 'git.exe')
            for root, _, files in os.walk(ghd_dir):
                if 'git.exe' in files:
                    return os.path.join(root, 'git.exe')
    for candidate in (
        r"C:\Program Files\Git\cmd\git.exe",
        r"C:\Program Files (x86)\Git\cmd\git.exe",
    ):
        if os.path.exists(candidate):
            return candidate
    return None


def clean_git_desktop_ini(git_dir):
    """Removes stray Google Drive desktop.ini files inside .git/ before Git commands."""
    dot_git = os.path.join(git_dir, '.git')
    if not os.path.isdir(dot_git):
        return 0
    removed = 0
    for root, _, files in os.walk(dot_git):
        for fn in files:
            if fn.lower() == 'desktop.ini':
                try:
                    os.remove(os.path.join(root, fn))
                    removed += 1
                except OSError:
                    pass
    return removed


def ensure_git_identity(git_exe, git_dir):
    """Ensures git user.name and user.email exist (especially on fresh CI runners)."""
    for key, fallback in (
        ('user.name', 'github-actions[bot]'),
        ('user.email', 'github-actions[bot]@users.noreply.github.com'),
    ):
        chk = subprocess.run([git_exe, 'config', '--get', key], cwd=git_dir,
                             capture_output=True, text=True)
        if chk.returncode != 0 or not (chk.stdout or '').strip():
            subprocess.run([git_exe, 'config', key, fallback], cwd=git_dir,
                           check=False, capture_output=True, text=True)


def commit_and_push_paths(git_dir, rel_paths, commit_msg, branch='main'):
    """
    Safely cleans .git/desktop.ini, stages rel_paths, commits if changed,
    rebases onto origin/<branch> (-X theirs keeps fresh synced data), and pushes.
    """
    git_exe = resolve_git_exe()
    if not git_exe or not os.path.exists(git_exe):
        print("❌ ไม่พบโปรแกรม git ในระบบ")
        return False

    clean_git_desktop_ini(git_dir)
    ensure_git_identity(git_exe, git_dir)

    existing = [p for p in rel_paths if os.path.exists(os.path.join(git_dir, p))]
    if not existing:
        print("ℹ️  ไม่มีไฟล์เป้าหมายสำหรับ stage ขึ้น Git")
        return True

    try:
        subprocess.run([git_exe, 'add', '--'] + existing, cwd=git_dir, check=True,
                       capture_output=True, text=True)
        staged = subprocess.run([git_exe, 'diff', '--cached', '--quiet'], cwd=git_dir)
        if staged.returncode == 0:
            print("ℹ️  ไม่มีการเปลี่ยนแปลงของข้อมูล จึงไม่มี commit ใหม่")
            return True
        if staged.returncode != 1:
            print(f"❌ git diff --cached ล้มเหลว (exit {staged.returncode})")
            return False

        subprocess.run([git_exe, 'commit', '-m', commit_msg], cwd=git_dir, check=True,
                       capture_output=True, text=True)
        clean_git_desktop_ini(git_dir)
        subprocess.run([git_exe, 'pull', '--rebase', '-X', 'theirs', 'origin', branch],
                       cwd=git_dir, check=True, capture_output=True, text=True)
        subprocess.run([git_exe, 'push', 'origin', branch], cwd=git_dir, check=True,
                       capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        cmd_name = e.cmd[1] if len(e.cmd) > 1 else 'command'
        print(f"❌ git {cmd_name} ล้มเหลว (exit {e.returncode})")
        detail = (e.stderr or e.stdout or '').strip()
        if detail:
            print(f"   {detail}")
        return False

