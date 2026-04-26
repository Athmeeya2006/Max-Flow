#!/bin/bash

#################################################
# Ford-Fulkerson Benchmark Runner
# Runs the C++ algorithm on all datasets
#################################################

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATASETS_DIR="$SCRIPT_DIR/../datasets"
CPP_SOURCE="$SCRIPT_DIR/ford_fulkerson.cpp"
CPP_EXE="$SCRIPT_DIR/ford_fulkerson.exe"
OUTPUT_FILE="$SCRIPT_DIR/output.txt"
METRICS_FILE="$SCRIPT_DIR/metrics.txt"

# Check if C++ source exists
if [ ! -f "$CPP_SOURCE" ]; then
    echo -e "${RED}Error: C++ source not found at $CPP_SOURCE${NC}"
    exit 1
fi

# Check if datasets directory exists
if [ ! -d "$DATASETS_DIR" ]; then
    echo -e "${RED}Error: Datasets directory not found at $DATASETS_DIR${NC}"
    exit 1
fi

# Compile C++ code
echo -e "${BLUE}Compiling Ford-Fulkerson...${NC}"
if g++ -std=c++17 -O2 -o "$CPP_EXE" "$CPP_SOURCE"; then
    echo -e "${GREEN}Compilation successful.${NC}"
else
    echo -e "${RED}Compilation failed.${NC}"
    exit 1
fi

# Initialize output files
echo "================================================================================" > "$OUTPUT_FILE"
echo "FORD-FULKERSON ALGORITHM - BENCHMARK RESULTS" >> "$OUTPUT_FILE"
echo "================================================================================" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"
echo "Run Date: $(date)" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

echo "================================================================================" > "$METRICS_FILE"
echo "FORD-FULKERSON ALGORITHM - PERFORMANCE METRICS" >> "$METRICS_FILE"
echo "================================================================================" >> "$METRICS_FILE"
echo "" >> "$METRICS_FILE"
printf "%-30s %-10s %-10s %-15s %-15s %-15s\n" "Dataset" "Nodes" "Edges" "Max Flow" "Runtime (ms)" "Memory (MB)" >> "$METRICS_FILE"
echo "--------------------------------------------------------------------------------" >> "$METRICS_FILE"

# Print header
echo -e "${BLUE}================================================================================${NC}"
echo -e "${BLUE}FORD-FULKERSON BENCHMARK SUITE${NC}"
echo -e "${BLUE}================================================================================${NC}"
echo ""

# Dataset categories
declare -a CATEGORIES=("DENSE" "SPARSE" "BIPARTITE" "GRID" "LONGPATH" "MULTISTAGE" "RANDOM_DAG")

total_tests=0
successful_tests=0
failed_tests=0

# Process each category
for category in "${CATEGORIES[@]}"; do
    echo -e "${YELLOW}Category: $category${NC}"
    echo "================================================================================" >> "$OUTPUT_FILE"
    echo "CATEGORY: $category" >> "$OUTPUT_FILE"
    echo "================================================================================" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
    
    # Find all datasets matching the category (handle spaces in path)
    found_datasets=0
    while IFS= read -r -d '' dataset; do
        found_datasets=1
        dataset_name=$(basename "$dataset")
        total_tests=$((total_tests + 1))
        
        echo -e "  ${GREEN}Testing: $dataset_name${NC}"
        
        # Read graph dimensions from first line
        read nodes edges < "$dataset"
        
        echo "Dataset: $dataset_name" >> "$OUTPUT_FILE"
        echo "  Nodes: $nodes, Edges: $edges" >> "$OUTPUT_FILE"
        
        # Create temporary files for output
        tmp_stdout=$(mktemp)
        tmp_stderr=$(mktemp)
        tmp_time=$(mktemp)
        
        # Run the C++ algorithm with /usr/bin/time to capture memory
        # Note: Using timeout to prevent infinite loops on very large graphs if any
        if /usr/bin/time -f "MAXRSS:%M" -o "$tmp_time" timeout 60s "$CPP_EXE" < "$dataset" > "$tmp_stdout" 2> "$tmp_stderr"; then
            # Extract results from stdout
            max_flow=$(grep "Maximum Flow:" "$tmp_stdout" | awk '{print $NF}')
            
            # Extract metrics from stderr
            runtime_ms=$(grep "Execution Time:" "$tmp_stderr" | awk '{print $3}')
            
            # Try to get memory from C++ stderr first (if implemented), fallback to /usr/bin/time
            if grep -q "Memory Usage:" "$tmp_stderr"; then
                memory_mb=$(grep "Memory Usage:" "$tmp_stderr" | awk '{print $3}')
            else
                # Get from /usr/bin/time (in KB, convert to MB)
                memory_kb=$(grep "MAXRSS:" "$tmp_time" | cut -d':' -f2)
                memory_mb=$(echo "scale=2; $memory_kb / 1024" | bc 2>/dev/null || echo "0.00")
            fi
            
            echo "  Maximum Flow: $max_flow" >> "$OUTPUT_FILE"
            echo "  Runtime: ${runtime_ms} ms" >> "$OUTPUT_FILE"
            echo "  Memory: ${memory_mb} MB" >> "$OUTPUT_FILE"
            echo "  Status: SUCCESS" >> "$OUTPUT_FILE"
            echo "" >> "$OUTPUT_FILE"
            
            # Add to metrics file
            printf "%-30s %-10s %-10s %-15s %-15s %-15s\n" \
                "$dataset_name" "$nodes" "$edges" "$max_flow" "$runtime_ms" "$memory_mb" >> "$METRICS_FILE"
            
            echo -e "    ${GREEN}✓${NC} Max Flow: $max_flow, Runtime: ${runtime_ms}ms, Memory: ${memory_mb}MB"
            successful_tests=$((successful_tests + 1))
        else
            exit_code=$?
            echo "  Status: FAILED (Exit Code: $exit_code)" >> "$OUTPUT_FILE"
            echo "" >> "$OUTPUT_FILE"
            
            status_msg="FAILED"
            if [ $exit_code -eq 124 ]; then
                status_msg="TIMEOUT"
            fi
            
            printf "%-30s %-10s %-10s %-15s %-15s %-15s\n" \
                "$dataset_name" "$nodes" "$edges" "$status_msg" "$status_msg" "$status_msg" >> "$METRICS_FILE"
            
            echo -e "    ${RED}✗${NC} $status_msg"
            failed_tests=$((failed_tests + 1))
        fi
        
        # Cleanup temporary files
        rm -f "$tmp_stdout" "$tmp_stderr" "$tmp_time"
    done < <(find "$DATASETS_DIR" -maxdepth 1 -name "${category}_*.txt" -type f -print0 2>/dev/null | sort -z)
    
    if [ $found_datasets -eq 0 ]; then
        echo -e "  ${RED}No datasets found for category $category${NC}"
        echo "No datasets found" >> "$OUTPUT_FILE"
    fi
    echo "" >> "$OUTPUT_FILE"
    echo ""
done

# Write summary
echo "================================================================================" >> "$OUTPUT_FILE"
echo "SUMMARY" >> "$OUTPUT_FILE"
echo "================================================================================" >> "$OUTPUT_FILE"
echo "Total Tests: $total_tests" >> "$OUTPUT_FILE"
echo "Successful: $successful_tests" >> "$OUTPUT_FILE"
echo "Failed: $failed_tests" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

echo "" >> "$METRICS_FILE"
echo "================================================================================" >> "$METRICS_FILE"
echo "SUMMARY" >> "$METRICS_FILE"
echo "================================================================================" >> "$METRICS_FILE"
echo "Total Tests: $total_tests" >> "$METRICS_FILE"
echo "Successful: $successful_tests" >> "$METRICS_FILE"
echo "Failed: $failed_tests" >> "$METRICS_FILE"

# Print summary
echo -e "${BLUE}================================================================================${NC}"
echo -e "${BLUE}BENCHMARK COMPLETE${NC}"
echo -e "${BLUE}================================================================================${NC}"
echo ""
echo -e "Total Tests:   $total_tests"
echo -e "Successful:    ${GREEN}$successful_tests${NC}"
echo -e "Failed:        ${RED}$failed_tests${NC}"
echo ""
echo -e "Results saved to:  ${GREEN}$OUTPUT_FILE${NC}"
echo -e "Metrics saved to:  ${GREEN}$METRICS_FILE${NC}"
echo ""
