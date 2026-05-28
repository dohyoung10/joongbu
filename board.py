from flask import Flask, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)
#DB 연결함수
def get_db():
    conn = sqlite3.connect('board.db')
    cursor = conn.cursor()
    return conn, cursor
#DB초기화 테이블생성
def int_db():
    conn,cursor = get_db()
    cursor.execute('''CREATE TABLE IF NOT EXISTS posts (
        id  INTEGER PRIMARY KEY AUTOINCREMENT,
        tite    TEXT,
        content  TEXT,
        author  TEXT,
        date TEXT
    )''')
    conn.commit()
    conn.close()

init_db()

#목록(Read-전체
@app.route('/')
def index():
    conn,cursor = get_db()
    cursor.execute('SELECT * FROM posts ORDER BY id DESC')
    posts = cursor.fetchall()
    conn.close()

    postList = ''
    for post in posts:
        postList += f'''
        <tr>
            <td>{post[0]}</td>
            <td><a href="/detail/{post[0]}">{post[1]}</a></td>
            <td>{post[3]}</td>
            <td>{post[4]}</td>
        </tr>
'''
    return f'''<!DOCTYPE html>
<html>
<body>
    <h1>게시판</h1>
    <button onclick="location.href='/create/'">글쓰기</button>
    <table border="1">
        <tr>
            <th>번호</th>제목</th><th>작성자</th><th>날짜</th>
        </tr>
        {postList}
    </table>
</body>
</html>    
'''
#상세보기(Read-단건)
@app.route('/detail/<id>/')
def detail(id):
    conn,cursor = get_db()
    cursor.execute('SELECT * FROM posts WHERE id = ?', (id,))
    post = cursor.fetchone()
    conn.close()

    return f'''<!DOCTYPE html>
<html>
<body>
    <h1>게시판</h1>
    <h2>{post[1]}</h2>
    <p>작성자: {post[3]}| 날짜: {post[4]}</p>
    <hr>
    <p>{post[2]}</p>
    <hr>
    <button onclick="location.href='/update/{post[0]}/'">수정</button>
    <button onclick="location.href='/delete/{post[0]}/'">삭제</button>
    <button onclick="location.href='/'">목록</button>
</body>
</html>
'''

#글쓰기(Create)
@app.route('/create/', methods=['GET','POST'])
def create():
    if request.method == 'POST':
        tite = request.form['tite']
        content = request.form['content']
        author = request.form['author']
        date = datetime.now().strftime('%Y-%m-%d')


        conn,cursor = get_db()
        cursor.execute(
            'INSERT INTO posts (tite, content, author, date) VALUES (?, ?, ?, ?)',
            (tite, content, author, date)
        )
        conn.commit()
        conn.close()
        return redirect('/')

    return f'''<!DOCTYPE html>
<html>
<body>
    <h1>글쓰기</h1>
    <from method="POST">
        제목:<input type="text" name="tite" id="tite"><br><br>
        작성자:<input type="text" name="author" id="author"><br><br>
        내용:<textarea name="content" id="content"></textarea><br><br>
        <input type="button" value="저장" onclick="
            if(document.getElementById('tite').value)==
            || document.getElementById('content').value==
            || document.getElementById('author').value=="){{
                alert('모든 항목을 입력해주세요');
            }}else{{
                document.querySelector('from').submit();
            }}
">
            <input type="button" value="취소" onclick="location.href='/'">
        </form>
    </body>
</html>'''
#수정(Update)
@app.route('/update/<id>/', methods=['GET','POST'])
def update(id):
    conn,cursor = get_db()
    if request.method == 'POST':
        title = request.form['tite']
        content = request.form['content']
        author = request.form['author']

        cursor.execute(
            'UPDATE posts SET tite = ?, content = ?, author = ? WHERE id = ?',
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
    <h1>글쓰기</h1>
    <from method="POST">
        제목:<input type="text" name="tite" id="tite" value={post[1]}><br><br>
        작성자:<input type="text" name="author" id="author" value={post[3]}><br><br>
        내용:<textarea name="content" id="content">{post[2]}</textarea><br><br>
        <input type="button" value="저장" onclick="
            if(document.getElementById('tite').value)=="
            || document.getElementById('content').value=="
            || document.getElementById('author').value=="){{
                alert('모든 항목을 입력해주세요');
            }}else{{
                document.querySelector('from').submit();
            }}
">
            <input type="button" value="취소" onclick="location.href='/detail/{id}'">
        </form>
    </body>
</html>'''

#삭제(Delete)
@app.route('/delete/<id>/')
def delete(id):
    conn,cursor = get_db()
    cursor.execute('DELETE FROM posts WHERE id = ?', (id,))
    conn.commit()

    cursor.execute('SELECT id FROM posts ORDER BY id LIMIT 1')
    first = cursor.fetchone()
    conn.close()

    if first:
        return redirect(f'/detail/{first[0]}/')
    else:
        return redirect('/empty/')

#글 없을때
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

app.run(debug=True)