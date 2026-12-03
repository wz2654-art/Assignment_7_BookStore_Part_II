"""Chapter & Compass: a SQLite-backed Flask bookstore, Dennis Zhu."""
from contextlib import closing
from pathlib import Path
import os
import sqlite3
from flask import Flask, abort, render_template, request

app = Flask(__name__)
app.config['DATABASE'] = Path(__file__).resolve().with_name('bookstore.db')


def get_db_connection():
    conn = sqlite3.connect(Path(app.config['DATABASE']).as_uri() + '?mode=rw', uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def categories(conn):
    return conn.execute('''SELECT c.*, COUNT(b.bookId) AS bookCount FROM category c
        LEFT JOIN book b ON b.categoryId = c.categoryId
        GROUP BY c.categoryId ORDER BY c.categoryId''').fetchall()


def listing(conn, category_id=None, term=None):
    # SQL fragments are selected from fixed code, never from raw user input.
    sort = request.values.get('sort', 'title')
    order = {'title': 'b.title COLLATE NOCASE', 'price_asc': 'b.price, b.title',
             'price_desc': 'b.price DESC, b.title'}.get(sort)
    if order is None:
        abort(400, description='Choose a valid sort order.')
    ready = request.values.get('readNow') == '1'
    sql = 'SELECT b.*, c.categoryName FROM book b JOIN category c ON c.categoryId=b.categoryId WHERE 1=1'
    params = []
    if category_id is not None:
        sql += ' AND b.categoryId = ?'
        params.append(category_id)
    if term is not None:
        escaped = term.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
        sql += " AND b.title LIKE ? ESCAPE '\\'"
        params.append('%' + escaped + '%')
    if ready:
        sql += ' AND b.readNow = ?'
        params.append(1)
    return conn.execute(sql + ' ORDER BY ' + order, params).fetchall(), sort, ready


@app.route('/')
def home():
    with closing(get_db_connection()) as conn:
        shelves = categories(conn)
    return render_template('index.html', categories=shelves)


@app.route('/category')
def category():
    category_id = request.args.get('categoryId', type=int)
    if category_id is None:
        abort(400, description='A numeric category ID is required.')
    with closing(get_db_connection()) as conn:
        selected = conn.execute('SELECT * FROM category WHERE categoryId=?', (category_id,)).fetchone()
        if selected is None:
            abort(404, description='That category does not exist.')
        books, sort, ready = listing(conn, category_id=category_id)
        shelves = categories(conn)
    return render_template('catalog.html', categories=shelves, selected=selected,
                           books=books, sort=sort, ready=ready, term=None)


@app.route('/search', methods=['POST'])
def search():
    term = request.form.get('search', '').strip()
    if not term:
        abort(400, description='Enter a title keyword to search.')
    with closing(get_db_connection()) as conn:
        books, sort, ready = listing(conn, term=term)
        shelves = categories(conn)
    return render_template('catalog.html', categories=shelves, selected=None,
                           books=books, sort=sort, ready=ready, term=term)


@app.route('/book')
def book_detail():
    book_id = request.args.get('bookId', type=int)
    if book_id is None:
        abort(400, description='A numeric book ID is required.')
    with closing(get_db_connection()) as conn:
        book = conn.execute('''SELECT b.*, c.categoryName FROM book b
            JOIN category c ON c.categoryId=b.categoryId WHERE b.bookId=?''', (book_id,)).fetchone()
        if book is None:
            abort(404, description='That book does not exist.')
        shelves = categories(conn)
    return render_template('book_detail.html', book=book, categories=shelves)


@app.errorhandler(400)
@app.errorhandler(404)
def friendly_error(error):
    return render_template('error.html', error=error, categories=[]), error.code


@app.template_filter('cover')
def cover_filename(filename):
    # Local, original typographic covers correspond to the existing DB filenames.
    return 'images/' + Path(filename).stem + '.svg'


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)), debug=False)
