"""
Test suite for FRL agents
"""

import unittest
import sys
import os
import numpy as np
import torch

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.digital_twin.network_models import (
    NetworkTopology, ServiceFunctionChain, PhysicalServer, VNFType
)
from src.frl_agents.drl_agent import DRLSchedulerAgent, DQNNetwork, ReplayBuffer
from src.frl_agents.federated_learning import (
    FederatedSchedulerClient, FederatedSchedulerServer
)


class TestDRLAgent(unittest.TestCase):
    """Test cases for DRL agent"""
    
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
            PhysicalServer("server_3", 20.0, 80.0, is_trusted=False)
        ]
        
        for server in servers:
            topology.add_server(server)
        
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
    
    def test_dqn_network(self):
        """Test DQN network architecture"""
        state_size = 50
        action_size = 100
        
        network = DQNNetwork(state_size, action_size)
        
        # Test forward pass
        state = torch.randn(1, state_size)
        output = network(state)
        
        self.assertEqual(output.shape, (1, action_size))
        self.assertIsInstance(output, torch.Tensor)
    
    def test_replay_buffer(self):
        """Test experience replay buffer"""
        buffer = ReplayBuffer(capacity=1000)
        
        # Test adding experiences
        for i in range(10):
            state = np.random.randn(50)
            action = (0, "server_0")
            reward = 1.0
            next_state = np.random.randn(50)
            done = False
            
            buffer.push(state, action, reward, next_state, done)
        
        self.assertEqual(len(buffer), 10)
        
        # Test sampling
        batch = buffer.sample(5)
        self.assertEqual(len(batch[0]), 5)  # states
        self.assertEqual(len(batch[1]), 5)  # actions
        self.assertEqual(len(batch[2]), 5)  # rewards
        self.assertEqual(len(batch[3]), 5)  # next_states
        self.assertEqual(len(batch[4]), 5)  # dones
    
    def test_drl_agent_initialization(self):
        """Test DRL agent initialization"""
        agent = DRLSchedulerAgent(self.topology)
        
        self.assertIsNotNone(agent.q_network)
        self.assertIsNotNone(agent.target_network)
        self.assertIsNotNone(agent.optimizer)
        self.assertIsNotNone(agent.memory)
        
        # Test initial parameters
        self.assertEqual(agent.epsilon, 1.0)
        self.assertEqual(agent.epsilon_min, 0.01)
        self.assertGreater(agent.epsilon_decay, 0.0)
        self.assertLess(agent.epsilon_decay, 1.0)
    
    def test_state_representation(self):
        """Test state representation generation"""
        agent = DRLSchedulerAgent(self.topology)
        sfc = self.sfcs[0]
        
        state = agent.get_state_representation(sfc)
        
        self.assertIsInstance(state, np.ndarray)
        self.assertEqual(len(state), agent.state_size)
        self.assertEqual(state.dtype, np.float32)
    
    def test_action_space_generation(self):
        """Test valid action space generation"""
        agent = DRLSchedulerAgent(self.topology)
        sfc = self.sfcs[0]
        
        valid_actions = agent.get_action_space(sfc)
        
        self.assertIsInstance(valid_actions, list)
        self.assertGreater(len(valid_actions), 0)
        
        # Check action format
        for action in valid_actions:
            self.assertIsInstance(action, tuple)
            self.assertEqual(len(action), 2)
            self.assertIsInstance(action[0], int)  # vnf_idx
            self.assertIsInstance(action[1], str)  # server_id
    
    def test_action_selection(self):
        """Test action selection mechanism"""
        agent = DRLSchedulerAgent(self.topology)
        sfc = self.sfcs[0]
        
        state = agent.get_state_representation(sfc)
        valid_actions = agent.get_action_space(sfc)
        
        if valid_actions:
            action = agent.select_action(state, valid_actions)
            self.assertIsNotNone(action)
            self.assertIn(action, valid_actions)
    
    def test_sfc_scheduling(self):
        """Test SFC scheduling with DRL agent"""
        agent = DRLSchedulerAgent(self.topology)
        sfc = self.sfcs[0]
        
        result = agent.schedule_sfc(sfc)
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        self.assertIn('placement', result)
        self.assertIn('total_delay', result)
        self.assertIn('reason', result)
        
        if result['success']:
            self.assertIsInstance(result['placement'], dict)
            self.assertGreaterEqual(result['total_delay'], 0.0)
    
    def test_training_step(self):
        """Test training step execution"""
        agent = DRLSchedulerAgent(self.topology)
        
        # Add some experiences to memory
        for i in range(agent.batch_size + 1):
            state = np.random.randn(agent.state_size)
            action = (0, "server_0")
            reward = 1.0
            next_state = np.random.randn(agent.state_size)
            done = False
            
            agent.memory.push(state, action, reward, next_state, done)
        
        # Test training step
        initial_training_step = agent.training_step
        agent.train()
        
        # Training step should not change unless target network is updated
        self.assertEqual(agent.training_step, initial_training_step)
    
    def test_model_save_load(self):
        """Test model saving and loading"""
        agent = DRLSchedulerAgent(self.topology)
        
        # Save model
        test_file = "test_model.pth"
        agent.save_model(test_file)
        
        # Check file exists
        self.assertTrue(os.path.exists(test_file))
        
        # Create new agent and load model
        new_agent = DRLSchedulerAgent(self.topology)
        new_agent.load_model(test_file)
        
        # Check that models are loaded correctly
        self.assertEqual(agent.epsilon, new_agent.epsilon)
        self.assertEqual(agent.training_step, new_agent.training_step)
        
        # Clean up
        os.remove(test_file)


class TestFederatedLearning(unittest.TestCase):
    """Test cases for federated learning"""
    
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
            PhysicalServer("server_2", 12.0, 48.0, is_trusted=False)
        ]
        
        for server in servers:
            topology.add_server(server)
        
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
            )
        ]
        
        return sfcs
    
    def test_federated_client_initialization(self):
        """Test federated client initialization"""
        client = FederatedSchedulerClient("test_client", self.topology)
        
        self.assertEqual(client.client_id, "test_client")
        self.assertIsNotNone(client.local_agent)
        self.assertEqual(len(client.local_experiences), 0)
        self.assertEqual(len(client.local_sfc_requests), 0)
    
    def test_federated_server_initialization(self):
        """Test federated server initialization"""
        server_config = {
            "state_size": 50,
            "action_size": 100,
            "hidden_sizes": [256, 128, 64]
        }
        
        server = FederatedSchedulerServer(server_config)
        
        self.assertIsNotNone(server.global_model)
        self.assertEqual(len(server.clients), 0)
        self.assertEqual(server.round_number, 0)
    
    def test_client_registration(self):
        """Test client registration with server"""
        server_config = {
            "state_size": 50,
            "action_size": 100,
            "hidden_sizes": [256, 128, 64]
        }
        
        server = FederatedSchedulerServer(server_config)
        client = FederatedSchedulerClient("test_client", self.topology)
        
        server.register_client(client)
        
        self.assertEqual(len(server.clients), 1)
        self.assertIn("test_client", server.clients)
    
    def test_local_training(self):
        """Test local training on client"""
        client = FederatedSchedulerClient("test_client", self.topology)
        
        # Add some experiences
        for i in range(10):
            state = np.random.randn(50)
            action = (0, "server_0")
            reward = 1.0
            next_state = np.random.randn(50)
            done = False
            
            client.add_local_experience(state, action, reward, next_state, done)
        
        # Add SFC requests
        for sfc in self.sfcs:
            client.add_sfc_request(sfc)
        
        # Train local model
        training_stats = client.train_local_model()
        
        self.assertIsInstance(training_stats, dict)
        self.assertIn('client_id', training_stats)
        self.assertIn('local_epochs', training_stats)
        self.assertIn('experiences_used', training_stats)
        self.assertIn('metrics', training_stats)
    
    def test_model_parameter_exchange(self):
        """Test model parameter exchange between client and server"""
        server_config = {
            "state_size": 50,
            "action_size": 100,
            "hidden_sizes": [256, 128, 64]
        }
        
        server = FederatedSchedulerServer(server_config)
        client = FederatedSchedulerClient("test_client", self.topology)
        
        server.register_client(client)
        
        # Get client parameters
        client_params = client.get_model_parameters()
        
        self.assertIsInstance(client_params, dict)
        self.assertIn('q_network', client_params)
        self.assertIn('client_id', client_params)
        self.assertIn('data_size', client_params)
        self.assertIn('metrics', client_params)
        
        # Update client with global parameters
        global_params = {"q_network": server.global_model.state_dict()}
        client.update_model_parameters(global_params)
        
        # Verify update (simplified check)
        self.assertIsNotNone(client.local_agent.q_network)
    
    def test_federated_round(self):
        """Test federated learning round"""
        server_config = {
            "state_size": 50,
            "action_size": 100,
            "hidden_sizes": [256, 128, 64]
        }
        
        server = FederatedSchedulerServer(server_config)
        
        # Register clients
        for i in range(2):
            client_topology = NetworkTopology()
            # Each client gets one server
            client_topology.add_server(self.topology.servers[f"server_{i}"])
            
            client = FederatedSchedulerClient(f"client_{i}", client_topology)
            server.register_client(client)
            
            # Add some data to client
            for j in range(5):
                state = np.random.randn(50)
                action = (0, f"server_{i}")
                reward = 1.0
                next_state = np.random.randn(50)
                done = False
                
                client.add_local_experience(state, action, reward, next_state, done)
        
        # Run federated round
        round_result = server.start_federated_round()
        
        self.assertIsInstance(round_result, dict)
        self.assertIn('round_number', round_result)
        self.assertIn('participating_clients', round_result)
        self.assertIn('total_data_size', round_result)
        self.assertIn('round_metrics', round_result)
        
        self.assertEqual(round_result['participating_clients'], 2)
        self.assertGreater(round_result['total_data_size'], 0)


if __name__ == '__main__':
    unittest.main()
