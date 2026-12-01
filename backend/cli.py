"""Command-line interface (the original chapter contract).

Run from the backend folder:
    python -m app --task coding --privacy high --ram 16 --requests 5000
"""

from __future__ import annotations

import argparse
import json
import sys

from pydantic import ValidationError

from app.schemas import ModelKind, PrivacyLevel, Recommendation, TaskType, UserNeeds
from app.clients.ollama import OllamaStatus, detect_ollama, is_installed
from app.services.pricing import monthly_tokens, required_context
from app.services.scoring import rank_models

TASK_ALIASES = {
    "summary": "summarization",
    "sum": "summarization",
    "generation": "content",
    "code": "coding",
}


def parse_task(value: str) -> str:
    key = value.strip().lower()
    key = TASK_ALIASES.get(key, key)
    if key not in {t.value for t in TaskType}:
        raise argparse.ArgumentTypeError(
            f"نوع کار نامعتبر: {value} | گزینه‌ها: summarization, qa, content, coding"
        )
    return key


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="llm-selector", description="انتخاب مدل زبانی محلی/ابری")
    p.add_argument("--task", type=parse_task, default="summarization", metavar="TASK",
                   help="summarization | qa | content | coding")
    p.add_argument("--privacy", choices=[x.value for x in PrivacyLevel], default="medium")
    p.add_argument("--ram", type=float, default=16, help="RAM در دسترس (GB)")
    p.add_argument("--requests", type=int, default=10_000, help="تعداد درخواست ماهانه")
    p.add_argument("--input-tokens", type=int, default=1_500)
    p.add_argument("--output-tokens", type=int, default=300)
    p.add_argument("--budget", type=float, default=100, help="بودجهٔ ماهانه ($)")
    p.add_argument("--top", type=int, default=3)
    p.add_argument("--check-ollama", action="store_true")
    p.add_argument("--json", action="store_true", dest="as_json")
    return p


def print_report(
    needs: UserNeeds,
    recs: list[Recommendation],
    status: OllamaStatus | None,
) -> None:
    tin, tout = monthly_tokens(needs)
    print("=" * 62)
    print(f" کار: {needs.task.value} | حریم خصوصی: {needs.privacy.value} | RAM: {needs.ram_gb:g}GB")
    print(f" درخواست ماهانه: {needs.requests:,} | توکن ورودی/خروجی: "
          f"{needs.input_tokens:,}/{needs.output_tokens:,}")
    print(f" توکن ماهانه: {tin:,} ورودی + {tout:,} خروجی = {tin + tout:,}")
    print(f" context لازم هر درخواست: {required_context(needs):,} | بودجه: ${needs.budget:,.2f}")
    if status is not None:
        mark = "[OK]" if status.available else "[هشدار]"
        print(f" {mark} {status.message}")
        if status.models:
            print(" مدل‌های نصب‌شده: " + ", ".join(status.models))
    print("=" * 62)

    for i, rec in enumerate(recs, 1):
        installed = (
            status is not None
            and rec.model.kind is ModelKind.LOCAL
            and is_installed(rec.model.name, status)
        )
        tag = " [نصب‌شده]" if installed else ""
        print(f"\n{i}. {rec.model.name} ({rec.model.kind.value}){tag} — امتیاز {rec.score}")
        print(f"   هزینهٔ ماهانه: ${rec.monthly_cost:,.2f}")
        print("   تفکیک: " + " | ".join(f"{k} {v:+g}" for k, v in rec.breakdown.items()))
        for text in rec.pros:
            print(f"   [+] {text}")
        for text in rec.limits:
            print(f"   [!] {text}")


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # فارسی در کنسول ویندوز
    except Exception:
        pass

    args = build_parser().parse_args(argv)

    try:
        needs = UserNeeds(
            task=TaskType(args.task),
            privacy=PrivacyLevel(args.privacy),
            ram_gb=args.ram,
            requests=args.requests,
            input_tokens=args.input_tokens,
            output_tokens=args.output_tokens,
            budget=args.budget,
        )
    except ValidationError:
        print("خطا: ورودی نامعتبر است؛ RAM و token باید مثبت باشند و تعداد درخواست ≥ 1.")
        return 2

    recs = rank_models(needs, top=args.top)
    status = detect_ollama() if args.check_ollama else None

    if args.as_json:
        payload = {
            "needs": needs.model_dump(mode="json"),
            "ollama": status.model_dump() if status else None,
            "recommendations": [r.model_dump(mode="json") for r in recs],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print_report(needs, recs, status)
    return 0