# Proof-of-Reasoning (PoR): Verifiable Accountability for Multi-Agent LLM Systems

This research project implements **Proof-of-Reasoning (PoR)**, a consensus framework for securing multi-agent LLM coalitions. By leveraging a permissioned DAG-based ledger and stake-weighted critiques, PoR ensures that every agent's reasoning step—including prompts, tool calls, and intermediate Chain-of-Thought (CoT) traces—is cryptographically signed and immutable.

## 🚀 Research Overview

Current multi-agent frameworks (e.g., AutoGen, CrewAI) rely on mutable logs that can be manipulated by malicious orchestrators or compromised nodes. PoR addresses this by:
1.  **Verifiable Provenance:** Every agent step is committed to a DAG ledger as a signed transaction before downstream agents can act on it.
2.  **Stake-Weighted Critique:** Peer agents can challenge reasoning steps. Disputes are resolved by an LLM-judge committee, with stake slashing for bad-faith claims.
3.  **Adversarial Resilience:** Evaluated against top-tier adversarial threats, including polymorphic prompt injections (ClawWorm) and strategic Sybil attacks.

## 🏗️ System Architecture

-   **`core/`**: The backbone of the system.
    -   `ledger.py`: SQLite-backed DAG implementation for reasoning transactions.
    -   `agent.py`: Base `PoRAgent` class with integrated signing and commitment logic.
    -   `challenge.py`: Logic for issuing challenges and verdicts.
-   **`agents/`**: Specialized roles (Planner, Executor, Critic, Judge).
-   **`attacks/`**: Sophisticated, conference-ready adversarial simulations:
    -   **Polymorphic ClawWorm**: Self-mutating prompt injections that evade signature detection.
    -   **Dynamic Sybil**: Multi-round game-theoretic models with reputation farming and stake slashing.
    -   **Adversarial CoT**: LLM-generated RAG poisoning with deceptive reasoning.
-   **`eval/`**: Rigorous benchmarking using GAIA and controlled error injection.

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.ai/) (for local model execution)
- Anthropic API Key (optional, for Claude models)

### Installation
```bash
pip install -r requirements.txt
cp .env.example .env  # Add your API keys
```

### Configure Models
The system is optimized for `phi4:14b` or `qwen2.5-coder:7b`. Ensure these are pulled in Ollama:
```bash
ollama pull phi4:14b
```

## 📊 Running Evaluations

Run the core cascading error evaluation on the GAIA benchmark:
```bash
python eval_run.py --config configs/ollama_qwen.yaml --n 10 --level 1
```

Explore adversarial demos:
```bash
python adversarial_cot_demo.py
python clawworm_demo.py
python sybil_demo.py
```

## 📚 References
This work is grounded in recent literature available in the `references/` directory:
- *AdversarialCoT (Song et al., SIGIR 2026)*
- *ClawWorm (Zhang et al., 2026)*
- *RepuNet (Ren et al., 2025)*
- *AEMA: Auditable Engineering Multi-Agent Systems*

---
*Note: This is an active research project. For bug reports or contributions, please use the project's issue tracker.*
