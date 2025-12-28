#!/bin/bash
set -e

# OMNeT++ Visual Simulation Launcher
# This script launches the simulation with the Qtenv GUI

cd "$(dirname "$0")"

# Rename NED files to avoid conflict with embedded NEDs
echo "Renaming NED files..."
mv NFVSimulation.ned NFVSimulation.ned.bak 2>/dev/null || true
mv PhysicalServer.ned PhysicalServer.ned.bak 2>/dev/null || true
mv SFCManager.ned SFCManager.ned.bak 2>/dev/null || true
mv TrafficGenerator.ned TrafficGenerator.ned.bak 2>/dev/null || true
mv VNFModule.ned VNFModule.ned.bak 2>/dev/null || true

# Run simulation with Qtenv (GUI)
echo "Starting OMNeT++ Qtenv..."
export PATH=$PATH:/Users/apple/Downloads/omnetpp-6.3.0/bin
./out/clang-release/nfv_simulator -u Qtenv -c General omnetpp.ini || true

# Restore NED files
echo "Restoring NED files..."
mv NFVSimulation.ned.bak NFVSimulation.ned 2>/dev/null || true
mv PhysicalServer.ned.bak PhysicalServer.ned 2>/dev/null || true
mv SFCManager.ned.bak SFCManager.ned 2>/dev/null || true
mv TrafficGenerator.ned.bak TrafficGenerator.ned 2>/dev/null || true
mv VNFModule.ned.bak VNFModule.ned 2>/dev/null || true

echo "Done."
