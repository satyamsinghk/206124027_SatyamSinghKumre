package nfv_simulator;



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
