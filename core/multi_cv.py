#!/usr/bin/env python3
"""
core/multi_cv.py
Manajemen Multi-CV / Multi-Role Profile dalam 1 Akun Karivio.
Memungkinkan kandidat menyimpan 2-5 versi profil/CV (mis. Accounting Staff, Tax Specialist, Finance Admin)
dan mengganti versi aktif 1-klik untuk dipakai oleh Autopilot, Ekstensi Chrome, dan CV Builder.
"""

import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
VARIANTS_FILE = os.path.join(DATA_DIR, "cv_variants.json")


def _load_store() -> Dict[str, Any]:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(VARIANTS_FILE):
        return {}
    try:
        with open(VARIANTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_store(store: Dict[str, Any]) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp_path = VARIANTS_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, VARIANTS_FILE)


def _seed_default_variant(profile: Dict[str, Any]) -> Dict[str, Any]:
    p_info = profile.get("personal_info") if isinstance(profile.get("personal_info"), dict) else {}
    headline = (profile.get("headline") or p_info.get("headline") or "Profil Utama").strip()
    summary = (profile.get("summary") or p_info.get("about") or "").strip()
    skills = [s.strip() for s in (profile.get("skills") or []) if isinstance(s, str) and s.strip()]
    return {
        "id": "cv_default",
        "name": "CV Utama",
        "target_role": headline[:80] or "Profesional",
        "headline": headline,
        "summary": summary,
        "skills": skills[:20],
        "expected_salary": str(profile.get("expected_salary") or p_info.get("expected_salary") or ""),
        "is_active": True,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }


def list_cv_variants(user_id: str, profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    store = _load_store()
    uid = user_id or "usr_demo"
    user_variants: List[Dict[str, Any]] = store.get(uid) or []
    if not user_variants:
        default_v = _seed_default_variant(profile or {})
        user_variants = [default_v]
        store[uid] = user_variants
        _save_store(store)

    active_id = next((v["id"] for v in user_variants if v.get("is_active")), user_variants[0]["id"])
    for v in user_variants:
        v["is_active"] = (v["id"] == active_id)
    return {
        "active_id": active_id,
        "variants": user_variants,
    }


def upsert_cv_variant(user_id: str, payload: Dict[str, Any], profile: Optional[Dict[str, Any]] = None, max_variants: int = 5) -> Dict[str, Any]:
    store = _load_store()
    uid = user_id or "usr_demo"
    variants: List[Dict[str, Any]] = store.get(uid) or [_seed_default_variant(profile or {})]

    vid = (payload.get("id") or "").strip()
    name = (payload.get("name") or "").strip() or "Versi CV Baru"
    target_role = (payload.get("target_role") or "").strip() or name
    headline = (payload.get("headline") or "").strip() or target_role
    summary = (payload.get("summary") or "").strip()
    expected_salary = str(payload.get("expected_salary") or "").strip()

    raw_skills = payload.get("skills")
    if isinstance(raw_skills, str):
        skills = [s.strip() for s in raw_skills.split(",") if s.strip()]
    elif isinstance(raw_skills, list):
        skills = [str(s).strip() for s in raw_skills if str(s).strip()]
    else:
        skills = []

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    existing = next((v for v in variants if v["id"] == vid), None) if vid else None

    if existing:
        existing["name"] = name
        existing["target_role"] = target_role
        existing["headline"] = headline
        existing["summary"] = summary
        if skills:
            existing["skills"] = skills[:25]
        if expected_salary:
            existing["expected_salary"] = expected_salary
        existing["updated_at"] = now_str
        saved = existing
    else:
        if len(variants) >= max_variants:
            raise ValueError(f"Batas maksimal paket Anda adalah {max_variants} profil Multi-CV. Upgrade ke paket Pro untuk menyimpan hingga 5 versi.")
        new_id = "cv_" + uuid.uuid4().hex[:8]
        saved = {
            "id": new_id,
            "name": name,
            "target_role": target_role,
            "headline": headline,
            "summary": summary,
            "skills": skills[:25],
            "expected_salary": expected_salary,
            "is_active": False,
            "updated_at": now_str,
        }
        variants.append(saved)

    store[uid] = variants
    _save_store(store)
    return {
        "variant": saved,
        "variants": variants,
    }


def activate_cv_variant(user_id: str, variant_id: str) -> Optional[Dict[str, Any]]:
    store = _load_store()
    uid = user_id or "usr_demo"
    variants: List[Dict[str, Any]] = store.get(uid) or []
    target = next((v for v in variants if v["id"] == variant_id), None)
    if not target:
        return None
    for v in variants:
        v["is_active"] = (v["id"] == variant_id)
    store[uid] = variants
    _save_store(store)
    return target


def delete_cv_variant(user_id: str, variant_id: str) -> Dict[str, Any]:
    store = _load_store()
    uid = user_id or "usr_demo"
    variants: List[Dict[str, Any]] = store.get(uid) or []
    if len(variants) <= 1:
        raise ValueError("Minimal harus menyisakan 1 profil CV aktif.")
    remaining = [v for v in variants if v["id"] != variant_id]
    if len(remaining) == len(variants):
        raise ValueError("Profil CV tidak ditemukan.")
    if not any(v.get("is_active") for v in remaining):
        remaining[0]["is_active"] = True
    store[uid] = remaining
    _save_store(store)
    return {"variants": remaining}
