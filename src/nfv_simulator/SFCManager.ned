package nfv_simulator;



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
