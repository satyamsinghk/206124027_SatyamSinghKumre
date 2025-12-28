package nfv_simulator;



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
