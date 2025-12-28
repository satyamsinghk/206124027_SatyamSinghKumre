#ifndef __NFVSIMULATION_PHYSICALSERVER_H
#define __NFVSIMULATION_PHYSICALSERVER_H

#include <omnetpp.h>

using namespace omnetpp;

namespace nfv_simulator {

class PhysicalServer : public cSimpleModule
{
private:
    // Server parameters
    double cpuCapacity;
    double memCapacity;
    double cpuUsed;
    double memUsed;
    bool isTrusted;
    double x, y;
    
    // Statistics
    int totalPacketsProcessed;
    double totalProcessingTime;
    double currentUtilization;
    
    // Methods
    void handleIncomingPacket(cPacket *packet);
    void handleControlMessage(cMessage *msg);
    bool hasResources(cPacket *packet);
    double calculateProcessingDelay(cPacket *packet);
    void updateResourceUsage(cPacket *packet);
    void updateUtilization();
    void allocateResources(cMessage *msg);
    void deallocateResources(cMessage *msg);

public:
    PhysicalServer();
    virtual ~PhysicalServer();

protected:
    virtual void initialize() override;
    virtual void handleMessage(cMessage *msg) override;
    virtual void finish() override;
};

} // namespace nfv_simulator

#endif // __NFVSIMULATION_PHYSICALSERVER_H
