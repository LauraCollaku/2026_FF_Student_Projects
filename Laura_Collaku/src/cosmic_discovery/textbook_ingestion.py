"""Private scientific textbook indexing and retrieval."""

import argparse
import bisect
import hashlib
import re
import sqlite3

from pathlib import Path

import pymupdf as fitz


ROOT = Path.home() / "cosmic_textbooks"

INDEX = ROOT / "scientific_index.sqlite3"

STOP_WORDS = set("""
a an the and or of in on at to for from with
by is are was were be been being it its this
that these those as can could would should
do does did how what why when where which
scientific science relevant study associated
including introduction general
""".split())


def clean(value):

    return str(value).encode(
        "utf-8", errors="replace"
    ).decode("utf-8")


def tokenize(value):

    return list(dict.fromkeys(
        word for word in re.findall(
            r"[a-z0-9]+", value.casefold()
        )
        if len(word) > 2 and word not in STOP_WORDS
    ))


def file_hash(path):

    digest = hashlib.sha256()

    with path.open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b""
        ):
            digest.update(block)

    return digest.hexdigest()


def initialize(connection):

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS books (
            book_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            page_count INTEGER NOT NULL,
            bookmark_count INTEGER NOT NULL,
            searchable_pages INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sections (
            section_id INTEGER PRIMARY KEY,
            book_id TEXT NOT NULL,
            title TEXT NOT NULL,
            start_page INTEGER NOT NULL,
            end_page INTEGER NOT NULL
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS pages
        USING fts5(
            book_id UNINDEXED,
            page_number UNINDEXED,
            heading,
            body,
            tokenize='porter unicode61'
        );
    """)


def extract_sections(document):

    toc = [
        (level, clean(title), page)
        for level, title, page in document.get_toc()
        if 1 <= page <= len(document)
    ]

    sections = []

    for index, (level, title, start) in enumerate(toc):

        end = len(document)

        for next_level, _, next_page in toc[index + 1:]:

            if next_level <= level and next_page > start:

                end = next_page - 1
                break

        sections.append({
            "title": title,
            "start_page": start,
            "end_page": max(start, end)
        })

    return sections


def index_book(connection, path):

    book_id = file_hash(path)

    existing = connection.execute(
        "SELECT book_id FROM books WHERE book_id=?",
        (book_id,)
    ).fetchone()

    if existing:

        connection.execute(
            "UPDATE books SET filename=? WHERE book_id=?",
            (str(path.resolve()), book_id)
        )

        connection.commit()

        print("Already indexed:", path.name)

        return

    with fitz.open(path) as document:

        if document.needs_pass:

            print("Skipped encrypted PDF:", path.name)
            return

        metadata = document.metadata or {}

        title = clean(
            metadata.get("title") or path.stem
        )

        author = clean(
            metadata.get("author") or "Not recorded"
        )

        sections = extract_sections(document)

        ordered = sorted(
            sections,
            key=lambda item: item["start_page"]
        )

        starts = [
            item["start_page"]
            for item in ordered
        ]

        searchable = 0

        with connection:

            for section in sections:

                connection.execute("""
                    INSERT INTO sections (
                        book_id, title,
                        start_page, end_page
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    book_id,
                    section["title"],
                    section["start_page"],
                    section["end_page"]
                ))

            for number, page in enumerate(
                document, start=1
            ):

                body = clean(
                    page.get_text("text", sort=True)
                )

                if len(body.strip()) < 50:
                    continue

                position = bisect.bisect_right(
                    starts, number
                ) - 1

                heading = (
                    ordered[position]["title"]
                    if position >= 0
                    else ""
                )

                connection.execute("""
                    INSERT INTO pages (
                        book_id,
                        page_number,
                        heading,
                        body
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    book_id,
                    number,
                    heading,
                    body
                ))

                searchable += 1

            connection.execute("""
                INSERT INTO books VALUES (
                    ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                book_id,
                str(path.resolve()),
                title,
                author,
                len(document),
                len(sections),
                searchable
            ))

        print(
            "Indexed:", title,
            "| PDF pages:", len(document),
            "| Searchable:", searchable,
            "| Sections:", len(sections),
            flush=True
        )


def build_index():

    ROOT.mkdir(parents=True, exist_ok=True)

    paths = sorted(ROOT.glob("*.pdf"))

    if not paths:

        raise FileNotFoundError(
            f"No PDF textbooks found in {ROOT}"
        )

    with sqlite3.connect(INDEX) as connection:

        initialize(connection)

        for path in paths:

            index_book(connection, path)

        # Remove index entries for PDFs no longer
        # present in the private textbook directory.

        books = connection.execute("""
            SELECT book_id, filename FROM books
        """).fetchall()

        for book_id, filename in books:

            if not Path(filename).is_file():

                connection.execute(
                    "DELETE FROM pages WHERE book_id=?",
                    (book_id,)
                )

                connection.execute(
                    "DELETE FROM sections WHERE book_id=?",
                    (book_id,)
                )

                connection.execute(
                    "DELETE FROM books WHERE book_id=?",
                    (book_id,)
                )

        connection.commit()

        summary = connection.execute("""
            SELECT
                COUNT(*),
                SUM(page_count),
                SUM(searchable_pages),
                SUM(bookmark_count)
            FROM books
        """).fetchone()

    print("\nTEXTBOOK INDEX SUMMARY")

    print("Books indexed:", summary[0])
    print("Total PDF pages:", summary[1])
    print("Searchable pages:", summary[2])
    print("Indexed bookmark sections:", summary[3])
    print("Index:", INDEX)


def search_textbooks(question, *, limit=5):

    tokens = tokenize(question)[:16]

    if not tokens:

        return []

    if not INDEX.is_file():

        raise FileNotFoundError(
            "Build the textbook index first."
        )

    query = " OR ".join(
        '"' + token + '"'
        for token in tokens
    )

    with sqlite3.connect(INDEX) as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                pages.book_id,
                pages.page_number,
                pages.heading,
                books.title,
                books.author,
                books.filename,
                books.page_count,
                bm25(pages, 0, 0, 5, 1) AS score
            FROM pages
            JOIN books
                ON pages.book_id = books.book_id
            WHERE pages MATCH ?
            ORDER BY score
            LIMIT 200
        """, (query,)).fetchall()

        results = []

        used = set()

        for row in rows:

            page = int(row["page_number"])

            section = connection.execute("""
                SELECT title, start_page, end_page
                FROM sections
                WHERE book_id=?
                  AND start_page <= ?
                  AND end_page >= ?
                ORDER BY
                    start_page DESC,
                    end_page - start_page ASC
                LIMIT 1
            """, (
                row["book_id"], page, page
            )).fetchone()

            if section:

                heading = section["title"]

                start = section["start_page"]

                end = section["end_page"]

            else:

                heading = "Relevant textbook pages"

                start = max(1, page - 2)

                end = min(
                    row["page_count"], page + 2
                )

            identity = (
                row["book_id"],
                start,
                end
            )

            if identity in used:

                continue

            used.add(identity)

            results.append({
                "book_id": row["book_id"],
                "book_title": row["title"],
                "author": row["author"],
                "filename": row["filename"],
                "section_title": heading,
                "start_page": start,
                "end_page": end,
                "matched_page": page,
                "score": float(row["score"]),
                "match_status":
                    "automatic_candidate",
                "scientifically_verified": False
            })

            if len(results) >= limit:

                break

    return results



def retrieve_textbook_passages(topics, *, limit_per_topic=8):
    """Retrieve original scientific passages with provenance."""

    if isinstance(topics, str):
        topics = [topics]

    results = []
    seen = set()

    with sqlite3.connect(INDEX) as connection:
        connection.row_factory = sqlite3.Row

        for topic in topics:
            candidates = search_textbooks(
                topic,
                limit=limit_per_topic * 3
            )

            accepted = 0

            for candidate in candidates:
                heading = candidate["section_title"].casefold()

                excluded = (
                    "index",
                    "bibliography",
                    "references",
                    "exercises",
                    "questions and problems",
                    "table of contents",
                )

                if any(word in heading for word in excluded):
                    continue

                identity = (
                    candidate["book_id"],
                    candidate["matched_page"]
                )

                if identity in seen:
                    continue

                row = connection.execute(
                    """
                    SELECT body
                    FROM pages
                    WHERE book_id = ?
                      AND page_number = ?
                    """,
                    identity
                ).fetchone()

                if not row or not row["body"].strip():
                    continue

                seen.add(identity)

                results.append({
                    **candidate,
                    "search_topic": topic,
                    "source_id": (
                        candidate["book_id"]
                        + ":"
                        + str(candidate["matched_page"])
                    ),
                    "passage": row["body"],
                    "page_number_type": "PDF page",
                })

                accepted += 1

                if accepted >= limit_per_topic:
                    break

    return results


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--build",
        action="store_true"
    )

    parser.add_argument("--search")

    args = parser.parse_args()

    if args.build:

        build_index()

    if args.search:

        for result in search_textbooks(args.search):

            print(
                "\nBOOK:", result["book_title"]
            )

            print(
                "SECTION:", result["section_title"]
            )

            print(
                "PDF PAGE:", result["matched_page"]
            )

            print(
                "SECTION RANGE:",
                result["start_page"],
                "-",
                result["end_page"]
            )
