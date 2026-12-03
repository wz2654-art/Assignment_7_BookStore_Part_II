import unittest
from contextlib import closing
from app import app, get_db_connection, listing, cover_filename


class BookstoreTests(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_home_and_categories(self):
        page = self.client.get('/')
        self.assertEqual(page.status_code, 200)
        with closing(get_db_connection()) as conn:
            for category in conn.execute('SELECT * FROM category'):
                self.assertIn(category['categoryName'].encode(), page.data)
                response = self.client.get('/category', query_string={'categoryId': category['categoryId']})
                self.assertEqual(response.status_code, 200)
                self.assertIn(b'3 results', response.data)

    def test_all_details_and_images(self):
        with closing(get_db_connection()) as conn:
            for book in conn.execute('SELECT * FROM book'):
                response = self.client.get('/book', query_string={'bookId': book['bookId']})
                self.assertEqual(response.status_code, 200)
                self.assertIn(str(book['isbn']).encode(), response.data)
                self.assertIn(book['author'].encode(), response.data)
                with self.client.get('/static/' + cover_filename(book['image'])) as image:
                    self.assertEqual(image.status_code, 200)

    def test_search(self):
        response = self.client.post('/search', data={'search': 'gAtSbY'})
        self.assertIn(b'The Great Gatsby', response.data)
        self.assertIn(b'1 result', response.data)
        self.assertNotIn(b'To Kill a Mockingbird', response.data)

    def test_empty_and_literal_search(self):
        for term in ['zzznothing', "' OR 1=1 --", '%', '_']:
            self.assertIn(b'No books found', self.client.post('/search', data={'search': term}).data)
        self.assertEqual(self.client.post('/search', data={'search': '  '}).status_code, 400)

    def test_sort_and_filter(self):
        for sort, reverse in [('price_asc', False), ('price_desc', True)]:
            with app.test_request_context('/category?sort=' + sort):
                with closing(get_db_connection()) as conn:
                    books, _, _ = listing(conn, category_id=1)
                prices = [b['price'] for b in books]
                self.assertEqual(prices, sorted(prices, reverse=reverse))
        response = self.client.get('/category?categoryId=1&readNow=1')
        self.assertIn(b'2 results', response.data)
        self.assertNotIn(b'To Kill a Mockingbird', response.data)
        response = self.client.post('/search', data={'search': 'hobbit', 'readNow': '1'})
        self.assertIn(b'No books found', response.data)

    def test_invalid_requests(self):
        for path in ['/book', '/category?categoryId=abc', '/category?categoryId=1&sort=bad']:
            self.assertEqual(self.client.get(path).status_code, 400)
        for path in ['/book?bookId=999', '/category?categoryId=999', '/missing']:
            self.assertEqual(self.client.get(path).status_code, 404)


if __name__ == '__main__':
    unittest.main()
