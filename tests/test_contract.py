from pathlib import Path

# These tests are intentionally lightweight placeholders for the project skeleton.
# Add GenLayer's direct_vm fixtures when running inside the official genlayer-test
# environment. The production contract's consensus path is implemented in
# contracts/ConsensusSourceOracle.py.

def test_project_contract_file_exists():
    from pathlib import Path
    assert Path("contracts/ConsensusSourceOracle.py").exists()


def test_expected_public_methods_are_present():
    source = Path("contracts/ConsensusSourceOracle.py").read_text(encoding="utf-8")
    assert "def verify_claim" in source
    assert "def get_claim" in source
    assert "def claim_count" in source
    assert "gl.vm.run_nondet_unsafe" in source