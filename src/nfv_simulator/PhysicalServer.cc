#include "PhysicalServer.h"




namespace nfv_simulator {

// Define_Module(PhysicalServer);

PhysicalServer::PhysicalServer()
{
}

PhysicalServer::~PhysicalServer()
{
}

void PhysicalServer::initialize()
{
    cpuCapacity = par("cpuCapacity").doubleValue();
    memCapacity = par("memCapacity").doubleValue();
    cpuUsed = par("cpuUsed").doubleValue();
    memUsed = par("memUsed").doubleValue();
    isTrusted = par("isTrusted").boolValue();
    x = par("x").doubleValue();
    y = par("y").doubleValue();
    
    // Initialize statistics
    totalPacketsProcessed = 0;
    totalProcessingTime = 0.0;
    currentUtilization = 0.0;
    
    // Schedule utilization update
    scheduleAt(simTime() + 1.0, new cMessage("updateUtilization"));
    
    EV << "PhysicalServer " << getIndex() << " initialized with CPU: " 
       << cpuCapacity << " GHz, Memory: " << memCapacity << " GB" << endl;
}

void PhysicalServer::handleMessage(cMessage *msg)
{
    if (msg->isSelfMessage()) {
        if (strcmp(msg->getName(), "updateUtilization") == 0) {
            updateUtilization();
            scheduleAt(simTime() + 1.0, msg);
        }
        return;
    }
    
    // Handle incoming packet
    if (msg->getArrivalGate() == gate("in")) {
        if (msg->isPacket()) {
            handleIncomingPacket(check_and_cast<cPacket*>(msg));
        } else {
            handleControlMessage(msg);
        }
    }
    else if (msg->getArrivalGate() == gate("controlIn")) {
        handleControlMessage(msg);
    }
}

void PhysicalServer::handleIncomingPacket(cPacket *packet)
{
    // Check if server has enough resources
    if (!hasResources(packet)) {
        EV << "Server " << getIndex() << " does not have enough resources for packet" << endl;
        delete packet;
        return;
    }
    
    // Calculate processing delay based on current utilization
    double processingDelay = calculateProcessingDelay(packet);
    
    // Update resource usage
    updateResourceUsage(packet);
    
    // Schedule packet processing
    scheduleAt(simTime() + processingDelay, packet);
    
    EV << "Packet scheduled for processing on server " << getIndex() 
       << " with delay " << processingDelay << "s" << endl;
}

void PhysicalServer::handleControlMessage(cMessage *msg)
{
    // Handle control messages from SFC Manager
    if (strcmp(msg->getName(), "allocateResources") == 0) {
        // Allocate resources for VNF
        allocateResources(msg);
    }
    else if (strcmp(msg->getName(), "deallocateResources") == 0) {
        // Deallocate resources
        deallocateResources(msg);
    }
    
    delete msg;
}

bool PhysicalServer::hasResources(cPacket *packet)
{
    // Simple resource check - in reality, this would be more sophisticated
    double requiredCPU = 0.2; // 0.2 GHz per packet
    double requiredMem = 0.05; // 0.05 GB per packet
    
    return (cpuUsed + requiredCPU <= cpuCapacity) && 
           (memUsed + requiredMem <= memCapacity);
}

double PhysicalServer::calculateProcessingDelay(cPacket *packet)
{
    // Base processing delay
    double baseDelay = 0.001; // 1ms base delay
    
    // Add delay based on current utilization
    double utilizationFactor = 1.0 + (currentUtilization * 2.0);
    
    return baseDelay * utilizationFactor;
}

void PhysicalServer::updateResourceUsage(cPacket *packet)
{
    double requiredCPU = 0.1;
    double requiredMem = 0.01;
    
    cpuUsed += requiredCPU;
    memUsed += requiredMem;
    
    // Ensure we don't exceed capacity
    cpuUsed = std::min(cpuUsed, cpuCapacity);
    memUsed = std::min(memUsed, memCapacity);
}

void PhysicalServer::updateUtilization()
{
    // Calculate current utilization
    double cpuUtil = (cpuCapacity > 0) ? (cpuUsed / cpuCapacity) : 0.0;
    double memUtil = (memCapacity > 0) ? (memUsed / memCapacity) : 0.0;
    currentUtilization = (cpuUtil + memUtil) / 2.0;
    
    // Gradually reduce resource usage (simulate processing completion)
    cpuUsed = std::max(0.0, cpuUsed - 0.1);
    memUsed = std::max(0.0, memUsed - 0.01);
    
    // Record statistics
    recordScalar("cpuUtilization", cpuUtil);
    recordScalar("memUtilization", memUtil);
    recordScalar("overallUtilization", currentUtilization);
}

void PhysicalServer::allocateResources(cMessage *msg)
{
    // Extract resource requirements from message
    // This is a simplified implementation
    double requiredCPU = 2.0; // Default VNF CPU requirement
    double requiredMem = 4.0; // Default VNF memory requirement
    
    if (cpuUsed + requiredCPU <= cpuCapacity && 
        memUsed + requiredMem <= memCapacity) {
        cpuUsed += requiredCPU;
        memUsed += requiredMem;
        
        EV << "Resources allocated on server " << getIndex() 
           << ": CPU " << requiredCPU << " GHz, Memory " << requiredMem << " GB" << endl;
    }
    else {
        EV << "Cannot allocate resources on server " << getIndex() 
           << " - insufficient capacity" << endl;
    }
}

void PhysicalServer::deallocateResources(cMessage *msg)
{
    // Deallocate resources
    double releasedCPU = 2.0; // Default VNF CPU requirement
    double releasedMem = 4.0; // Default VNF memory requirement
    
    cpuUsed = std::max(0.0, cpuUsed - releasedCPU);
    memUsed = std::max(0.0, memUsed - releasedMem);
    
    EV << "Resources deallocated on server " << getIndex() 
       << ": CPU " << releasedCPU << " GHz, Memory " << releasedMem << " GB" << endl;
}

void PhysicalServer::finish()
{
    // Record final statistics
    recordScalar("totalPacketsProcessed", totalPacketsProcessed);
    recordScalar("totalProcessingTime", totalProcessingTime);
    recordScalar("finalCpuUtilization", cpuUsed / cpuCapacity);
    recordScalar("finalMemUtilization", memUsed / memCapacity);
}

} // namespace nfvsimulation

Define_Module(nfv_simulator::PhysicalServer);

namespace {
    struct DebugCheck {
        DebugCheck() {
            const char* names[] = {
                "PhysicalServer",
                "nfv_simulator.PhysicalServer",
                "nfv_simulator::PhysicalServer"
            };
            
            std::cout << "DEBUG: Checking registrations:" << std::endl;
            for (const char* name : names) {
                cComponentType *t = cComponentType::find(name);
                if (t) {
                    std::cout << "  " << name << ": REGISTERED (" << t->getFullName() << ")" << std::endl;
                } else {
                    std::cout << "  " << name << ": NOT registered" << std::endl;
                }
            }
        }
    };
    DebugCheck __debug_check;
}
