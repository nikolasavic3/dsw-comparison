#!/usr/bin/env python3
"""Generate performance plots from benchmark results."""
import json, os
import matplotlib.pyplot as plt
import numpy as np

def load_results(fn):
    with open(fn) as f: return json.load(f)

def plot_all(results, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    
    # Organize data
    ops = {}
    for r in results:
        op = r['operation']
        if op not in ops: ops[op] = {'reference': {'sizes': [], 'times': [], 'mem': [], 'ops': []}, 
                                      'array': {'sizes': [], 'times': [], 'mem': [], 'ops': []}}
        tt = r['tree_type']
        ops[op][tt]['sizes'].append(r['dataset_size'])
        ops[op][tt]['times'].append(r['time_seconds'])
        ops[op][tt]['mem'].append(r['memory_bytes']/1024)
        ops[op][tt]['ops'].append(r['operations_per_second'])
    
    # Time comparison plots
    for op, data in ops.items():
        fig, ax = plt.subplots(figsize=(10, 6))
        for tt, col, mk in [('reference', '#1f77b4', 'o'), ('array', '#2ca02c', 's')]:
            idx = np.argsort(data[tt]['sizes'])
            sizes = [data[tt]['sizes'][i] for i in idx]
            times = [data[tt]['times'][i] for i in idx]
            ax.plot(sizes, times, f'{mk}-', label=f'{tt.title()}-based', color=col, linewidth=2, markersize=8)
        ax.set_xlabel('Dataset Size', fontsize=12)
        ax.set_ylabel('Time (seconds)', fontsize=12)
        ax.set_title(f'{op.replace("_"," ").title()} - Time Comparison', fontsize=14)
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, f'{op}_time.png'), dpi=150)
        plt.close()
        print(f"Saved: {op}_time.png")
    
    # Memory comparison plots
    for op, data in ops.items():
        fig, ax = plt.subplots(figsize=(10, 6))
        for tt, col, mk in [('reference', '#1f77b4', 'o'), ('array', '#2ca02c', 's')]:
            idx = np.argsort(data[tt]['sizes'])
            sizes = [data[tt]['sizes'][i] for i in idx]
            mems = [data[tt]['mem'][i] for i in idx]
            ax.plot(sizes, mems, f'{mk}-', label=f'{tt.title()}-based', color=col, linewidth=2, markersize=8)
        ax.set_xlabel('Dataset Size', fontsize=12)
        ax.set_ylabel('Memory (KB)', fontsize=12)
        ax.set_title(f'{op.replace("_"," ").title()} - Memory Usage', fontsize=14)
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, f'{op}_memory.png'), dpi=150)
        plt.close()
        print(f"Saved: {op}_memory.png")
    
    # Throughput plots
    for op, data in ops.items():
        fig, ax = plt.subplots(figsize=(10, 6))
        for tt, col, mk in [('reference', '#1f77b4', 'o'), ('array', '#2ca02c', 's')]:
            idx = np.argsort(data[tt]['sizes'])
            sizes = [data[tt]['sizes'][i] for i in idx]
            ops_s = [data[tt]['ops'][i] for i in idx]
            ax.plot(sizes, ops_s, f'{mk}-', label=f'{tt.title()}-based', color=col, linewidth=2, markersize=8)
        ax.set_xlabel('Dataset Size', fontsize=12)
        ax.set_ylabel('Operations/Second', fontsize=12)
        ax.set_title(f'{op.replace("_"," ").title()} - Throughput', fontsize=14)
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, f'{op}_throughput.png'), dpi=150)
        plt.close()
        print(f"Saved: {op}_throughput.png")
    
    # Combined summary plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    op_list = list(ops.keys())
    
    for i, op in enumerate(op_list[:4]):
        ax = axes[i//2, i%2]
        data = ops[op]
        for tt, col, mk in [('reference', '#1f77b4', 'o'), ('array', '#2ca02c', 's')]:
            idx = np.argsort(data[tt]['sizes'])
            sizes = [data[tt]['sizes'][j] for j in idx]
            times = [data[tt]['times'][j] for j in idx]
            ax.plot(sizes, times, f'{mk}-', label=f'{tt.title()}-based', color=col, linewidth=2, markersize=6)
        ax.set_xlabel('Dataset Size')
        ax.set_ylabel('Time (seconds)')
        ax.set_title(op.replace("_"," ").title())
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    plt.suptitle('DSW Algorithm Performance Comparison', fontsize=16, y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'combined_summary.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("Saved: combined_summary.png")

if __name__ == "__main__":
    results = load_results('../results/benchmark_results.json')
    plot_all(results, '../results/plots')
    print("\nAll plots generated!")
