import tkinter as tk
from tkinter import messagebox, ttk
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

current_G = None
edge_entries = {}

def parse_matrix(text):
    try:
        lines = [ln for ln in text.strip().split("\n") if ln.strip() != ""]
        matrix = [list(map(int, line.split())) for line in lines]
        return np.array(matrix)
    except Exception:
        return None


def build_graph_from_matrix():
    global current_G
    text = text_matrix.get("1.0", tk.END)
    matrix = parse_matrix(text)
    m_type = matrix_type_var.get()

    if matrix is None or matrix.size == 0:
        messagebox.showerror("Помилка", "Матриця порожня або має помилки.")
        return None

    rows, cols = matrix.shape
    oriented = False
    if m_type == "adjacency":
        if rows != cols:
            messagebox.showerror("Помилка", "Матриця суміжності має бути квадратною.")
            return None
        if np.any(matrix != matrix.T):
            oriented = True
    else:  # incidence
        if matrix.min() < 0 or matrix.max() > 1:
            oriented = True

    G = nx.DiGraph() if oriented else nx.Graph()
    for i in range(rows):
        G.add_node(i + 1)

    try:
        if m_type == "adjacency":
            for i in range(rows):
                for j in range(rows):
                    if matrix[i, j] > 0:
                        if not oriented and i > j:
                            continue
                        G.add_edge(i + 1, j + 1)
        else:  # incidence
            for j in range(cols):
                col = matrix[:, j]
                if oriented:
                    u = [i for i, v in enumerate(col) if v == -1]
                    v = [i for i, v in enumerate(col) if v == 1]
                    if u and v:
                        G.add_edge(u[0] + 1, v[0] + 1)
                else:
                    nodes = [i for i, v in enumerate(col) if v == 1]
                    if len(nodes) == 2:
                        G.add_edge(nodes[0] + 1, nodes[1] + 1)
                    elif len(nodes) == 1:
                        G.add_edge(nodes[0] + 1, nodes[0] + 1)
    except Exception as e:
        messagebox.showerror("Помилка побудови", str(e))
        return None

    current_G = G
    status_label.config(text=f"Граф завантажено. Вершин: {len(G.nodes)}, Ребер: {len(G.edges)}")
    return G

def load_edges_ui():
    global edge_entries
    G = build_graph_from_matrix()
    if G is None:
        return
    edge_entries = {}
    for w in scrollable_frame.winfo_children():
        w.destroy()
    tk.Label(scrollable_frame, text="Ребра графа:", font=("Segoe UI", 10, "bold")).pack(pady=4)
    edges = sorted(list(G.edges()))
    if not edges:
        tk.Label(scrollable_frame, text="Граф не має ребер").pack()
    for u, v in edges:
        fr = tk.Frame(scrollable_frame, bg="#f7fbff", bd=1, relief="solid")
        fr.pack(fill="x", padx=4, pady=3)
        lbl = tk.Label(fr, text=f"{u} -> {v}" if G.is_directed() else f"{u} -- {v}",
                       font=("Segoe UI", 10), bg="#f7fbff")
        lbl.pack(side="left", padx=6)

def find_hamiltonian_cycles_and_search_tree(G):
    """
    Повертає:
      - список циклiв (кожен як список вершин у порядку циклу)
      - дерево пошуку як networkx.DiGraph (вершини нумеруються як індекси у шляхах або 'root' і т.д.)
    Алгоритм: перебір (backtracking) — для простого графа.
    Для неорієнтованого графа цикл нормалізуємо для унікальності (ротація + інверсія).
    """
    if G is None or len(G) == 0:
        return [], nx.DiGraph()

    n = G.number_of_nodes()
    nodes = list(G.nodes())
    is_directed = G.is_directed()

    # help: встановимо нормалізацію циклу (для неорієнтованого)
    def normalize_cycle(cycle):
        # cycle — список вершин, цикл починається й повертається на початок не включаючи повтор
        # повертаємо мінімальну ротацію або її реверс
        best = None
        L = len(cycle)
        for shift in range(L):
            rot = cycle[shift:] + cycle[:shift]
            if best is None or tuple(rot) < tuple(best):
                best = list(rot)
        rev = list(reversed(cycle))
        for shift in range(L):
            rot = rev[shift:] + rev[:shift]
            if tuple(rot) < tuple(best):
                best = list(rot)
        return tuple(best)

    found_cycles = set()
    cycles = []

    # Дерево пошуку: зв'язки між станами - кожен стан представимо як tuple(path)
    search_tree = nx.DiGraph()
    root = tuple()  # пустий шлях як корінь
    search_tree.add_node(root)

    # рекурсивний backtracking
    def backtrack(path):
        # запис у дерево: якщо path має попередника, додати ребро prev -> path
        if len(path) >= 1:
            prev = tuple(path[:-1])
            cur = tuple(path)
            if not search_tree.has_node(cur):
                search_tree.add_node(cur)
            if not search_tree.has_edge(prev, cur):
                search_tree.add_edge(prev, cur)

        if len(path) == n:
            # закриття циклу: перевірити наявність ребра між останньою і першою для циклa
            start = path[0]
            last = path[-1]
            if G.has_edge(last, start):
                # знайшли гамільтоновий цикл
                cycle = list(path)
                # нормалізувати для уникнення дублікатів (тільки для неорієнтованого)
                if not is_directed:
                    key = normalize_cycle(cycle)
                else:
                    key = tuple(cycle)  # для орієнтованого враховуємо порядок
                if key not in found_cycles:
                    found_cycles.add(key)
                    cycles.append(list(key))
            return

        # простий перебір сусідів останньої вершини
        if len(path) == 0:
            # старт з кожної вершини (щоб знайти всі цикли)
            for v in nodes:
                if tuple([v]) not in search_tree:
                    search_tree.add_node(tuple([v]))
                # edge root -> (v,)
                if not search_tree.has_edge(root, tuple([v])):
                    search_tree.add_edge(root, tuple([v]))
                backtrack([v])
        else:
            last = path[-1]
            for nb in G.neighbors(last):
                if nb not in path:
                    backtrack(path + [nb])

    backtrack([])
    return cycles, search_tree

# -----------------------
# Візуалізація: граф + підсвічені цикли, дерево пошуку окремо
# -----------------------
def visualize_cycles_and_tree(G, cycles, search_tree):
    # Створимо нове вікно tkinter для візуалізації
    vis_win = tk.Toplevel(root)
    vis_win.title("Візуалізація: граф та дерево пошуку")
    vis_win.geometry("1000x520")

    # Панелі (ліва — граф, права — дерево)
    left_frame = tk.Frame(vis_win)
    left_frame.pack(side="left", fill="both", expand=True)
    right_frame = tk.Frame(vis_win)
    right_frame.pack(side="right", fill="both", expand=True)

    # --- Ліва: граф з підсвіченими циклами ---
    fig1 = plt.Figure(figsize=(6,5))
    ax1 = fig1.add_subplot(111)
    canvas1 = FigureCanvasTkAgg(fig1, master=left_frame)
    canvas1.get_tk_widget().pack(fill="both", expand=True)

    pos = nx.kamada_kawai_layout(G)
    ax1.set_title("Граф — підсвічені гамільтонові цикли")
    ax1.axis("off")

    # малюємо весь граф
    nx.draw_networkx_nodes(G, pos, ax=ax1, node_color="#add8e6", node_size=450)
    nx.draw_networkx_labels(G, pos, ax=ax1)
    nx.draw_networkx_edges(G, pos, ax=ax1, edge_color="gray", arrows=G.is_directed())

    # якщо є цикли — підсвітимо перший червоним, інші іншим кольором
    colors = ["red", "orange", "magenta", "green", "blue"]
    for idx, cyc in enumerate(cycles):
        cyc_edges = list(zip(cyc, cyc[1:] + cyc[:1]))  # цикл замкнутий
        color = colors[idx % len(colors)]
        nx.draw_networkx_edges(G, pos, edgelist=cyc_edges, width=3, edge_color=color, ax=ax1, arrows=G.is_directed())
        # підкреслимо вершини циклу
        nx.draw_networkx_nodes(G, pos, nodelist=cyc, node_color=color, node_size=500, ax=ax1)

    if not cycles:
        ax1.text(0.5, 0.02, "Гамільтонових циклів не знайдено", transform=ax1.transAxes, ha="center", color="darkred")

    canvas1.draw()

    # --- Права: дерево пошуку (візуалізуємо як орієнтований граф) ---
    fig2 = plt.Figure(figsize=(6,5))
    ax2 = fig2.add_subplot(111)
    canvas2 = FigureCanvasTkAgg(fig2, master=right_frame)
    canvas2.get_tk_widget().pack(fill="both", expand=True)

    ax2.set_title("Дерево пошуку (стани — шлях як tuple)")
    ax2.axis("off")

    # Для дерева пошуку створимо компактний layout: використаємо tree_layout з networkx (graphviz не гарантуємо)
    try:
        pos_tree = nx.spring_layout(search_tree, seed=42, k=0.8)
    except Exception:
        pos_tree = nx.random_layout(search_tree)

    # Для читабельності, підписи вершин обріжемо: покажемо лише останню вершину шляху або "root"
    labels = {}
    for node in search_tree.nodes():
        if node == tuple():
            labels[node] = "root"
        else:
            labels[node] = str(node[-1])  # остання вершина у шляху

    nx.draw_networkx_nodes(search_tree, pos_tree, ax=ax2, node_size=120, node_color="#fff2cc")
    nx.draw_networkx_edges(search_tree, pos_tree, ax=ax2, arrows=True, arrowstyle='-|>', arrowsize=10)
    nx.draw_networkx_labels(search_tree, pos_tree, labels=labels, font_size=8, ax=ax2)

    canvas2.draw()

# -----------------------
# Обробник кнопки: знайти цикли та візуалізувати
# -----------------------
def on_find_hamiltonian():
    G = current_G
    if G is None:
        # якщо граф не завантажено, спробуємо побудувати
        G = build_graph_from_matrix()
        if G is None:
            return

    # прості попередні перевірки
    if G.number_of_nodes() < 3:
        messagebox.showinfo("Результат", "Для гамільтонового циклу потрібно ≥ 3 вершини.")
        return

    # знаходимо цикли та дерево пошуку
    cycles, search_tree = find_hamiltonian_cycles_and_search_tree(G)

    # відобразимо результати у текстовому полі
    if not cycles:
        result_text.set("Гамільтонових циклів не знайдено.")
    else:
        # коротко виведемо знайдені цикли
        s = f"Знайдено {len(cycles)} гамільтонових цикл(ів):\n"
        for cyc in cycles:
            s += " → ".join(map(str, cyc)) + " → " + str(cyc[0]) + "\n"
        result_text.set(s)

    # візуалізуємо
    visualize_cycles_and_tree(G, cycles, search_tree)

# -----------------------
# GUI
# -----------------------
root = tk.Tk()
root.title("Перевірка гамільтонових циклів (через дерево пошуку)")
root.geometry("760x700")
root.configure(bg="#f7fbff")

title = tk.Label(root, text="Hamiltonian cycles via search tree", font=("Segoe UI", 16, "bold"), bg="#f7fbff", fg="#003366")
title.pack(pady=8)

top_frame = tk.Frame(root, bg="#eaf2ff", bd=2, relief="solid")
top_frame.pack(padx=10, pady=6, fill="x")

tk.Label(top_frame, text="Введіть матрицю:", bg="#eaf2ff", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", padx=6, pady=4)
text_matrix = tk.Text(top_frame, width=40, height=7, font=("Consolas", 10))
text_matrix.grid(row=1, column=0, rowspan=3, padx=6, pady=6)

matrix_type_var = tk.StringVar(value="adjacency")
tk.Radiobutton(top_frame, text="Матриця суміжності", variable=matrix_type_var, value="adjacency", bg="#eaf2ff").grid(row=1, column=1, sticky="w", padx=6)
tk.Radiobutton(top_frame, text="Матриця інцидентності", variable=matrix_type_var, value="incidence", bg="#eaf2ff").grid(row=2, column=1, sticky="w", padx=6)

btn_load = tk.Button(top_frame, text="Завантажити/Оновити граф", command=build_graph_from_matrix, bg="#0066cc", fg="white")
btn_load.grid(row=3, column=1, padx=6, pady=6, sticky="ew")

status_label = tk.Label(root, text="Граф не завантажено", bg="#f7fbff", fg="#555")
status_label.pack()

mid_frame = tk.Frame(root, bd=2, relief="solid", bg="white")
mid_frame.pack(padx=10, pady=6, fill="both", expand=True)

canvas_frame = tk.Canvas(mid_frame, bg="white")
scrollbar = tk.Scrollbar(mid_frame, orient="vertical", command=canvas_frame.yview)
scrollable_frame = tk.Frame(canvas_frame, bg="white")
scrollable_frame.bind("<Configure>", lambda e: canvas_frame.configure(scrollregion=canvas_frame.bbox("all")))
canvas_frame.create_window((0,0), window=scrollable_frame, anchor="nw")
canvas_frame.configure(yscrollcommand=scrollbar.set)
canvas_frame.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# кнопки знизу
bottom = tk.Frame(root, bg="#f7fbff")
bottom.pack(pady=8)

btn_show_edges = tk.Button(bottom, text="Показати ребра", command=load_edges_ui, bg="#999", fg="white")
btn_show_edges.grid(row=0, column=0, padx=6)

btn_find = tk.Button(bottom, text="Знайти гамільтонові цикли", command=on_find_hamiltonian, bg="#007acc", fg="white", font=("Segoe UI", 10, "bold"))
btn_find.grid(row=0, column=1, padx=6)

result_text = tk.StringVar()
lbl_res = tk.Label(root, textvariable=result_text, bg="#f7fbff", fg="#003366", justify="left", font=("Segoe UI", 10))
lbl_res.pack(padx=10, pady=6, fill="x")

# приклад матриці для швидкого тесту (необов'язково)
example = """0 1 1 0
1 0 1 1
1 1 0 1
0 1 1 0"""
text_matrix.insert("1.0", example)

root.mainloop()
