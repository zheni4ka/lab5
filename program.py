import tkinter as tk
import math
import time

class HamiltonianVisualizer:
    def __init__(self, root, adj_matrix):
        self.root = root
        self.root.title("Гамільтонів цикл + Дерево пошуку")
        self.adj_matrix = adj_matrix
        self.num_vertices = len(adj_matrix)
        
        # Canvas
        self.width = 600
        self.height = 600
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="white")
        self.canvas.pack()

        # Параметри графа
        self.center_x = self.width // 2
        self.center_y = self.height // 2
        self.radius = 200
        self.node_radius = 20
        self.node_coords = self.calculate_positions()

        # Кнопка запуску
        self.btn_run = tk.Button(
            root, 
            text="Запустити та вивести дерево в консоль",
            command=self.run_algorithm,
            font=("Arial", 12),
            bg="#dddddd"
        )
        self.btn_run.pack(pady=10)

        self.draw_graph()

    def calculate_positions(self):
        coords = []
        angle_step = 2 * math.pi / self.num_vertices
        for i in range(self.num_vertices):
            angle = i * angle_step - math.pi / 2
            x = self.center_x + self.radius * math.cos(angle)
            y = self.center_y + self.radius * math.sin(angle)
            coords.append((x, y))
        return coords

    def draw_graph(self):
        self.canvas.delete("all")
        # Ребра
        for i in range(self.num_vertices):
            for j in range(i + 1, self.num_vertices):
                if self.adj_matrix[i][j] == 1:
                    x1, y1 = self.node_coords[i]
                    x2, y2 = self.node_coords[j]
                    self.canvas.create_line(x1, y1, x2, y2, fill="lightgray", width=2)

        # Вершини
        for i, (x, y) in enumerate(self.node_coords):
            self.canvas.create_oval(
                x - self.node_radius, y - self.node_radius,
                x + self.node_radius, y + self.node_radius,
                fill="lightblue",
                outline="black"
            )
            self.canvas.create_text(x, y, text=str(i), font=("Arial", 14, "bold"))

    # ======== ПІДСВІЧУВАННЯ =========
    def animate_highlight(self, color, x, y, tag):
        """Плавне моргання вершини"""
        for w in range(2, 6):
            self.canvas.delete(tag)
            self.canvas.create_oval(
                x - self.node_radius - w,
                y - self.node_radius - w,
                x + self.node_radius + w,
                y + self.node_radius + w,
                outline=color,
                width=3,
                tags=tag
            )
            self.root.update()
            time.sleep(0.05)

    def highlight_current(self, v):
        """Зелена підсвітка поточної вершини"""
        self.canvas.delete("current_v")
        x, y = self.node_coords[v]
        self.animate_highlight("green", x, y, "current_v")

    def highlight_previous(self, v):
        """Жовта підсвітка попередньої вершини"""
        self.canvas.delete("prev_v")
        x, y = self.node_coords[v]
        self.animate_highlight("gold", x, y, "prev_v")

    def clear_highlights(self):
        self.canvas.delete("current_v")
        self.canvas.delete("prev_v")

    # ======== ЛОГІКА ПОШУКУ =========
    def is_safe(self, v, path):
        if self.adj_matrix[path[-1]][v] == 0:
            return False
        if v in path:
            return False
        return True

    def hamiltonian_util(self, path):
        depth = len(path) - 1
        prefix = "    " * depth + "|-- "

        if len(path) == self.num_vertices:
            if self.adj_matrix[path[-1]][path[0]] == 1:
                print(f"{prefix}[УСПІХ] Замикаємо на {path[0]}! Шлях: {path + [path[0]]}")
                return True
            else:
                print(f"{prefix}[ТУПИК] Немає шляху назад до {path[0]}")
                return False

        for v in range(1, self.num_vertices):

            if self.is_safe(v, path):

                # Підсвічування попередньої вершини
                self.highlight_previous(path[-1])

                # Підсвічування поточної вершини
                self.highlight_current(v)

                print(f"{prefix}Вхід у вузол {v} (Шлях: {path + [v]})")

                path.append(v)

                if self.hamiltonian_util(path):
                    return True

                # BACKTRACK
                path.pop()
                print(f"{'    ' * (depth + 1)}|-- [BACKTRACK] Повернення з {v}")

                # Очищення після повернення
                self.clear_highlights()

        return False

    def highlight_path(self, path):
        for k in range(len(path) - 1):
            u, v = path[k], path[k+1]
            x1, y1 = self.node_coords[u]
            x2, y2 = self.node_coords[v]
            self.canvas.create_line(x1, y1, x2, y2, fill="red", width=4, tags="path")
            self.root.update()
            self.root.after(400)

    def run_algorithm(self):
        self.canvas.delete("path")
        self.clear_highlights()

        print("\n" + "="*40)
        print(" ПОБУДОВА ДЕРЕВА ПОШУКУ (КОНСОЛЬ)")
        print("="*40)
        print("Root: 0")

        path = [0]
        self.highlight_current(0)

        if self.hamiltonian_util(path):
            full_path = path + [path[0]]
            print("\n>>> РЕЗУЛЬТАТ: Цикл знайдено! <<<")
            self.highlight_path(full_path)
            tk.Label(self.root, text=f"Цикл: {full_path}", fg="green").pack()
        else:
            print("\n>>> РЕЗУЛЬТАТ: Цикл не знайдено <<<")
            tk.Label(self.root, text="Цикл не знайдено", fg="red").pack()


# ======== Запуск ========
if __name__ == "__main__":
    graph_matrix = [
      #  0  1  2  3  4  5  6  7
        [0, 1, 0, 1, 1, 0, 0, 0], # 0
        [1, 0, 1, 0, 0, 1, 0, 0], # 1
        [0, 1, 0, 1, 0, 0, 1, 0], # 2
        [1, 0, 1, 0, 0, 0, 0, 1], # 3
        [1, 0, 0, 0, 0, 1, 0, 1], # 4
        [0, 1, 0, 0, 1, 0, 1, 0], # 5
        [0, 0, 1, 0, 0, 1, 0, 1], # 6
        [0, 0, 0, 1, 1, 0, 1, 0]  # 7
    ]

    root = tk.Tk()
    app = HamiltonianVisualizer(root, graph_matrix)
    root.mainloop()
