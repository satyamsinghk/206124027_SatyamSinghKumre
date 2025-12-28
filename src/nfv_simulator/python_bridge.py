"""
Python Bridge for OMNET++ Integration
Provides interface for OMNET++ to call Python scheduling algorithms
"""

import json
import sys
import os
from typing import Dict, List, Optional

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from src.digital_twin.network_models import NetworkTopology, ServiceFunctionChain, PhysicalServer, VNFType
from src.baseline.earliest_finish_time import EarliestFinishTimeScheduler
from src.frl_agents.drl_agent import DRLSchedulerAgent


class OMNETPythonBridge:
    """Bridge between OMNET++ and Python scheduling algorithms"""
    
    def __init__(self, algorithm: str = "baseline"):
        self.algorithm = algorithm
        self.topology = None
        self.scheduler = None
    
    def initialize_topology(self, topology_json: str) -> bool:
        """
        Initialize network topology from JSON
        
        Args:
            topology_json: JSON string containing topology data
        
        Returns:
            True if successful
        """
        try:
            topology_data = json.loads(topology_json)
            self.topology = NetworkTopology.from_dict(topology_data)
            
            # Initialize scheduler
            if self.algorithm == "baseline":
                self.scheduler = EarliestFinishTimeScheduler(self.topology)
            elif self.algorithm == "drl":
                self.scheduler = DRLSchedulerAgent(self.topology)
            else:
                self.scheduler = EarliestFinishTimeScheduler(self.topology)
            
            return True
        except Exception as e:
            print(f"Error initializing topology: {e}")
            return False
    
    def schedule_sfc(self, sfc_json: str) -> str:
        """
        Schedule an SFC and return result as JSON
        
        Args:
            sfc_json: JSON string containing SFC data
        
        Returns:
            JSON string with scheduling result
        """
        try:
            sfc_data = json.loads(sfc_json)
            
            # Create SFC object
            sfc = ServiceFunctionChain(
                id=sfc_data["id"],
                vnf_sequence=[VNFType(vt) for vt in sfc_data["vnf_sequence"]],
                arrival_time=sfc_data["arrival_time"],
                deadline=sfc_data["deadline"],
                priority=sfc_data.get("priority", 1),
                security_level=sfc_data.get("security_level", 1),
                bandwidth_requirement=sfc_data.get("bandwidth_requirement", 100.0)
            )
            
            # Schedule
            result = self.scheduler.schedule_sfc(sfc)
            
            # Convert result to JSON
            if hasattr(result, 'is_successful'):
                result_dict = {
                    "success": result.is_successful,
                    "placement": result.placement,
                    "total_delay": result.total_delay,
                    "scheduling_time": result.scheduling_time,
                    "failure_reason": getattr(result, 'failure_reason', None)
                }
            else:
                result_dict = result
            
            return json.dumps(result_dict)
        except Exception as e:
            error_result = {
                "success": False,
                "error": str(e),
                "placement": {},
                "total_delay": 0.0
            }
            return json.dumps(error_result)
    
    def update_topology_state(self, state_json: str) -> bool:
        """
        Update topology state (resource utilization, etc.)
        
        Args:
            state_json: JSON string with state updates
        
        Returns:
            True if successful
        """
        try:
            state_data = json.loads(state_json)
            
            for server_id, server_state in state_data.get("servers", {}).items():
                server = self.topology.get_server(server_id)
                if server:
                    if "cpu_used" in server_state:
                        server.cpu_used = server_state["cpu_used"]
                    if "mem_used" in server_state:
                        server.mem_used = server_state["mem_used"]
            
            return True
        except Exception as e:
            print(f"Error updating topology state: {e}")
            return False


# Standalone server for OMNET++ to connect to
if __name__ == "__main__":
    import socket
    
    bridge = OMNETPythonBridge(algorithm="baseline")
    
    # Create socket server
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', 9999))
    server_socket.listen(1)
    
    print("Python bridge server listening on port 9999...")
    
    while True:
        client_socket, address = server_socket.accept()
        print(f"Connection from {address}")
        
        try:
            # Receive command
            data = client_socket.recv(4096).decode('utf-8')
            command = json.loads(data)
            
            if command["type"] == "init":
                result = bridge.initialize_topology(command["topology"])
                response = {"success": result}
            elif command["type"] == "schedule":
                result = bridge.schedule_sfc(command["sfc"])
                response = {"result": result}
            elif command["type"] == "update":
                result = bridge.update_topology_state(command["state"])
                response = {"success": result}
            else:
                response = {"error": "Unknown command"}
            
            # Send response
            client_socket.send(json.dumps(response).encode('utf-8'))
        except Exception as e:
            error_response = {"error": str(e)}
            client_socket.send(json.dumps(error_response).encode('utf-8'))
        finally:
            client_socket.close()

