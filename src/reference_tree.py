"""
Reference-based Binary Search Tree implementation with DSW algorithm.

This module provides a traditional pointer/reference-based BST with
the Day-Stout-Warren (DSW) algorithm for tree balancing.
"""
from typing import Optional, List
import graphviz


class TreeNode:
    """A node in the reference-based binary search tree."""
    __slots__ = ['value', 'left', 'right']
    
    def __init__(self, value: int):
        self.value: int = value
        self.left: Optional['TreeNode'] = None
        self.right: Optional['TreeNode'] = None


class ReferenceBST:
    """
    Reference-based Binary Search Tree with DSW balancing.
    Uses traditional node objects with left/right pointers.
    """
    
    def __init__(self):
        self.root: Optional[TreeNode] = None
        self._size: int = 0
    
    @property
    def size(self) -> int:
        return self._size
    
    def insert(self, value: int) -> None:
        """Insert a value into the BST. O(h) time."""
        if self.root is None:
            self.root = TreeNode(value)
            self._size = 1
            return
        
        current = self.root
        while True:
            if value < current.value:
                if current.left is None:
                    current.left = TreeNode(value)
                    self._size += 1
                    return
                current = current.left
            elif value > current.value:
                if current.right is None:
                    current.right = TreeNode(value)
                    self._size += 1
                    return
                current = current.right
            else:
                return  # Duplicate, don't insert
    
    def search(self, value: int) -> bool:
        """Search for a value. O(h) time."""
        current = self.root
        while current is not None:
            if value == current.value:
                return True
            elif value < current.value:
                current = current.left
            else:
                current = current.right
        return False
    
    def delete(self, value: int) -> bool:
        """Delete a value from the BST. Returns True if deleted. O(h) time."""
        parent = None
        current = self.root
        is_left_child = False
        
        # Find the node
        while current is not None and current.value != value:
            parent = current
            if value < current.value:
                current = current.left
                is_left_child = True
            else:
                current = current.right
                is_left_child = False
        
        if current is None:
            return False
        
        # Case 1: No children
        if current.left is None and current.right is None:
            if parent is None:
                self.root = None
            elif is_left_child:
                parent.left = None
            else:
                parent.right = None
        
        # Case 2: One child
        elif current.left is None:
            if parent is None:
                self.root = current.right
            elif is_left_child:
                parent.left = current.right
            else:
                parent.right = current.right
        elif current.right is None:
            if parent is None:
                self.root = current.left
            elif is_left_child:
                parent.left = current.left
            else:
                parent.right = current.left
        
        # Case 3: Two children - find inorder successor
        else:
            successor_parent = current
            successor = current.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            
            current.value = successor.value
            
            if successor_parent == current:
                successor_parent.right = successor.right
            else:
                successor_parent.left = successor.right
        
        self._size -= 1
        return True
    
    def _tree_to_vine(self) -> int:
        """
        Phase 1 of DSW: Convert tree to right-leaning vine.
        Uses right rotations. O(n) time, O(1) space.
        Returns the number of nodes.
        """
        pseudo_root = TreeNode(-1)
        pseudo_root.right = self.root
        
        count = 0
        parent = pseudo_root
        current = pseudo_root.right
        
        while current is not None:
            if current.left is not None:
                # Right rotation
                old_current = current
                current = current.left
                old_current.left = current.right
                current.right = old_current
                parent.right = current
            else:
                count += 1
                parent = current
                current = current.right
        
        self.root = pseudo_root.right
        return count
    
    def _compress(self, count: int) -> None:
        """Perform count left rotations starting from root."""
        pseudo_root = TreeNode(-1)
        pseudo_root.right = self.root
        
        scanner = pseudo_root
        for _ in range(count):
            child = scanner.right
            if child is None or child.right is None:
                break
            grandchild = child.right
            child.right = grandchild.left
            grandchild.left = child
            scanner.right = grandchild
            scanner = grandchild
        
        self.root = pseudo_root.right
    
    def _vine_to_tree(self, size: int) -> None:
        """
        Phase 2 of DSW: Convert vine to balanced tree.
        Uses left rotations. O(n) time, O(1) space.
        """
        # m = 2^floor(log2(n+1)) - 1 (largest complete tree <= n)
        m = 2 ** (size.bit_length() - 1) - 1 if size > 0 else 0
        
        # Initial compression for extra nodes
        self._compress(size - m)
        
        # Repeated compression to build balanced tree
        while m > 1:
            m = m // 2
            self._compress(m)
    
    def balance_dsw(self) -> None:
        """
        Balance the tree using the Day-Stout-Warren (DSW) algorithm.
        
        The DSW algorithm balances a BST in O(n) time and O(1) auxiliary space:
        1. Convert tree to a vine (right-leaning backbone) via right rotations
        2. Convert vine to balanced tree via left rotations
        
        After balancing, the tree has height ceil(log2(n+1)) - 1.
        """
        if self.root is None:
            return
        
        size = self._tree_to_vine()
        self._vine_to_tree(size)
    
    def get_height(self) -> int:
        """Return the height of the tree. O(n) time."""
        def height_helper(node: Optional[TreeNode]) -> int:
            if node is None:
                return -1
            return 1 + max(height_helper(node.left), height_helper(node.right))
        return height_helper(self.root)
    
    def inorder(self) -> List[int]:
        """Return inorder traversal. O(n) time."""
        result = []
        stack = []
        current = self.root
        
        while stack or current:
            while current:
                stack.append(current)
                current = current.left
            current = stack.pop()
            result.append(current.value)
            current = current.right
        
        return result
    
    def visualize(self, filename: Optional[str] = None) -> 'graphviz.Digraph':
        """Create Graphviz visualization of the tree."""
        dot = graphviz.Digraph(comment='Reference BST')
        dot.attr(rankdir='TB')
        dot.attr('node', shape='circle', style='filled', fillcolor='lightblue')
        
        if self.root is None:
            dot.node('empty', 'Empty Tree', shape='plaintext')
            return dot
        
        def add_nodes(node: TreeNode, node_id: str):
            dot.node(node_id, str(node.value))
            if node.left:
                add_nodes(node.left, f"{node_id}L")
                dot.edge(node_id, f"{node_id}L")
            if node.right:
                add_nodes(node.right, f"{node_id}R")
                dot.edge(node_id, f"{node_id}R")
        
        add_nodes(self.root, 'root')
        
        if filename:
            dot.render(filename, format='png', cleanup=True)
        
        return dot
