import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx

# -------------------------
# Node structure
# -------------------------
class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1

# -------------------------
# AVL Tree Implementation
# -------------------------
class AVLTree:
    def insert(self, root, key):
        if not root:
            return Node(key)
        elif key < root.key:
            root.left = self.insert(root.left, key)
        else:
            root.right = self.insert(root.right, key)

        root.height = 1 + max(self.getHeight(root.left), self.getHeight(root.right))
        balance = self.getBalance(root)

        # Rotations
        if balance > 1 and key < root.left.key:
            return self.rightRotate(root)
        if balance < -1 and key > root.right.key:
            return self.leftRotate(root)
        if balance > 1 and key > root.left.key:
            root.left = self.leftRotate(root.left)
            return self.rightRotate(root)
        if balance < -1 and key < root.right.key:
            root.right = self.rightRotate(root.right)
            return self.leftRotate(root)

        return root

    def delete(self, root, key):
        if not root:
            return root
        elif key < root.key:
            root.left = self.delete(root.left, key)
        elif key > root.key:
            root.right = self.delete(root.right, key)
        else:
            if not root.left:
                return root.right
            elif not root.right:
                return root.left
            temp = self.getMinValueNode(root.right)
            root.key = temp.key
            root.right = self.delete(root.right, temp.key)

        if not root:
            return root

        root.height = 1 + max(self.getHeight(root.left), self.getHeight(root.right))
        balance = self.getBalance(root)

        # Rotations
        if balance > 1 and self.getBalance(root.left) >= 0:
            return self.rightRotate(root)
        if balance > 1 and self.getBalance(root.left) < 0:
            root.left = self.leftRotate(root.left)
            return self.rightRotate(root)
        if balance < -1 and self.getBalance(root.right) <= 0:
            return self.leftRotate(root)
        if balance < -1 and self.getBalance(root.right) > 0:
            root.right = self.rightRotate(root.right)
            return self.leftRotate(root)

        return root

    def leftRotate(self, z):
        y = z.right
        T2 = y.left
        y.left = z
        z.right = T2
        z.height = 1 + max(self.getHeight(z.left), self.getHeight(z.right))
        y.height = 1 + max(self.getHeight(y.left), self.getHeight(y.right))
        return y

    def rightRotate(self, z):
        y = z.left
        T3 = y.right
        y.right = z
        z.left = T3
        z.height = 1 + max(self.getHeight(z.left), self.getHeight(z.right))
        y.height = 1 + max(self.getHeight(y.left), self.getHeight(y.right))
        return y

    def getHeight(self, root):
        return root.height if root else 0

    def getBalance(self, root):
        return self.getHeight(root.left) - self.getHeight(root.right) if root else 0

    def getMinValueNode(self, root):
        if root is None or root.left is None:
            return root
        return self.getMinValueNode(root.left)

# -------------------------
# Tree Layout Helper
# -------------------------
def hierarchy_pos(node, x=0, y=0, dx=1.0):
    """
    Compute positions for nodes in a binary tree recursively.
    Returns a dict mapping node.key -> (x,y).
    """
    pos = {}

    def traverse(n, x, y, dx):
        if not n:
            return
        pos[n.key] = (x, y)
        # left child
        traverse(n.left, x - dx, y - 1, dx / 2)
        # right child
        traverse(n.right, x + dx, y - 1, dx / 2)

    traverse(node, x, y, dx)
    return pos

# -------------------------
# Draw AVL Tree with NetworkX + Matplotlib
# -------------------------
def draw_tree(root, tree):
    if not root:
        st.info("Tree is empty.")
        return

    G = nx.DiGraph()
    labels = {}

    def add_edges(node):
        if not node:
            return
        bf = tree.getBalance(node)
        labels[node.key] = f"{node.key}\n(BF={bf})"
        if node.left:
            G.add_edge(node.key, node.left.key)
            add_edges(node.left)
        if node.right:
            G.add_edge(node.key, node.right.key)
            add_edges(node.right)

    add_edges(root)

    pos = hierarchy_pos(root)  # positions from actual Node structure

    fig, ax = plt.subplots(figsize=(8, 6))
    nx.draw(G, pos, with_labels=True, labels=labels,
            node_size=2000, node_color="lightblue",
            font_size=9, ax=ax)
    st.pyplot(fig)

# -------------------------
# Streamlit App
# -------------------------
st.title("🌳 AVL Tree Visualizer")

# Initialize session state
if "tree" not in st.session_state:
    st.session_state.tree = AVLTree()
    st.session_state.root = None

# Input section
st.subheader("Initial Tree Setup")
num_nodes = st.number_input("Number of nodes", min_value=0, max_value=20, value=0, step=1)
nodes_input = st.text_input("Enter node values (comma-separated)", "")

if st.button("Build Tree"):
    st.session_state.root = None
    if nodes_input.strip():
        values = [int(x) for x in nodes_input.split(",")]
        for v in values:
            st.session_state.root = st.session_state.tree.insert(st.session_state.root, v)

# Display tree
if st.session_state.root:
    st.subheader("Current AVL Tree")
    draw_tree(st.session_state.root, st.session_state.tree)

# Insert/Delete section
st.subheader("Update Tree")
insert_val = st.number_input("Insert value", step=1, key="insert_val")
if st.button("Insert"):
    st.session_state.root = st.session_state.tree.insert(st.session_state.root, insert_val)

delete_val = st.number_input("Delete value", step=1, key="delete_val")
if st.button("Delete"):
    st.session_state.root = st.session_state.tree.delete(st.session_state.root, delete_val)

# Redisplay tree after update
if st.session_state.root:
    draw_tree(st.session_state.root, st.session_state.tree)
