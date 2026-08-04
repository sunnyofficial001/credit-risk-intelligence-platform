## 📝 Description

Please include a summary of the change, relevant context, and the problem it solves.

- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update / Model validation report

---

## 🧪 Testing & Verification

Please describe the tests that you ran to verify your changes:

- [ ] Unit tests pass (`pytest tests/test_all.py`)
- [ ] End-to-end training pipeline executes cleanly (`python scripts/train.py`)
- [ ] API endpoints verified (`uvicorn api.main:app`)
- [ ] Frontend build succeeds (`cd frontend && npm run build`)

---

## 🛡️ Model Governance & Compliance Check

- [ ] Does this change affect feature WoE binning or model weights?
- [ ] Have SR 11-7 model validation tests been re-run?
- [ ] Are adverse action reason codes updated if feature attributions changed?
