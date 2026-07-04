from __future__ import annotations

import re


DEFAULT_ROLE_CODES = {
    "Founder": "FND",
    "Owner": "OWN",
    "CEO": "CEO",
    "CFO": "CFO",
    "CTO": "CTO",
    "COO": "COO",
    "HR": "HR",
    "Manager": "MGR",
    "Team Lead": "TL",
    "Employee": "EMP",
    "Intern": "INT",
}

COMPANY_CODE_OVERRIDES = {
    "microsoft": "MS",
    "google": "GG",
    "openai": "OA",
}


def generate_company_code(company_name: str, collision_number: int | None = None) -> str:
    normalized_name = re.sub(r"[^A-Za-z0-9]+", "", company_name).lower()
    if normalized_name in COMPANY_CODE_OVERRIDES:
        base = COMPANY_CODE_OVERRIDES[normalized_name]
        return f"{base}{collision_number:02d}" if collision_number is not None else base
    words = re.findall(r"[A-Za-z0-9]+", company_name)
    if not words:
        base = "CO"
    elif len(words) == 1:
        base = words[0][:2].upper().ljust(2, "X")
    else:
        base = "".join(word[0] for word in words[:2]).upper()
    return f"{base}{collision_number:02d}" if collision_number is not None else base


def generate_role_code(role_name: str) -> str:
    if role_name in DEFAULT_ROLE_CODES:
        return DEFAULT_ROLE_CODES[role_name]
    words = re.findall(r"[A-Za-z0-9]+", role_name)
    if len(words) == 1:
        return words[0][:3].upper()
    return "".join(word[0] for word in words[:3]).upper()


def generate_employee_id(company_code: str, role_code: str, sequence: int) -> str:
    width = 9 if role_code in {"EMP", "INT"} else 3
    return f"{company_code}{role_code}{sequence:0{width}d}"
