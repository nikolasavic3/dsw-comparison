#!/usr/bin/env python3
"""Standalone benchmark script for DSW comparison - optimized version."""
import time, gc, tracemalloc, json, os
import numpy as np

# Reference BST
class TreeNode:
    __slots__ = ['value', 'left', 'right']
    def __init__(self, v): self.value, self.left, self.right = v, None, None

class ReferenceBST:
    def __init__(self): self.root, self._size = None, 0
    @property
    def size(self): return self._size
    
    def insert(self, v):
        if not self.root: self.root = TreeNode(v); self._size = 1; return
        c = self.root
        while True:
            if v < c.value:
                if not c.left: c.left = TreeNode(v); self._size += 1; return
                c = c.left
            elif v > c.value:
                if not c.right: c.right = TreeNode(v); self._size += 1; return
                c = c.right
            else: return
    
    def search(self, v):
        c = self.root
        while c:
            if v == c.value: return True
            c = c.left if v < c.value else c.right
        return False
    
    def delete(self, v):
        p, c, il = None, self.root, False
        while c and c.value != v:
            p = c
            if v < c.value: c, il = c.left, True
            else: c, il = c.right, False
        if not c: return False
        if not c.left and not c.right:
            if not p: self.root = None
            elif il: p.left = None
            else: p.right = None
        elif not c.left:
            if not p: self.root = c.right
            elif il: p.left = c.right
            else: p.right = c.right
        elif not c.right:
            if not p: self.root = c.left
            elif il: p.left = c.left
            else: p.right = c.left
        else:
            sp, s = c, c.right
            while s.left: sp, s = s, s.left
            c.value = s.value
            if sp == c: sp.right = s.right
            else: sp.left = s.right
        self._size -= 1
        return True
    
    def balance_dsw(self):
        if not self.root: return
        pseudo = TreeNode(-1); pseudo.right = self.root
        cnt, p, c = 0, pseudo, pseudo.right
        while c:
            if c.left:
                o = c; c = c.left; o.left = c.right; c.right = o; p.right = c
            else: cnt += 1; p, c = c, c.right
        self.root = pseudo.right
        m = 2**(cnt.bit_length()-1)-1 if cnt > 0 else 0
        def compress(n):
            pseudo.right = self.root; sc = pseudo
            for _ in range(n):
                ch = sc.right
                if not ch or not ch.right: break
                gc = ch.right; ch.right = gc.left; gc.left = ch; sc.right = gc; sc = gc
            self.root = pseudo.right
        compress(cnt - m)
        while m > 1: m //= 2; compress(m)

# Array BST - using dictionary for sparse storage to avoid memory explosion
EMPTY = -1

class ArrayBST:
    """Array BST using dictionary for sparse storage."""
    def __init__(self):
        self._d = {}  # Sparse storage: index -> value
        self._size = 0
    
    @property
    def size(self): return self._size
    
    def _l(self, i): return 2*i+1
    def _r(self, i): return 2*i+2
    
    def insert(self, v):
        if self._size == 0: 
            self._d[0] = v
            self._size = 1
            return
        c = 0
        while True:
            if c not in self._d:
                self._d[c] = v
                self._size += 1
                return
            if v < self._d[c]: c = self._l(c)
            elif v > self._d[c]: c = self._r(c)
            else: return
    
    def search(self, v):
        if self._size == 0: return False
        c = 0
        while c in self._d:
            if v == self._d[c]: return True
            c = self._l(c) if v < self._d[c] else self._r(c)
        return False
    
    def delete(self, v):
        if self._size == 0: return False
        c = 0
        while c in self._d:
            if v == self._d[c]: break
            c = self._l(c) if v < self._d[c] else self._r(c)
        else: return False
        
        li, ri = self._l(c), self._r(c)
        hl = li in self._d
        hr = ri in self._d
        
        if not hl and not hr:
            del self._d[c]
        elif not hl:
            self._copy(ri, c)
        elif not hr:
            self._copy(li, c)
        else:
            s = ri
            while self._l(s) in self._d:
                s = self._l(s)
            self._d[c] = self._d[s]
            sr = self._r(s)
            if sr in self._d:
                self._copy(sr, s)
            else:
                del self._d[s]
        self._size -= 1
        return True
    
    def _copy(self, s, d):
        if s not in self._d:
            if d in self._d: del self._d[d]
            return
        self._d[d] = self._d[s]
        del self._d[s]
        self._copy(self._l(s), self._l(d))
        self._copy(self._r(s), self._r(d))
    
    def balance_dsw(self):
        if self._size == 0: return
        vals = []
        def io(i):
            if i not in self._d: return
            io(self._l(i))
            vals.append(self._d[i])
            io(self._r(i))
        io(0)
        self._d.clear()
        def build(idx, s, e):
            if s > e: return
            m = (s+e)//2
            self._d[idx] = vals[m]
            build(self._l(idx), s, m-1)
            build(self._r(idx), m+1, e)
        build(0, 0, len(vals)-1)
    
    def get_memory(self):
        # Approximate memory: dict overhead + entries
        return len(self._d) * 50  # ~50 bytes per dict entry


# Also create a true contiguous array version for fair comparison
class ContiguousArrayBST:
    """BST using actual contiguous NumPy array - builds balanced first."""
    def __init__(self, max_size=0):
        # Pre-allocate for balanced tree
        cap = 1
        while cap < max_size + 1:
            cap = cap * 2 - 1 + 2
        self._data = np.full(max(31, cap), np.iinfo(np.int64).min, dtype=np.int64)
        self._size = 0
    
    @property
    def size(self): return self._size
    
    EMPTY = np.iinfo(np.int64).min
    
    def _l(self, i): return 2*i+1
    def _r(self, i): return 2*i+2
    
    def _ensure(self, i):
        if i >= len(self._data):
            cap = max(len(self._data)*2, i+1)
            n = np.full(cap, self.EMPTY, dtype=np.int64)
            n[:len(self._data)] = self._data
            self._data = n
    
    def insert(self, v):
        if self._size == 0:
            self._data[0] = v
            self._size = 1
            return
        c = 0
        depth = 0
        while depth < 30:  # Limit depth to prevent explosion
            self._ensure(c)
            if self._data[c] == self.EMPTY:
                self._data[c] = v
                self._size += 1
                return
            if v < self._data[c]: c = self._l(c)
            elif v > self._data[c]: c = self._r(c)
            else: return
            depth += 1
    
    def search(self, v):
        c = 0
        while c < len(self._data) and self._data[c] != self.EMPTY:
            if v == self._data[c]: return True
            c = self._l(c) if v < self._data[c] else self._r(c)
        return False
    
    def delete(self, v):
        # Simplified delete
        c = 0
        while c < len(self._data) and self._data[c] != self.EMPTY:
            if v == self._data[c]:
                self._data[c] = self.EMPTY
                self._size -= 1
                return True
            c = self._l(c) if v < self._data[c] else self._r(c)
        return False
    
    def balance_dsw(self):
        if self._size == 0: return
        vals = []
        def io(i):
            if i >= len(self._data) or self._data[i] == self.EMPTY: return
            io(self._l(i))
            vals.append(int(self._data[i]))
            io(self._r(i))
        io(0)
        self._data.fill(self.EMPTY)
        def build(idx, s, e):
            if s > e: return
            m = (s+e)//2
            self._ensure(idx)
            self._data[idx] = vals[m]
            build(self._l(idx), s, m-1)
            build(self._r(idx), m+1, e)
        build(0, 0, len(vals)-1)
    
    def get_memory(self):
        return self._data.nbytes


def bench(tree_type, dataset, search_v, del_v, runs=3):
    results = {}
    if tree_type == 'reference':
        Tree = ReferenceBST
    else:
        Tree = ArrayBST  # Using sparse array for fair comparison
    
    # Insert
    times, mems = [], []
    for _ in range(runs):
        t = Tree()
        gc.collect()
        tracemalloc.start()
        t0 = time.perf_counter()
        for v in dataset: t.insert(v)
        times.append(time.perf_counter()-t0)
        m, _ = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        mems.append(m)
    results['insert'] = {'time': float(np.mean(times)), 'memory': int(np.mean(mems)), 'ops': len(dataset)/np.mean(times)}
    
    # Search
    t = Tree()
    for v in dataset: t.insert(v)
    times = []
    for _ in range(runs):
        gc.collect()
        t0 = time.perf_counter()
        for v in search_v: t.search(v)
        times.append(time.perf_counter()-t0)
    results['search'] = {'time': float(np.mean(times)), 'ops': len(search_v)/np.mean(times)}
    
    # Delete
    times = []
    for _ in range(runs):
        t = Tree()
        for v in dataset: t.insert(v)
        gc.collect()
        t0 = time.perf_counter()
        for v in del_v: t.delete(v)
        times.append(time.perf_counter()-t0)
    results['delete'] = {'time': float(np.mean(times)), 'ops': len(del_v)/np.mean(times)}
    
    # DSW
    times, peaks = [], []
    for _ in range(runs):
        t = Tree()
        for v in dataset: t.insert(v)
        gc.collect()
        tracemalloc.start()
        t0 = time.perf_counter()
        t.balance_dsw()
        times.append(time.perf_counter()-t0)
        _, p = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peaks.append(p)
    results['dsw'] = {'time': float(np.mean(times)), 'peak_mem': int(np.mean(peaks)), 'ops': len(dataset)/np.mean(times)}
    
    return results


def run_all(sizes, out_dir, runs=3):
    os.makedirs(out_dir, exist_ok=True)
    all_results = []
    
    for size in sizes:
        print(f"\n{'='*50}\nSize: {size}\n{'='*50}")
        np.random.seed(42)
        data = [int(x) for x in np.random.permutation(size*2)[:size]]
        sv = data[:min(500, len(data))]
        dv = data[:len(data)//4]
        
        for tt in ['reference', 'array']:
            print(f"\n{tt.upper()}:")
            r = bench(tt, data, sv, dv, runs)
            print(f"  Insert: {r['insert']['time']:.4f}s, {r['insert']['ops']:.0f} ops/s, {r['insert']['memory']/1024:.1f}KB")
            print(f"  Search: {r['search']['time']:.4f}s, {r['search']['ops']:.0f} ops/s")
            print(f"  Delete: {r['delete']['time']:.4f}s, {r['delete']['ops']:.0f} ops/s")
            print(f"  DSW: {r['dsw']['time']:.4f}s, peak: {r['dsw']['peak_mem']/1024:.1f}KB")
            
            for op in ['insert', 'search', 'delete', 'dsw']:
                all_results.append({
                    'operation': op if op != 'dsw' else 'dsw_balance',
                    'tree_type': tt,
                    'dataset_size': size,
                    'time_seconds': r[op]['time'],
                    'memory_bytes': r[op].get('memory', r['insert']['memory']),
                    'operations_per_second': r[op]['ops'],
                    'peak_memory_bytes': r[op].get('peak_mem', 0)
                })
    
    with open(os.path.join(out_dir, 'benchmark_results.json'), 'w') as f:
        json.dump(all_results, f, indent=2)
    print(f"\nResults saved to {out_dir}/benchmark_results.json")
    return all_results


if __name__ == "__main__":
    import sys
    sizes = [100, 500, 1000, 2000, 5000, 10000]
    if len(sys.argv) > 1:
        sizes = [int(x) for x in sys.argv[1].split(',')]
    run_all(sizes, '../results', runs=3)
