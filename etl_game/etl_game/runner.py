from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .config import settings
from .connectors.base import ConnectorRegistry
from .connectors.mock_1688 import Mock1688
from .connectors.mock_amazon import MockAmazon
from .cosmo.extract import extract_intent_from_cn
from .cosmo.querygen import generate_queries
from .db import init_db, log_event, new_task, save_report
from .decision.cost_model import estimate_costs
from .decision.criteria import evaluate_success
from .decision.critic import critique, evidence_quality_score
from .decision.judge import LLMClient, safe_json_parse
from .decision.rules import apply_risk_rules, load_yaml
from .models import DecisionReport, Evidence, TaskRequest
from .search.ddg_html import DuckDuckGoHTML
from .search.fetch import fetch_snippet


def build_registry() -> ConnectorRegistry:
    reg = ConnectorRegistry()
    reg.register("1688", Mock1688())
    reg.register("amazon", MockAmazon())
    return reg


def load_prompt(name: str) -> str:
    path = Path(__file__).resolve().parent / "prompts" / name
    return path.read_text(encoding="utf-8")


def run_task(req: TaskRequest, task_id: str | None = None) -> dict[str, Any]:
    init_db()
    if not task_id:
        task_id = new_task(req.model_dump())
    log_event(task_id, "TaskCreated", req.model_dump())

    registry = build_registry()
    searcher = DuckDuckGoHTML()
    llm = LLMClient()

    risk_rules = load_yaml(
        str(Path(__file__).resolve().parent / "rulesets" / "risk_rules_v1.yaml")
    )
    thresholds = load_yaml(
        str(Path(__file__).resolve().parent / "rulesets" / "thresholds_v1.yaml")
    )

    success_rules = {}
    success_ruleset = "generic_v1"
    category_hint = req.category_hint or ""
    if "phone stand" in category_hint.lower() or "手机支架" in category_hint:
        success_rules = load_yaml(
            str(
                Path(__file__).resolve().parent
                / "rulesets"
                / "success_phone_stand_v1.yaml"
            )
        )
        success_ruleset = "phone_stand_v1"

    system_judge = load_prompt("judge.txt")
    system_critic = load_prompt("critic.txt")
    system_planner = load_prompt("planner.txt")
    _ = system_critic, system_planner

    iterations = 0
    evidence: list[dict[str, Any]] = []
    last_decision: dict[str, Any] = {}

    cn = registry.get(req.source_platform).fetch_item(req.source_item_id)
    log_event(task_id, "DataFetched", {"source": "cn", "data": cn})
    evidence.append(
        {
            "type": "platform_api",
            "ref": f"{req.source_platform}:{req.source_item_id}",
            "title": cn.get("title_cn"),
        }
    )

    card = extract_intent_from_cn(cn)
    log_event(task_id, "IntentExtracted", {"intent": card.model_dump()})

    violations, warnings = apply_risk_rules(cn, risk_rules)
    cost = estimate_costs(cn, {"marketplace": req.target_marketplace}, thresholds)
    log_event(task_id, "CostEstimated", cost)
    evidence.append(
        {"type": "calc", "ref": "cost_model:simple_v1", "snippet": json.dumps(cost, ensure_ascii=False)}
    )

    queries = generate_queries(card, req.category_hint)
    queries += [
        f"Amazon restricted products policy {req.category_hint or ''}".strip(),
        f"{queries[0]} compliance certification requirements"
        if queries
        else "Amazon compliance certification requirements",
    ]

    max_iters = settings.max_iterations
    for it in range(max_iters):
        iterations = it + 1
        log_event(task_id, "IterationStarted", {"iteration": iterations})

        used_queries = []
        web_hits = []
        for q in queries[:3]:
            used_queries.append(q)
            hits = searcher.search(q, k=settings.search_results)
            for h in hits:
                snippet = fetch_snippet(h["url"])
                web_hits.append(
                    {
                        "type": "web",
                        "ref": h["url"],
                        "title": h.get("title"),
                        "source": "ddg_html",
                        "snippet": snippet,
                    }
                )
        log_event(
            task_id, "SearchPerformed", {"queries": used_queries, "hits": web_hits[:10]}
        )
        evidence.extend(web_hits[:10])

        judge_input = {
            "task": req.model_dump(),
            "cn_item": cn,
            "intent_card": card.model_dump(),
            "violations": violations,
            "warnings": warnings,
            "cost": cost,
            "web_evidence": web_hits[:10],
            "success_rules": success_rules,
            "success_ruleset": success_ruleset,
        }
        user_msg = (
            "Return STRICT JSON with keys: verdict, confidence, why[], assumptions[], unknowns[], next_actions[].\n"
            f"INPUT:\n{json.dumps(judge_input, ensure_ascii=False)}"
        )

        raw_out = llm.chat(system=system_judge, user=user_msg)
        log_event(task_id, "LLMJudged", {"iteration": iterations, "raw": raw_out[:4000]})

        try:
            decision = safe_json_parse(raw_out)
        except Exception as exc:
            decision = {
                "verdict": "NEED_MORE_INFO",
                "confidence": 0.5,
                "why": ["LLM output not parseable; fallback to NEED_MORE_INFO."],
                "assumptions": ["Parser fallback"],
                "unknowns": [str(exc)],
                "next_actions": [
                    {
                        "action": "web_search",
                        "query": "authoritative Amazon policy for product restrictions",
                    }
                ],
            }

        eq = evidence_quality_score(evidence)
        decision2 = critique(decision, eq, violations)
        log_event(
            task_id,
            "CritiqueCompleted",
            {"iteration": iterations, "evidence_quality": eq, "decision": decision2},
        )

        last_decision = decision2

        if decision2.get("verdict") == "NEED_MORE_INFO":
            next_actions = decision2.get("next_actions", [])
            new_queries = []
            for action in next_actions:
                if action.get("action") == "web_search" and action.get("query"):
                    new_queries.append(action["query"])
            queries = (new_queries + queries)[:8]
            continue

        break

    verdict = last_decision.get("verdict", "NEED_MORE_INFO")
    conf = float(last_decision.get("confidence", 0.5))

    final_eq = evidence_quality_score(evidence)
    success = evaluate_success(
        raw=cn,
        cost=cost,
        constraints=req.constraints,
        evidence_quality=final_eq,
        violations=violations,
        category_rules=success_rules,
    )

    report = DecisionReport(
        task_id=task_id,
        verdict=verdict,
        confidence=conf,
        why=list(last_decision.get("why", [])),
        assumptions=list(last_decision.get("assumptions", [])),
        unknowns=list(last_decision.get("unknowns", [])),
        next_actions=list(last_decision.get("next_actions", [])),
        evidence=[Evidence(**e) for e in evidence[:25]],
        success_passed=bool(success["passed"]),
        success_criteria=success["checks"],
        versions={
            "risk_ruleset": "risk_rules_v1",
            "thresholds": "thresholds_v1",
            "cost_model": "simple_v1",
            "prompt_judge": "judge_v1",
            "search": "ddg_html_v1",
            "success_criteria": success_ruleset,
        },
        iterations=iterations,
    ).model_dump()

    save_report(task_id, report)
    log_event(task_id, "VerdictIssued", {"report": report})
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    if args.demo:
        req = TaskRequest(
            source_platform="1688",
            source_item_id="DEMO-001",
            target_marketplace="amazon_us",
            category_hint="phone stand",
            constraints={"min_margin": 0.25, "restricted_ok": False, "max_weight_kg": 1.0},
        )
        report = run_task(req)
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
