
"""
Fourier Structural Lab
Application pédagogique pour l'analyse d'une charge rectangulaire périodique
par série de Fourier et la réponse stationnaire d'un système SDOF amorti.

Dépendances : Python standard uniquement (tkinter, math).
Lancement : python fourier_structural_lab.py
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox


class FourierStructuralLab:
    def __init__(self, root):
        self.root = root
        self.root.title("Fourier Structural Lab | Dynamic Structural Dynamics")
        self.root.geometry("1180x820")
        self.root.minsize(900, 650)
        self.root.configure(bg="#eef2f7")

        self.vars = {
            "m": tk.StringVar(value="2.0"),
            "k": tk.StringVar(value="200"),
            "F0": tk.StringVar(value="20"),
            "T": tk.StringVar(value=str(math.pi)),
            "zeta": tk.StringVar(value="5"),
            "N": tk.StringVar(value="15"),
            "cycles": tk.StringVar(value="3"),
        }
        self.result_text = tk.StringVar(
            value="Entrez les paramètres puis cliquez sur « Calculer »."
        )
        self.last_result = None

        self._build_ui()
        self.root.after(250, self.calculate)

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#17365d", padx=18, pady=14)
        header.pack(fill="x")

        tk.Label(
            header, text="FOURIER STRUCTURAL LAB",
            bg="#17365d", fg="white",
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Série de Fourier • Système à un degré de liberté (SDOF)",
            bg="#17365d", fg="#dce8f7",
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(3, 0))

        body = tk.Frame(self.root, bg="#eef2f7", padx=14, pady=12)
        body.pack(fill="both", expand=True)

        left = tk.Frame(
            body, bg="white", padx=14, pady=12,
            highlightbackground="#d6deea", highlightthickness=1
        )
        left.pack(side="left", fill="y", padx=(0, 12))

        tk.Label(
            left, text="PARAMÈTRES DU SYSTÈME",
            bg="white", fg="#17365d",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 10))

        fields = [
            ("Masse m (tonnes)", "m"),
            ("Raideur k (kN/m)", "k"),
            ("Force maximale F₀ (kN)", "F0"),
            ("Période de la charge T (s)", "T"),
            ("Amortissement ζ (%)", "zeta"),
            ("Nombre d'harmoniques", "N"),
            ("Nombre de périodes affichées", "cycles"),
        ]

        for label, key in fields:
            tk.Label(
                left, text=label, bg="white",
                fg="#334155", font=("Segoe UI", 9)
            ).pack(anchor="w", pady=(7, 2))

            entry = ttk.Entry(
                left, textvariable=self.vars[key], width=25
            )
            entry.pack(anchor="w", ipady=4)

        ttk.Button(
            left, text="Calculer", command=self.calculate
        ).pack(fill="x", pady=(16, 6))

        ttk.Button(
            left, text="Restaurer l'exemple", command=self.reset
        ).pack(fill="x", pady=3)

        tk.Label(
            left, text="Modèle de charge",
            bg="white", fg="#17365d",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(18, 5))

        tk.Label(
            left,
            text="F(t) = F₀ pendant la première moitié\n"
                 "de chaque période, puis 0.\n\n"
                 "Réponse calculée : régime permanent\n"
                 "(la réponse transitoire initiale\n"
                 "n'est pas incluse).",
            bg="white", fg="#475569",
            justify="left", font=("Segoe UI", 9)
        ).pack(anchor="w")

        right = tk.Frame(body, bg="#eef2f7")
        right.pack(side="left", fill="both", expand=True)

        self.summary = tk.Label(
            right, textvariable=self.result_text,
            bg="white", fg="#17365d",
            justify="left", anchor="w",
            padx=12, pady=10, font=("Segoe UI", 10),
            highlightbackground="#d6deea",
            highlightthickness=1
        )
        self.summary.pack(fill="x", pady=(0, 10))

        plots = tk.Frame(right, bg="#eef2f7")
        plots.pack(fill="both", expand=True)

        self.force_canvas = tk.Canvas(
            plots, bg="white", height=170,
            highlightthickness=1,
            highlightbackground="#d6deea"
        )
        self.force_canvas.pack(fill="both", expand=True, pady=(0, 8))

        self.response_canvas = tk.Canvas(
            plots, bg="white", height=210,
            highlightthickness=1,
            highlightbackground="#d6deea"
        )
        self.response_canvas.pack(fill="both", expand=True, pady=(0, 8))

        table_frame = tk.Frame(
            right, bg="white",
            highlightbackground="#d6deea",
            highlightthickness=1
        )
        table_frame.pack(fill="both", expand=True)

        tk.Label(
            table_frame, text="TABLEAU DES HARMONIQUES",
            bg="white", fg="#17365d",
            font=("Segoe UI", 10, "bold"),
            padx=8, pady=6
        ).pack(anchor="w")

        columns = ("n", "omega", "bn", "r", "x", "phi", "status")

        self.table = ttk.Treeview(
            table_frame, columns=columns,
            show="headings", height=7
        )

        headings = {
            "n": "n",
            "omega": "ωₙ (rad/s)",
            "bn": "bₙ (kN)",
            "r": "rₙ",
            "x": "Xₙ (mm)",
            "phi": "φₙ (°)",
            "status": "État"
        }

        widths = {
            "n": 38, "omega": 105, "bn": 90,
            "r": 65, "x": 90, "phi": 85, "status": 105
        }

        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(
                col, width=widths[col], anchor="center"
            )

        self.table.pack(fill="both", expand=True, padx=7, pady=(0, 7))

        self.table.tag_configure(
            "resonance", background="#ffe2df"
        )
        self.table.tag_configure(
            "normal", background="white"
        )

        footer = tk.Label(
            self.root,
            text="Outil pédagogique — charge rectangulaire périodique et oscillateur SDOF amorti",
            bg="#eef2f7", fg="#64748b",
            font=("Segoe UI", 8)
        )
        footer.pack(pady=(0, 6))

    def reset(self):
        defaults = {
            "m": "2.0",
            "k": "200",
            "F0": "20",
            "T": str(math.pi),
            "zeta": "5",
            "N": "15",
            "cycles": "3"
        }

        for key, value in defaults.items():
            self.vars[key].set(value)

        self.calculate()

    def _read_inputs(self):
        try:
            m = float(self.vars["m"].get())
            k = float(self.vars["k"].get())
            f0 = float(self.vars["F0"].get())
            period = float(self.vars["T"].get())
            zeta = float(self.vars["zeta"].get()) / 100.0
            nmax = int(self.vars["N"].get())
            cycles = float(self.vars["cycles"].get())

            if m <= 0 or k <= 0 or period <= 0 or f0 < 0:
                raise ValueError(
                    "La masse, la raideur et la période doivent être positives ; F₀ doit être ≥ 0."
                )

            if not (0 <= zeta <= 1):
                raise ValueError(
                    "L'amortissement doit être compris entre 0 et 100 %."
                )

            if not (1 <= nmax <= 100):
                raise ValueError(
                    "Le nombre d'harmoniques doit être entre 1 et 100."
                )

            if not (1 <= cycles <= 10):
                raise ValueError(
                    "Le nombre de périodes affichées doit être entre 1 et 10."
                )

            return m, k, f0, period, zeta, nmax, cycles

        except ValueError as exc:
            raise ValueError(str(exc) or "Vérifiez les valeurs saisies.")

    def calculate(self):
        try:
            m_t, k_kn, f0_kn, period, zeta, nmax, cycles = (
                self._read_inputs()
            )
        except ValueError as exc:
            messagebox.showerror("Paramètres invalides", str(exc))
            return

        # Conversion des unités vers le système SI.
        m = m_t * 1000.0
        k = k_kn * 1000.0
        f0 = f0_kn * 1000.0

        omega_n = math.sqrt(k / m)
        omega = 2.0 * math.pi / period

        mean_force = f0 / 2.0
        mean_disp = mean_force / k

        harmonics = []
        resonant = []

        for n in range(1, nmax + 1):
            bn = f0 * (1.0 - math.cos(n * math.pi)) / (n * math.pi)

            wn = n * omega
            r = wn / omega_n

            denom = math.sqrt(
                (1.0 - r * r) ** 2 +
                (2.0 * zeta * r) ** 2
            )

            amp = (
                abs(bn) / k / denom
                if denom > 1e-14
                else float("inf")
            )

            phase = math.degrees(
                math.atan2(
                    2.0 * zeta * r,
                    1.0 - r * r
                )
            )

            near = abs(r - 1.0) < 0.05

            if near:
                resonant.append(n)

            harmonics.append({
                "n": n,
                "bn": bn / 1000.0,
                "wn": wn,
                "r": r,
                "amp": amp,
                "phase": phase,
                "near": near
            })

        self.last_result = (
            m, k, f0, period, zeta,
            omega_n, omega, mean_disp,
            harmonics, cycles
        )

        self.result_text.set(
            f"ωₙ = √(k/m) = {omega_n:.4f} rad/s"
            f"     |     fₙ = {omega_n/(2*math.pi):.4f} Hz\n"
            f"Ω = 2π/T = {omega:.4f} rad/s"
            f"     |     ζ = {zeta*100:.2f}%\n"
            f"Déplacement moyen = F₀/(2k) = {mean_disp*1000:.4f} mm\n"
            +
            (
                f"⚠ Harmoniques proches de la résonance : "
                f"{', '.join(map(str, resonant))}"
                if resonant
                else "Aucune harmonique dans la zone de résonance ±5%."
            )
        )

        for item in self.table.get_children():
            self.table.delete(item)

        for h in harmonics:
            status = (
                "RÉSONANCE" if h["near"]
                else ("—" if h["bn"] == 0 else "Normal")
            )

            vals = (
                h["n"],
                f'{h["wn"]:.3f}',
                f'{h["bn"]:.4f}',
                f'{h["r"]:.4f}',
                "∞" if math.isinf(h["amp"])
                else f'{h["amp"]*1000:.4f}',
                f'{h["phase"]:.2f}',
                status
            )

            self.table.insert(
                "", "end", values=vals,
                tags=("resonance" if h["near"] else "normal",)
            )

        self._draw_plots()

    def _draw_axes(self, canvas, title, ylabel):
        canvas.delete("all")

        w = max(canvas.winfo_width(), 400)
        h = max(canvas.winfo_height(), 130)

        canvas.create_text(
            12, 10, text=title, anchor="nw",
            fill="#17365d",
            font=("Segoe UI", 10, "bold")
        )

        left, right = 58, w - 18
        top, bottom = 34, h - 30

        canvas.create_line(
            left, top, left, bottom,
            fill="#64748b"
        )
        canvas.create_line(
            left, bottom, right, bottom,
            fill="#64748b"
        )

        canvas.create_text(
            10, (top + bottom) / 2,
            text=ylabel, angle=90,
            fill="#475569",
            font=("Segoe UI", 8)
        )

        return w, h, left, right, top, bottom

    def _draw_plots(self):
        if not self.last_result:
            return

        (
            m, k, f0, period, zeta,
            omega_n, omega, mean_disp,
            harmonics, cycles
        ) = self.last_result

        samples = 700
        t_end = period * cycles

        times = [
            t_end * i / (samples - 1)
            for i in range(samples)
        ]

        forces = [
            f0 if (t % period) < period / 2 else 0.0
            for t in times
        ]

        responses = []

        for t in times:
            u = mean_disp

            for h in harmonics:
                if h["amp"] == 0 or math.isinf(h["amp"]):
                    continue

                u += h["amp"] * math.sin(
                    h["wn"] * t - math.radians(h["phase"])
                )

            responses.append(u * 1000.0)

        w, h, left, right, top, bottom = self._draw_axes(
            self.force_canvas,
            "CHARGE PÉRIODIQUE F(t)",
            "Force (kN)"
        )

        self._plot_line(
            self.force_canvas,
            times,
            [v / 1000 for v in forces],
            left, right, top, bottom,
            "#d97706", zero=True
        )

        self.force_canvas.create_text(
            right, bottom + 16,
            text=f"Temps (s) — 0 à {t_end:.2f}",
            anchor="e", fill="#475569",
            font=("Segoe UI", 8)
        )

        w, h, left, right, top, bottom = self._draw_axes(
            self.response_canvas,
            "RÉPONSE EN DÉPLACEMENT — RÉGIME PERMANENT",
            "u (mm)"
        )

        self._plot_line(
            self.response_canvas,
            times, responses,
            left, right, top, bottom,
            "#1677b8", zero=True
        )

        self.response_canvas.create_text(
            right, bottom + 16,
            text=f"Temps (s) — 0 à {t_end:.2f}",
            anchor="e", fill="#475569",
            font=("Segoe UI", 8)
        )

    def _plot_line(
        self, canvas, xs, ys,
        left, right, top, bottom,
        color, zero=False
    ):
        if not ys:
            return

        ymin, ymax = min(ys), max(ys)

        if abs(ymax - ymin) < 1e-12:
            ymax += 1
            ymin -= 1

        pad = 0.08 * (ymax - ymin)
        ymin -= pad
        ymax += pad

        if zero and ymin < 0 < ymax:
            yzero = (
                bottom -
                (0 - ymin) / (ymax - ymin) * (bottom - top)
            )

            canvas.create_line(
                left, yzero, right, yzero,
                fill="#cbd5e1", dash=(3, 3)
            )

        canvas.create_text(
            left - 7, top,
            text=f"{ymax:.2f}",
            anchor="e", fill="#64748b",
            font=("Segoe UI", 7)
        )

        canvas.create_text(
            left - 7, bottom,
            text=f"{ymin:.2f}",
            anchor="e", fill="#64748b",
            font=("Segoe UI", 7)
        )

        coords = []

        for i, value in enumerate(ys):
            x = left + i / (len(ys) - 1) * (right - left)
            y = bottom - (
                (value - ymin) / (ymax - ymin) * (bottom - top)
            )

            coords.extend((x, y))

        canvas.create_line(
            *coords, fill=color,
            width=2, smooth=False
        )


def main():
    root = tk.Tk()

    try:
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=23,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold")
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 9, "bold"),
            padding=7
        )

        style.configure("TEntry", padding=5)

    except tk.TclError:
        pass

    FourierStructuralLab(root)
    root.mainloop()


if __name__ == "__main__":
    main()
