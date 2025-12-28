#ifndef __NFVSIMULATOR_VNFMODULE_H
#define __NFVSIMULATOR_VNFMODULE_H

#include <omnetpp.h>

using namespace omnetpp;

namespace nfv_simulator {

class VNFModule : public cSimpleModule
{
  protected:
    virtual void initialize() override;
    virtual void handleMessage(cMessage *msg) override;
};

} // namespace nfv_simulator

#endif
