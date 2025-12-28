package nfv_simulator;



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
