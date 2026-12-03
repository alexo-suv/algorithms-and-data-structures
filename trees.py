# -*- coding: utf-8 -*-
"""
Домашнее задание: деревья.

Задание 1: класс BinaryTree (insert, search).
Задание 2: обход дерева в ширину (BFS).
Задание 3: три обхода в глубину (DFS): preorder, inorder, postorder.
Задание 4: класс AVLTree с балансировкой при вставке (повороты left_rotate,
right_rotate и rebalance).
"""

from collections import deque


# ---------- Задание 1. Класс BinaryTree ----------

class BinaryTree:
    """
    Бинарное дерево поиска (BST).

    Каждый узел хранит значение и ссылки на левого и правого потомка.
    Значения слева меньше, справа больше — это позволяет искать за
    высоту дерева.

    Сложность insert и search:
        O(h), где h — высота дерева;
        для случайных данных в среднем O(log n),
        в худшем случае (вырожденное дерево-«палка») — O(n).
    """

    class Node:
        __slots__ = ("value", "left", "right")

        def __init__(self, value):
            self.value = value
            self.left = None
            self.right = None

    def __init__(self):
        self.root = None

    def insert(self, value):
        """Вставка значения: меньшие — влево, большие/равные — вправо."""
        if self.root is None:
            self.root = self.Node(value)
            return
        node = self.root
        while True:
            if value < node.value:
                if node.left is None:
                    node.left = self.Node(value)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = self.Node(value)
                    return
                node = node.right

    def search(self, value):
        """Поиск значения: возвращает узел или None, если значения нет."""
        node = self.root
        while node is not None:
            if value == node.value:
                return node
            node = node.left if value < node.value else node.right
        return None


# ---------- Задание 2. Обход в ширину (BFS) ----------

def bfs(tree):
    """
    Обход бинарного дерева в ширину (BFS).

    Идём уровнями: сначала корень, затем все узлы 2-го уровня,
    затем 3-го и так далее. Реализован через очередь (deque):
    из начала достаём узел, его потомков добавляем в конец.

    Сложность: O(n) по времени и памяти (каждый узел посещается один раз).
    """
    if tree.root is None:
        return []
    result = []
    queue = deque([tree.root])
    while queue:
        node = queue.popleft()
        result.append(node.value)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return result


# ---------- Задание 3. Три обхода в глубину (DFS) ----------

def preorder(node):
    """Прямой обход (preorder): узел -> левое поддерево -> правое. O(n)."""
    if node is None:
        return []
    return [node.value] + preorder(node.left) + preorder(node.right)


def inorder(node):
    """Симметричный обход (inorder): левое -> узел -> правое. O(n)."""
    if node is None:
        return []
    return inorder(node.left) + [node.value] + inorder(node.right)


def postorder(node):
    """Обратный обход (postorder): левое -> правое -> узел. O(n)."""
    if node is None:
        return []
    return postorder(node.left) + postorder(node.right) + [node.value]


# ---------- Задание 4. Класс AVLTree ----------

class AVLTree(BinaryTree):
    """
    AVL-дерево — наследник BinaryTree с балансировкой при вставке.

    В каждом узле хранится высота; разница высот левого и правого
    поддеревьев (balance factor) не должна превышать 1. Если после
    вставки баланс нарушается, выполняется rebalance с поворотами.

    Сложность insert и search: O(log n) гарантированно — высота
    AVL-дерева ограничена примерно 1.44 * log2(n) даже в худшем случае.
    """

    class AVLNode(BinaryTree.Node):
        __slots__ = ("height",)

        def __init__(self, value):
            super().__init__(value)
            self.height = 1  # высота листа

    def __init__(self):
        super().__init__()
        self.root = None

    # --- вспомогательные методы высот и баланса ---

    @staticmethod
    def _height(node):
        return node.height if node is not None else 0

    @classmethod
    def _update_height(cls, node):
        node.height = 1 + max(cls._height(node.left), cls._height(node.right))

    @classmethod
    def _balance_factor(cls, node):
        return cls._height(node.left) - cls._height(node.right)

    # --- повороты ---

    def right_rotate(self, node):
        r"""
        Правый поворот вокруг node:

              node            b
             /    \         /   \
            b      T4  ->  a    node
           /  \           / \    / \
          a    T3       T1  T2 T3  T4
         / \
        T1  T2
        """
        b = node.left
        node.left = b.right
        b.right = node
        self._update_height(node)
        self._update_height(b)
        return b

    def left_rotate(self, node):
        r"""
        Левый поворот вокруг node — зеркально правому:

              node              b
             /    \           /   \
            T1     b    ->  node   a
                  / \       / \   / \
                T2  a     T1 T2 T3 T4
                   / \
                 T3  T4
        """
        b = node.right
        node.right = b.left
        b.left = node
        self._update_height(node)
        self._update_height(b)
        return b

    # --- балансировка ---

    def rebalance(self, node):
        """
        Балансировка узла после вставки.

        Четыре случая нарушения баланса (balance factor по модулю > 1):
        - LL (левый-левый): правый поворот;
        - RR (правый-правый): левый поворот;
        - LR (левый-правый): левый поворот левого потомка + правый поворот;
        - RL (правый-левый): правый поворот правого потомка + левый поворот.
        """
        self._update_height(node)
        balance = self._balance_factor(node)

        if balance > 1:                                   # левое перевешивает
            if self._balance_factor(node.left) < 0:       # случай LR
                node.left = self.left_rotate(node.left)
            return self.right_rotate(node)                # случай LL

        if balance < -1:                                  # правое перевешивает
            if self._balance_factor(node.right) > 0:      # случай RL
                node.right = self.right_rotate(node.right)
            return self.left_rotate(node)                 # случай RR

        return node

    # --- вставка с балансировкой (рекурсивно, возвращает новый корень) ---

    def insert(self, value):
        self.root = self._insert(self.root, value)

    def _insert(self, node, value):
        if node is None:
            return self.AVLNode(value)
        if value < node.value:
            node.left = self._insert(node.left, value)
        else:
            node.right = self._insert(node.right, value)
        return self.rebalance(node)


# ---------- Проверки всех заданий ----------

if __name__ == "__main__":
    # Задание 1: BinaryTree
    print("Задание 1. BinaryTree:")
    tree = BinaryTree()
    for v in (8, 3, 10, 1, 6, 14, 4, 7):
        tree.insert(v)
    print("  insert: 8 3 10 1 6 14 4 7")
    for v, expected in ((6, True), (14, True), (8, True), (5, False), (99, False)):
        found = tree.search(v) is not None
        print(f"  search({v}) -> {found} (ожидалось {expected})")
    assert tree.search(6) is not None and tree.search(5) is None

    # Задание 2: BFS
    print("\nЗадание 2. Обход в ширину (BFS):")
    print(" ", bfs(tree))
    assert bfs(tree) == [8, 3, 10, 1, 6, 14, 4, 7]

    # Задание 3: DFS-обходы
    print("\nЗадание 3. Обходы в глубину (DFS):")
    print("  preorder :", preorder(tree.root))
    print("  inorder  :", inorder(tree.root))
    print("  postorder:", postorder(tree.root))
    # inorder у BST всегда даёт отсортированный порядок — проверим:
    assert inorder(tree.root) == sorted([8, 3, 10, 1, 6, 14, 4, 7])

    # Задание 4: AVLTree
    print("\nЗадание 4. AVLTree:")
    avl = AVLTree()
    for v in range(1, 8):  # 1..7 по возрастанию — худший случай для обычного BST
        avl.insert(v)
    print("  вставили 1..7 по возрастанию")
    print("  корень AVL:", avl.root.value, "(для BST-«палки» был бы 1)")
    print("  высота AVL:", avl.root.height, "(log2(7) ~ 2.8, высота 3 — сбалансировано)")
    print("  inorder AVL:", inorder(avl.root), "(тот же набор, отсортирован)")
    for v in (1, 4, 7, 8):
        print(f"  search({v}) ->", avl.search(v) is not None)
    assert inorder(avl.root) == [1, 2, 3, 4, 5, 6, 7]

    # Проверка баланса всех узлов AVL
    def check_balanced(node):
        if node is None:
            return 0
        lh = check_balanced(node.left)
        rh = check_balanced(node.right)
        assert abs(lh - rh) <= 1, f"нарушен баланс в узле {node.value}"
        return 1 + max(lh, rh)

    check_balanced(avl.root)
    print("  баланс всех узлов в норме (|левое-правое| <= 1)")

    print("\nВсе проверки пройдены!")
