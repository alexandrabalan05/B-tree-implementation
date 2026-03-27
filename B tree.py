class BTreeNode:
    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys = []
        self.children = []

    def display(self, level=0):
        """Displays the tree structure clearly."""
        print("  " * level + f"Level {level}: {self.keys}")
        if not self.leaf:
            for child in self.children:
                child.display(level + 1)


class BTree:
    def __init__(self, t):
        self.root = BTreeNode(True)
        self.t = t  # Minimum degree

    def display(self):
        if len(self.root.keys) == 0 and len(self.root.children) == 0:
            print("Tree is empty.")
        else:
            self.root.display()

    # ==========================================
    # INSERTION LOGIC
    # ==========================================
    def insert(self, k):
        root = self.root
        # If root is full, tree grows in height
        if len(root.keys) == (2 * self.t) - 1:
            temp = BTreeNode(leaf=False)
            self.root = temp
            temp.children.append(root)
            self.split_child(temp, 0)
            self.insert_non_full(temp, k)
        else:
            self.insert_non_full(root, k)

    def insert_non_full(self, x, k):
        i = len(x.keys) - 1
        if x.leaf:
            x.keys.append(None)  # Make space
            while i >= 0 and k < x.keys[i]:
                x.keys[i + 1] = x.keys[i]
                i -= 1
            x.keys[i + 1] = k
        else:
            while i >= 0 and k < x.keys[i]:
                i -= 1
            i += 1
            if len(x.children[i].keys) == (2 * self.t) - 1:
                self.split_child(x, i)
                if k > x.keys[i]:
                    i += 1
            self.insert_non_full(x.children[i], k)

    def split_child(self, x, i):
        t = self.t
        y = x.children[i]
        z = BTreeNode(leaf=y.leaf)
        
        # Move the median key up
        x.keys.insert(i, y.keys[t - 1])
        x.children.insert(i + 1, z)

        # Split keys
        z.keys = y.keys[t: (2 * t) - 1]
        y.keys = y.keys[0: t - 1]

        # Split children if not a leaf
        if not y.leaf:
            z.children = y.children[t: 2 * t]
            y.children = y.children[0: t]  # FIXED: Originally t - 1, which dropped a child!

    # ==========================================
    # DELETION LOGIC
    # ==========================================
    def delete(self, k):
        if not self.root:
            print("The tree is empty.")
            return

        self._delete(self.root, k)

        # If the root has no keys left after deletion, shrink the tree
        if len(self.root.keys) == 0:
            if not self.root.leaf:
                self.root = self.root.children[0]
            else:
                self.root = BTreeNode(leaf=True) # Tree is completely empty

    def _delete(self, node, k):
        idx = self._find_key(node, k)

        # Case 1: The key is in the current node
        if idx < len(node.keys) and node.keys[idx] == k:
            if node.leaf:
                node.keys.pop(idx) # 1a: Key is in a leaf
            else:
                self._delete_from_non_leaf(node, idx) # 1b: Key is in an internal node
        
        # Case 2: The key is not in this node
        else:
            if node.leaf:
                print(f"Key {k} is not in the tree.")
                return

            # Flag to check if the child we are descending into is the last one
            is_last_child = (idx == len(node.keys))

            # If the child we need to go to has less than 't' keys, fill it
            if len(node.children[idx].keys) < self.t:
                self._fill(node, idx)

            # If the last child was merged, it might have shifted to idx-1
            if is_last_child and idx > len(node.keys):
                self._delete(node.children[idx - 1], k)
            else:
                self._delete(node.children[idx], k)

    def _find_key(self, node, k):
        idx = 0
        while idx < len(node.keys) and node.keys[idx] < k:
            idx += 1
        return idx

    def _delete_from_non_leaf(self, node, idx):
        k = node.keys[idx]

        # If left child has at least t keys, replace with predecessor
        if len(node.children[idx].keys) >= self.t:
            pred = self._get_pred(node, idx)
            node.keys[idx] = pred
            self._delete(node.children[idx], pred)
        
        # If right child has at least t keys, replace with successor
        elif len(node.children[idx + 1].keys) >= self.t:
            succ = self._get_succ(node, idx)
            node.keys[idx] = succ
            self._delete(node.children[idx + 1], succ)
        
        # If both have t-1 keys, merge them and then delete
        else:
            self._merge(node, idx)
            self._delete(node.children[idx], k)

    def _get_pred(self, node, idx):
        # Keep moving to the right-most node
        current = node.children[idx]
        while not current.leaf:
            current = current.children[len(current.keys)]
        return current.keys[-1]

    def _get_succ(self, node, idx):
        # Keep moving to the left-most node
        current = node.children[idx + 1]
        while not current.leaf:
            current = current.children[0]
        return current.keys[0]

    def _fill(self, node, idx):
        # Borrow from left sibling
        if idx != 0 and len(node.children[idx - 1].keys) >= self.t:
            self._borrow_from_prev(node, idx)
        # Borrow from right sibling
        elif idx != len(node.keys) and len(node.children[idx + 1].keys) >= self.t:
            self._borrow_from_next(node, idx)
        # Merge if no siblings have spare keys
        else:
            if idx != len(node.keys):
                self._merge(node, idx)
            else:
                self._merge(node, idx - 1)

    def _borrow_from_prev(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx - 1]

        # Shift keys and children in the target child to the right
        child.keys.insert(0, node.keys[idx - 1])
        if not child.leaf:
            child.children.insert(0, sibling.children.pop())

        # Move a key from the sibling up to the parent
        node.keys[idx - 1] = sibling.keys.pop()

    def _borrow_from_next(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx + 1]

        # Move a key from the parent down to the child
        child.keys.append(node.keys[idx])
        if not child.leaf:
            child.children.append(sibling.children.pop(0))

        # Move a key from the sibling up to the parent
        node.keys[idx] = sibling.keys.pop(0)

    def _merge(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx + 1]

        # Pull a key down from the parent
        child.keys.append(node.keys.pop(idx))

        # Move all keys and children from the sibling to the child
        child.keys.extend(sibling.keys)
        if not child.leaf:
            child.children.extend(sibling.children)

        # Remove the merged sibling
        node.children.pop(idx + 1)


def main():
    B = BTree(3) # Minimum degree 3 (max 5 keys per node)

    keys = [10, 20, 5, 6, 12, 30, 7, 17, 25, 3]
    print("--- Inserting Keys ---")
    for key in keys:
        B.insert(key)

    B.display()

    print("\n--- Deleting 6 (Leaf node) ---")
    B.delete(6)
    B.display()

    print("\n--- Deleting 10 (Internal node) ---")
    B.delete(10)
    B.display()


if __name__ == '__main__':
    main()