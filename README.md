# B-Tree Implementation in Python

This repository contains a robust, fully functional implementation of a **B-Tree** in Python. It is designed to be highly readable and educational, complete with insertion, deletion, and a tree-structure display.

## What is a B-Tree?
A B-Tree is a self-balancing search tree in which nodes can have more than two children. It is highly optimized for systems that read and write large blocks of data, making it the underlying data structure for most modern databases and file systems.

**Key Properties Maintained in this Code:**
* Every node has at most `2t - 1` keys.
* Every internal node (except the root) has at least `t - 1` keys.
* All leaves appear on the same level.
* Keys within a node are stored in ascending order.

## Features
* **Insert (`insert(k)`):** Adds a new key `k` to the tree. Handles proactive node-splitting to maintain B-Tree properties as the tree grows.
* **Delete (`delete(k)`):** Removes a key `k` from the tree. Handles complex rebalancing scenarios, including:
  * Deleting from leaf and internal nodes.
  * Borrowing keys from left or right siblings.
  * Merging nodes when siblings lack spare keys.
* **Display (`display()`):** Prints a structured, indented representation of the tree to the console so you can easily visualize the levels, keys, and parent-child relationships.

## How to Run

1. Ensure you have Python installed on your system (Python 3.6+ recommended).
2. Save the code to a file named `btree.py`.
3. Run the script from your terminal:

```bash
python btree.py
