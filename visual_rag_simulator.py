import tkinter as tk
from tkinter import messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle
import re
import os


# ================== RESOURCE MANAGER ==================
class ResourceManager:
    def __init__(self):
        self.graph = nx.DiGraph()

    def reset(self):
        self.graph.clear()

    def add_process(self, p):
        self.graph.add_node(p, type="process")

    def add_resource(self, r):
        self.graph.add_node(r, type="resource")

    def allocate(self, r, p):
        self.graph.add_edge(r, p)

    def request(self, p, r):
        self.graph.add_edge(p, r)

    def detect_deadlock(self):
        cycles = list(nx.simple_cycles(self.graph))
        return cycles[0] if cycles else None

    def remove_process(self, p):
        if p in self.graph:
            self.graph.remove_node(p)

    def remove_resource(self, r):
        if r in self.graph:
            self.graph.remove_node(r)

    def remove_edge(self, u, v):
        if self.graph.has_edge(u, v):
            self.graph.remove_edge(u, v)


# ================== MAIN APP ==================
class RAGApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Resource Allocation Graph Simulator")
        self.root.state("zoomed")

        self.rm = ResourceManager()
        self.deadlock_found = False
        self.deadlock_cycle = None

        self.left = tk.Frame(root, width=380, bg="#020617")
        self.left.pack(side=tk.LEFT, fill=tk.Y)

        self.right = tk.Frame(root, bg="white")
        self.right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.build_ui()
        self.build_canvas()

    # ---------------- VALIDATION ----------------
    def validate_node_id(self, node_id):
        """Validate node ID format (P1, R1, etc.)"""
        if not node_id:
            return False, "Node ID cannot be empty"
        if not re.match(r'^[PR]\d+$', node_id.upper()):
            return False, "Node ID must start with 'P' or 'R' followed by digits (e.g., P1, R2)"
        return True, ""

    def node_exists(self, node_id):
        """Check if node exists in graph"""
        return node_id.upper() in self.rm.graph.nodes

    def clear_entries(self):
        """Clear all entry fields"""
        self.node_entry.delete(0, tk.END)
        self.p_entry.delete(0, tk.END)
        self.r_entry.delete(0, tk.END)

    # ---------------- UI ----------------
    def build_ui(self):
        tk.Label(self.left, text="RAG CONTROL PANEL",
                 fg="#38bdf8", bg="#020617",
                 font=("Segoe UI", 16, "bold")).pack(pady=10)

        tk.Label(self.left, text="Node ID (P1 / R1)",
                 bg="#020617", fg="white").pack()
        self.node_entry = tk.Entry(self.left)
        self.node_entry.pack(fill=tk.X, padx=10)

        tk.Button(self.left, text="Add Process",
                  command=self.add_process).pack(fill=tk.X, padx=10)
        tk.Button(self.left, text="Add Resource",
                  command=self.add_resource).pack(fill=tk.X, padx=10)

        tk.Button(self.left, text="Remove Process",
                  bg="#dc2626", fg="white", command=self.remove_process).pack(fill=tk.X, padx=10, pady=2)
        tk.Button(self.left, text="Remove Resource",
                  bg="#dc2626", fg="white", command=self.remove_resource).pack(fill=tk.X, padx=10, pady=2)

        tk.Label(self.left, text="Process ID",
                 bg="#020617", fg="white").pack()
        self.p_entry = tk.Entry(self.left)
        self.p_entry.pack(fill=tk.X, padx=10)

        tk.Label(self.left, text="Resource ID",
                 bg="#020617", fg="white").pack()
        self.r_entry = tk.Entry(self.left)
        self.r_entry.pack(fill=tk.X, padx=10)

        tk.Button(self.left, text="Allocate (R → P)",
                  bg="#a78bfa", command=self.allocate).pack(fill=tk.X, padx=10, pady=3)

        tk.Button(self.left, text="Request (P → R)",
                  bg="#fb7185", command=self.request).pack(fill=tk.X, padx=10, pady=3)

        tk.Label(self.left, text="Write / Type Theory Question",
                 bg="#020617", fg="white",
                 font=("Segoe UI", 11, "bold")).pack(pady=6)

        self.theory_box = tk.Text(self.left, height=6,
                                  bg="#020617", fg="#e5e7eb",
                                  font=("Consolas", 10))
        self.theory_box.pack(fill=tk.X, padx=10)

        tk.Button(self.left, text="Draw Diagram from Typed Question",
                  bg="#22c55e", command=self.draw_from_text).pack(fill=tk.X, padx=10, pady=6)

        tk.Button(self.left, text="Detect Deadlock",
                  bg="#ef4444", fg="white",
                  command=self.detect_deadlock).pack(fill=tk.X, padx=10, pady=6)

        tk.Button(self.left, text="Save Graph Image",
                  bg="#10b981", fg="white",
                  command=self.save_graph).pack(fill=tk.X, padx=10, pady=6)

        tk.Button(self.left, text="Reset",
                  bg="#94a3b8", command=self.reset).pack(fill=tk.X, padx=10)

    # ---------------- CANVAS ----------------
    def build_canvas(self):
        self.fig, self.ax = plt.subplots(figsize=(11, 8))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # ---------------- PARSER ----------------
    def parse_text(self, text):
        for raw in text.splitlines():
            line = re.sub(r"\s+", " ", raw.upper())

            a = re.search(r"(R\d+) IS ALLOCATED TO (P\d+)", line)
            if a:
                r, p = a.groups()
                self.rm.add_resource(r)
                self.rm.add_process(p)
                self.rm.allocate(r, p)
                continue

            b = re.search(r"(P\d+) REQUESTS (R\d+)", line)
            if b:
                p, r = b.groups()
                self.rm.add_process(p)
                self.rm.add_resource(r)
                self.rm.request(p, r)

    # ---------------- ACTIONS ----------------
    def draw_from_text(self):
        self.reset()
        self.parse_text(self.theory_box.get(1.0, tk.END))
        self.draw()

    def add_process(self):
        node_id = self.node_entry.get().strip()
        valid, msg = self.validate_node_id(node_id)
        if not valid:
            messagebox.showerror("Invalid Input", msg)
            return
        if self.node_exists(node_id):
            messagebox.showerror("Duplicate Node", f"Node {node_id.upper()} already exists")
            return
        self.rm.add_process(node_id.upper())
        messagebox.showinfo("Success", f"Process {node_id.upper()} added successfully")
        self.clear_entries()
        self.draw()

    def add_resource(self):
        node_id = self.node_entry.get().strip()
        valid, msg = self.validate_node_id(node_id)
        if not valid:
            messagebox.showerror("Invalid Input", msg)
            return
        if self.node_exists(node_id):
            messagebox.showerror("Duplicate Node", f"Node {node_id.upper()} already exists")
            return
        self.rm.add_resource(node_id.upper())
        messagebox.showinfo("Success", f"Resource {node_id.upper()} added successfully")
        self.clear_entries()
        self.draw()

    def allocate(self):
        r_id = self.r_entry.get().strip()
        p_id = self.p_entry.get().strip()

        valid_r, msg_r = self.validate_node_id(r_id)
        valid_p, msg_p = self.validate_node_id(p_id)

        if not valid_r:
            messagebox.showerror("Invalid Resource ID", msg_r)
            return
        if not valid_p:
            messagebox.showerror("Invalid Process ID", msg_p)
            return

        if not self.node_exists(r_id):
            messagebox.showerror("Resource Not Found", f"Resource {r_id.upper()} does not exist")
            return
        if not self.node_exists(p_id):
            messagebox.showerror("Process Not Found", f"Process {p_id.upper()} does not exist")
            return

        self.rm.allocate(r_id.upper(), p_id.upper())
        messagebox.showinfo("Success", f"Resource {r_id.upper()} allocated to Process {p_id.upper()}")
        self.clear_entries()
        self.draw()

    def request(self):
        p_id = self.p_entry.get().strip()
        r_id = self.r_entry.get().strip()

        valid_p, msg_p = self.validate_node_id(p_id)
        valid_r, msg_r = self.validate_node_id(r_id)

        if not valid_p:
            messagebox.showerror("Invalid Process ID", msg_p)
            return
        if not valid_r:
            messagebox.showerror("Invalid Resource ID", msg_r)
            return

        if not self.node_exists(p_id):
            messagebox.showerror("Process Not Found", f"Process {p_id.upper()} does not exist")
            return
        if not self.node_exists(r_id):
            messagebox.showerror("Resource Not Found", f"Resource {r_id.upper()} does not exist")
            return

        self.rm.request(p_id.upper(), r_id.upper())
        messagebox.showinfo("Success", f"Process {p_id.upper()} requested Resource {r_id.upper()}")
        self.clear_entries()
        self.draw()

    def remove_process(self):
        node_id = self.node_entry.get().strip()
        valid, msg = self.validate_node_id(node_id)
        if not valid:
            messagebox.showerror("Invalid Input", msg)
            return
        if not self.node_exists(node_id):
            messagebox.showerror("Process Not Found", f"Process {node_id.upper()} does not exist")
            return
        if self.rm.graph.nodes[node_id.upper()]["type"] != "process":
            messagebox.showerror("Invalid Type", f"{node_id.upper()} is not a process")
            return
        self.rm.remove_process(node_id.upper())
        messagebox.showinfo("Success", f"Process {node_id.upper()} removed successfully")
        self.clear_entries()
        self.draw()

    def remove_resource(self):
        node_id = self.node_entry.get().strip()
        valid, msg = self.validate_node_id(node_id)
        if not valid:
            messagebox.showerror("Invalid Input", msg)
            return
        if not self.node_exists(node_id):
            messagebox.showerror("Resource Not Found", f"Resource {node_id.upper()} does not exist")
            return
        if self.rm.graph.nodes[node_id.upper()]["type"] != "resource":
            messagebox.showerror("Invalid Type", f"{node_id.upper()} is not a resource")
            return
        self.rm.remove_resource(node_id.upper())
        messagebox.showinfo("Success", f"Resource {node_id.upper()} removed successfully")
        self.clear_entries()
        self.draw()

    def detect_deadlock(self):
        self.deadlock_cycle = self.rm.detect_deadlock()
        self.deadlock_found = bool(self.deadlock_cycle)

        if self.deadlock_found:
            messagebox.showwarning(
                "Deadlock Detected",
                " → ".join(self.deadlock_cycle + [self.deadlock_cycle[0]])
            )
        else:
            messagebox.showinfo("Safe State", "No Deadlock")

        self.draw()

    def save_graph(self):
        try:
            from tkinter import filedialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
            )
            if file_path:
                self.fig.savefig(file_path, dpi=300, bbox_inches='tight')
                messagebox.showinfo("Success", f"Graph saved as {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save graph: {str(e)}")

    # ---------------- DRAW GRAPH ----------------
    def draw(self):
        self.ax.clear()

        if not self.rm.graph.nodes:
            self.canvas.draw()
            return

        pos = nx.spring_layout(self.rm.graph, seed=42, k=2.2)

        # Draw processes
        for n, (x, y) in pos.items():
            if self.rm.graph.nodes[n]["type"] == "process":
                self.ax.scatter(x, y, s=3200, c="#38bdf8", zorder=3)
                self.ax.text(x, y, n, ha="center", va="center", fontsize=12, zorder=4)

        # Draw resources (LARGE RECTANGLE)
        for n, (x, y) in pos.items():
            if self.rm.graph.nodes[n]["type"] == "resource":
                if self.deadlock_found:
                    rect = Rectangle(
                        (x - 0.14, y - 0.06),
                        0.28, 0.12,
                        facecolor="#fb923c",
                        edgecolor="black",
                        linewidth=2,
                        zorder=3
                    )
                    self.ax.add_patch(rect)
                else:
                    self.ax.scatter(x, y, s=3200, c="#4ade80", zorder=3)

                self.ax.text(x, y, n, ha="center", va="center", fontsize=12, zorder=4)

        # Draw edges (VISIBLE ARROWS)
        if self.deadlock_found and self.deadlock_cycle:
            # Separate cycle edges from non-cycle edges
            cycle_edges = []
            for i in range(len(self.deadlock_cycle)):
                u = self.deadlock_cycle[i]
                v = self.deadlock_cycle[(i + 1) % len(self.deadlock_cycle)]
                if self.rm.graph.has_edge(u, v):
                    cycle_edges.append((u, v))

            # Draw non-cycle edges in black
            non_cycle_edges = [e for e in self.rm.graph.edges() if e not in cycle_edges]
            nx.draw_networkx_edges(
                self.rm.graph, pos,
                edgelist=non_cycle_edges,
                arrows=True,
                arrowstyle='-|>',
                arrowsize=28,
                edge_color="#111827",
                width=2.2,
                ax=self.ax
            )

            # Draw cycle edges in red
            nx.draw_networkx_edges(
                self.rm.graph, pos,
                edgelist=cycle_edges,
                arrows=True,
                arrowstyle='-|>',
                arrowsize=28,
                edge_color="red",
                width=3.0,
                ax=self.ax
            )
        else:
            # Draw all edges in black if no deadlock
            nx.draw_networkx_edges(
                self.rm.graph, pos,
                arrows=True,
                arrowstyle='-|>',
                arrowsize=28,
                edge_color="#111827",
                width=2.2,
                ax=self.ax
            )

        # Show deadlock cycle text
        if self.deadlock_found:
            cycle_text = "Deadlock Cycle: " + " → ".join(self.deadlock_cycle + [self.deadlock_cycle[0]])
            self.ax.text(0.5, -0.08, cycle_text,
                         transform=self.ax.transAxes,
                         ha="center", fontsize=13,
                         color="red", fontweight="bold")

        self.ax.set_title("Resource Allocation Graph", fontsize=16)
        self.ax.axis("off")
        self.canvas.draw()

    # ---------------- RESET ----------------
    def reset(self):
        self.rm.reset()
        self.deadlock_found = False
        self.deadlock_cycle = None
        self.ax.clear()
        self.canvas.draw()


# ================== RUN ==================
if __name__ == "__main__":
    root = tk.Tk()
    app = RAGApp(root)
    root.mainloop()
