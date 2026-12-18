import os
from flask import Flask, render_template, request

app = Flask(__name__)

STUDENTS = []


def evaluate_student(midterm: float, final: float, attendance: float, recovery: float | None):
    base_avg = round((midterm + final) / 2, 2)

    if attendance < 70:
        return {
            "final_avg": base_avg,
            "status": "Reprobado",
            "reason": "Asistencia menor al 70%.",
        }

    if base_avg >= 7.0:
        return {
            "final_avg": base_avg,
            "status": "Aprobado",
            "reason": "Promedio mayor o igual a 7.0 con asistencia válida.",
        }

    if 5.0 <= base_avg < 7.0:
        if recovery is not None:
            final_avg = round((base_avg + recovery) / 2, 2)
            if final_avg >= 7.0:
                return {
                    "final_avg": final_avg,
                    "status": "Aprobado",
                    "reason": "Aprobado tras examen de recuperación.",
                }
            return {
                "final_avg": final_avg,
                "status": "Reprobado",
                "reason": "No alcanzó 7.0 tras la recuperación.",
            }
        return {
            "final_avg": base_avg,
            "status": "Recuperación",
            "reason": "Promedio entre 5.0 y 6.99; requiere nota de recuperación.",
        }

    return {
        "final_avg": base_avg,
        "status": "Reprobado",
        "reason": "Promedio menor a 5.0.",
    }


@app.route("/", methods=["GET", "POST"])
def index():
    global STUDENTS

    if request.method == "POST":
        action = request.form.get("action", "add")
        if action == "reset":
            STUDENTS = []
        else:
            name = request.form.get("name", "").strip()
            last_name = request.form.get("last_name", "").strip()
            midterm = float(request.form.get("midterm", 0))
            final = float(request.form.get("final", 0))
            attendance = float(request.form.get("attendance", 0))
            recovery_raw = request.form.get("recovery", "").strip()
            recovery = float(recovery_raw) if recovery_raw else None

            result = evaluate_student(midterm, final, attendance, recovery)
            STUDENTS.append(
                {
                    "student": f"{name} {last_name}".strip(),
                    "midterm": f"{midterm:.2f}",
                    "final": f"{final:.2f}",
                    "attendance": f"{attendance:.2f}%",
                    "recovery": f"{recovery:.2f}" if recovery is not None else "N/A",
                    "final_avg": f"{result['final_avg']:.2f}",
                    "status": result["status"],
                    "reason": result["reason"],
                }
            )

    return render_template("index.html", students=STUDENTS)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
