#ifndef __NFVSIMULATION_SFCMANAGER_H
#define __NFVSIMULATION_SFCMANAGER_H

#include <omnetpp.h>
#include <vector>
#include <map>
#include <string>

using namespace omnetpp;

namespace nfv_simulator {

class SFCManager : public cSimpleModule
{
private:
    // Parameters
    int numServers;
    int numSFCs;
    double arrivalRate;
    
    // SFC management
    struct SFCRequest {
        std::string id;
        double arrivalTime;
        double deadline;
        int priority;
        int securityLevel;
        double bandwidthRequirement;
        std::vector<std::string> vnfSequence;
    };
    
    std::vector<SFCRequest> sfcQueue;
    std::map<std::string, SFCRequest> activeSFCs;
    
    // Statistics
    int totalSFCsReceived;
    int totalSFCsScheduled;
    int totalSFCsCompleted;
    int totalSFCsRejected;
    
    // Methods
    void handleSFCArrival();
    void handleSFCCompletion(cMessage *msg);
    void handleTrafficMessage(cPacket *packet);
    void handleVNFControlMessage(cMessage *msg);
    SFCRequest generateRandomSFC();
    void scheduleSFC(const SFCRequest &sfc);
    int findAvailableServer(const std::string &vnfType, int securityLevel);
    bool isServerAvailable(int serverIndex, const std::string &vnfType, int securityLevel);
    void scheduleSFCOnServers(const SFCRequest &sfc, const std::vector<int> &placement);
    void forwardPacketToVNF(cPacket *packet);

public:
    SFCManager();
    virtual ~SFCManager();

protected:
    virtual void initialize() override;
    virtual void handleMessage(cMessage *msg) override;
    virtual void finish() override;
};

} // namespace nfv_simulator

#endif // __NFVSIMULATION_SFCMANAGER_H
