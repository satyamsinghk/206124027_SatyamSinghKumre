//
// generated file, do not edit
//

#include <omnetpp.h>

using namespace omnetpp;
using namespace omnetpp::internal;

static const char *FILE1_NFVSIMULATION_NED_CONTENTS = R"raw(package nfv_simulator;








network NFVSimulation
{
    parameters:
        int numServers = default(10);
        int numSFCs = default(100);
        double simulationTime @unit(s) = default(1000s);
        @display("bgb=1200,800;bgg=200,200,white");
    
    submodules:
        server[numServers]: PhysicalServer {
            parameters:
                @display("p=250,200,row,150");
        }
        vnf[numServers]: VNFModule {
            parameters:
                @display("p=250,350,row,150");
        }
        sfcManager: SFCManager {
            parameters:
                @display("p=100,100");
        }
        trafficGen: TrafficGenerator {
            parameters:
                @display("p=50,200");
        }
    
    connections:
        // Connect servers to VNF modules with visual links
        for i=0..numServers-1 {
            server[i].out --> {  delay = 10ms; datarate = 1Gbps; } --> vnf[i].in;
            vnf[i].out --> {  delay = 10ms; datarate = 1Gbps; } --> server[i].in;
        }
        
        // Connect SFC Manager to all VNF modules with control links
        for i=0..numServers-1 {
            sfcManager.out[i] --> {  delay = 10ms; datarate = 1Gbps; } --> vnf[i].controlIn;
            vnf[i].controlOut --> {  delay = 10ms; datarate = 1Gbps; } --> sfcManager.in[i];
        }
        
        // Connect Traffic Generator to SFC Manager
        trafficGen.out --> {  delay = 10ms; datarate = 1Gbps; } --> sfcManager.trafficIn;
        sfcManager.trafficOut --> trafficGen.in;
}
)raw";

static const char *FILE2_PHYSICALSERVER_NED_CONTENTS = R"raw(package nfv_simulator;



simple PhysicalServer
{
    parameters:
        @class("nfv_simulator::PhysicalServer");
        double cpuCapacity @unit(GHz) = default(16.0GHz);
        double memCapacity @unit(GB) = default(64.0GB);
        double cpuUsed @unit(GHz) = default(0.0GHz);
        double memUsed @unit(GB) = default(0.0GB);
        bool isTrusted = default(false);
        double x @unit(m) = default(0m);
        double y @unit(m) = default(0m);
        @display("i=block/server;b=60,40,rect,black,2,white,5");
    
    gates:
        input in;
        output out;
        input controlIn @loose;
        output controlOut @loose;
    
    // @statistic[utilization](title="CPU Utilization"; unit=percent); 
    // @statistic[packetsProcessed](title="Packets Processed"; unit=packets);
    // @statistic[trustStatus](title="Trust Status"; unit=status);
}
)raw";

static const char *FILE3_SFCMANAGER_NED_CONTENTS = R"raw(package nfv_simulator;



simple SFCManager
{
    parameters:
        @class("nfv_simulator::SFCManager");
        int numServers = default(10);
        int numSFCs = default(100);
        double arrivalRate @unit(Hz) = default(2.0Hz);
        @display("i=block/sfc_manager;b=150,80,rect,red,3,yellow,5");
    
    gates:
        input trafficIn;
        output trafficOut;
        input in[numServers];
        output out[numServers];
    
    // @statistic[sfcScheduled](title="SFCs Scheduled"; unit=sfcs);
    // @statistic[sfcRejected](title="SFCs Rejected"; unit=sfcs);
    // @statistic[avgDelay](title="Average Delay"; unit=ms);
    // @statistic[acceptanceRate](title="Acceptance Rate"; unit=percent);
}
)raw";

static const char *FILE4_TRAFFICGENERATOR_NED_CONTENTS = R"raw(package nfv_simulator;



simple TrafficGenerator
{
    parameters:
        @class("nfv_simulator::TrafficGenerator");
        double packetRate @unit(Hz) = default(200Hz);
        double packetSize @unit(B) = default(1500B);
        double interArrivalTime @unit(s) = default(0.1s);
        @display("i=block/traffic;b=100,30,rect,green,2,lightgreen,5");
    
    gates:
        input in;
        output out;
    
    // @statistic[packetsGenerated](title="Packets Generated"; unit=packets);
    // @statistic[generationRate](title="Generation Rate"; unit=packets/s);
}
)raw";

static const char *FILE5_VNFMODULE_NED_CONTENTS = R"raw(package nfv_simulator;



simple VNFModule
{
    parameters:
        @class("nfv_simulator::VNFModule");
        string vnfType = default("firewall");
        double processingDelay @unit(ms) = default(5.0ms);
        double cpuRequirement @unit(GHz) = default(2.0GHz);
        double memRequirement @unit(GB) = default(4.0GB);
        bool isActive = default(true);
        @display("i=block/vnf;b=50,30,rect,blue,1,lightblue,5");
    
    gates:
        input in;
        output out;
        input controlIn;
        output controlOut;
    
    // @statistic[processingTime](title="Processing Time"; unit=ms);
    // @statistic[packetsProcessed](title="Packets Processed"; unit=packets);
    // @statistic[vnfType](title="VNF Type"; unit=type);
}
)raw";

EXECUTE_ON_STARTUP(
    embeddedNedFiles.push_back(EmbeddedNedFile("NFVSimulation.ned", FILE1_NFVSIMULATION_NED_CONTENTS));
    embeddedNedFiles.push_back(EmbeddedNedFile("PhysicalServer.ned", FILE2_PHYSICALSERVER_NED_CONTENTS));
    embeddedNedFiles.push_back(EmbeddedNedFile("SFCManager.ned", FILE3_SFCMANAGER_NED_CONTENTS));
    embeddedNedFiles.push_back(EmbeddedNedFile("TrafficGenerator.ned", FILE4_TRAFFICGENERATOR_NED_CONTENTS));
    embeddedNedFiles.push_back(EmbeddedNedFile("VNFModule.ned", FILE5_VNFMODULE_NED_CONTENTS));
)
