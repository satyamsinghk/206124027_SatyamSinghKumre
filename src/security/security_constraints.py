"""
Security Constraints Module
Implements security-aware placement and scheduling constraints
"""

import numpy as np
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from ..digital_twin.network_models import (
    NetworkTopology, ServiceFunctionChain, PhysicalServer, VNFType
)


class SecurityLevel(Enum):
    """Security levels for SFCs and servers"""
    CRITICAL = 1  # Highest security (e.g., financial, healthcare)
    HIGH = 2      # High security (e.g., government, enterprise)
    MEDIUM = 3    # Medium security (e.g., general business)
    LOW = 4       # Low security (e.g., public services)


class TrustLevel(Enum):
    """Trust levels for physical servers"""
    TRUSTED = 1      # Fully trusted (e.g., on-premises, certified)
    SEMI_TRUSTED = 2 # Semi-trusted (e.g., known cloud providers)
    UNTRUSTED = 3    # Untrusted (e.g., public cloud, unknown providers)


@dataclass
class SecurityPolicy:
    """Security policy for SFC scheduling"""
    sfc_id: str
    security_level: SecurityLevel
    trusted_servers_only: bool = False
    geographic_constraints: Optional[List[str]] = None  # Allowed regions
    encryption_required: bool = True
    isolation_required: bool = False
    audit_logging: bool = True
    max_latency: Optional[float] = None  # Maximum allowed latency in ms


@dataclass
class ServerSecurityProfile:
    """Security profile for a physical server"""
    server_id: str
    trust_level: TrustLevel
    security_certifications: List[str]
    geographic_region: str
    encryption_support: bool
    isolation_capability: bool
    audit_logging: bool
    compliance_standards: List[str]  # e.g., ["ISO27001", "SOC2", "PCI-DSS"]


class SecurityConstraintChecker:
    """
    Checks security constraints for SFC placement
    """
    
    def __init__(self, topology: NetworkTopology):
        self.topology = topology
        self.security_policies: Dict[str, SecurityPolicy] = {}
        self.server_profiles: Dict[str, ServerSecurityProfile] = {}
        self.violation_history: List[Dict] = []
    
    def add_security_policy(self, policy: SecurityPolicy):
        """Add a security policy for an SFC"""
        self.security_policies[policy.sfc_id] = policy
    
    def add_server_profile(self, profile: ServerSecurityProfile):
        """Add security profile for a server"""
        self.server_profiles[profile.server_id] = profile
    
    def check_placement_constraints(
        self, 
        sfc: ServiceFunctionChain, 
        placement: Dict[int, str]
    ) -> Tuple[bool, List[str]]:
        """
        Check if a placement satisfies security constraints
        
        Args:
            sfc: Service Function Chain
            placement: VNF index -> server_id mapping
            
        Returns:
            (is_valid, list_of_violations)
        """
        violations = []
        
        # Get security policy for this SFC
        policy = self.security_policies.get(sfc.id)
        if not policy:
            # Default policy based on SFC security level
            policy = self._create_default_policy(sfc)
        
        # Check each VNF placement
        for vnf_idx, server_id in placement.items():
            server_profile = self.server_profiles.get(server_id)
            if not server_profile:
                violations.append(f"Server {server_id} has no security profile")
                continue
            
            # Check trust level constraints
            if policy.trusted_servers_only and server_profile.trust_level != TrustLevel.TRUSTED:
                violations.append(
                    f"VNF {vnf_idx} on server {server_id}: Trust level {server_profile.trust_level.name} "
                    f"insufficient for security level {policy.security_level.name}"
                )
            
            # Check geographic constraints
            if policy.geographic_constraints:
                if server_profile.geographic_region not in policy.geographic_constraints:
                    violations.append(
                        f"VNF {vnf_idx} on server {server_id}: Region {server_profile.geographic_region} "
                        f"not allowed (allowed: {policy.geographic_constraints})"
                    )
            
            # Check encryption requirement
            if policy.encryption_required and not server_profile.encryption_support:
                violations.append(
                    f"VNF {vnf_idx} on server {server_id}: Encryption not supported but required"
                )
            
            # Check isolation requirement
            if policy.isolation_required and not server_profile.isolation_capability:
                violations.append(
                    f"VNF {vnf_idx} on server {server_id}: Isolation not supported but required"
                )
            
            # Check audit logging requirement
            if policy.audit_logging and not server_profile.audit_logging:
                violations.append(
                    f"VNF {vnf_idx} on server {server_id}: Audit logging not supported but required"
                )
        
        # Check latency constraints
        if policy.max_latency:
            total_latency = self._calculate_total_latency(placement, sfc)
            if total_latency > policy.max_latency:
                violations.append(
                    f"Total latency {total_latency:.2f}ms exceeds maximum {policy.max_latency}ms"
                )
        
        # Record violations
        if violations:
            self.violation_history.append({
                "sfc_id": sfc.id,
                "placement": placement,
                "violations": violations,
                "timestamp": np.datetime64('now')
            })
        
        return len(violations) == 0, violations
    
    def get_valid_servers(self, sfc: ServiceFunctionChain, vnf_type: VNFType) -> List[str]:
        """
        Get list of servers that can host a VNF based on security constraints
        
        Args:
            sfc: Service Function Chain
            vnf_type: Type of VNF to place
            
        Returns:
            List of valid server IDs
        """
        policy = self.security_policies.get(sfc.id)
        if not policy:
            policy = self._create_default_policy(sfc)
        
        valid_servers = []
        
        for server_id, profile in self.server_profiles.items():
            # Check basic constraints
            if policy.trusted_servers_only and profile.trust_level != TrustLevel.TRUSTED:
                continue
            
            if policy.geographic_constraints:
                if profile.geographic_region not in policy.geographic_constraints:
                    continue
            
            if policy.encryption_required and not profile.encryption_support:
                continue
            
            if policy.isolation_required and not profile.isolation_capability:
                continue
            
            if policy.audit_logging and not profile.audit_logging:
                continue
            
            # Check if server is available
            server = self.topology.get_server(server_id)
            if server and server.is_available:
                valid_servers.append(server_id)
        
        return valid_servers
    
    def calculate_security_score(self, placement: Dict[int, str]) -> float:
        """
        Calculate security score for a placement (0-1, higher is better)
        
        Args:
            placement: VNF index -> server_id mapping
            
        Returns:
            Security score between 0 and 1
        """
        if not placement:
            return 0.0
        
        total_score = 0.0
        count = 0
        
        for server_id in placement.values():
            profile = self.server_profiles.get(server_id)
            if profile:
                # Trust level score
                trust_score = {
                    TrustLevel.TRUSTED: 1.0,
                    TrustLevel.SEMI_TRUSTED: 0.6,
                    TrustLevel.UNTRUSTED: 0.2
                }.get(profile.trust_level, 0.0)
                
                # Certification score
                cert_score = min(1.0, len(profile.security_certifications) / 3.0)
                
                # Feature score
                feature_score = 0.0
                if profile.encryption_support:
                    feature_score += 0.25
                if profile.isolation_capability:
                    feature_score += 0.25
                if profile.audit_logging:
                    feature_score += 0.25
                if len(profile.compliance_standards) > 0:
                    feature_score += 0.25
                
                server_score = (trust_score + cert_score + feature_score) / 3.0
                total_score += server_score
                count += 1
        
        return total_score / count if count > 0 else 0.0
    
    def _create_default_policy(self, sfc: ServiceFunctionChain) -> SecurityPolicy:
        """Create default security policy based on SFC characteristics"""
        # Ensure security_level is an integer
        security_level_value = int(sfc.security_level) if isinstance(sfc.security_level, str) else sfc.security_level
        security_level = SecurityLevel(security_level_value)
        
        return SecurityPolicy(
            sfc_id=sfc.id,
            security_level=security_level,
            trusted_servers_only=(security_level == SecurityLevel.CRITICAL),
            encryption_required=(security_level in [SecurityLevel.CRITICAL, SecurityLevel.HIGH]),
            isolation_required=(security_level == SecurityLevel.CRITICAL),
            audit_logging=True,
            max_latency=100.0 if security_level == SecurityLevel.CRITICAL else None
        )
    
    def _calculate_total_latency(self, placement: Dict[int, str], sfc: ServiceFunctionChain) -> float:
        """Calculate total latency for a placement"""
        total_latency = 0.0
        
        # Processing delays
        for vnf_idx, vnf_type in enumerate(sfc.vnf_sequence):
            if vnf_idx in placement:
                server_id = placement[vnf_idx]
                server = self.topology.get_server(server_id)
                if server:
                    vnf_requirements = self.topology.vnf_requirements[vnf_type]
                    total_latency += vnf_requirements["delay"]
        
        # Transmission delays
        for i in range(len(placement) - 1):
            if i in placement and i + 1 in placement:
                source_server = placement[i]
                dest_server = placement[i + 1]
                
                if source_server != dest_server:
                    link = self.topology.get_link(source_server, dest_server)
                    if link:
                        total_latency += link.latency
        
        return total_latency
    
    def get_violation_statistics(self) -> Dict:
        """Get security violation statistics"""
        if not self.violation_history:
            return {
                "total_violations": 0,
                "violations_by_type": {},
                "violations_by_sfc": {},
                "avg_violations_per_placement": 0.0,
                "compliance_rate": 1.0
            }
        
        total_violations = sum(len(v["violations"]) for v in self.violation_history)
        
        # Count violations by type
        violation_types = {}
        for violation_record in self.violation_history:
            for violation in violation_record["violations"]:
                violation_type = violation.split(":")[0] if ":" in violation else "Unknown"
                violation_types[violation_type] = violation_types.get(violation_type, 0) + 1
        
        # Count violations by SFC
        violations_by_sfc = {}
        for violation_record in self.violation_history:
            sfc_id = violation_record["sfc_id"]
            violations_by_sfc[sfc_id] = violations_by_sfc.get(sfc_id, 0) + len(violation_record["violations"])
        
        # Calculate compliance rate
        compliant_placements = sum(1 for v in self.violation_history if len(v["violations"]) == 0)
        compliance_rate = compliant_placements / len(self.violation_history) if self.violation_history else 1.0
        
        return {
            "total_violations": total_violations,
            "violations_by_type": violation_types,
            "violations_by_sfc": violations_by_sfc,
            "avg_violations_per_placement": total_violations / len(self.violation_history),
            "compliance_rate": compliance_rate,
            "compliant_placements": compliant_placements,
            "total_placements": len(self.violation_history)
        }
    
    def check_compliance_standards(self, placement: Dict[int, str], sfc: ServiceFunctionChain, standards: List[str]) -> Tuple[bool, List[str]]:
        """
        Check compliance with specific standards (GDPR, HIPAA, PCI-DSS, etc.)
        
        Args:
            placement: VNF placement
            sfc: Service Function Chain
            standards: List of compliance standards to check
        
        Returns:
            (is_compliant, list_of_violations)
        """
        violations = []
        
        for server_id in placement.values():
            profile = self.server_profiles.get(server_id)
            if not profile:
                violations.append(f"Server {server_id} has no security profile")
                continue
            
            # Check each required standard
            for standard in standards:
                if standard.upper() not in [s.upper() for s in profile.compliance_standards]:
                    violations.append(f"Server {server_id} does not comply with {standard}")
        
        # GDPR specific checks
        if "GDPR" in standards:
            # Check geographic constraints for EU data
            policy = self.security_policies.get(sfc.id)
            if policy and policy.geographic_constraints:
                for server_id in placement.values():
                    profile = self.server_profiles.get(server_id)
                    if profile and "EU" not in profile.geographic_region:
                        violations.append(f"GDPR violation: Server {server_id} not in EU region")
        
        # HIPAA specific checks
        if "HIPAA" in standards:
            # Require encryption and audit logging
            for server_id in placement.values():
                profile = self.server_profiles.get(server_id)
                if profile:
                    if not profile.encryption_support:
                        violations.append(f"HIPAA violation: Server {server_id} does not support encryption")
                    if not profile.audit_logging:
                        violations.append(f"HIPAA violation: Server {server_id} does not support audit logging")
        
        return len(violations) == 0, violations


class SecurityAwareScheduler:
    """
    Security-aware scheduler that integrates security constraints
    """
    
    def __init__(self, topology: NetworkTopology, security_checker: SecurityConstraintChecker):
        self.topology = topology
        self.security_checker = security_checker
        self.placement_history: List[Dict] = []
    
    def schedule_sfc_with_security(
        self, 
        sfc: ServiceFunctionChain,
        base_scheduler
    ) -> Dict:
        """
        Schedule SFC with security constraints
        
        Args:
            sfc: Service Function Chain to schedule
            base_scheduler: Base scheduler (e.g., DRL agent or heuristic)
            
        Returns:
            Scheduling result with security information
        """
        # Get base placement from scheduler
        base_result = base_scheduler.schedule_sfc(sfc)
        
        # Handle both dictionary and object results
        if hasattr(base_result, 'is_successful'):
            # SchedulingResult object
            if not base_result.is_successful:
                return {
                    "success": False,
                    "placement": {},
                    "total_delay": float('inf'),
                    "security_score": 0.0,
                    "violations": ["Base scheduling failed"],
                    "reason": getattr(base_result, 'failure_reason', "Unknown error")
                }
            placement = base_result.placement
            total_delay = base_result.total_delay
        else:
            # Dictionary result
            if not base_result.get("success", False):
                return {
                    "success": False,
                    "placement": {},
                    "total_delay": float('inf'),
                    "security_score": 0.0,
                    "violations": ["Base scheduling failed"],
                    "reason": base_result.get("reason", "Unknown error")
                }
            placement = base_result["placement"]
            total_delay = base_result["total_delay"]
        
        # Check security constraints
        is_valid, violations = self.security_checker.check_placement_constraints(sfc, placement)
        
        if not is_valid:
            # Try to find alternative placement
            alternative_placement = self._find_secure_alternative(sfc, placement)
            
            if alternative_placement:
                placement = alternative_placement
                is_valid, violations = self.security_checker.check_placement_constraints(sfc, placement)
            else:
                return {
                    "success": False,
                    "placement": placement,
                    "total_delay": base_result["total_delay"],
                    "security_score": 0.0,
                    "violations": violations,
                    "reason": "No secure alternative placement found"
                }
        
        # Calculate security score
        security_score = self.security_checker.calculate_security_score(placement)
        
        # Record placement
        self.placement_history.append({
            "sfc_id": sfc.id,
            "placement": placement,
            "security_score": security_score,
            "violations": violations,
            "timestamp": np.datetime64('now')
        })
        
        return {
            "success": is_valid,
            "placement": placement,
            "total_delay": total_delay,
            "security_score": security_score,
            "violations": violations,
            "reason": "Successfully scheduled with security constraints"
        }
    
    def _find_secure_alternative(
        self, 
        sfc: ServiceFunctionChain, 
        original_placement: Dict[int, str]
    ) -> Optional[Dict[int, str]]:
        """
        Find alternative secure placement
        
        Args:
            sfc: Service Function Chain
            original_placement: Original placement that failed security checks
            
        Returns:
            Alternative placement or None
        """
        # Simple strategy: try to replace each VNF with a more secure server
        alternative_placement = original_placement.copy()
        
        for vnf_idx, vnf_type in enumerate(sfc.vnf_sequence):
            if vnf_idx in alternative_placement:
                # Get valid servers for this VNF
                valid_servers = self.security_checker.get_valid_servers(sfc, vnf_type)
                
                if valid_servers:
                    # Find the most secure server
                    best_server = None
                    best_score = 0.0
                    
                    for server_id in valid_servers:
                        test_placement = alternative_placement.copy()
                        test_placement[vnf_idx] = server_id
                        
                        score = self.security_checker.calculate_security_score(test_placement)
                        if score > best_score:
                            best_score = score
                            best_server = server_id
                    
                    if best_server:
                        alternative_placement[vnf_idx] = best_server
        
        # Check if alternative placement is valid
        is_valid, _ = self.security_checker.check_placement_constraints(sfc, alternative_placement)
        
        return alternative_placement if is_valid else None
    
    def get_security_statistics(self) -> Dict:
        """Get security statistics"""
        if not self.placement_history:
            return {
                "total_placements": 0,
                "avg_security_score": 0.0,
                "secure_placements": 0,
                "security_compliance_rate": 0.0
            }
        
        total_placements = len(self.placement_history)
        avg_security_score = np.mean([p["security_score"] for p in self.placement_history])
        secure_placements = sum(1 for p in self.placement_history if p["security_score"] > 0.7)
        
        return {
            "total_placements": total_placements,
            "avg_security_score": avg_security_score,
            "secure_placements": secure_placements,
            "security_compliance_rate": secure_placements / total_placements,
            "violation_statistics": self.security_checker.get_violation_statistics()
        }
