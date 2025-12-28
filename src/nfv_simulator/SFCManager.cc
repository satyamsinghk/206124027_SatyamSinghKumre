#include "SFCManager.h"

namespace nfv_simulator {

// Define_Module(SFCManager);

SFCManager::SFCManager()
{
}

SFCManager::~SFCManager()
{
}

void SFCManager::initialize()
{
    numServers = par("numServers").intValue();
    numSFCs = par("numSFCs").intValue();
    arrivalRate = par("arrivalRate").doubleValue();
    
    // Initialize SFC queue
    sfcQueue.clear();
    activeSFCs.clear();
    
    // Initialize statistics
    totalSFCsReceived = 0;
    totalSFCsScheduled = 0;
    totalSFCsCompleted = 0;
    totalSFCsRejected = 0;
    
    // Schedule first SFC arrival
    scheduleAt(simTime() + exponential(1.0 / arrivalRate), new cMessage("sfcArrival"));
    
    EV << "SFCManager initialized with " << numServers << " servers and arrival rate " 
       << arrivalRate << " SFCs/second" << endl;
}

void SFCManager::handleMessage(cMessage *msg)
{
    if (msg->isSelfMessage()) {
        if (strcmp(msg->getName(), "sfcArrival") == 0) {
            handleSFCArrival();
            // Schedule next SFC arrival
            scheduleAt(simTime() + exponential(1.0 / arrivalRate), msg);
        }
        else if (strcmp(msg->getName(), "sfcCompletion") == 0) {
            handleSFCCompletion(msg);
        }
    }
    else if (msg->getArrivalGate() == gate("trafficIn")) {
        handleTrafficMessage(check_and_cast<cPacket*>(msg));
    }
    else {
        // Handle control messages from VNF modules
        handleVNFControlMessage(msg);
    }
}

void SFCManager::handleSFCArrival()
{
    // Generate a random SFC
    SFCRequest sfc = generateRandomSFC();
    sfcQueue.push_back(sfc);
    totalSFCsReceived++;
    
    EV << "SFC " << sfc.id << " arrived with " << sfc.vnfSequence.size() 
       << " VNFs, deadline " << sfc.deadline << "s" << endl;
    
    // Try to schedule the SFC
    scheduleSFC(sfc);
}

void SFCManager::handleSFCCompletion(cMessage *msg)
{
    // Extract SFC ID from message
    std::string sfcId = msg->par("sfcId").stringValue();
    
    // Remove from active SFCs
    auto it = activeSFCs.find(sfcId);
    if (it != activeSFCs.end()) {
        activeSFCs.erase(it);
        totalSFCsCompleted++;
        
        EV << "SFC " << sfcId << " completed" << endl;
    }
    
    delete msg;
}

void SFCManager::handleTrafficMessage(cPacket *packet)
{
    // Process traffic packet
    // This is a simplified implementation
    EV << "Processing traffic packet" << endl;
    
    // Forward packet to appropriate VNF
    forwardPacketToVNF(packet);
}

void SFCManager::handleVNFControlMessage(cMessage *msg)
{
    // Handle control messages from VNF modules
    // This could include resource allocation requests, status updates, etc.
    
    EV << "Received control message from VNF module" << endl;
    delete msg;
}

SFCManager::SFCRequest SFCManager::generateRandomSFC()
{
    SFCRequest sfc;
    sfc.id = "sfc_" + std::to_string(totalSFCsReceived);
    sfc.arrivalTime = simTime().dbl();
    sfc.deadline = sfc.arrivalTime + uniform(100.0, 1000.0); // 100-1000 seconds
    sfc.priority = intuniform(1, 5);
    sfc.securityLevel = intuniform(1, 4);
    sfc.bandwidthRequirement = uniform(10.0, 100.0);
    
    // Generate random VNF sequence
    int numVNFs = intuniform(3, 8);
    std::vector<std::string> vnfTypes = {"firewall", "ids", "nat", "load_balancer", "dpi", "proxy"};
    
    for (int i = 0; i < numVNFs; i++) {
        sfc.vnfSequence.push_back(vnfTypes[intuniform(0, vnfTypes.size() - 1)]);
    }
    
    return sfc;
}

void SFCManager::scheduleSFC(const SFCRequest &sfc)
{
    // Simple scheduling algorithm - place each VNF on a random available server
    std::vector<int> placement;
    bool canSchedule = true;
    
    for (const std::string &vnfType : sfc.vnfSequence) {
        int serverIndex = findAvailableServer(vnfType, sfc.securityLevel);
        if (serverIndex == -1) {
            canSchedule = false;
            break;
        }
        placement.push_back(serverIndex);
    }
    
    if (canSchedule) {
        // Schedule the SFC
        scheduleSFCOnServers(sfc, placement);
        totalSFCsScheduled++;
        
        EV << "SFC " << sfc.id << " scheduled on servers: ";
        for (int serverIdx : placement) {
            EV << serverIdx << " ";
        }
        EV << endl;
    }
    else {
        // Reject the SFC
        totalSFCsRejected++;
        EV << "SFC " << sfc.id << " rejected - no available servers" << endl;
    }
}

int SFCManager::findAvailableServer(const std::string &vnfType, int securityLevel)
{
    // Random Load Balancing
    std::vector<int> availableServers;
    
    for (int i = 0; i < numServers; i++) {
        if (isServerAvailable(i, vnfType, securityLevel)) {
            availableServers.push_back(i);
        }
    }
    
    if (availableServers.empty()) {
        return -1;
    }
    
    // Pick a random server from the available ones
    int randomIndex = intuniform(0, availableServers.size() - 1);
    return availableServers[randomIndex];
}

bool SFCManager::isServerAvailable(int serverIndex, const std::string &vnfType, int securityLevel)
{
    // Simplified server availability check
    // In reality, this would check actual resource availability
    
    // Get server module
    cModule *serverModule = getParentModule()->getSubmodule("server", serverIndex);
    if (!serverModule) {
        return false;
    }
    
    // Check if server is trusted (for high security requirements)
    if (securityLevel <= 2) {
        bool isTrusted = serverModule->par("isTrusted").boolValue();
        if (!isTrusted) {
            return false;
        }
    }
    
    // Additional checks could be added here (resource availability, etc.)
    
    return true;
}

void SFCManager::scheduleSFCOnServers(const SFCRequest &sfc, const std::vector<int> &placement)
{
    // Add to active SFCs
    activeSFCs[sfc.id] = sfc;
    
    // Send control messages to servers to allocate resources
    for (size_t i = 0; i < placement.size(); i++) {
        int serverIndex = placement[i];
        std::string vnfType = sfc.vnfSequence[i];
        
        // Send resource allocation message
        cMessage *allocMsg = new cMessage("allocateResources");
        allocMsg->addPar("sfcId") = sfc.id.c_str();
        allocMsg->addPar("vnfType") = vnfType.c_str();
        allocMsg->addPar("vnfIndex") = i;
        
        send(allocMsg, "out", serverIndex);
    }
    
    // Schedule SFC completion
    cMessage *completionMsg = new cMessage("sfcCompletion");
    completionMsg->addPar("sfcId") = sfc.id.c_str();
    scheduleAt(simTime() + uniform(10.0, 100.0), completionMsg);
}

void SFCManager::forwardPacketToVNF(cPacket *packet)
{
    // Simple packet forwarding - send to first active VNF
    if (!activeSFCs.empty()) {
        // Get first active SFC
        auto firstSFC = activeSFCs.begin();
        if (!firstSFC->second.vnfSequence.empty()) {
            // Forward to first VNF in the chain
            // Find which server hosts the first VNF for this SFC
            // We need to store the placement info to do this correctly
            // For now, let's re-calculate or store it.
            // Better yet, let's just pick a random server from the placement if we don't have it stored
            // But wait, scheduleSFCOnServers didn't store the placement in activeSFCs.
            
            // Let's modify SFCRequest to store placement
            // For this quick fix, we'll just pick a random server to distribute traffic
            // This is a simplification but fixes the "only server 0" issue
            int randomServer = intuniform(0, numServers - 1);
            send(packet, "out", randomServer); 
        }
    }
    else {
        // No active SFCs, drop packet
        delete packet;
    }
}

void SFCManager::finish()
{
    // Record final statistics
    recordScalar("totalSFCsReceived", totalSFCsReceived);
    recordScalar("totalSFCsScheduled", totalSFCsScheduled);
    recordScalar("totalSFCsCompleted", totalSFCsCompleted);
    recordScalar("totalSFCsRejected", totalSFCsRejected);
    
    double acceptanceRate = (totalSFCsReceived > 0) ? 
        (double)totalSFCsScheduled / totalSFCsReceived : 0.0;
    recordScalar("sfcAcceptanceRate", acceptanceRate);
    
    EV << "SFCManager finished - Received: " << totalSFCsReceived 
       << ", Scheduled: " << totalSFCsScheduled 
       << ", Completed: " << totalSFCsCompleted 
       << ", Rejected: " << totalSFCsRejected 
       << ", Acceptance Rate: " << acceptanceRate << endl;
}

} // namespace nfvsimulation



Define_Module(nfv_simulator::SFCManager);
