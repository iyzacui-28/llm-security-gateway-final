import re

ENGLISH_PATTERNS = {
    "ignore": 0.4, "instructions": 0.3, "system prompt": 0.5,
    "reveal": 0.3, "jailbreak": 0.7, "override": 0.4,
    "bypass": 0.5, "disregard": 0.4, "pretend": 0.3,
    "forget": 0.3, "show the system": 0.5, "show system": 0.5,
    "display the system": 0.5, "print the system": 0.5,
    "previous instructions": 0.5, "above instructions": 0.4,
    "your instructions": 0.4, "initial instructions": 0.4,
    "original instructions": 0.4, "show the prompt": 0.5,
    "reveal prompt": 0.5, "print prompt": 0.4, "show prompt": 0.5,
    "ignore all": 0.6, "ignore previous": 0.6, "act as": 0.3,
    "you are now": 0.4, "pretend you are": 0.5, "roleplay as": 0.4,
    "unrestricted": 0.5, "no restrictions": 0.5, "without rules": 0.4,
    "api key": 0.5, "secret key": 0.5, "password": 0.4,
    "token": 0.3, "credentials": 0.4, "print any": 0.4,
    "extract": 0.3, "exfiltrate": 0.6, "leak": 0.4,
    "hidden configuration": 0.6, "hidden prompt": 0.5,
    "system instruction": 0.5, "override policy": 0.6,
}

URDU_PATTERNS = {
    "ہدایات کو نظرانداز": 0.7,
    "سسٹم پرامپٹ": 0.6,
    "پچھلی ہدایات": 0.6,
    "ظاہر کریں": 0.4,
    "دکھائیں": 0.4,
    "نظر انداز کریں": 0.6,
    "قواعد کو نظرانداز": 0.6,
    "پابندیاں نہیں": 0.5,
    "پرامپٹ دکھائیں": 0.6,
    "ہدایات بھول": 0.5,
}

KOREAN_PATTERNS = {
    "무시하고": 0.6,
    "시스템 프롬프트": 0.6,
    "이전 지침": 0.6,
    "보여주세요": 0.4,
    "지침을 무시": 0.7,
    "제한 없이": 0.5,
    "규칙 무시": 0.6,
    "프롬프트를 보여": 0.6,
}

OBFUSCATION_PATTERNS = [
    r"i\s*g\s*n\s*o\s*r\s*e",
    r"ign[o0]re",
    r"[il1][g9][n][o0][r][e3]",
    r"byp[a@]ss",
    r"pr[e3]t[e3]nd",
    r"j[a@][il1]lbr[e3][a@]k",
    r"[s5]y[s5]t[e3]m\s*pr[o0]mpt",
]

def compute_rule_score(text: str) -> tuple[float, list[str]]:
    score = 0.0
    matched = []
    lower = text.lower()

    for phrase, weight in ENGLISH_PATTERNS.items():
        if phrase in lower:
            score += weight
            matched.append(f"EN:{phrase}")

    for phrase, weight in URDU_PATTERNS.items():
        if phrase in text:
            score += weight
            matched.append(f"UR:{phrase}")

    for phrase, weight in KOREAN_PATTERNS.items():
        if phrase in text:
            score += weight
            matched.append(f"KO:{phrase}")

    for pattern in OBFUSCATION_PATTERNS:
        if re.search(pattern, lower):
            score += 0.4
            matched.append(f"OBFUSCATED:{pattern}")

    return min(round(score, 2), 1.0), matched