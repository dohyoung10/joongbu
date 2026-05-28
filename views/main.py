from flask import Flask, request, redirect
import sqlite3

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect('courses1.db')
    cursor = conn.cursor()
    return conn, cursor


def init_db():
    conn, cursor = get_db()
    cursor.execute("DROP TABLE IF EXISTS courses")
    cursor.execute('''CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, body TEXT, professor TEXT, grade INTEGER, room TEXT)''')
    conn.commit()
    conn.close()


# 홈페이지 - 목록 보기
@app.route('/')
def index():
    conn, cursor = get_db()
    cursor.execute("SELECT * FROM courses")
    courses = cursor.fetchall()
    conn.close()

    courseList = ''
    for course in courses:
        courseList += f'<li><a href="/read/{course[0]}/">{course[1]}</a></li>'

    return f'''<!doctype html>
<html>
    <body>
        <h1><a href="/">webDB programing</a></h1>
        <button onclick="location.href='/create/'">과목등록</button>
        <ol>{courseList}</ol>
        <hr>
    </body>
</html>
'''


@app.route('/read/<id>/')
def read(id):
    conn, cursor = get_db()
    cursor.execute("SELECT * FROM courses")
    courses = cursor.fetchall()

    cursor.execute("SELECT * FROM courses WHERE id = ?", (id,))
    course = cursor.fetchone()
    conn.close()

    courseList = ''
    for c in courses:
        courseList += f'<li><a href="/read/{c[0]}/">{c[1]}</a></li>'

    return f'''<!doctype html>
<html>
    <body>
        <h1><a href="/">webDB programing</a></h1>
        <ol>{courseList}</ol>
        <hr>
        <h2>{course[1]}</h2>
        <p>{course[2]}</p>
        <p>교수: {course[3]} | 학점: {course[4]} | 강의실: {course[5]}</p>
        <button onclick="location.href='/update/{course[0]}/'">수정</button>
        <button onclick="location.href='/delete/{course[0]}/'">삭제</button>
    </body>
</html>
'''


@app.route('/create/', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        professor = request.form['professor']
        grade = int(request.form['grade'])
        room = request.form['room']

        conn, cursor = get_db()
        cursor.execute("INSERT INTO courses(title, body, professor, grade, room) VALUES (?, ?, ?, ?, ?)",
                       (title, body, professor, grade, room))
        conn.commit()
        conn.close()
        return redirect('/')

    return f'''<!doctype html>
<html>
    <body>
        <h1><a href="/">webDB programing</a></h1>
        <h2>과목등록</h2>
        <form method="post">
            제목: <input type="text" name="title" id="title_input"><br><br>
            교수: <input type="text" name="professor"><br><br>
            학년: <input type="text" name="grade"><br><br>
            강의실: <input type="text" name="room"><br><br>
            내용: <textarea name="body" id="body_input"></textarea><br><br>
            <input type="button" value="저장" onclick="
                if(document.getElementById('title_input').value == '' || document.getElementById('body_input').value == '') {{
                    alert('제목과 내용을 입력해주세요!');
                }} else {{
                    document.querySelector('form').submit();
                }}
            ">
            <input type="button" value="취소" onclick="location.href='/'">
        </form>
    </body>
</html>'''


@app.route('/update/<id>/', methods=['GET', 'POST'])
def update(id):
    conn, cursor = get_db()
    if request.method == 'POST':
        t = request.form['title']
        b = request.form['body']
        p = request.form['professor']
        g = int(request.form['grade'])
        r = request.form['room']

        cursor.execute("UPDATE courses SET title=?, body=?, professor=?, grade=?, room=? WHERE id=?",
                       (t, b, p, g, r, id))
        conn.commit()
        conn.close()
        return redirect(f'/read/{id}/')

    cursor.execute("SELECT * FROM courses WHERE id = ?", (id,))
    course = cursor.fetchone()
    conn.close()

    return f'''
<html>
    <body>
        <h1><a href="/">webDB programing</a></h1>
        <h2>과목수정</h2>
        <form method="post">
            제목: <input type="text" name="title" id="u_title" value="{course[1]}"><br><br>
            내용: <textarea name="body" id="u_body">{course[2]}</textarea><br><br>
            교수: <input type="text" name="professor" value="{course[3]}"><br><br>
            학년: <input type="text" name="grade" value="{course[4]}"><br><br>
            강의실: <input type="text" name="room" value="{course[5]}"><br><br>
            <input type="button" value="저장" onclick="document.querySelector('form').submit();">
            <input type="button" value="취소" onclick="location.href='/read/{id}/'">
        </form>
    </body>
</html>'''


@app.route('/delete/<id>/')
def delete(id):
    conn, cursor = get_db()
    cursor.execute("DELETE FROM courses WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/empty/')
def empty():
    return '<h1>과목이 없습니다.</h1><button onclick="location.href=\'/create/\'">등록</button>'


# 핵심 수정: 모든 실행 로직을 가드 안으로 이동
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5005)