import keyword
from itertools import count
from re import search

from flask import Flask, request, redirect, render_template, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = '12345'


# DB 연결함수
def get_db():
    conn = sqlite3.connect('board.db')
    cursor = conn.cursor()
    return conn, cursor


# DB초기화 테이블생성
def init_db():
    conn, cursor = get_db()

    # 1. 기존에 잘못 만들어진 테이블이 있다면 과감하게 삭제합니다.
    cursor.execute('DROP TABLE IF EXISTS posts')
    cursor.execute('DROP TABLE IF EXISTS users')

    # posts 테이블: role 대신 views(조회수) 추가
    cursor.execute('''CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        content TEXT,
        author TEXT,
        date TEXT,
        views INTEGER DEFAULT 0
    )''')

    # users 테이블: 문법 오류 수정 및 views 대신 role 추가
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT DEFAULT 'user'
    )''')

    # 오타 수정: SELETE -> SELECT
    cursor.execute('SELECT COUNT(*) FROM users')
    count_val = cursor.fetchone()[0]  # fetchall()[0] 대신 fetchone()[0]이 안전합니다.
    if count_val == 0:
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ('admin', '1234', 'admin')
        )

    conn.commit()
    conn.close()


init_db()


# 목록(Read-전체)
@app.route('/')
def index():
    if 'username' not in session:
        return redirect('/login/')
    conn, cursor = get_db()

    cursor.execute('SELECT COUNT(*) FROM posts')
    count = cursor.fetchone()[0]

    keyword = request.args.get('keyword', '')
    if keyword:
        cursor.execute('SELECT * FROM posts WHERE title LIKE ? ORDER BY id DESC', ('%' + keyword + '%',))
    else:
        cursor.execute('SELECT * FROM posts ORDER BY id DESC')

    posts = cursor.fetchall()
    conn.close()

    if keyword and len(posts) == 0:
        searchResult = f'"{keyword}" 검색 결과가 없습니다.'
    elif not keyword:
        searchResult = '검색어를 입력해주세요.'
    else:
        searchResult = ''

    postList = ''
    for post in posts:
        postList += f'''
        <tr>
            <td>{post[0]}</td>
            <td><a href="/detail/{post[0]}/">{post[1]}</a></td>
            <td>{post[3]}</td>
            <td>{post[4]}</td>
            <td>{post[5]}</td>
        </tr>
'''

    return render_template('index.html',
                           count=count,
                           keyword=keyword,
                           searchResult=searchResult,
                           postList=postList)


# 상세보기(Read-단건)
@app.route('/detail/<id>/')
def detail(id):
    conn, cursor = get_db()

    # 조회수 +1
    cursor.execute('UPDATE posts SET views = views + 1 WHERE id = ?', (id,))
    conn.commit()

    cursor.execute('SELECT * FROM posts WHERE id = ?', (id,))
    post = cursor.fetchone()
    conn.close()

    return f'''<!DOCTYPE html>
<html>
<body>
    <h1>게시판</h1>
    <h2>{post[1]}</h2>
    <p>작성자: {post[3]} | 날짜: {post[4]} | 조회수: {post[5]}</p>
    <hr>
    <p>{post[2]}</p>
    <hr>
    <button onclick="location.href='/update/{post[0]}/'">수정</button>
    <button onclick="location.href='/delete/{post[0]}/'">삭제</button>
    <button onclick="location.href='/'">목록</button>
</body>
</html>'''


# 글쓰기(Create)
@app.route('/create/', methods=['GET', 'POST'])
def create():
    if 'username' not in session:
        return redirect('/login/')

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = request.form['author']
        date = datetime.now().strftime('%Y-%m-%d')

        conn, cursor = get_db()
        cursor.execute(
            'INSERT INTO posts (title, content, author, date) VALUES (?, ?, ?, ?)',
            (title, content, author, date)
        )
        conn.commit()
        conn.close()
        return redirect('/')

    return '''<!DOCTYPE html>
<html>
<body>
    <h1>글쓰기</h1>
    <form id="postForm" method="POST">
        제목: <input type="text" name="title" id="title"><br><br>
        작성자: <input type="text" name="author" id="author"><br><br>
        내용: <textarea name="content" id="content"></textarea><br><br>
        <input type="button" value="저장" onclick="
            if(document.getElementById('title').value == '' || 
               document.getElementById('content').value == '' || 
               document.getElementById('author').value == '') {
                alert('모든 항목을 입력해주세요');
            } else {
                document.getElementById('postForm').submit();
            }
        ">
        <input type="button" value="취소" onclick="location.href='/'">
    </form>
</body>
</html>'''


# 수정(Update)
@app.route('/update/<id>/', methods=['GET', 'POST'])
def update(id):
    if 'username' not in session:
        return redirect('/login/')

    conn, cursor = get_db()
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = request.form['author']

        cursor.execute(
            'UPDATE posts SET title = ?, content = ?, author = ? WHERE id = ?',
            (title, content, author, id)
        )
        conn.commit()
        conn.close()
        return redirect(f'/detail/{id}/')

    cursor.execute('SELECT * FROM posts WHERE id = ?', (id,))
    post = cursor.fetchone()
    conn.close()

    return f'''<!DOCTYPE html>
<html>
<body>
    <h1>글 수정</h1>
    <form id="updateForm" method="POST">
        제목: <input type="text" name="title" id="title" value="{post[1]}"><br><br>
        작성자: <input type="text" name="author" id="author" value="{post[3]}"><br><br>
        내용: <textarea name="content" id="content">{post[2]}</textarea><br><br>
        <input type="button" value="저장" onclick="
            if(document.getElementById('title').value == '' || 
               document.getElementById('content').value == '' || 
               document.getElementById('author').value == '') {{
                alert('모든 항목을 입력해주세요');
            }} else {{
                document.getElementById('updateForm').submit();
            }}
        ">
        <input type="button" value="취소" onclick="location.href='/detail/{id}/'">
    </form>
</body>
</html>'''


# 삭제(Delete)
@app.route('/delete/<id>/')
def delete(id):
    if 'username' not in session:
        return redirect('/login/')

    conn, cursor = get_db()
    cursor.execute('DELETE FROM posts WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/')


# 글 없을때
@app.route('/empty/')
def empty():
    return '''<!DOCTYPE html>
<html>
<body>
    <h1>게시판</h1>
    <p>등록된 글이 없습니다.</p>
    <button onclick="location.href='/create/'">첫 글 쓰기</button>
</body>
</html>'''


# ---------회원가입------------
@app.route('/register/', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn, cursor = get_db()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        if user:
            conn.close()
            return render_template('register.html', error='이미 존재하는 아이디입니다.', success='')
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
        conn.commit()
        conn.close()

        session['username'] = username
        session['role'] = 'user'  # 기본 회원 등급 지정
        return redirect('/')
    return render_template('register.html', error='', success='')


# ---------로그인------------
@app.route('/login/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn, cursor = get_db()
        # 오타 수정: user -> users
        cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?',
                       (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['username'] = user[1]
            session['role'] = user[3]
            if user[3] == 'admin':
                return redirect('/admin/')
            else:
                return redirect('/')
        else:
            return render_template('login.html', error='아이디 또는 비밀번호가 틀렸습니다.')
    return render_template('login.html', error='')


@app.route('/logout/')
def logout():
    session.clear()  # 세션 전체를 깔끔하게 비워주는 것이 좋습니다.
    return redirect('/')


# ─── 관리자 페이지 (중복 제거 후 통합) ────────────────────────────────────
@app.route('/admin/')
def admin():
    if 'username' not in session:
        return redirect('/login/')
    if session.get('role') != 'admin':
        return redirect('/')

    conn, cursor = get_db()
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    cursor.execute('SELECT * FROM posts ORDER BY id DESC')
    posts = cursor.fetchall()
    cursor.execute('SELECT COUNT(*) FROM users')
    userCount = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM posts')
    postCount = cursor.fetchone()[0]
    conn.close()

    return render_template('admin.html',
                           users=users,
                           posts=posts,
                           userCount=userCount,
                           postCount=postCount)


# ─── 회원 삭제 (관리자 전용) ──────────────────────────
@app.route('/admin/delete/<id>/')
def admin_delete(id):
    if session.get('role') != 'admin':
        return redirect('/')
    conn, cursor = get_db()
    cursor.execute('DELETE FROM users WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/admin/')


# ─── 회원 권한 변경 (관리자 전용) ────────────────────
@app.route('/admin/role/<id>/')
def admin_role(id):
    if session.get('role') != 'admin':
        return redirect('/')
    conn, cursor = get_db()
    cursor.execute('SELECT role FROM users WHERE id = ?', (id,))
    user = cursor.fetchone()
    if user[0] == 'user':
        newRole = 'admin'
    else:
        newRole = 'user'
    cursor.execute('UPDATE users SET role=? WHERE id=?', (newRole, id))
    conn.commit()
    conn.close()
    return redirect('/admin/')


# ─── 게시글 삭제 (관리자 전용) ───────────────────────
@app.route('/admin/post/delete/<id>/')
def admin_post_delete(id):
    if session.get('role') != 'admin':
        return redirect('/')
    conn, cursor = get_db()
    cursor.execute('DELETE FROM posts WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/admin/')


if __name__ == '__main__':
    #app.run(debug=True)