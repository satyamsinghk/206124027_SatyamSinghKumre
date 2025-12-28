#ifndef __NFVSIMULATOR_TRAFFICGENERATOR_H
#define __NFVSIMULATOR_TRAFFICGENERATOR_H

#include <omnetpp.h>

using namespace omnetpp;

namespace nfv_simulator {

class TrafficGenerator : public cSimpleModule
{
  protected:
    virtual void initialize() override;
    virtual void handleMessage(cMessage *msg) override;
};

} // namespace nfv_simulator

#endif
