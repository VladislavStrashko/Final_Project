from flask import Flask,render_template,request,redirect,url_for,flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'supersecretkey'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_co2 REAL,
                date TEXT
            )
        ''')
        conn.commit()


CO2_PER_KM_CAR = 0.20  # кг CO2 на 1 км на авто
CO2_PER_KWH = 0.45     # кг CO2 за 1 кВт⋅ч

def calculate_co2(transport_km, electricity_kwh):
    transport_co2 = transport_km * CO2_PER_KM_CAR
    energy_co2 = electricity_kwh * CO2_PER_KWH
    return transport_co2 + energy_co2

def get_suggestion(total):
    if total > 10:
        return "Твоё загрязнение привышает норму! Попробуй в следующий раз заменить поездку на авто на общественный транспорт или поездку на велосипеде."
    elif total > 5:
        return "Неплохо! Попробуй экономить электроэнергию, чтобы снизить загрязнение."
    else:
        return "Отличный результат! Продолжай в том же духе!"


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            transport_km = float(request.form['transport'])
            electricity_kwh = float(request.form['electricity'])
            if transport_km < 0 or electricity_kwh < 0:
                flash('Пожалуйста, введите положительные числа.')
                return redirect(url_for('index'))
            
        except ValueError:
            flash('Ошибка: введите числа в поля.')
            return redirect(url_for('index'))

        total_co2 = calculate_co2(transport_km, electricity_kwh)
        suggestion = get_suggestion(total_co2)

        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO users (total_co2, date) VALUES (?, datetime("now"))', (total_co2,))
            conn.commit()

        except sqlite3.Error as e:
            flash('Произошла ошибка при сохранении данных. Попробуй ещё раз.')
            print(f"Ошибка базы данных: {e}")

        finally:
            if 'conn' in locals():
                conn.close()

        return render_template('result.html', total_co2=round(total_co2, 2), suggestion=suggestion)
    return render_template('index.html')




if __name__ == '__main__':
    init_db()
    app.run(debug=True)