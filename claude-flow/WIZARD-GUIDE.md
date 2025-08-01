# Claude-Flow Setup Wizard Guide

## Overview

The Claude-Flow Setup Wizard is a comprehensive, interactive tool that guides you through setting up enterprise-grade AI agent orchestration from basic to advanced configurations.

## Features

### 🎯 **Smart Configuration Profiles**
- **Quick Start**: Basic swarm, minimal setup (Ring topology, 3 agents)
- **Developer**: Full features, moderate complexity (Mesh topology, 5 agents)  
- **Enterprise**: Advanced features, maximum performance (Mesh topology, 8 agents)
- **Custom**: Manual configuration for specific needs

### 🔧 **System Compatibility**
- Automatic system requirements checking
- RAM, disk space, and Node.js version validation
- Linux optimization with cross-platform support

### 🕸️ **Swarm Orchestration**
- **Topologies**: Ring, Star, Mesh, Hierarchical
- **Agent Types**: Coordinator, Researcher, Coder, Analyst, Architect, Optimizer
- **Strategies**: Balanced, Adaptive, Specialized

### 🧠 **Memory Systems**
- **SQLite**: Local, fast persistence
- **Graphiti**: Knowledge graph integration (your existing setup)
- **Both**: Dual-memory architecture for maximum capability

### 🔌 **MCP Integration**
- Automatic detection of your 37 MCP servers
- Seamless integration with existing `~/.claude/global-mcp-config.json`
- Optional skip for standalone operation

### ⚡ **Advanced Features**
- Neural network training with coordination patterns
- Real-time performance monitoring
- Automated workflow creation
- Load balancing optimization
- SPARC development mode integration

## Quick Start

```bash
cd /home/tabs/Documents/reCONTACT/claude-flow
./claude-flow-wizard.sh
```

## Wizard Flow

### Step 1: System Requirements Check
- Validates 8GB+ RAM (you have 62GB ✓)
- Confirms 10GB+ disk space (you have 929GB ✓)
- Verifies Node.js v20+ installation

### Step 2: Configuration Selection
Choose your path:
1. **Quick Start** → Ring topology, 3 agents, basic features
2. **Developer** → Mesh topology, 5 agents, full features  
3. **Enterprise** → Mesh topology, 8 agents, all advanced features
4. **Custom** → Manual selection of all options

### Step 3: Swarm Configuration
- Topology selection (Ring/Star/Mesh/Hierarchical)
- Maximum agent count (2-20)
- Distribution strategy (Balanced/Adaptive/Specialized)

### Step 4: Memory System Setup
- SQLite for fast local persistence
- Graphiti for knowledge graph capabilities
- Both systems for dual-architecture

### Step 5: MCP Integration
- Detects your existing MCP configuration
- 37 servers including docker, github, desktop-commander, etc.
- Optional integration or standalone mode

### Step 6: Advanced Features
Enterprise features:
- **Neural Training**: Coordination pattern learning
- **Performance Monitoring**: Real-time metrics and bottleneck analysis
- **Automated Workflows**: SPARC mode integration
- **Load Balancing**: Adaptive agent distribution

### Step 7-10: System Initialization
- Swarm initialization with selected topology
- Memory system configuration
- Agent spawning (coordinator + specialized agents)
- Advanced feature setup

### Step 11: Startup Script Creation
Generates `~/.claude-flow/start-claude-flow.sh` for easy system startup

## Post-Setup Usage

### Immediate Commands
```bash
# Start the system
~/.claude-flow/start-claude-flow.sh

# Check status
cd /home/tabs/Documents/reCONTACT/claude-flow
./bin/claude-flow.js swarm status

# Run a task
./bin/claude-flow.js task orchestrate "analyze project structure"

# View active agents
./bin/claude-flow.js agent list
```

### Advanced Operations
```bash
# SPARC Development Mode
./bin/claude-flow.js sparc mode dev --task-description "build authentication system"

# Performance Analysis  
./bin/claude-flow.js performance report --format detailed
./bin/claude-flow.js bottleneck analyze --component swarm

# Neural Network Training
./bin/claude-flow.js neural train --pattern coordination --epochs 50

# Memory Operations
./bin/claude-flow.js memory usage --action store --key "project_data" --value "..."
./bin/claude-flow.js memory search --pattern "database schema"
```

## Configuration Persistence

The wizard creates:
- `~/.claude-flow/wizard-state.json` - Configuration backup
- `~/.claude-flow/start-claude-flow.sh` - Startup script  
- `~/.claude-flow/monitor.pid` - Performance monitor process

## Integration with Your Environment

### Existing MCP Servers (37 detected)
- **System**: docker, github, desktop-commander
- **AI**: sequentialthinking, ai-collaboration-hub  
- **Web**: puppeteer, browser-tools
- **Data**: notionApi, supabase, quick-data

### Memory Integration
- **Graphiti**: Your existing knowledge graph system
- **SQLite**: New fast caching layer
- **Dual Architecture**: Best of both worlds

### Resource Optimization
- **62GB RAM**: Optimal for 8+ agent mesh topology
- **929GB Storage**: Ample space for all features
- **Linux Environment**: Maximum performance

## Troubleshooting

### Common Issues
1. **Permission Denied**: Run `chmod +x claude-flow-wizard.sh`
2. **MCP Not Found**: Source `~/.claude/enable-mcp.sh` first
3. **Node Version**: Update to Node.js v20+
4. **Memory Issues**: Ensure Graphiti database is accessible

### Recovery Commands  
```bash
# Reset configuration
rm -rf ~/.claude-flow
./claude-flow-wizard.sh

# View logs
./bin/claude-flow.js swarm status --verbose
./bin/claude-flow.js diagnostic --detailed

# Restart system
pkill -f claude-flow
~/.claude-flow/start-claude-flow.sh
```

## Next Steps After Setup

1. **Test Basic Functionality**: Run sample tasks
2. **Explore SPARC Mode**: Advanced development workflows  
3. **Configure Integrations**: Connect with your 37 MCP servers
4. **Monitor Performance**: Use built-in analytics
5. **Scale Operations**: Add more agents as needed

The wizard creates a production-ready claude-flow environment optimized for your specific system configuration and requirements.