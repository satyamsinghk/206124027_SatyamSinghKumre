# OMNeT++ Visual GUI Simulation Guide

## Overview

This guide explains how to run and interact with the visual OMNeT++ GUI simulation for the NFV SFC scheduling project. The visual simulation provides real-time visualization of:

- Physical servers and their resource utilization
- VNF modules and processing activities
- SFC Manager orchestrating service chains
- Traffic generator creating SFC requests
- Network links showing data flow
- Real-time statistics and metrics

## Prerequisites

### 1. Install OMNeT++

**macOS:**
```bash
# Download OMNeT++ 6.0 or later from https://omnetpp.org/download
# Extract and follow installation instructions
cd omnetpp-6.x
./configure
make
```

**Linux:**
```bash
# Install dependencies
sudo apt-get install build-essential gcc g++ bison flex perl \
  python python3 qt5-default libqt5opengl5-dev tcl-dev tk-dev \
  libxml2-dev zlib1g-dev default-jre doxygen graphviz libwebkitgtk-3.0-dev

# Download and install OMNeT++
cd omnetpp-6.x
./configure
make
```

**Windows:**
- Download OMNeT++ installer from https://omnetpp.org/download
- Run the installer and follow instructions
- Ensure Qt5 is installed for GUI support

### 2. Install INET Framework (Optional but Recommended)

```bash
cd omnetpp-6.x
git clone https://github.com/inet-framework/inet.git
cd inet
make makefiles
make
```

### 3. Build the Project

```bash
cd /Users/apple/Desktop/project_Mtech/src/nfv_simulator

# If using Makefile
make

# Or use OMNeT++ IDE
# Open OMNeT++ IDE and import the project
```

## Running the Visual Simulation

### Method 1: Using OMNeT++ IDE (Recommended)

1. **Launch OMNeT++ IDE:**
   ```bash
   cd /path/to/omnetpp-6.x
   ./omnetpp
   ```

2. **Import Project:**
   - File → Import → General → Existing Projects into Workspace
   - Select `/Users/apple/Desktop/project_Mtech/src/nfv_simulator`
   - Click Finish

3. **Build Project:**
   - Right-click on project → Build Project
   - Or use Ctrl+B (Cmd+B on Mac)

4. **Run Simulation:**
   - Right-click on `omnetpp.ini` → Run As → OMNeT++ Simulation
   - Or use the Run button in toolbar
   - Select "NFVSimulation" configuration

5. **GUI Window:**
   - The Qtenv GUI window will open automatically
   - You'll see the network topology with servers, VNFs, and connections

### Method 2: Using Command Line

```bash
cd /Users/apple/Desktop/project_Mtech/src/nfv_simulator

# Build first
make

# Run with GUI (Qtenv)
./NFVSimulation -f omnetpp.ini

# Or specify configuration
./NFVSimulation -f omnetpp.ini -c NFVSimulation
```

## GUI Features and Controls

### Main Window Components

1. **Network Canvas:**
   - Shows physical servers (white rectangles)
   - VNF modules (blue rectangles) below each server
   - SFC Manager (yellow rectangle) in center
   - Traffic Generator (green rectangle) at top
   - Colored links showing connections

2. **Color Coding:**
   - **Black links:** Server to VNF data flow
   - **Blue links:** VNF to Server data flow
   - **Red dashed links:** Control messages from SFC Manager
   - **Orange dashed links:** Control responses to SFC Manager
   - **Green links:** Traffic generation
   - **Purple links:** Traffic responses

3. **Server Visualization:**
   - **White background:** Normal server
   - **Yellow border:** Trusted server (can host high-security VNFs)
   - **Color intensity:** Indicates resource utilization
   - **Text labels:** Show server ID and status

### GUI Controls

#### Playback Controls

- **▶ Run:** Start/pause simulation
- **⏸ Pause:** Pause simulation
- **⏹ Stop:** Stop simulation
- **⏮ Step:** Execute one event
- **⏭ Fast:** Fast-forward mode
- **⏪ Back:** Step backward (if enabled)

#### Speed Control

- **Speed slider:** Adjust simulation speed (0.1x to 100x)
- **Real-time:** Match real-world time
- **As fast as possible:** Maximum speed

#### View Controls

- **Zoom In/Out:** Mouse wheel or zoom buttons
- **Pan:** Click and drag on canvas
- **Fit to Window:** Auto-adjust view
- **Inspect:** Click on modules to see details

### Inspecting Modules

1. **Click on any module** to open inspector window
2. **View parameters:** Configuration values
3. **View statistics:** Real-time metrics
4. **View messages:** Message queue and history
5. **View connections:** Gate connections

### Statistics Windows

1. **Open Statistics:**
   - View → Statistics
   - Or press F2

2. **Available Statistics:**
   - **PhysicalServer:**
     - CPU Utilization (%)
     - Packets Processed
     - Trust Status
   
   - **VNFModule:**
     - Processing Time (ms)
     - Packets Processed
     - VNF Type
   
   - **SFCManager:**
     - SFCs Scheduled
     - SFCs Rejected
     - Average Delay (ms)
     - Acceptance Rate (%)
   
   - **TrafficGenerator:**
     - Packets Generated
     - Generation Rate (packets/s)

3. **Plot Statistics:**
   - Right-click on statistic → Plot
   - Real-time graphs will appear

## Visual Indicators

### Server Status

- **Green:** Normal operation, low utilization
- **Yellow:** Medium utilization (50-75%)
- **Orange:** High utilization (75-90%)
- **Red:** Critical utilization (>90%)
- **Gray:** Offline or unavailable

### VNF Activity

- **Blue:** Active VNF processing packets
- **Light Blue:** Idle VNF waiting for packets
- **Pulsing:** Currently processing a packet

### Link Activity

- **Thick lines:** High traffic
- **Thin lines:** Low traffic
- **Animated:** Packets flowing through
- **Color intensity:** Bandwidth utilization

## Simulation Scenarios

### Basic Simulation

```bash
# Run default configuration
./NFVSimulation -f omnetpp.ini -c NFVSimulation
```

**Features:**
- 10 servers
- 100 SFCs
- 0.1 Hz arrival rate
- 1000s simulation time

### Large Network

```bash
# Run large network configuration
./NFVSimulation -f omnetpp.ini -c LargeNetwork
```

**Features:**
- 50 servers
- 500 SFCs
- Extended simulation time

### High Load

```bash
# Run high load configuration
./NFVSimulation -f omnetpp.ini -c HighLoad
```

**Features:**
- Increased arrival rate (0.5 Hz)
- Higher packet rate (50 Hz)
- Stress testing scenario

### Security-Focused

```bash
# Run security-focused configuration
./NFVSimulation -f omnetpp.ini -c SecurityFocused
```

**Features:**
- More trusted servers
- Security-aware scheduling
- Compliance monitoring

## Customizing Visualization

### Adjusting Display Parameters

Edit `omnetpp.ini`:

```ini
# Update display refresh rate
**.update-display-interval = 0.1s  # Update every 0.1 seconds

# Enable/disable visual updates
**.update-display = true

# GUI mode settings
cmdenv-express-mode = false  # Enable GUI
qtenv-default-config = true
```

### Changing Network Layout

Edit `NFVSimulation.ned`:

```ned
// Adjust server positions
server[numServers]: PhysicalServer {
    @display("p=100+($i%5)*200,150+($i/5)*150");
}

// Change canvas size
@display("bgb=1200,800");  // Width x Height
```

### Customizing Colors

Edit module `.ned` files:

```ned
// Server color
@display("b=60,40,rect,black,2,white,5");
// Format: b=width,height,shape,border_color,thickness,fill_color,radius

// Link color
@display("ls=red,2,solid");
// Format: ls=color,width,style (solid/dashed/dotted)
```

## Troubleshooting

### GUI Not Opening

**Problem:** Simulation runs but no GUI appears

**Solutions:**
1. Check Qt installation:
   ```bash
   qmake --version
   ```

2. Verify GUI mode in `omnetpp.ini`:
   ```ini
   cmdenv-express-mode = false
   ```

3. Try explicit GUI launch:
   ```bash
   ./NFVSimulation -f omnetpp.ini --qtenv
   ```

### Slow Performance

**Problem:** GUI is slow or laggy

**Solutions:**
1. Reduce update frequency:
   ```ini
   **.update-display-interval = 0.5s  # Update less frequently
   ```

2. Disable some visual features:
   ```ini
   **.update-display = false  # Disable for specific modules
   ```

3. Reduce network size for visualization

### Display Issues

**Problem:** Elements not visible or overlapping

**Solutions:**
1. Adjust canvas size in `NFVSimulation.ned`
2. Reposition modules using `@display("p=x,y")`
3. Use "Fit to Window" in GUI

### Build Errors

**Problem:** Compilation fails

**Solutions:**
1. Check OMNeT++ version (6.0+ recommended)
2. Verify INET framework installation
3. Check Makefile configuration
4. Clean and rebuild:
   ```bash
   make clean
   make
   ```

## Advanced Features

### Recording Simulation

```bash
# Record simulation for playback
./NFVSimulation -f omnetpp.ini --record-eventlog

# Playback recorded simulation
./NFVSimulation -f omnetpp.ini --playback-eventlog=eventlog.txt
```

### Exporting Statistics

1. Run simulation with statistics collection:
   ```ini
   **.vector-recording = true
   **.scalar-recording = true
   ```

2. Statistics saved to:
   - `results/scalars.sca` - Scalar statistics
   - `results/vectors.vec` - Vector statistics

3. Analyze with OMNeT++ Analysis Tool:
   ```bash
   opp_scavetool x results/*.sca results/*.vec -o results.csv
   ```

### Integration with Python

The simulation can be integrated with your Python framework:

1. Run simulation from Python:
   ```python
   import subprocess
   subprocess.run(["./NFVSimulation", "-f", "omnetpp.ini"])
   ```

2. Parse results:
   ```python
   import pandas as pd
   # Parse .sca and .vec files
   ```

## Tips for Best Visualization

1. **Start with small networks** (5-10 servers) for better visibility
2. **Use slow speed** (0.1x-1x) to observe behavior
3. **Enable statistics plots** for real-time metrics
4. **Use different colors** for different server types
5. **Record important runs** for later analysis
6. **Take screenshots** for presentations and papers

## Example Workflow

1. **Launch GUI:**
   ```bash
   cd src/nfv_simulator
   ./NFVSimulation -f omnetpp.ini
   ```

2. **Configure:**
   - Select "NFVSimulation" configuration
   - Set speed to 1x (real-time)

3. **Run:**
   - Click Run button
   - Observe network activity
   - Watch statistics update

4. **Inspect:**
   - Click on servers to see utilization
   - Click on SFC Manager to see scheduling decisions
   - View statistics plots

5. **Analyze:**
   - Check acceptance rates
   - Monitor delays
   - Observe resource utilization

## Screenshots for Paper

To create screenshots for your conference paper:

1. Run simulation in GUI mode
2. Pause at interesting moments
3. Arrange view for best visibility
4. Use GUI's screenshot feature or system screenshot
5. Annotate if needed

**Recommended screenshots:**
- Network topology overview
- High utilization scenario
- SFC scheduling in action
- Statistics dashboard
- Security-aware placement

## Next Steps

1. **Customize visualization** for your specific needs
2. **Add more visual indicators** (e.g., SFC paths, delays)
3. **Integrate with Python framework** for hybrid simulation
4. **Create video recordings** for presentations
5. **Export animations** for paper figures

## Support

For OMNeT++ specific issues:
- OMNeT++ Documentation: https://doc.omnetpp.org/
- OMNeT++ Forum: https://forum.omnetpp.org/
- INET Framework: https://inet.omnetpp.org/

For project-specific issues:
- Check project documentation
- Review code comments
- Contact project maintainers

