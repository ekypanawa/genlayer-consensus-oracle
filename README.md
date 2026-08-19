# GenLayer Consensus Source Oracle

A reusable Intelligent Contract primitive for source-grounded claim verification.

## Why it exists

Builders often need a trustworthy answer to questions such as:

- Does a public source support this claim?
- Does an official announcement confirm an event?
- Is a documented condition satisfied?

A normal smart contract cannot independently read arbitrary web pages or resolve non-deterministic evidence. This contract uses GenLayer's Intelligent Contract execution and Equivalence Principle to make the verification result consensus-driven.

## Consensus design

For `verify_claim(claim, source_url)`:

1. The leader fetches the source URL.
2. The leader asks an LLM to produce a normalized result:
   - `SUPPORTED`
   - `REFUTED`
   - `INCONCLUSIVE`
3. Validators independently fetch the same source and run the same verification task.
4. Validators accept the leader result only when the substantive `verdict` and normalized `evidence` agree.
5. Only the consensus-approved result is written to contract state.

The free-form `reason` is stored but is intentionally not part of the equality check because LLM explanations can differ while the underlying decision is the same.

## Contract state

Each accepted verification stores:

- claim
- source URL
- verdict
- evidence
- reason

## Example

Claim:

> "The documentation states that GenLayer supports web access."

Source:

> `https://docs.genlayer.com/developers/intelligent-contracts/features/web-access`

Expected result:

> `SUPPORTED`

## Why this is reusable

The primitive can be adapted for:

- DAO proposal evidence checks
- protocol announcement verification
- grant/reward eligibility evidence
- compliance or policy checks against public documents
- oracle-style source verification

The core primitive is the consensus-backed verification flow, not a one-off application.

## Development

The contract is designed for local/direct testing first, followed by Studio or testnet integration testing.

Suggested workflow:

```bash
npm install -g genlayer
genlayer init
genlayer up
pip install genlayer-test
gltest tests/ -v
```

For final testnet validation, deploy to a GenLayer testnet and record the contract address and transaction evidence.

## Important limitation

Consensus does not make a source truthful. It makes the network agree on a source-grounded interpretation under the contract's rules. Use authoritative, stable sources and keep the evidence criteria explicit.
