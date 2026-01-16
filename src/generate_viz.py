#!/usr/bin/env python3
"""Generate DSW algorithm visualizations using Graphviz."""
import os
import graphviz

class TreeNode:
    __slots__ = ['value', 'left', 'right']
    def __init__(self, v): self.value, self.left, self.right = v, None, None

class ReferenceBST:
    def __init__(self): self.root = None
    
    def insert(self, v):
        if not self.root: self.root = TreeNode(v); return
        c = self.root
        while True:
            if v < c.value:
                if not c.left: c.left = TreeNode(v); return
                c = c.left
            elif v > c.value:
                if not c.right: c.right = TreeNode(v); return
                c = c.right
            else: return
    
    def balance_dsw(self):
        if not self.root: return []
        steps = []
        
        # Initial
        steps.append(("Initial unbalanced tree", self._viz()))
        
        # Tree to vine
        pseudo = TreeNode(-1); pseudo.right = self.root
        cnt, p, c = 0, pseudo, pseudo.right
        while c:
            if c.left:
                o = c; c = c.left; o.left = c.right; c.right = o; p.right = c
            else: cnt += 1; p, c = c, c.right
        self.root = pseudo.right
        steps.append((f"Vine (backbone) - {cnt} nodes", self._viz()))
        
        # Vine to tree
        m = 2**(cnt.bit_length()-1)-1 if cnt > 0 else 0
        def compress(n, desc):
            pseudo.right = self.root; sc = pseudo
            for _ in range(n):
                ch = sc.right
                if not ch or not ch.right: break
                gc = ch.right; ch.right = gc.left; gc.left = ch; sc.right = gc; sc = gc
            self.root = pseudo.right
            steps.append((desc, self._viz()))
        
        if cnt - m > 0:
            compress(cnt - m, f"After {cnt-m} initial rotations")
        
        while m > 1:
            m //= 2
            compress(m, f"After {m} rotations")
        
        steps.append(("Final balanced tree", self._viz()))
        return steps
    
    def _viz(self):
        dot = graphviz.Digraph()
        dot.attr(rankdir='TB')
        dot.attr('node', shape='circle', style='filled', fillcolor='lightblue', fontsize='12')
        if not self.root:
            dot.node('empty', 'Empty', shape='plaintext')
            return dot
        def add(n, nid):
            dot.node(nid, str(n.value))
            if n.left:
                add(n.left, f"{nid}L")
                dot.edge(nid, f"{nid}L")
            if n.right:
                add(n.right, f"{nid}R")
                dot.edge(nid, f"{nid}R")
        add(self.root, 'r')
        return dot

def generate_visualizations(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    
    # Create a degenerate (worst-case) tree
    tree = ReferenceBST()
    for v in range(1, 16):  # Insert 1-15 in order -> right-leaning vine
        tree.insert(v)
    
    print("Generating DSW algorithm step-by-step visualizations...")
    steps = tree.balance_dsw()
    
    for i, (desc, dot) in enumerate(steps):
        dot.attr(label=f"Step {i}: {desc}")
        fn = os.path.join(out_dir, f"step_{i:02d}")
        dot.render(fn, format='png', cleanup=True)
        print(f"  {fn}.png - {desc}")
    
    print(f"\n{len(steps)} visualization steps saved to {out_dir}")
    return steps

if __name__ == "__main__":
    generate_visualizations('../results/visualizations')
