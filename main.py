# main.py

import webbrowser
from flask import Flask, render_template, request, redirect, url_for, flash
from gestor import Gestor

class AppManager:
    def __init__(self):
        self.gestor = Gestor()
        self.app = Flask(__name__)
        self.app.secret_key = 'tu_clave_secreta'
        self._register_routes()

    def _register_routes(self):
        app = self.app
        g   = self.gestor

        @app.route('/')
        def index():
            return render_template('index.html', gestor=g)

        @app.route('/crear_bd', methods=['GET','POST'])
        def crear_bd():
            if request.method == 'POST':
                nombre = request.form['nombre'].strip()
                if g.crear_bd(nombre):
                    flash(f'BD \"{nombre}\" creada y seleccionada.', 'success')
                else:
                    flash('Nombre inválido o ya existe.', 'warning')
                return redirect(url_for('index'))
            return render_template('crear_bd.html', gestor=g)

        @app.route('/seleccionar_bd/<n>')
        def seleccionar_bd(n):
            if g.seleccionar_bd(n):
                flash(f'BD \"{n}\" seleccionada.', 'info')
            return redirect(url_for('index'))

        @app.route('/borrar_bd/<n>')
        def borrar_bd(n):
            if g.borrar_bd(n):
                flash(f'BD \"{n}\" borrada.', 'danger')
            return redirect(url_for('index'))

        # —– CRUD Tablas —– #
        @app.route('/crear_tabla', methods=['GET','POST'])
        def crear_tabla():
            if not g.activa:
                flash('❗ Selecciona primero una BD.', 'warning')
                return redirect(url_for('index'))
            if request.method == 'POST':
                nt  = request.form['nombre'].strip()
                raw = request.form['campos'].strip()
                campos = [
                    (n.strip(), t)
                    for part in raw.split(',')
                    if ':' in part
                    for n,t in [part.split(':',1)]
                    if t in ('int','varchar','float')
                ]
                if nt and campos:
                    g.bd_actual.crear_tabla(nt, campos)
                    flash(f'Tabla \"{nt}\" creada.', 'success')
                    return redirect(url_for('modificar_tabla'))
                flash('Formato de campos inválido.', 'warning')
            return render_template('crear_tabla.html', gestor=g)

        @app.route('/modificar_tabla', methods=['GET','POST'])
        def modificar_tabla():
            if not g.activa:
                return redirect(url_for('index'))
            bd = g.bd_actual
            if not bd.tablas:
                flash('❗ No hay tablas: crea una primero.', 'warning')
                return redirect(url_for('crear_tabla'))
            if request.method == 'POST':
                tbl    = request.form['tabla']
                accion = request.form['accion']
                if accion == 'renombrar':
                    nuevo = request.form['nuevo_nombre'].strip()
                    if tbl in bd.tablas and nuevo and nuevo not in bd.tablas:
                        tabla_obj = bd.tablas.pop(tbl)
                        tabla_obj.nombre = nuevo
                        bd.tablas[nuevo] = tabla_obj
                        flash(f'Tabla renombrada a \"{nuevo}\".', 'success')
                    else:
                        flash('Nombre inválido o ya existe.', 'warning')
                else:
                    campo = request.form['campo'].strip()
                    if tbl in bd.tablas and campo:
                        if accion == 'agregar':
                            bd.tablas[tbl].agregar_columna(campo, request.form['tipo'])
                            flash(f'Columna \"{campo}\" agregada.', 'success')
                        else:
                            bd.tablas[tbl].eliminar_columna(campo)
                            flash(f'Columna \"{campo}\" eliminada.', 'success')
                return redirect(url_for('index'))
            return render_template('modificar_tabla.html', gestor=g)

        @app.route('/eliminar_tabla_list')
        def eliminar_tabla_list():
            if not g.activa:
                return redirect(url_for('index'))
            bd = g.bd_actual
            if not bd.tablas:
                flash('❗ No hay tablas para eliminar.', 'warning')
                return redirect(url_for('crear_tabla'))
            return render_template('eliminar_tabla.html', gestor=g)

        @app.route('/eliminar_tabla/<t>')
        def eliminar_tabla(t):
            bd = g.bd_actual
            if bd and t in bd.tablas:
                bd.borrar_tabla(t)
                flash(f'Tabla \"{t}\" eliminada.', 'danger')
            return redirect(url_for('index'))

        # —– CRUD Datos —– #
        @app.route('/insertar_dato_list')
        def insertar_dato_list():
            if not g.activa:
                return redirect(url_for('index'))
            bd = g.bd_actual
            if not bd.tablas:
                flash('❗ Crea primero una tabla.', 'warning')
                return redirect(url_for('crear_tabla'))
            return render_template('insertar_dato_list.html', gestor=g)

        @app.route('/insertar_dato/<t>', methods=['GET','POST'])
        def insertar_dato(t):
            bd = g.bd_actual
            if not bd or t not in bd.tablas:
                return redirect(url_for('insertar_dato_list'))
            tabla = bd.tablas[t]
            if request.method == 'POST':
                valores = {n: request.form.get(n) for (n,_) in tabla.campos}
                tabla.insertar(valores)
                flash(f'Fila insertada en \"{t}\".', 'success')
                return redirect(url_for('mostrar_datos', t=t))
            return render_template('insertar_form.html', gestor=g, t=t, tabla=tabla)

        @app.route('/mostrar_datos_list')
        def mostrar_datos_list():
            if not g.activa:
                return redirect(url_for('index'))
            bd = g.bd_actual
            if not bd.tablas:
                flash('❗ Crea primero una tabla.', 'warning')
                return redirect(url_for('crear_tabla'))
            return render_template('mostrar_datos_list.html', gestor=g)

        @app.route('/mostrar_datos/<t>')
        def mostrar_datos(t):
            bd = g.bd_actual
            if not bd or t not in bd.tablas:
                return redirect(url_for('mostrar_datos_list'))
            return render_template('mostrar_datos.html', gestor=g, t=t, tabla=bd.tablas[t])

        @app.route('/modificar_dato_list')
        def modificar_dato_list():
            if not g.activa:
                return redirect(url_for('index'))
            bd = g.bd_actual
            if not bd.tablas:
                flash('❗ Crea primero una tabla.', 'warning')
                return redirect(url_for('crear_tabla'))
            return render_template('modificar_dato_list.html', gestor=g)

        @app.route('/modificar_dato/<t>')
        def elegir_fila_modificar(t):
            bd = g.bd_actual
            if not bd or t not in bd.tablas or not bd.tablas[t].datos:
                return redirect(url_for('modificar_dato_list'))
            return render_template('elegir_fila_modificar.html', gestor=g, t=t, tabla=bd.tablas[t])

        @app.route('/modificar_dato/<t>/<int:i>', methods=['GET','POST'])
        def modificar_form(t, i):
            bd = g.bd_actual
            tabla = bd.tablas.get(t) if bd else None
            if not tabla or i < 0 or i >= len(tabla.datos):
                return redirect(url_for('modificar_dato_list'))
            if request.method == 'POST':
                valores = {n: request.form.get(n) for (n,_) in tabla.campos}
                tabla.modificar(i, valores)
                flash(f'Fila {i} en \"{t}\" modificada.', 'success')
                return redirect(url_for('mostrar_datos', t=t))
            return render_template('modificar_form.html', gestor=g, t=t, tabla=tabla, i=i)

        @app.route('/eliminar_dato_list')
        def eliminar_dato_list():
            if not g.activa:
                return redirect(url_for('index'))
            bd = g.bd_actual
            if not bd.tablas:
                flash('❗ Crea primero una tabla.', 'warning')
                return redirect(url_for('crear_tabla'))
            return render_template('eliminar_dato_list.html', gestor=g)

        @app.route('/eliminar_dato/<t>')
        def elegir_fila_eliminar(t):
            bd = g.bd_actual
            if not bd or t not in bd.tablas or not bd.tablas[t].datos:
                return redirect(url_for('eliminar_dato_list'))
            return render_template('elegir_fila_eliminar.html', gestor=g, t=t, tabla=bd.tablas[t])

        @app.route('/eliminar_dato/<t>/<int:i>')
        def eliminar_dato(t, i):
            bd = g.bd_actual
            tabla = bd.tablas.get(t) if bd else None
            if tabla and 0 <= i < len(tabla.datos):
                tabla.eliminar(i)
                flash(f'Fila {i} eliminada de \"{t}\".', 'danger')
            return redirect(url_for('mostrar_datos', t=t))

    def run(self):
        # abre el navegador con la URL de la app al arrancar
        webbrowser.open('http://127.0.0.1:5000')
        self.app.run(debug=True)

if __name__ == '__main__':
    AppManager().run()
