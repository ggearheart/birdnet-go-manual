#!/usr/bin/env python3
"""Encrypt private/manual.html into index.html.

The manual is encrypted with AES-256-GCM using a key derived from the password
(PBKDF2-SHA256) and decrypted in the browser. private/ is never committed.

Usage: python3 build.py   (asks for the password, or reads MANUAL_PASSWORD)
"""
import base64, getpass, os
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = Path(__file__).resolve().parent
ITER = 1_000_000

SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>BirdNET-Go user manual</title>
<style>
  :root { color-scheme: light dark; --line: light-dark(#d5d8d2, #3a3f3a); --soft: light-dark(#f1f3ef, #232723); --link: light-dark(#1f6b45, #7fcf9f); }
  body { margin: 0; background: light-dark(#fff, #161916); color: light-dark(#1b1f1b, #e8ebe6); font: 16px/1.6 system-ui, -apple-system, "Segoe UI", sans-serif; }
  main { max-width: 760px; margin: 0 auto; padding: 32px 20px 64px; overflow-wrap: break-word; }
  h1 { font-size: 30px; line-height: 1.2; } h2 { margin-top: 44px; padding-top: 20px; border-top: 1px solid var(--line); font-size: 23px; } h3 { margin-top: 28px; font-size: 18px; }
  a { color: var(--link); }
  table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 15px; }
  th, td { text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--line); overflow-wrap: anywhere; }
  code { font: 0.9em ui-monospace, Menlo, monospace; background: var(--soft); padding: 2px 5px; border-radius: 4px; }
  pre { background: var(--soft); padding: 12px 14px; border-radius: 8px; overflow-x: auto; } pre code { padding: 0; background: none; }
  li p { margin: 4px 0; }
  form { width: min(340px, 88vw); margin: 22vh auto 0; } form[hidden] { display: none; }
  form h1 { font-size: 22px; margin: 0 0 16px; } label { font-size: 14px; font-weight: 600; }
  input, button { width: 100%; box-sizing: border-box; padding: 10px 12px; font: inherit; border-radius: 8px; border: 1px solid var(--line); margin-top: 6px; }
  button { margin-top: 10px; border: 0; background: #1f6b45; color: #fff; font-weight: 600; cursor: pointer; }
  #msg { min-height: 24px; margin-top: 10px; font-size: 14px; color: light-dark(#b3261e, #ff9d94); }
</style>
</head>
<body>
<form id="gate" hidden>
  <h1>BirdNET-Go user manual</h1>
  <label for="pw">Password</label>
  <input id="pw" type="password" autocomplete="current-password" required>
  <button type="submit">Open</button>
  <div id="msg" role="alert"></div>
</form>
<main id="manual" hidden></main>
<script>
(() => {
  const SALT = "__SALT__", ITER = __ITER__, DATA = "__DATA__", STORE = "birdnet-manual-key";
  const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const enc = b => btoa(String.fromCharCode(...b));
  const $ = id => document.getElementById(id);
  async function derive(pw) {
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveBits"]);
    return new Uint8Array(await crypto.subtle.deriveBits({ name: "PBKDF2", salt: b64(SALT), iterations: ITER, hash: "SHA-256" }, base, 256));
  }
  async function open(raw) {
    const buf = b64(DATA), key = await crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["decrypt"]);
    const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: buf.slice(0, 12) }, key, buf.slice(12));
    sessionStorage.setItem(STORE, enc(raw));
    $("manual").innerHTML = new TextDecoder().decode(plain);
    $("gate").hidden = true; $("manual").hidden = false;
  }
  $("gate").addEventListener("submit", async e => {
    e.preventDefault(); $("msg").textContent = "Opening\\u2026";
    try { await open(await derive($("pw").value.trim())); $("msg").textContent = ""; }
    catch { $("msg").textContent = "That password did not work."; }
  });
  (async () => {
    const saved = sessionStorage.getItem(STORE);
    if (saved) { try { return await open(b64(saved)); } catch { sessionStorage.removeItem(STORE); } }
    $("gate").hidden = false; $("pw").focus();
  })();
})();
</script>
</body>
</html>
"""


def build(password: str, html: str) -> str:
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode())
    data = base64.b64encode(iv + AESGCM(key).encrypt(iv, html.encode(), None)).decode()
    return SHELL.replace("__SALT__", base64.b64encode(salt).decode()).replace("__ITER__", str(ITER)).replace("__DATA__", data)


if __name__ == "__main__":
    password = (os.environ.get("MANUAL_PASSWORD") or getpass.getpass("Password: ")).strip()
    if not password:
        raise SystemExit("No password given.")
    (ROOT / "index.html").write_text(build(password, (ROOT / "private/manual.html").read_text()))
    print("encrypted index.html")
