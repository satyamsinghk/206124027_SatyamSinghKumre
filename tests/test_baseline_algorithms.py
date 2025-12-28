"""
Test suite for baseline algorithms
"""

import unittest
import sys
import os
import numpy as np

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.digital_twin.network_models import (
    NetworkTopology, ServiceFunctionChain, PhysicalServer, VNFType, ServerStatus
)
from src.baseline.earliest_finish_time import (
    EarliestFinishTimeScheduler, AdvancedEarliestFinishTimeScheduler, SchedulingResult
)


class TestBaselineAlgorithms(unittest.TestCase):
    """Test cases for baseline scheduling algorithms"""
    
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
    
    def test_earliest_finish_time_scheduler(self):
        """Test basic earliest finish time scheduler"""
        scheduler = EarliestFinishTimeScheduler(self.topology)
        
        # Test scheduling first SFC
        sfc = self.sfcs[0]
        result = scheduler.schedule_sfc(sfc)
        
        self.assertIsInstance(result, SchedulingResult)
        self.assertEqual(result.sfc_id, sfc.id)
        self.assertGreater(result.scheduling_time, 0.0)
        
        # Test performance metrics
        metrics = scheduler.get_performance_metrics()
        self.assertIn('total_sfcs', metrics)
        self.assertIn('successful_sfcs', metrics)
        self.assertIn('success_rate', metrics)
        self.assertIn('avg_delay', metrics)
        self.assertIn('avg_scheduling_time', metrics)
    
    def test_advanced_earliest_finish_time_scheduler(self):
        """Test advanced earliest finish time scheduler with load balancing"""
        scheduler = AdvancedEarliestFinishTimeScheduler(
            self.topology, 
            consider_load_balancing=True
        )
        
        # Test scheduling
        sfc = self.sfcs[0]
        result = scheduler.schedule_sfc(sfc)
        
        self.assertIsInstance(result, SchedulingResult)
        self.assertEqual(result.sfc_id, sfc.id)
        
        # Test load balancing
        self.assertTrue(scheduler.consider_load_balancing)
        self.assertGreater(scheduler.load_balancing_weight, 0.0)
    
    def test_scheduling_with_security_constraints(self):
        """Test scheduling with security constraints"""
        scheduler = EarliestFinishTimeScheduler(self.topology)
        
        # Test high security SFC (should only use trusted servers)
        high_security_sfc = ServiceFunctionChain(
            id="sfc_high_security",
            vnf_sequence=[VNFType.FIREWALL, VNFType.IDS],
            arrival_time=0.0,
            deadline=200.0,
            priority=1,
            security_level=1,  # High security
            bandwidth_requirement=50.0
        )
        
        result = scheduler.schedule_sfc(high_security_sfc)
        
        if result.is_successful:
            # Check that all placed VNFs are on trusted servers
            for vnf_idx, server_id in result.placement.items():
                server = self.topology.get_server(server_id)
                self.assertTrue(server.is_trusted, 
                    f"VNF {vnf_idx} placed on untrusted server {server_id}")
    
    def test_resource_constraints(self):
        """Test resource constraint handling"""
        scheduler = EarliestFinishTimeScheduler(self.topology)
        
        # Create SFC with high resource requirements
        high_resource_sfc = ServiceFunctionChain(
            id="sfc_high_resource",
            vnf_sequence=[VNFType.DPI, VNFType.DPI, VNFType.DPI],  # High resource VNFs
            arrival_time=0.0,
            deadline=200.0,
            priority=1,
            security_level=3,
            bandwidth_requirement=100.0
        )
        
        result = scheduler.schedule_sfc(high_resource_sfc)
        
        # Should either succeed or fail due to resource constraints
        self.assertIsInstance(result.is_successful, bool)
        if not result.is_successful:
            self.assertIsNotNone(result.failure_reason)
    
    def test_multiple_sfc_scheduling(self):
        """Test scheduling multiple SFCs"""
        scheduler = EarliestFinishTimeScheduler(self.topology)
        
        results = []
        for sfc in self.sfcs:
            result = scheduler.schedule_sfc(sfc)
            results.append(result)
        
        # Check that all SFCs were processed
        self.assertEqual(len(results), len(self.sfcs))
        
        # Check performance metrics
        metrics = scheduler.get_performance_metrics()
        self.assertEqual(metrics['total_sfcs'], len(self.sfcs))
        self.assertGreaterEqual(metrics['successful_sfcs'], 0)
        self.assertLessEqual(metrics['successful_sfcs'], len(self.sfcs))
    
    def test_scheduler_reset(self):
        """Test scheduler history reset"""
        scheduler = EarliestFinishTimeScheduler(self.topology)
        
        # Schedule some SFCs
        for sfc in self.sfcs:
            scheduler.schedule_sfc(sfc)
        
        # Check that history is not empty
        metrics_before = scheduler.get_performance_metrics()
        self.assertGreater(metrics_before['total_sfcs'], 0)
        
        # Reset history
        scheduler.reset_history()
        
        # Check that history is empty
        metrics_after = scheduler.get_performance_metrics()
        self.assertEqual(metrics_after['total_sfcs'], 0)
    
    def test_network_topology_operations(self):
        """Test network topology operations"""
        # Test server retrieval
        server = self.topology.get_server("server_0")
        self.assertIsNotNone(server)
        self.assertEqual(server.id, "server_0")
        
        # Test link retrieval
        link = self.topology.get_link("server_0", "server_1")
        self.assertIsNotNone(link)
        self.assertEqual(link.source, "server_0")
        self.assertEqual(link.destination, "server_1")
        
        # Test available servers
        available_servers = self.topology.get_available_servers()
        self.assertGreater(len(available_servers), 0)
        
        # Test trusted servers
        trusted_servers = self.topology.get_available_servers(security_level=1)
        self.assertGreater(len(trusted_servers), 0)
        for server in trusted_servers:
            self.assertTrue(server.is_trusted)
    
    def test_sfc_characteristics(self):
        """Test SFC characteristics and constraints"""
        sfc = self.sfcs[0]
        
        # Test basic properties
        self.assertEqual(sfc.id, "sfc_1")
        self.assertEqual(len(sfc.vnf_sequence), 2)
        self.assertEqual(sfc.priority, 1)
        self.assertEqual(sfc.security_level, 1)
        self.assertEqual(sfc.bandwidth_requirement, 50.0)
        
        # Test VNF sequence
        self.assertIn(VNFType.FIREWALL, sfc.vnf_sequence)
        self.assertIn(VNFType.IDS, sfc.vnf_sequence)
        
        # Test timing constraints
        self.assertGreater(sfc.deadline, sfc.arrival_time)
        self.assertGreater(sfc.deadline - sfc.arrival_time, 0)


if __name__ == '__main__':
    unittest.main()
