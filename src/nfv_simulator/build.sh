#!/bin/bash
set -e

# Configuration
OMNETPP_ROOT="/Users/apple/Downloads/omnetpp-6.3.0"
OUT_DIR="out/clang-release"
mkdir -p $OUT_DIR

echo "Generating C++ code from NED files..."
$OMNETPP_ROOT/bin/opp_nedtool cpp *.ned

# Fix namespace in generated code
if [ -f "out_n.cc" ]; then
    sed -i '' 's/using namespace omnetpp;/using namespace omnetpp;\nusing namespace omnetpp::internal;/g' out_n.cc
fi

echo "Compiling C++ files..."
FLAGS="-std=c++17 -O3 -DNDEBUG=1 -g1 -ffp-contract=off -DOMNETPPLIBS_IMPORT -I. -I$OMNETPP_ROOT/include"

clang++ -c $FLAGS PhysicalServer.cc -o $OUT_DIR/PhysicalServer.o
clang++ -c $FLAGS SFCManager.cc -o $OUT_DIR/SFCManager.o
clang++ -c $FLAGS TrafficGenerator.cc -o $OUT_DIR/TrafficGenerator.o
clang++ -c $FLAGS VNFModule.cc -o $OUT_DIR/VNFModule.o

# Compile generated _n.cc files
# We need to find them.
for f in *_n.cc; do
    if [ -f "$f" ]; then
        echo "Compiling $f..."
        clang++ -c $FLAGS "$f" -o "$OUT_DIR/${f%.cc}.o"
    fi
done

echo "Linking..."
OBJS="$OUT_DIR/PhysicalServer.o $OUT_DIR/SFCManager.o $OUT_DIR/TrafficGenerator.o $OUT_DIR/VNFModule.o"
for f in *_n.cc; do
    if [ -f "$f" ]; then
        OBJS="$OBJS $OUT_DIR/${f%.cc}.o"
    fi
done

clang++ -L/usr/local/lib -Wl,-headerpad_max_install_names -Wl,-no_warn_duplicate_libraries -L$OMNETPP_ROOT/lib -o $OUT_DIR/nfv_simulator $OBJS -Wl,-all_load -loppmain -Wl,-u,_cmdenv_lib -loppcmdenv -loppenvir -Wl,-u,_qtenv_lib -loppqtenv -loppenvir -lopplayout -loppsim -lc++

echo "Build successful!"
