package nfv_simulator;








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
