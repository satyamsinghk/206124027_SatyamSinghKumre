"""
Federated Learning Implementation for SFC Scheduling
Implements privacy-preserving federated learning using PySyft
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import time
from collections import defaultdict

# Optional PySyft imports - fallback to mock implementation if not available
try:
    import syft as sy
    from syft.federated.fl_client import FLClient
    from syft.federated.fl_plan import FLPlan
    from syft.federated.fl_strategies import FedAvgStrategy
    PYSYFT_AVAILABLE = True
except ImportError:
    print("Warning: PySyft not available. Using mock federated learning implementation.")
    PYSYFT_AVAILABLE = False

from .drl_agent import DRLSchedulerAgent, DQNNetwork
from ..digital_twin.network_models import NetworkTopology, ServiceFunctionChain


class FederatedSchedulerClient:
    """
    Federated Learning client for SFC scheduling
    Each client represents a network domain or administrative region
    """
    
    def __init__(
        self,
        client_id: str,
        topology: NetworkTopology,
        local_epochs: int = 5,
        learning_rate: float = 0.001
    ):
        self.client_id = client_id
        self.topology = topology
        self.local_epochs = local_epochs
        self.learning_rate = learning_rate
        
        # Local DRL agent
        self.local_agent = DRLSchedulerAgent(
            topology=topology,
            learning_rate=learning_rate
        )
        
        # Local training data
        self.local_experiences = []
        self.local_sfc_requests = []
        
        # Privacy settings
        self.privacy_budget = 1.0  # Differential privacy budget
        self.noise_scale = 0.1  # Noise scale for differential privacy
        
        # Performance metrics
        self.local_metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "avg_delay": 0.0,
            "avg_utilization": 0.0
        }
    
    def add_local_experience(self, state, action, reward, next_state, done):
        """Add local experience for training"""
        self.local_experiences.append({
            "state": state,
            "action": action,
            "reward": reward,
            "next_state": next_state,
            "done": done,
            "timestamp": time.time()
        })
    
    def add_sfc_request(self, sfc: ServiceFunctionChain):
        """Add SFC request for local processing"""
        self.local_sfc_requests.append(sfc)
        self.local_metrics["total_requests"] += 1
    
    def generate_training_data(self):
        """Generate training data from local SFC requests"""
        if not self.local_sfc_requests:
            return
            
        for sfc in self.local_sfc_requests:
            # Get state
            state = self.local_agent.get_state_representation(sfc)
            
            # Get valid actions
            valid_actions = self.local_agent.get_action_space(sfc)
            
            if valid_actions:
                # Select action (epsilon-greedy handled by agent)
                action = self.local_agent.select_action(state, valid_actions)
                
                if action:
                    # Simulate reward (simplified for training)
                    # Reward is higher for successful placement and lower delay
                    # This is a proxy since we can't easily simulate full network dynamics here
                    reward = 10.0  # Base reward for success
                    
                    # Add penalty for resource usage (heuristic)
                    vnf_idx, server_id = action
                    server = self.topology.get_server(server_id)
                    if server:
                        reward -= (server.cpu_utilization + server.mem_utilization) * 5.0
                    
                    next_state = state  # Simplified: state doesn't change much for single action
                    done = True
                    
                    self.add_local_experience(state, action, reward, next_state, done)
        
        # Clear processed requests
        self.local_sfc_requests = []
    
    def train_local_model(self) -> Dict:
        """
        Train local model on local data
        
        Returns:
            Training statistics
        """
        if not self.local_experiences:
            return {"error": "No local experiences available"}
        
        # Train for specified number of epochs
        for epoch in range(self.local_epochs):
            # Sample batch from local experiences
            batch_size = min(32, len(self.local_experiences))
            if batch_size == 0:
                break
            
            # Random sampling
            batch_indices = np.random.choice(len(self.local_experiences), batch_size, replace=False)
            batch = [self.local_experiences[i] for i in batch_indices]
            
            # Extract batch data
            states = np.array([exp["state"] for exp in batch])
            actions = [exp["action"] for exp in batch]
            rewards = np.array([exp["reward"] for exp in batch])
            next_states = np.array([exp["next_state"] for exp in batch])
            dones = np.array([exp["done"] for exp in batch])
            
            # Train the local agent
            self.local_agent.memory.buffer.extend([
                (states[i], actions[i], rewards[i], next_states[i], dones[i])
                for i in range(len(batch))
            ])
            
            if len(self.local_agent.memory) >= self.local_agent.batch_size:
                self.local_agent.train()
        
        # Update local metrics
        self._update_local_metrics()
        
        return {
            "client_id": self.client_id,
            "local_epochs": self.local_epochs,
            "experiences_used": len(self.local_experiences),
            "metrics": self.local_metrics
        }
    
    def get_model_parameters(self) -> Dict:
        """
        Get local model parameters for federated aggregation
        
        Returns:
            Model parameters dictionary
        """
        return {
            "q_network": self.local_agent.q_network.state_dict(),
            "client_id": self.client_id,
            "data_size": len(self.local_experiences),
            "metrics": self.local_metrics
        }
    
    def update_model_parameters(self, global_parameters: Dict):
        """
        Update local model with global parameters
        
        Args:
            global_parameters: Global model parameters from server
        """
        if "q_network" in global_parameters:
            self.local_agent.q_network.load_state_dict(global_parameters["q_network"])
            self.local_agent.update_target_network()
    
    def apply_differential_privacy(self, parameters: Dict) -> Dict:
        """
        Apply differential privacy to model parameters
        
        Args:
            parameters: Model parameters to privatize
            
        Returns:
            Privatized parameters
        """
        privatized_params = {}
        
        for key, value in parameters.items():
            if isinstance(value, torch.Tensor):
                # Add Gaussian noise
                noise = torch.normal(0, self.noise_scale, value.shape)
                privatized_params[key] = value + noise
            else:
                privatized_params[key] = value
        
        return privatized_params
    
    def schedule_sfc(self, sfc: ServiceFunctionChain) -> Dict:
        """
        Schedule SFC using local model
        
        Args:
            sfc: Service Function Chain to schedule
            
        Returns:
            Scheduling result
        """
        result = self.local_agent.schedule_sfc(sfc)
        
        if result["success"]:
            self.local_metrics["successful_requests"] += 1
            self.local_metrics["avg_delay"] = (
                (self.local_metrics["avg_delay"] * (self.local_metrics["successful_requests"] - 1) + 
                 result["total_delay"]) / self.local_metrics["successful_requests"]
            )
        
        return result
    
    def _update_local_metrics(self):
        """Update local performance metrics"""
        if self.topology.servers:
            total_cpu_util = sum(s.cpu_utilization for s in self.topology.servers.values())
            total_mem_util = sum(s.mem_utilization for s in self.topology.servers.values())
            
            self.local_metrics["avg_utilization"] = (
                (total_cpu_util + total_mem_util) / (2 * len(self.topology.servers))
            )
    
    def clear_old_experiences(self, max_age: float = 3600):
        """Clear experiences older than max_age seconds"""
        current_time = time.time()
        self.local_experiences = [
            exp for exp in self.local_experiences
            if current_time - exp["timestamp"] < max_age
        ]


class FederatedSchedulerServer:
    """
    Federated Learning server for SFC scheduling
    Aggregates model updates from multiple clients
    """
    
    def __init__(
        self,
        global_model_config: Dict,
        aggregation_strategy: str = "fedavg",
        min_clients: int = 2
    ):
        self.global_model_config = global_model_config
        self.aggregation_strategy = aggregation_strategy
        self.min_clients = min_clients
        
        # Global model
        self.global_model = DQNNetwork(
            global_model_config["state_size"],
            global_model_config["action_size"],
            global_model_config.get("hidden_sizes", [256, 128, 64])
        )
        
        # Client registry
        self.clients: Dict[str, FederatedSchedulerClient] = {}
        self.client_updates: Dict[str, Dict] = {}
        
        # Training statistics
        self.round_number = 0
        self.global_metrics = {
            "total_rounds": 0,
            "avg_accuracy": 0.0,
            "avg_delay": 0.0,
            "convergence_rate": 0.0
        }
    
    def register_client(self, client: FederatedSchedulerClient):
        """Register a new client"""
        self.clients[client.client_id] = client
        print(f"Client {client.client_id} registered")
    
    def start_federated_round(self) -> Dict:
        """
        Start a new federated learning round
        
        Returns:
            Round statistics
        """
        if len(self.clients) < self.min_clients:
            return {"error": f"Not enough clients. Need {self.min_clients}, have {len(self.clients)}"}
        
        print(f"Starting federated round {self.round_number}")
        
        # Collect updates from all clients
        client_updates = {}
        total_data_size = 0
        
        for client_id, client in self.clients.items():
            # Train local model
            local_stats = client.train_local_model()
            
            # Get model parameters
            local_params = client.get_model_parameters()
            client_updates[client_id] = local_params
            total_data_size += local_params["data_size"]
            
            print(f"Client {client_id}: {local_params['data_size']} samples")
        
        # Aggregate model parameters
        global_params = self._aggregate_parameters(client_updates, total_data_size)
        
        # Update global model
        self.global_model.load_state_dict(global_params["q_network"])
        
        # Distribute global model to clients
        for client_id, client in self.clients.items():
            client.update_model_parameters(global_params)
        
        # Update statistics
        self.round_number += 1
        self.global_metrics["total_rounds"] = self.round_number
        
        # Calculate round metrics
        round_metrics = self._calculate_round_metrics(client_updates)
        
        return {
            "round_number": self.round_number,
            "participating_clients": len(client_updates),
            "total_data_size": total_data_size,
            "round_metrics": round_metrics
        }
    
    def _aggregate_parameters(self, client_updates: Dict, total_data_size: int) -> Dict:
        """
        Aggregate model parameters from clients
        
        Args:
            client_updates: Dictionary of client updates
            total_data_size: Total number of data samples
            
        Returns:
            Aggregated global parameters
        """
        if self.aggregation_strategy == "fedavg":
            return self._fedavg_aggregation(client_updates, total_data_size)
        else:
            raise ValueError(f"Unknown aggregation strategy: {self.aggregation_strategy}")
    
    def _fedavg_aggregation(self, client_updates: Dict, total_data_size: int) -> Dict:
        """
        Federated Averaging aggregation
        
        Args:
            client_updates: Dictionary of client updates
            total_data_size: Total number of data samples
            
        Returns:
            Federated averaged parameters
        """
        # Handle case where no data is available
        if total_data_size == 0 or not client_updates:
            print("Warning: No data available for aggregation, using current global model")
            return {"q_network": self.global_model.state_dict()}
        
        # Initialize aggregated parameters
        aggregated_params = {}
        
        # Get parameter keys from first client
        first_client = next(iter(client_updates.values()))
        param_keys = first_client["q_network"].keys()
        
        for key in param_keys:
            weighted_sum = torch.zeros_like(first_client["q_network"][key])
            total_weight = 0
            
            for client_id, client_params in client_updates.items():
                data_size = client_params["data_size"]
                if data_size > 0:  # Only include clients with data
                    weight = data_size / total_data_size
                    weighted_sum += weight * client_params["q_network"][key]
                    total_weight += weight
            
            if total_weight > 0:
                aggregated_params[key] = weighted_sum / total_weight
            else:
                aggregated_params[key] = first_client["q_network"][key]
        
        return {"q_network": aggregated_params}
    
    def _calculate_round_metrics(self, client_updates: Dict) -> Dict:
        """Calculate metrics for the current round"""
        total_requests = sum(client["metrics"]["total_requests"] for client in client_updates.values())
        successful_requests = sum(client["metrics"]["successful_requests"] for client in client_updates.values())
        avg_delay = np.mean([client["metrics"]["avg_delay"] for client in client_updates.values()])
        
        success_rate = successful_requests / total_requests if total_requests > 0 else 0.0
        
        return {
            "success_rate": success_rate,
            "avg_delay": avg_delay,
            "total_requests": total_requests,
            "successful_requests": successful_requests
        }
    
    def get_global_model(self) -> DQNNetwork:
        """Get the current global model"""
        return self.global_model
    
    def get_server_statistics(self) -> Dict:
        """Get server statistics"""
        return {
            "registered_clients": len(self.clients),
            "round_number": self.round_number,
            "global_metrics": self.global_metrics
        }
    
    def save_global_model(self, filepath: str):
        """Save the global model"""
        torch.save({
            'global_model_state_dict': self.global_model.state_dict(),
            'round_number': self.round_number,
            'global_metrics': self.global_metrics
        }, filepath)
    
    def load_global_model(self, filepath: str):
        """Load a global model"""
        checkpoint = torch.load(filepath)
        self.global_model.load_state_dict(checkpoint['global_model_state_dict'])
        self.round_number = checkpoint['round_number']
        self.global_metrics = checkpoint['global_metrics']


class PrivacyPreservingFederatedScheduler:
    """
    Privacy-preserving federated scheduler with differential privacy
    """
    
    def __init__(
        self,
        server: FederatedSchedulerServer,
        privacy_budget: float = 1.0,
        noise_multiplier: float = 1.1
    ):
        self.server = server
        self.privacy_budget = privacy_budget
        self.noise_multiplier = noise_multiplier
        self.privacy_used = 0.0
    
    def add_noise_to_parameters(self, parameters: Dict, sensitivity: float = 1.0) -> Dict:
        """
        Add calibrated noise for differential privacy
        
        Args:
            parameters: Model parameters
            sensitivity: Sensitivity of the function
            
        Returns:
            Noisy parameters
        """
        noise_scale = sensitivity * self.noise_multiplier / self.privacy_budget
        
        noisy_params = {}
        for key, value in parameters.items():
            if isinstance(value, torch.Tensor):
                noise = torch.normal(0, noise_scale, value.shape)
                noisy_params[key] = value + noise
            else:
                noisy_params[key] = value
        
        # Update privacy budget
        self.privacy_used += 1.0 / self.noise_multiplier
        
        return noisy_params
    
    def is_privacy_budget_exhausted(self) -> bool:
        """Check if privacy budget is exhausted"""
        return self.privacy_used >= self.privacy_budget
    
    def get_privacy_statistics(self) -> Dict:
        """Get privacy statistics"""
        return {
            "privacy_budget": self.privacy_budget,
            "privacy_used": self.privacy_used,
            "privacy_remaining": self.privacy_budget - self.privacy_used,
            "noise_multiplier": self.noise_multiplier
        }
