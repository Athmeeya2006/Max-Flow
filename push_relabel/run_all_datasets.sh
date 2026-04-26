#!/bin/bash

#################################################
# Push-Relabel Algorithm Benchmark Runner
# Compiles and runs the C++ algorithm on all datasets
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
CPP_SOURCE_STD="$SCRIPT_DIR/push_relabel.cpp"
CPP_SOURCE_GAP="$SCRIPT_DIR/push_relabel_gap.cpp"
BINARY_STD="$SCRIPT_DIR/push_relabel.exe"
BINARY_GAP="$SCRIPT_DIR/push_relabel_gap.exe"
OUTPUT_FILE="$SCRIPT_DIR/output.txt"
METRICS_FILE="$SCRIPT_DIR/metrics.txt"

# Check if datasets directory exists
if [ ! -d "$DATASETS_DIR" ]; then
    echo -e "${RED}Error: Datasets directory not found at $DATASETS_DIR${NC}"
    exit 1
fi

# Compile Standard Implementation
echo -e "${BLUE}Compiling Standard C++ Push-Relabel implementation...${NC}"
if [ -f "$CPP_SOURCE_STD" ]; then
    if ! g++ -std=c++17 -O2 -pipe -static -s -o "$BINARY_STD" "$CPP_SOURCE_STD"; then
        echo -e "${RED}Error: Standard compilation failed.${NC}"
        exit 1
    fi
    echo -e "${GREEN}Standard compilation successful.${NC}"
else
    echo -e "${RED}Error: Standard source not found at $CPP_SOURCE_STD${NC}"
    exit 1
fi

# Compile Gap Heuristic Implementation
echo -e "${BLUE}Compiling Gap Heuristic C++ Push-Relabel implementation...${NC}"
if [ -f "$CPP_SOURCE_GAP" ]; then
    if ! g++ -std=c++17 -O2 -pipe -static -s -o "$BINARY_GAP" "$CPP_SOURCE_GAP"; then
        echo -e "${RED}Error: Gap Heuristic compilation failed.${NC}"
        exit 1
    fi
    echo -e "${GREEN}Gap Heuristic compilation successful.${NC}"
else
    echo -e "${RED}Error: Gap Heuristic source not found at $CPP_SOURCE_GAP${NC}"
    exit 1
fi
echo ""

# Initialize output files
echo "================================================================================" > "$OUTPUT_FILE"
echo "PUSH-RELABEL ALGORITHM - BENCHMARK RESULTS" >> "$OUTPUT_FILE"
echo "================================================================================" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"
echo "Run Date: $(date)" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

echo "================================================================================" > "$METRICS_FILE"
echo "PUSH-RELABEL ALGORITHM - PERFORMANCE METRICS" >> "$METRICS_FILE"
echo "================================================================================" >> "$METRICS_FILE"
echo "" >> "$METRICS_FILE"
printf "%-30s %-10s %-10s %-15s %-15s %-15s %-15s\n" "Dataset" "Nodes" "Edges" "Max Flow" "Standard(ms)" "Gap(ms)" "Speedup" >> "$METRICS_FILE"
echo "------------------------------------------------------------------------------------------------------------------------" >> "$METRICS_FILE"

# Print header
echo -e "${BLUE}================================================================================${NC}"
echo -e "${BLUE}PUSH-RELABEL ALGORITHM BENCHMARK SUITE (Standard vs Gap Heuristic)${NC}"
echo -e "${BLUE}================================================================================${NC}"
echo ""

# Dataset categories
declare -a CATEGORIES=("DENSE" "SPARSE" "BIPARTITE" "GRID" "LONGPATH" "MULTISTAGE" "RANDOM_DAG" "LARGE")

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
        
        # --- Run Standard ---
        std_time="N/A"
        max_flow="N/A"
        std_success=false
        
        if /usr/bin/time -f "MAXRSS:%M" -o "$tmp_time" "$BINARY_STD" < "$dataset" > "$tmp_stdout" 2> "$tmp_stderr"; then
            max_flow=$(grep "Maximum Flow:" "$tmp_stdout" | awk '{print $NF}')
            std_time=$(grep "Execution Time:" "$tmp_stderr" | awk '{print $3}')
            std_success=true
            echo "  Standard Runtime: ${std_time} ms" >> "$OUTPUT_FILE"
        else
            echo "  Standard Status: FAILED" >> "$OUTPUT_FILE"
        fi

        # --- Run Gap Heuristic ---
        gap_time="N/A"
        gap_success=false
        
        if /usr/bin/time -f "MAXRSS:%M" -o "$tmp_time" "$BINARY_GAP" < "$dataset" > "$tmp_stdout" 2> "$tmp_stderr"; then
            # Verify max flow matches if standard succeeded
            g_max_flow=$(grep "Maximum Flow:" "$tmp_stdout" | awk '{print $NF}')
            gap_time=$(grep "Execution Time:" "$tmp_stderr" | awk '{print $3}')
            gap_success=true
            echo "  Gap Runtime: ${gap_time} ms" >> "$OUTPUT_FILE"
            
            if [ "$std_success" = true ] && [ "$max_flow" != "$g_max_flow" ]; then
                echo -e "    ${RED}Warning: Flow mismatch! Standard: $max_flow, Gap: $g_max_flow${NC}"
                echo "  Warning: Flow mismatch! Standard: $max_flow, Gap: $g_max_flow" >> "$OUTPUT_FILE"
            fi
        else
            echo "  Gap Status: FAILED" >> "$OUTPUT_FILE"
        fi
        
        echo "" >> "$OUTPUT_FILE"
        
        # Calculate Speedup
        speedup="N/A"
        if [ "$std_success" = true ] && [ "$gap_success" = true ]; then
            speedup=$(echo "scale=2; $std_time / $gap_time" | bc 2>/dev/null || echo "N/A")
            echo -e "    ${GREEN}✓${NC} Flow: $max_flow | Standard: ${std_time}ms | Gap: ${gap_time}ms | Speedup: ${speedup}x"
            successful_tests=$((successful_tests + 1))
            
            # Add to metrics file
            printf "%-30s %-10s %-10s %-15s %-15s %-15s %-15s\n" \
                "$dataset_name" "$nodes" "$edges" "$max_flow" "$std_time" "$gap_time" "$speedup" >> "$METRICS_FILE"
        else
            echo -e "    ${RED}✗${NC} FAILED (Standard: $std_success, Gap: $gap_success)"
            failed_tests=$((failed_tests + 1))
            
            printf "%-30s %-10s %-10s %-15s %-15s %-15s %-15s\n" \
                "$dataset_name" "$nodes" "$edges" "FAILED" "$std_time" "$gap_time" "N/A" >> "$METRICS_FILE"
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
