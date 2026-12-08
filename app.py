from flask import Flask, render_template, request,redirect,url_for,session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = 'quizsecret'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'spsrso@'
app.config['MYSQL_DB'] = 'quiz_system'

mysql = MySQL(app)

# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Registration Page
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor()

        query = "INSERT INTO users(name, email, password) VALUES(%s, %s, %s)"

        values = (name, email, password)

        cursor.execute(query, values)

        mysql.connection.commit()

        cursor.close()

        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor()

        query = "SELECT * FROM users WHERE email=%s AND password=%s"

        values = (email, password)

        cursor.execute(query, values)

        user = cursor.fetchone()

        cursor.close()

        if user:
            session['email'] = email
            return redirect(url_for('dashboard'))

        else:
            return "Invalid Email or Password"

    return render_template('login.html')

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    
    if 'email' not in session:
        return redirect(url_for('login'))
    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM questions ORDER BY RAND() LIMIT 5")

    questions = cursor.fetchall()

    score = 0

    if request.method == 'POST':

        for q in questions:

            selected_answer = request.form.get(str(q[0]))

            correct_answer = q[6]

            if selected_answer == correct_answer:
                score += 1

        email = session['email']

        cursor.execute(
            "INSERT INTO scores(user_email, score) VALUES(%s, %s)",
            (email, score)
        )

        mysql.connection.commit()
        cursor.close()
        return render_template('result.html', score=score)

    return render_template('quiz.html', questions=questions)

@app.route('/dashboard')
def dashboard():

    if 'email' not in session:
        return redirect(url_for('login'))

    email = session['email']

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT name FROM users WHERE email=%s",
        (email,)
    )

    user = cursor.fetchone()

    cursor.close()

    return render_template(
        'dashboard.html',
        name=user[0]
    )

@app.route('/logout')
def logout():

    session.pop('email', None)

    return redirect(url_for('home'))

@app.route('/scores')
def scores():

    if 'email' not in session:
        return redirect(url_for('login'))
    email = session['email']

    cursor = mysql.connection.cursor()

    query = "SELECT * FROM scores WHERE user_email=%s"

    cursor.execute(query, (email,))

    user_scores = cursor.fetchall()

    cursor.close()

    return render_template('scores.html', scores=user_scores)

@app.route('/admin', methods=['GET', 'POST'])
def admin():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'admin123':

            session['admin'] = username

            return redirect(url_for('admin_dashboard'))

        else:
            return "Invalid Admin Login"

    return render_template('admin.html')

@app.route('/admin_dashboard')
def admin_dashboard():

    if 'admin' not in session:
        return redirect(url_for('admin'))

    return render_template('admin_dashboard.html')

@app.route('/add_question', methods=['GET', 'POST'])
def add_question():

    if 'admin' not in session:
        return redirect(url_for('admin'))

    if request.method == 'POST':

        question = request.form['question']
        option1 = request.form['option1']
        option2 = request.form['option2']
        option3 = request.form['option3']
        option4 = request.form['option4']
        correct_answer = request.form['correct_answer']

        cursor = mysql.connection.cursor()

        query = """
        INSERT INTO questions
        (question, option1, option2, option3, option4, correct_answer)
        VALUES(%s, %s, %s, %s, %s, %s)
        """

        values = (
            question,
            option1,
            option2,
            option3,
            option4,
            correct_answer
        )

        cursor.execute(query, values)

        mysql.connection.commit()

        cursor.close()

        return "Question Added Successfully"

    return render_template('add_question.html')

if __name__ == '__main__':
    app.run(debug=True)