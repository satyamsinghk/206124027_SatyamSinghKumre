# Federated Reinforcement Learning for Service Function Chain Scheduling in NFV

This project implements a comprehensive framework for proactive and predictive Service Function Chain (SFC) scheduling in Network Function Virtualization (NFV) environments using Federated Reinforcement Learning (FRL) with Digital Twin integration.

> **🎓 FOR FACULTY REVIEW:**
> 1. **[Faculty Demo Guide](FACULTY_DEMO_GUIDE.md)**: Walkthrough of the demo and results.
> 2. **[Code Explanation Guide](CODE_EXPLANATION_GUIDE.md)**: Detailed file-by-file explanation of the source code.
> 3. **[Digital Twin Deep Dive](DIGITAL_TWIN_DEEP_DIVE.md)**: Explanation of the "Digital Twin" concept and implementation.
> 4. **[Code Flow Walkthrough](CODE_FLOW_WALKTHROUGH.md)**: "The Story of a Simulation Run" - Start to End explanation.

## Key Features

- **Federated Learning**: Privacy-preserving distributed learning across multiple network domains
- **Digital Twin Integration**: Real-time network state prediction and "what-if" analysis
- **Security Constraints**: Trusted node placement and security-aware scheduling
- **Dynamic Adaptation**: Real-time adaptation to network fluctuations
- **Comprehensive Evaluation**: Performance comparison with baseline heuristic algorithms

## Project Structure

```
project_Mtech/
├── src/
│   ├── nfv_simulator/          # OMNET++ simulation environment
│   ├── baseline/               # Baseline heuristic algorithms
│   ├── digital_twin/           # Digital Twin implementation
│   ├── frl_agents/             # Federated RL agents
│   ├── security/               # Security constraints and trusted nodes
│   └── experiments/            # Experiment framework and evaluation
├── data/                       # Simulation data and results
├── config/                     # Configuration files
├── docs/                       # Documentation
└── tests/                      # Unit tests
```

## Quick Start

### Option 1: Automated Installation (Recommended)

```bash
# Run the automated installer
python install_dependencies.py

# Run the simplified demo
python demo_simple.py
```

### Option 2: Manual Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the demo
python demo_simple.py
```

### Option 3: Full Installation (with Federated Learning)

```bash
# Install all dependencies including PySyft
pip install -r requirements.txt
pip install pysyft

# Run the full demo
python demo_script.py
```

## Installation

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Install OMNET++ (v5.6 or later) following the official documentation (optional)

3. Set up the environment:

```bash
python setup.py install
```

## Usage

### Quick Demo

```bash
# Run simplified demo (works without PySyft)
python demo_simple.py

# Run full demo (requires PySyft)
python demo_script.py
```

### Running Experiments

```bash
# Run all experiments
python run_experiments.py

# Run specific algorithms
python run_experiments.py --algorithms baseline drl security_aware

# Run with custom configuration
python run_experiments.py --config config/experiment_config.json
```

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test modules
python -m pytest tests/test_baseline_algorithms.py
```

## Performance Metrics

- **Performance**: Average End-to-End Delay, SLA Violation Ratio
- **Efficiency**: Resource Utilization, SFC Acceptance Ratio
- **Security**: Security Compliance Rate
- **Scalability**: Communication Overhead

## Research Contributions

1. Novel FRL framework for SFC scheduling
2. Digital Twin integration for predictive scheduling
3. Security-aware placement constraints
4. Comprehensive performance evaluation

## References

[1] S. Dubba and B. R. Killi, "End to end delay aware service function chain scheduling in network function virtualization enabled networks," Peer-to-Peer Networking and Applications, vol. 17, no. 6, pp. 3883–3904, 2024.

[2] J. Pei, et al., "Optimal VNF Placement via Deep Reinforcement Learning in SDN/NFV-Enabled Networks," IEEE Journal on Selected Areas in Communications, vol. 38, no. 2, pp. 263-278, Feb. 2020.

[3] X. Chen, et al., "Digital Twin-assisted Reinforcement Learning for Resource-aware Microservice Offloading in Edge Computing," 2023 IEEE 20th International Conference on Mobile Ad Hoc and Smart Systems (MASS), Toronto, ON, Canada, 2023, pp. 308-316.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
