import os

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Los estudiantes se guardan en memoria (se pierden al reiniciar el servidor).
estudiantes = []
siguiente_id = 1


def evaluar(est):
    """Aplica el algoritmo y completa promedio, estado y resultado del estudiante."""
    est["promedio"] = None
    est["promedio_final"] = None

    # Si la asistencia es menor a 75, reprueba por faltas
    if est["asistencia"] < 75:
        est["estado"] = "reprueba"
        est["resultado"] = "REPRUEBA por faltas"
        return

    # Se suman las dos notas y se dividen para 2
    promedio = (est["nota_medio"] + est["nota_fin"]) / 2
    est["promedio"] = promedio

    if promedio < 4:
        est["estado"] = "reprueba"
        est["resultado"] = "REPRUEBA por notas"
    elif promedio >= 7:
        est["estado"] = "aprueba"
        est["resultado"] = "APRUEBA con las notas de medio y fin de ciclo"
    else:
        # Promedio entre 4 y 6.99: examen de recuperación
        if est["nota_recuperacion"] is None:
            est["estado"] = "pendiente"
            est["resultado"] = "Debe rendir examen de recuperación"
        else:
            final = (promedio + est["nota_recuperacion"]) / 2
            est["promedio_final"] = final
            if final >= 7:
                est["estado"] = "aprueba"
                est["resultado"] = "APRUEBA con la recuperación"
            else:
                est["estado"] = "reprueba"
                est["resultado"] = "REPRUEBA"


def leer_numero(valor, minimo, maximo):
    """Convierte a float y valida el rango; devuelve None si no es válido."""
    try:
        numero = float(str(valor).replace(",", "."))
    except (TypeError, ValueError):
        return None
    return numero if minimo <= numero <= maximo else None


@app.route("/")
def index():
    error = request.args.get("error")
    return render_template("index.html", estudiantes=estudiantes, error=error)


@app.route("/agregar", methods=["POST"])
def agregar():
    global siguiente_id
    nombre = request.form.get("nombre", "").strip()
    apellido = request.form.get("apellido", "").strip()
    nota_medio = leer_numero(request.form.get("nota_medio"), 0, 10)
    nota_fin = leer_numero(request.form.get("nota_fin"), 0, 10)
    asistencia = leer_numero(request.form.get("asistencia"), 0, 100)

    if not nombre or not apellido:
        return redirect(url_for("index", error="Ingrese nombre y apellido."))
    if nota_medio is None or nota_fin is None:
        return redirect(url_for("index", error="Las notas deben ser números entre 0 y 10."))
    if asistencia is None:
        return redirect(url_for("index", error="La asistencia debe ser un número entre 0 y 100."))

    est = {
        "id": siguiente_id,
        "nombre": nombre,
        "apellido": apellido,
        "nota_medio": nota_medio,
        "nota_fin": nota_fin,
        "asistencia": asistencia,
        "nota_recuperacion": None,
    }
    siguiente_id += 1
    evaluar(est)
    estudiantes.append(est)
    return redirect(url_for("index"))


@app.route("/recuperacion/<int:est_id>", methods=["POST"])
def recuperacion(est_id):
    nota = leer_numero(request.form.get("nota_recuperacion"), 0, 10)
    if nota is None:
        return redirect(url_for("index", error="La nota de recuperación debe estar entre 0 y 10."))
    for est in estudiantes:
        if est["id"] == est_id and est["estado"] == "pendiente":
            est["nota_recuperacion"] = nota
            evaluar(est)
            break
    return redirect(url_for("index"))


@app.route("/limpiar", methods=["POST"])
def limpiar():
    estudiantes.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto)
