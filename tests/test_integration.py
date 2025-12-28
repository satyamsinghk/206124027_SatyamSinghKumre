"""
Integration tests for the complete FRL-DT framework
"""

import unittest
import sys
import os
import numpy as np

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.digital_twin.network_models import (
    NetworkTopology, ServiceFunctionChain, PhysicalServer, VNFType, DigitalTwinState
)
from src.baseline.earliest_finish_time import EarliestFinishTimeScheduler
from src.baseline.first_fit import FirstFitScheduler
from src.baseline.best_fit import BestFitScheduler
from src.frl_agents.drl_agent import DRLSchedulerAgent
from src.frl_agents.federated_learning import FederatedSchedulerServer, FederatedSchedulerClient
from src.security.security_constraints import SecurityConstraintChecker, SecurityAwareScheduler
from src.experiments.experiment_framework import ExperimentRunner, ExperimentConfig


class TestFullPipeline(unittest.TestCase):
    """Test complete pipeline integration"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.topology = self.create_test_topology()
        self.sfcs = self.create_test_sfcs()
    
    def create_test_topology(self):
        """Create a test network topology"""
        topology = NetworkTopology()
        
        # Add servers
        servers = [
            PhysicalServer("server_0", 16.0, 64.0, is_trusted=True),
            PhysicalServer("server_1", 24.0, 96.0, is_trusted=True),
            PhysicalServer("server_2", 12.0, 48.0, is_trusted=False),
            PhysicalServer("server_3", 20.0, 80.0, is_trusted=False),
            PhysicalServer("server_4", 8.0, 32.0, is_trusted=False)
        ]
        
        for server in servers:
            topology.add_server(server)
        
        # Add links
        from src.digital_twin.network_models import NetworkLink
        
        links = [
            NetworkLink("server_0", "server_1", 1000.0, 2.0),
            NetworkLink("server_1", "server_2", 800.0, 3.0),
            NetworkLink("server_0", "server_3", 600.0, 4.0),
            NetworkLink("server_1", "server_3", 700.0, 3.5),
            NetworkLink("server_2", "server_4", 500.0, 5.0),
            NetworkLink("server_3", "server_4", 400.0, 6.0)
        ]
        
        for link in links:
            topology.add_link(link)
        
        return topology
    
    def create_test_sfcs(self):
        """Create test Service Function Chains"""
        sfcs = [
            ServiceFunctionChain(
                id="sfc_1",
                vnf_sequence=[VNFType.FIREWALL, VNFType.IDS],
                arrival_time=0.0,
                deadline=200.0,
                priority=1,
                security_level=1,
                bandwidth_requirement=50.0
            ),
            ServiceFunctionChain(
                id="sfc_2",
                vnf_sequence=[VNFType.NAT, VNFType.PROXY],
                arrival_time=10.0,
                deadline=150.0,
                priority=2,
                security_level=2,
                bandwidth_requirement=30.0
            )
        ]
        
        return sfcs
    
    def test_baseline_algorithms_integration(self):
        """Test all baseline algorithms work together"""
        schedulers = [
            EarliestFinishTimeScheduler(self.topology),
            FirstFitScheduler(self.topology),
            BestFitScheduler(self.topology)
        ]
        
        for scheduler in schedulers:
            for sfc in self.sfcs:
                result = scheduler.schedule_sfc(sfc)
                self.assertIsNotNone(result)
                self.assertIn('is_successful' if hasattr(result, 'is_successful') else 'success', 
                             dir(result) if hasattr(result, '__dict__') else result)
    
    def test_drl_integration(self):
        """Test DRL agent integration"""
        agent = DRLSchedulerAgent(self.topology)
        
        # Quick training
        for episode in range(10):
            for sfc in self.sfcs:
                state = agent.get_state_representation(sfc)
                valid_actions = agent.get_action_space(sfc)
                if valid_actions:
                    action = agent.select_action(state, valid_actions)
                    if action:
                        reward = 1.0
                        agent.step(state, action, reward, state, True)
        
        # Test scheduling
        for sfc in self.sfcs:
            result = agent.schedule_sfc(sfc)
            self.assertIsInstance(result, dict)
            self.assertIn('success', result)
    
    def test_federated_learning_integration(self):
        """Test federated learning integration"""
        server_config = {
            "state_size": 50,
            "action_size": 1000,
            "hidden_sizes": [256, 128, 64]
        }
        server = FederatedSchedulerServer(server_config)
        
        # Create clients
        clients = []
        for i in range(2):
            client_topology = NetworkTopology()
            client_topology.add_server(self.topology.servers[f"server_{i}"])
            client = FederatedSchedulerClient(f"client_{i}", client_topology)
            server.register_client(client)
            clients.append(client)
        
        # Add data to clients
        for client in clients:
            for sfc in self.sfcs:
                client.add_sfc_request(sfc)
                # Add some experiences
                state = np.random.randn(50)
                action = (0, f"server_{clients.index(client)}")
                reward = 1.0
                next_state = np.random.randn(50)
                client.add_local_experience(state, action, reward, next_state, False)
        
        # Run federated round
        result = server.start_federated_round()
        self.assertIsInstance(result, dict)
        self.assertIn('round_number', result)
    
    def test_security_aware_integration(self):
        """Test security-aware scheduling integration"""
        from src.security.security_constraints import ServerSecurityProfile, TrustLevel
        
        security_checker = SecurityConstraintChecker(self.topology)
        
        # Add server profiles
        for server in self.topology.servers.values():
            profile = ServerSecurityProfile(
                server_id=server.id,
                trust_level=TrustLevel.TRUSTED if server.is_trusted else TrustLevel.SEMI_TRUSTED,
                security_certifications=["ISO27001"] if server.is_trusted else [],
                geographic_region="US-East",
                encryption_support=True,
                isolation_capability=server.is_trusted,
                audit_logging=True,
                compliance_standards=["SOC2"] if server.is_trusted else []
            )
            security_checker.add_server_profile(profile)
        
        # Create security-aware scheduler
        base_scheduler = EarliestFinishTimeScheduler(self.topology)
        security_scheduler = SecurityAwareScheduler(self.topology, security_checker)
        
        # Test scheduling
        for sfc in self.sfcs:
            result = security_scheduler.schedule_sfc_with_security(sfc, base_scheduler)
            self.assertIsInstance(result, dict)
            self.assertIn('success', result)
            self.assertIn('security_score', result)
    
    def test_digital_twin_integration(self):
        """Test Digital Twin integration"""
        dt_state = DigitalTwinState(self.topology, use_ml_prediction=False)
        
        # Update state
        dt_state.update_state(0.0)
        metrics = dt_state.performance_metrics
        self.assertIn('avg_cpu_utilization', metrics)
        self.assertIn('avg_mem_utilization', metrics)
        
        # Predict future state
        prediction = dt_state.predict_future_state(1.0)
        self.assertIsInstance(prediction, dict)
        self.assertIn('avg_cpu_utilization', prediction)
    
    def test_path_finding_integration(self):
        """Test path finding algorithm"""
        # Test shortest path
        path = self.topology.get_shortest_path("server_0", "server_4")
        self.assertIsInstance(path, list)
        
        # Test path delay calculation
        if len(path) > 1:
            delay = self.topology.calculate_path_delay(path)
            self.assertGreaterEqual(delay, 0.0)
    
    def test_experiment_framework_integration(self):
        """Test experiment framework integration"""
        config = ExperimentConfig(
            num_servers=5,
            num_sfcs=10,
            num_runs=2
        )
        
        runner = ExperimentRunner(config)
        
        # Test baseline experiment
        results = runner.run_baseline_experiment()
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)


class TestEndToEndWorkflow(unittest.TestCase):
    """Test complete end-to-end workflow"""
    
    def test_complete_scheduling_workflow(self):
        """Test complete scheduling workflow from SFC arrival to placement"""
        # Create topology
        topology = NetworkTopology()
        topology.add_server(PhysicalServer("server_0", 16.0, 64.0, is_trusted=True))
        topology.add_server(PhysicalServer("server_1", 24.0, 96.0, is_trusted=True))
        
        from src.digital_twin.network_models import NetworkLink
        topology.add_link(NetworkLink("server_0", "server_1", 1000.0, 2.0))
        
        # Create SFC
        sfc = ServiceFunctionChain(
            id="sfc_test",
            vnf_sequence=[VNFType.FIREWALL, VNFType.IDS],
            arrival_time=0.0,
            deadline=200.0,
            priority=1,
            security_level=1,
            bandwidth_requirement=50.0
        )
        
        # Schedule using baseline
        scheduler = EarliestFinishTimeScheduler(topology)
        result = scheduler.schedule_sfc(sfc)
        
        # Verify result
        self.assertIsNotNone(result)
        if hasattr(result, 'is_successful'):
            if result.is_successful:
                self.assertGreater(len(result.placement), 0)
        else:
            if result.get('success', False):
                self.assertGreater(len(result.get('placement', {})), 0)


if __name__ == '__main__':
    unittest.main()

