# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import json
import typing


class ConsensusSourceOracle(gl.Contract):
    """Reusable source-grounded fact verification primitive.

    A caller submits a claim and a public source URL. The leader independently
    reads the source and extracts a normalized verdict. Validators re-run the
    same source-grounded task and must agree on the decision and normalized
    evidence fields before the state update is accepted.
    """

    claims: DynArray[dict]

    def __init__(self):
        self.claims = []

    @gl.public.write
    def verify_claim(self, claim: str, source_url: str) -> typing.Any:
        if not claim.strip():
            raise gl.UserError("CLAIM_REQUIRED")
        if not source_url.startswith(("https://", "http://")):
            raise gl.UserError("INVALID_SOURCE_URL")

        def evaluate() -> dict:
            page = gl.nondet.web.get(source_url).body.decode("utf-8")

            prompt = f"""
You are a source verification agent.

Claim:
{claim}

Source URL:
{source_url}

Source content:
{page[:12000]}

Determine whether the source supports the claim.

Return JSON only:
{{
  "verdict": "SUPPORTED" | "REFUTED" | "INCONCLUSIVE",
  "evidence": "one short quote or factual passage from the source",
  "reason": "one short explanation"
}}

Rules:
- SUPPORTED only when the source directly supports the claim.
- REFUTED only when the source directly contradicts the claim.
- INCONCLUSIVE when the source does not provide enough evidence.
- Do not use outside knowledge.
- Keep evidence and reason concise.
"""
            result = gl.nondet.exec_prompt(prompt, response_format="json")

            if not isinstance(result, dict):
                raise gl.UserError("INVALID_LLM_RESULT")

            verdict = result.get("verdict")
            evidence = result.get("evidence")
            reason = result.get("reason")

            if verdict not in ("SUPPORTED", "REFUTED", "INCONCLUSIVE"):
                raise gl.UserError("INVALID_VERDICT")
            if not isinstance(evidence, str) or not evidence.strip():
                raise gl.UserError("INVALID_EVIDENCE")
            if not isinstance(reason, str) or not reason.strip():
                raise gl.UserError("INVALID_REASON")

            return {
                "verdict": verdict,
                "evidence": evidence.strip()[:500],
                "reason": reason.strip()[:500],
            }

        def validate(leader_result) -> bool:
            if not isinstance(leader_result, gl.vm.Return):
                return False

            try:
                validator_result = evaluate()
            except Exception:
                return False

            leader_data = leader_result.calldata
            if not isinstance(leader_data, dict):
                return False

            # Consensus is based on the substantive decision and normalized
            # evidence. Natural-language reasoning may differ between nodes.
            return (
                leader_data.get("verdict") == validator_result.get("verdict")
                and leader_data.get("evidence") == validator_result.get("evidence")
            )

        result = gl.vm.run_nondet_unsafe(evaluate, validate)

        record = {
            "claim": claim,
            "source_url": source_url,
            "verdict": result["verdict"],
            "evidence": result["evidence"],
            "reason": result["reason"],
        }
        self.claims.append(record)
        return record

    @gl.public.view
    def get_claim(self, index: int) -> dict:
        if index < 0 or index >= len(self.claims):
            raise gl.UserError("CLAIM_NOT_FOUND")
        return self.claims[index]

    @gl.public.view
    def claim_count(self) -> int:
        return len(self.claims)
