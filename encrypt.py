#!/usr/bin/env python3
"""
늑돌이 비서실 — 데이터 암호화 스크립트

data.json  -> data.enc.json
drafts.json -> drafts.enc.json

암호 방식 (브라우저 Web Crypto API 와 100% 호환):
  · PBKDF2-HMAC-SHA256 (기본 300,000회, 16바이트 salt)
  · AES-256-GCM (12바이트 IV, 128비트 인증 태그)
  · 결과는 salt / iv / ciphertext 를 base64 로 담은 JSON

브라우저 쪽(lib: lock.js)은 crypto.subtle 로 같은 방식으로 복호화합니다.
비밀번호는 파일에 적지 않습니다 — 실행할 때 인자/환경변수/입력으로 받습니다.

사용법
  python3 encrypt.py '<비밀번호>'              # 비밀번호를 인자로
  OFFICE_PASS='<비밀번호>' python3 encrypt.py   # 환경변수로
  python3 encrypt.py                          # 실행하면 비밀번호를 물어봅니다
  python3 encrypt.py '<비밀번호>' --iterations 400000
  python3 encrypt.py '<비밀번호>' --check        # 암호화 후 바로 복호화해 검증
"""

from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITERATIONS = 300_000          # Web Crypto 쪽 기본값(lock.js)과 같아야 합니다
SALT_BYTES = 16
IV_BYTES = 12
KEY_BYTES = 32                # AES-256

HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS = (
    ("data.json", "data.enc.json"),
    ("drafts.json", "drafts.enc.json"),
)


def b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def unb64(text: str) -> bytes:
    return base64.b64decode(text.encode("ascii"))


def derive_key(password: str, salt: bytes, iterations: int) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_BYTES,
        salt=salt,
        iterations=iterations,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_obj(obj, password: str, iterations: int = ITERATIONS) -> dict:
    salt = os.urandom(SALT_BYTES)
    iv = os.urandom(IV_BYTES)
    key = derive_key(password, salt, iterations)
    plaintext = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ciphertext = AESGCM(key).encrypt(iv, plaintext, None)      # ct || tag(16B)
    return {
        "v": 1,
        "alg": "AES-256-GCM",
        "kdf": "PBKDF2-HMAC-SHA256",
        "iterations": iterations,
        "salt": b64(salt),
        "iv": b64(iv),
        "ciphertext": b64(ciphertext),
    }


def decrypt_obj(env: dict, password: str):
    key = derive_key(password, unb64(env["salt"]), int(env["iterations"]))
    plaintext = AESGCM(key).decrypt(unb64(env["iv"]), unb64(env["ciphertext"]), None)
    return json.loads(plaintext.decode("utf-8"))


def find_password(arg: str | None) -> str:
    if arg:
        return arg
    env_pass = os.environ.get("OFFICE_PASS")
    if env_pass:
        return env_pass
    if not sys.stdin.isatty():
        sys.exit("비밀번호가 없습니다. `python3 encrypt.py <비밀번호>` 로 실행해 주세요.")
    return getpass.getpass("비서실 비밀번호: ")


def main() -> int:
    ap = argparse.ArgumentParser(description="늑돌이 비서실 데이터 암호화")
    ap.add_argument("password", nargs="?", help="비밀번호 (없으면 환경변수 OFFICE_PASS 또는 입력 프롬프트)")
    ap.add_argument("--iterations", type=int, default=ITERATIONS, help=f"PBKDF2 반복 횟수 (기본 {ITERATIONS:,})")
    ap.add_argument("--check", action="store_true", help="암호화 직후 복호화해 원본과 같은지 검증")
    ap.add_argument("--dir", default=HERE, help="작업 폴더 (기본: 이 스크립트 위치)")
    args = ap.parse_args()

    if args.iterations < 100_000:
        sys.exit("반복 횟수는 100,000 이상이어야 합니다.")
    password = find_password(args.password)
    if not password:
        sys.exit("비밀번호가 비어 있습니다.")

    rc = 0
    for src_name, dst_name in PAIRS:
        src = os.path.join(args.dir, src_name)
        dst = os.path.join(args.dir, dst_name)
        if not os.path.exists(src):
            print(f"[건너뜀] {src_name} 없음")
            rc = 1
            continue

        with open(src, encoding="utf-8") as f:
            obj = json.load(f)          # 형식이 깨졌으면 여기서 바로 실패

        env = encrypt_obj(obj, password, args.iterations)
        text = json.dumps(env, ensure_ascii=False, indent=2) + "\n"
        with open(dst, "w", encoding="utf-8") as f:
            f.write(text)

        line = f"[완료] {src_name} → {dst_name}  ({os.path.getsize(src):,}B → {os.path.getsize(dst):,}B, PBKDF2 {args.iterations:,}회)"
        if args.check:
            same = decrypt_obj(env, password) == obj
            line += "  · 복호화 검증 " + ("OK" if same else "실패")
            if not same:
                rc = 1
        print(line)

    print("평문(data.json, drafts.json)은 로컬에 그대로 두고, 저장소에는 *.enc.json 만 올리세요.")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
