#include "VNFModule.h"

namespace nfv_simulator {

Define_Module(nfv_simulator::VNFModule);

void VNFModule::initialize()
{
}

void VNFModule::handleMessage(cMessage *msg)
{
    // Simple pass-through for now
    send(msg, "out");
}

} // namespace nfv_simulator
