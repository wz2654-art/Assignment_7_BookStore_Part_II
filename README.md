# Assignment 7 — BookStore Part II

Chapter & Compass is a Flask and SQLite bookstore catalog built on the Assignment 6 database: four categories and twelve books.

## Run

Use Python 3.10 or newer. In the project folder:

```sh
python3 -m pip install -r requirements.txt
python3 app.py
```

Open http://localhost:8080 locally, or in Ed click Network and then 0.0.0.0:8080 (the default Web Preview may show the file directory). Keep the terminal running. The app locates its database relative to app.py, so it does not depend on the terminal's current directory. The PORT environment variable can override 8080.

## Assignment requirements

| Requirement | Implementation |
| --- | --- |
| Reuse Part I database | bookstore.db is an unchanged copy of the completed Assignment 6 database. |
| Connection helper and named columns | get_db_connection() uses sqlite3.Row; connections are closed after each request. |
| Database-driven homepage | Home and navigation load all categories from SQLite, with book counts. |
| Category query | /category?categoryId=1 selects only books in that category with a bound parameter. |
| POST title search | /search receives the search form and uses parameterized SQL LIKE for a case-insensitive partial title match. Literal % and _ are escaped. |
| Book details | /book?bookId=1 displays title, author, ISBN, price, category, availability, ID, and cover. |
| Extra features | Price sorting in both directions, title sorting, and a Read now availability filter; these work on both category and search results. |
| Personalization | Literary Fiction, Fantasy, Science Fiction and Nonfiction catalog; original Chapter & Compass branding; cream/green/rust palette; responsive cards and original SVG covers. |
| Visible improvements | Labeled search, keyboard focus and skip link, responsive mobile layout, result counts, empty-state guidance and friendly invalid-ID pages. |

## How the code works

A browser request reaches a Flask route in app.py. The route opens SQLite, executes SQL with bound values, obtains sqlite3.Row results and closes the connection. Jinja templates turn those rows into HTML. static/css/main.css controls appearance; static/images holds twelve original typographic SVG illustrations, not publisher artwork.

The database retains its original image filenames. The cover template filter maps each filename stem to its corresponding local SVG; no database changes are needed. Read now is a catalog flag only: no copyrighted full texts, checkout or payment processing are provided.

Sorting uses a fixed allowlist of SQL expressions because SQL placeholders bind values, not column identifiers. User input is never concatenated into SQL. Jinja escapes displayed user text. This is a read-only class demo, not a production storefront.

## Verify

```sh
python3 -m unittest -v test_app
```

Tests cover all categories, all twelve detail pages and cover URLs, case-insensitive search, no-result searches, literal wildcard and injection-like inputs, sorting, combined filters, and invalid requests.

Manual walkthrough: select Literary Fiction; choose descending price; enable Read now; search for Gatsby; open its detail page; search for a nonexistent title; narrow the browser to a phone-sized width.

## AI assistance

OpenAI Codex assisted with implementation, original cover generation, documentation and testing. Before submitting, the student should review the route functions, parameterized queries, template loops and additional sorting/filtering features and be prepared to explain them.
