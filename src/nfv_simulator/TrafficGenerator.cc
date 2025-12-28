#include "TrafficGenerator.h"

namespace nfv_simulator {

Define_Module(nfv_simulator::TrafficGenerator);

void TrafficGenerator::initialize()
{
    // Schedule first packet
    scheduleAt(simTime() + par("interArrivalTime").doubleValue(), new cMessage("traffic"));
}

void TrafficGenerator::handleMessage(cMessage *msg)
{
    if (msg->isSelfMessage()) {
        // Generate traffic
        cPacket *pkt = new cPacket("data");
        send(pkt, "out");
        
        // Schedule next
        scheduleAt(simTime() + par("interArrivalTime").doubleValue(), msg);
    }
}

} // namespace nfv_simulator
