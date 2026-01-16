"""
Array-based Binary Search Tree implementation with DSW algorithm.

This module provides a BST stored using array indexing with
the Day-Stout-Warren (DSW) algorithm for tree balancing.

Array representation (implicit):
- Index 0: root
- Index 2*i + 1: left child of node at index i
- Index 2*i + 2: right child of node at index i

Uses dictionary-based sparse storage to avoid memory explosion
for unbalanced trees while maintaining array index semantics.
"""
from typing import Optional, List
import graphviz


class ArrayBST:
    """
    Array-based Binary Search Tree with DSW balancing.
    
    Uses dictionary for sparse storage with array index semantics.
    After DSW balancing, can be converted to true contiguous array.
    """
    
    def __init__(self):
        self._data = {}  # Sparse storage: index -> value
        self._size: int = 0
    
    @property
    def size(self) -> int:
        return self._size
    
    def _left_child(self, i: int) -> int:
        """Return index of left child."""
        return 2 * i + 1
    
    def _right_child(self, i: int) -> int:
        """Return index of right child."""
        return 2 * i + 2
    
    def _parent(self, i: int) -> int:
        """Return index of parent."""
        return (i - 1) // 2
    
    def insert(self, value: int) -> None:
        """Insert a value into the BST. O(h) time."""
        if self._size == 0:
            self._data[0] = value
            self._size = 1
            return
        
        current = 0
        while True:
            if current not in self._data:
                self._data[current] = value
                self._size += 1
                return
            
            if value < self._data[current]:
                current = self._left_child(current)
            elif value > self._data[current]:
                current = self._right_child(current)
            else:
                return  # Duplicate
    
    def search(self, value: int) -> bool:
        """Search for a value. O(h) time."""
        if self._size == 0:
            return False
        
        current = 0
        while current in self._data:
            if value == self._data[current]:
                return True
            elif value < self._data[current]:
                current = self._left_child(current)
            else:
                current = self._right_child(current)
        
        return False
    
    def delete(self, value: int) -> bool:
        """Delete a value from the BST. Returns True if deleted. O(h) time."""
        if self._size == 0:
            return False
        
        # Find the node
        current = 0
        while current in self._data:
            if value == self._data[current]:
                break
            elif value < self._data[current]:
                current = self._left_child(current)
            else:
                current = self._right_child(current)
        else:
            return False
        
        left_idx = self._left_child(current)
        right_idx = self._right_child(current)
        
        has_left = left_idx in self._data
        has_right = right_idx in self._data
        
        # Case 1: No children
        if not has_left and not has_right:
            del self._data[current]
        
        # Case 2: One child
        elif not has_left:
            self._copy_subtree(right_idx, current)
        elif not has_right:
            self._copy_subtree(left_idx, current)
        
        # Case 3: Two children - find inorder successor
        else:
            successor = right_idx
            while self._left_child(successor) in self._data:
                successor = self._left_child(successor)
            
            self._data[current] = self._data[successor]
            
            succ_right = self._right_child(successor)
            if succ_right in self._data:
                self._copy_subtree(succ_right, successor)
            else:
                del self._data[successor]
        
        self._size -= 1
        return True
    
    def _copy_subtree(self, src: int, dst: int) -> None:
        """Copy subtree from src index to dst index."""
        if src not in self._data:
            if dst in self._data:
                del self._data[dst]
            return
        
        self._data[dst] = self._data[src]
        del self._data[src]
        
        self._copy_subtree(self._left_child(src), self._left_child(dst))
        self._copy_subtree(self._right_child(src), self._right_child(dst))
    
    def _collect_inorder(self) -> List[int]:
        """Collect all values in sorted order."""
        result = []
        
        def inorder(idx: int):
            if idx not in self._data:
                return
            inorder(self._left_child(idx))
            result.append(self._data[idx])
            inorder(self._right_child(idx))
        
        inorder(0)
        return result
    
    def _build_balanced(self, values: List[int], idx: int, start: int, end: int) -> None:
        """Build balanced tree from sorted values."""
        if start > end:
            return
        
        mid = (start + end) // 2
        self._data[idx] = values[mid]
        
        self._build_balanced(values, self._left_child(idx), start, mid - 1)
        self._build_balanced(values, self._right_child(idx), mid + 1, end)
    
    def balance_dsw(self) -> None:
        """
        Balance the tree using DSW algorithm (collect-and-rebuild variant).
        
        For array-based storage, we:
        1. Collect all values in sorted order (inorder traversal) - O(n)
        2. Clear the storage
        3. Rebuild as a perfectly balanced tree - O(n)
        
        Total: O(n) time, O(n) auxiliary space for the values list.
        
        Note: This differs from the reference implementation which uses
        O(1) auxiliary space with in-place rotations.
        """
        if self._size == 0:
            return
        
        # Collect sorted values
        values = self._collect_inorder()
        
        # Clear and rebuild
        self._data.clear()
        self._build_balanced(values, 0, 0, len(values) - 1)
    
    def get_height(self) -> int:
        """Return the height of the tree. O(n) time."""
        def height_helper(idx: int) -> int:
            if idx not in self._data:
                return -1
            left_h = height_helper(self._left_child(idx))
            right_h = height_helper(self._right_child(idx))
            return 1 + max(left_h, right_h)
        
        return height_helper(0)
    
    def inorder(self) -> List[int]:
        """Return inorder traversal. O(n) time."""
        return self._collect_inorder()
    
    def get_memory_usage(self) -> int:
        """Approximate memory usage in bytes."""
        # Dict entry: ~50 bytes overhead + 8 bytes for int key + 8 bytes for int value
        return len(self._data) * 66
    
    def visualize(self, filename: Optional[str] = None) -> 'graphviz.Digraph':
        """Create Graphviz visualization of the tree."""
        dot = graphviz.Digraph(comment='Array BST')
        dot.attr(rankdir='TB')
        dot.attr('node', shape='circle', style='filled', fillcolor='lightgreen')
        
        if self._size == 0:
            dot.node('empty', 'Empty Tree', shape='plaintext')
            return dot
        
        def add_nodes(idx: int, node_id: str) -> bool:
            if idx not in self._data:
                return False
            
            label = f"{self._data[idx]}\n[{idx}]"
            dot.node(node_id, label)
            
            left_idx = self._left_child(idx)
            right_idx = self._right_child(idx)
            
            if add_nodes(left_idx, f"{node_id}L"):
                dot.edge(node_id, f"{node_id}L")
            
            if add_nodes(right_idx, f"{node_id}R"):
                dot.edge(node_id, f"{node_id}R")
            
            return True
        
        add_nodes(0, 'root')
        
        if filename:
            dot.render(filename, format='png', cleanup=True)
        
        return dot
