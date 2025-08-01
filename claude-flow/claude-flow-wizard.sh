#!/bin/bash

# Claude-Flow Setup Wizard
# Enterprise-grade AI agent orchestration setup and configuration
# Version: 2.0.0-alpha.77 Compatible

set -e

# Colors and formatting
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color
BOLD='\033[1m'

# Configuration variables
CLAUDE_FLOW_DIR="/home/tabs/Documents/reCONTACT/claude-flow"
CONFIG_DIR="$HOME/.claude-flow"
WIZARD_STATE_FILE="$CONFIG_DIR/wizard-state.json"

# System requirements
MIN_RAM_GB=8
MIN_DISK_GB=10
REQUIRED_NODE_VERSION="20"

print_header() {
    clear
    echo -e "${PURPLE}${BOLD}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                  CLAUDE-FLOW SETUP WIZARD                   ║"
    echo "║              Enterprise AI Agent Orchestration              ║"
    echo "║                    Version 2.0.0-alpha.77                   ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo
}

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${CYAN}${BOLD}[STEP $1]${NC} $2"
}

# Create config directory
create_config_dir() {
    mkdir -p "$CONFIG_DIR"
    touch "$WIZARD_STATE_FILE"
}

# System compatibility check
check_system_requirements() {
    log_step "1" "Checking System Requirements"
    
    # Check OS
    if [[ "$OSTYPE" != "linux-gnu"* ]]; then
        log_warning "This wizard is optimized for Linux. Proceeding with caution."
    fi
    
    # Check RAM
    TOTAL_RAM_KB=$(grep MemTotal /proc/meminfo | awk '{print $2}')
    TOTAL_RAM_GB=$((TOTAL_RAM_KB / 1024 / 1024))
    
    if [ $TOTAL_RAM_GB -lt $MIN_RAM_GB ]; then
        log_error "Insufficient RAM: ${TOTAL_RAM_GB}GB (minimum ${MIN_RAM_GB}GB required)"
        exit 1
    else
        log_success "RAM: ${TOTAL_RAM_GB}GB ✓"
    fi
    
    # Check disk space
    AVAILABLE_DISK_GB=$(df -BG "$HOME" | awk 'NR==2 {print $4}' | sed 's/G//')
    
    if [ $AVAILABLE_DISK_GB -lt $MIN_DISK_GB ]; then
        log_error "Insufficient disk space: ${AVAILABLE_DISK_GB}GB (minimum ${MIN_DISK_GB}GB required)"
        exit 1
    else
        log_success "Disk Space: ${AVAILABLE_DISK_GB}GB available ✓"
    fi
    
    # Check Node.js
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version | sed 's/v//' | cut -d. -f1)
        if [ $NODE_VERSION -ge $REQUIRED_NODE_VERSION ]; then
            log_success "Node.js: v$(node --version | sed 's/v//') ✓"
        else
            log_error "Node.js version too old: v$(node --version | sed 's/v//') (minimum v${REQUIRED_NODE_VERSION} required)"
            exit 1
        fi
    else
        log_error "Node.js not found. Please install Node.js v${REQUIRED_NODE_VERSION}+ first."
        exit 1
    fi
    
    echo
}

# Configuration selection menu
select_configuration() {
    log_step "2" "Configuration Selection"
    
    echo "Choose your setup profile:"
    echo "1) Quick Start (Basic swarm, minimal features)"
    echo "2) Developer (Full features, moderate complexity)" 
    echo "3) Enterprise (Advanced features, maximum performance)"
    echo "4) Custom (Manual configuration)"
    echo
    
    while true; do
        read -p "Select option (1-4): " choice
        case $choice in
            1) SETUP_PROFILE="quick"; break;;
            2) SETUP_PROFILE="developer"; break;;
            3) SETUP_PROFILE="enterprise"; break;;
            4) SETUP_PROFILE="custom"; break;;
            *) echo "Invalid option. Please select 1-4.";;
        esac
    done
    
    log_info "Selected profile: $SETUP_PROFILE"
    echo
}

# Configure swarm topology
configure_swarm() {
    log_step "3" "Swarm Configuration"
    
    case $SETUP_PROFILE in
        "quick")
            TOPOLOGY="ring"
            MAX_AGENTS=3
            STRATEGY="balanced"
            ;;
        "developer") 
            TOPOLOGY="mesh"
            MAX_AGENTS=5
            STRATEGY="adaptive"
            ;;
        "enterprise")
            TOPOLOGY="mesh"
            MAX_AGENTS=8
            STRATEGY="adaptive"
            ;;
        "custom")
            echo "Available topologies:"
            echo "1) Ring (Simple, low resource)"
            echo "2) Star (Centralized coordination)"
            echo "3) Mesh (Maximum connectivity)"
            echo "4) Hierarchical (Structured layers)"
            
            while true; do
                read -p "Select topology (1-4): " topo_choice
                case $topo_choice in
                    1) TOPOLOGY="ring"; break;;
                    2) TOPOLOGY="star"; break;;
                    3) TOPOLOGY="mesh"; break;;
                    4) TOPOLOGY="hierarchical"; break;;
                    *) echo "Invalid option. Please select 1-4.";;
                esac
            done
            
            while true; do
                read -p "Maximum agents (2-20): " MAX_AGENTS
                if [[ $MAX_AGENTS =~ ^[0-9]+$ ]] && [ $MAX_AGENTS -ge 2 ] && [ $MAX_AGENTS -le 20 ]; then
                    break
                else
                    echo "Please enter a number between 2 and 20."
                fi
            done
            ;;
    esac
    
    log_success "Swarm Configuration:"
    log_info "  Topology: $TOPOLOGY"
    log_info "  Max Agents: $MAX_AGENTS"
    log_info "  Strategy: $STRATEGY"
    echo
}

# Memory system configuration
configure_memory() {
    log_step "4" "Memory System Configuration"
    
    echo "Available memory systems:"
    echo "1) SQLite (Local, fast)"
    echo "2) Graphiti (Knowledge graph, advanced)"
    echo "3) Both (Recommended for enterprise)"
    
    while true; do
        read -p "Select memory system (1-3): " mem_choice
        case $mem_choice in
            1) MEMORY_SYSTEM="sqlite"; break;;
            2) MEMORY_SYSTEM="graphiti"; break;;
            3) MEMORY_SYSTEM="both"; break;;
            *) echo "Invalid option. Please select 1-3.";;
        esac
    done
    
    if [[ $MEMORY_SYSTEM == "graphiti" || $MEMORY_SYSTEM == "both" ]]; then
        echo
        echo "Graphiti requires additional configuration:"
        read -p "Graphiti database URL (press Enter for default): " GRAPHITI_URL
        GRAPHITI_URL=${GRAPHITI_URL:-"sqlite:///claude-flow-graphiti.db"}
    fi
    
    log_success "Memory system configured: $MEMORY_SYSTEM"
    echo
}

# MCP Integration
configure_mcp() {
    log_step "5" "MCP Integration Setup"
    
    MCP_CONFIG_PATH="$HOME/.claude/global-mcp-config.json"
    
    if [ -f "$MCP_CONFIG_PATH" ]; then
        log_success "Found existing MCP configuration with $(jq -r '.mcpServers | length' "$MCP_CONFIG_PATH") servers"
        
        read -p "Use existing MCP configuration? (y/n): " use_existing
        if [[ $use_existing =~ ^[Yy]$ ]]; then
            ENABLE_MCP=true
            MCP_SERVERS=$(jq -r '.mcpServers | length' "$MCP_CONFIG_PATH")
        else
            ENABLE_MCP=false
        fi
    else
        log_warning "No MCP configuration found"
        read -p "Skip MCP integration for now? (y/n): " skip_mcp
        if [[ $skip_mcp =~ ^[Yy]$ ]]; then
            ENABLE_MCP=false
        else
            log_info "Please set up MCP servers first using: source ~/.claude/enable-mcp.sh"
            exit 1
        fi
    fi
    
    echo
}

# Advanced features configuration
configure_advanced_features() {
    log_step "6" "Advanced Features Configuration"
    
    if [[ $SETUP_PROFILE == "enterprise" || $SETUP_PROFILE == "custom" ]]; then
        echo "Available advanced features:"
        echo "1) Neural network training"
        echo "2) Performance monitoring"
        echo "3) Automated workflows"
        echo "4) Load balancing"
        echo "5) All features"
        
        while true; do
            read -p "Select features (1-5): " feature_choice
            case $feature_choice in
                1) FEATURES="neural"; break;;
                2) FEATURES="monitoring"; break;;
                3) FEATURES="workflows"; break;;
                4) FEATURES="balancing"; break;;
                5) FEATURES="all"; break;;
                *) echo "Invalid option. Please select 1-5.";;
            esac
        done
    else
        FEATURES="basic"
    fi
    
    log_success "Advanced features: $FEATURES"
    echo
}

# Initialize claude-flow
initialize_claude_flow() {
    log_step "7" "Initializing Claude-Flow"
    
    cd "$CLAUDE_FLOW_DIR"
    
    # Initialize swarm
    log_info "Initializing swarm..."
    ./bin/claude-flow.js swarm init \
        --topology "$TOPOLOGY" \
        --max-agents "$MAX_AGENTS" \
        --strategy "$STRATEGY" || {
        log_error "Failed to initialize swarm"
        exit 1
    }
    
    log_success "Swarm initialized successfully"
    
    # Configure memory
    if [[ $MEMORY_SYSTEM == "sqlite" || $MEMORY_SYSTEM == "both" ]]; then
        log_info "Setting up SQLite memory..."
        ./bin/claude-flow.js memory usage --action store --key "system_init" --value "$(date)"
    fi
    
    if [[ $MEMORY_SYSTEM == "graphiti" || $MEMORY_SYSTEM == "both" ]]; then
        log_info "Setting up Graphiti memory..."
        # Add Graphiti initialization here when available
    fi
    
    echo
}

# Spawn initial agents
spawn_agents() {
    log_step "8" "Spawning Initial Agents"
    
    cd "$CLAUDE_FLOW_DIR"
    
    # Always spawn coordinator
    log_info "Spawning coordinator agent..."
    ./bin/claude-flow.js agent spawn coordinator --name "main-coordinator"
    
    # Spawn additional agents based on profile
    case $SETUP_PROFILE in
        "quick")
            ./bin/claude-flow.js agent spawn researcher --name "quick-researcher"
            ;;
        "developer"|"enterprise")
            ./bin/claude-flow.js agent spawn researcher --name "lead-researcher"
            ./bin/claude-flow.js agent spawn coder --name "primary-coder" 
            ./bin/claude-flow.js agent spawn analyst --name "data-analyst"
            
            if [[ $SETUP_PROFILE == "enterprise" ]]; then
                ./bin/claude-flow.js agent spawn architect --name "system-architect"
                ./bin/claude-flow.js agent spawn optimizer --name "performance-optimizer"
            fi
            ;;
        "custom")
            echo "Available agent types:"
            echo "coordinator, researcher, coder, analyst, architect, tester, reviewer, optimizer, documenter, monitor"
            read -p "Enter agent types to spawn (space-separated): " agent_types
            
            for agent_type in $agent_types; do
                ./bin/claude-flow.js agent spawn "$agent_type" --name "${agent_type}-001"
            done
            ;;
    esac
    
    log_success "Agents spawned successfully"
    echo
}

# Configure advanced features
setup_advanced_features() {
    log_step "9" "Setting Up Advanced Features"
    
    cd "$CLAUDE_FLOW_DIR"
    
    case $FEATURES in
        "neural"|"all")
            log_info "Configuring neural network training..."
            ./bin/claude-flow.js neural train --pattern coordination --epochs 10
            ;;
        "monitoring"|"all")
            log_info "Setting up performance monitoring..."
            ./bin/claude-flow.js swarm monitor --interval 5 &
            MONITOR_PID=$!
            echo $MONITOR_PID > "$CONFIG_DIR/monitor.pid"
            ;;
        "workflows"|"all")
            log_info "Creating default workflows..."
            ./bin/claude-flow.js workflow create --name "development" --steps '["analysis", "coding", "testing"]'
            ;;
    esac
    
    if [[ $FEATURES == "all" ]]; then
        log_info "Enabling load balancing..."
        ./bin/claude-flow.js load balance --strategy adaptive
    fi
    
    echo
}

# Create startup script
create_startup_script() {
    log_step "10" "Creating Startup Script"
    
    cat > "$CONFIG_DIR/start-claude-flow.sh" << EOF
#!/bin/bash
# Claude-Flow Startup Script
# Generated by Claude-Flow Setup Wizard

cd "$CLAUDE_FLOW_DIR"

echo "Starting Claude-Flow System..."

# Check if swarm is running
if ! ./bin/claude-flow.js swarm status &>/dev/null; then
    echo "Initializing swarm..."
    ./bin/claude-flow.js swarm init --topology $TOPOLOGY --max-agents $MAX_AGENTS --strategy $STRATEGY
fi

# Start monitoring if enabled
if [[ "$FEATURES" == "monitoring" || "$FEATURES" == "all" ]]; then
    if [ ! -f "$CONFIG_DIR/monitor.pid" ] || ! ps -p \$(cat "$CONFIG_DIR/monitor.pid") > /dev/null 2>&1; then
        echo "Starting performance monitor..."
        ./bin/claude-flow.js swarm monitor --interval 5 &
        echo \$! > "$CONFIG_DIR/monitor.pid"
    fi
fi

echo "Claude-Flow system is ready!"
echo "Use: ./bin/claude-flow.js --help for available commands"
EOF
    
    chmod +x "$CONFIG_DIR/start-claude-flow.sh"
    
    log_success "Startup script created: $CONFIG_DIR/start-claude-flow.sh"
    echo
}

# Save configuration
save_configuration() {
    cat > "$WIZARD_STATE_FILE" << EOF
{
    "setup_profile": "$SETUP_PROFILE",
    "topology": "$TOPOLOGY",
    "max_agents": $MAX_AGENTS,
    "strategy": "$STRATEGY",
    "memory_system": "$MEMORY_SYSTEM",
    "mcp_enabled": $ENABLE_MCP,
    "features": "$FEATURES",
    "setup_date": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "version": "2.0.0-alpha.77"
}
EOF
    
    log_success "Configuration saved to: $WIZARD_STATE_FILE"
}

# Final summary and next steps
show_summary() {
    log_step "11" "Setup Complete!"
    
    echo -e "${GREEN}${BOLD}╔═══════════════════════════════════════════════════════════════╗"
    echo -e "║                    SETUP SUCCESSFUL!                         ║"
    echo -e "╚═══════════════════════════════════════════════════════════════╝${NC}"
    echo
    
    echo -e "${CYAN}Configuration Summary:${NC}"
    echo "  Profile: $SETUP_PROFILE"
    echo "  Topology: $TOPOLOGY"
    echo "  Max Agents: $MAX_AGENTS"
    echo "  Memory: $MEMORY_SYSTEM"
    echo "  Features: $FEATURES"
    echo
    
    echo -e "${CYAN}Quick Start Commands:${NC}"
    echo "  Start System:     $CONFIG_DIR/start-claude-flow.sh"
    echo "  Check Status:     cd $CLAUDE_FLOW_DIR && ./bin/claude-flow.js swarm status"
    echo "  Run Task:         cd $CLAUDE_FLOW_DIR && ./bin/claude-flow.js task orchestrate \"your task\""
    echo "  View Agents:      cd $CLAUDE_FLOW_DIR && ./bin/claude-flow.js agent list"
    echo
    
    echo -e "${CYAN}Advanced Usage:${NC}"
    echo "  SPARC Mode:       cd $CLAUDE_FLOW_DIR && ./bin/claude-flow.js sparc mode dev --task-description \"build X\""
    echo "  Performance:      cd $CLAUDE_FLOW_DIR && ./bin/claude-flow.js performance report"
    echo "  Neural Training:  cd $CLAUDE_FLOW_DIR && ./bin/claude-flow.js neural train --pattern coordination"
    echo
    
    echo -e "${YELLOW}Next Steps:${NC}"
    echo "1. Test your setup: $CONFIG_DIR/start-claude-flow.sh"
    echo "2. Read the documentation: $CLAUDE_FLOW_DIR/README.md"
    echo "3. Join the community: https://github.com/ruvnet/claude-code-flow"
    echo
    
    read -p "Press Enter to continue..."
}

# Main execution flow
main() {
    print_header
    create_config_dir
    check_system_requirements
    select_configuration
    configure_swarm
    configure_memory
    configure_mcp
    configure_advanced_features
    initialize_claude_flow
    spawn_agents
    setup_advanced_features
    create_startup_script
    save_configuration
    show_summary
    
    log_success "Claude-Flow setup wizard completed successfully!"
}

# Handle interrupts
trap 'echo -e "\n${RED}Setup interrupted by user${NC}"; exit 1' INT

# Run main function
main "$@"