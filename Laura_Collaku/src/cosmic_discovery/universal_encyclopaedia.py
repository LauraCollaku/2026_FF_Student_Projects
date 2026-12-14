"""Universal offline scientific encyclopaedia."""

import argparse
import json
import html

from pathlib import Path


BOOK_ROOT = Path("results/textbook_enriched_books/v5")

OBJECTS = {
    1: "Andromeda Galaxy",
    2: "Orion Nebula",
    5: "HD 226868",
    6: "Cygnus X-1 black hole"
}


def escape(value):
    return html.escape(str(value), quote=True)


def load_book(object_id):

    path = BOOK_ROOT / f"object_{object_id}.json"

    book = json.loads(
        path.read_text(encoding="utf-8")
    )

    if book["entity"]["object_id"] != object_id:
        raise ValueError("Object identity mismatch.")

    return book


def render_value(value):

    if isinstance(value, str):
        return f"<p>{escape(value)}</p>"

    if isinstance(value, list):
        return "".join(
            render_value(item)
            for item in value
        )

    if isinstance(value, dict):
        return "".join(
            f"<h4>{escape(key.replace('_', ' ').title())}</h4>"
            + render_value(item)
            for key, item in value.items()
        )

    if value is None:
        return "<p>Not recorded.</p>"

    return f"<p>{escape(value)}</p>"


def render_lesson(lesson):

    equations = "".join(
        f"<pre>{escape(eq)}</pre>"
        for eq in lesson["equations"]
    )

    references = []

    for reference in lesson["references"]:

        references.append(
            "<li>"
            + escape(reference.get("authors", ""))
            + " — "
            + escape(reference.get("title", ""))
            + "<br>"
            + escape(reference["locator"])
            + "</li>"
        )

    return f"""
    <article class="lesson">

        <h3>{escape(lesson["title"])}</h3>

        <p class="notice">
            Educational draft — scientific review pending.
        </p>

        <details open>
            <summary>Beginner</summary>
            {render_value(lesson["beginner"])}
        </details>

        <details>
            <summary>Intermediate</summary>
            {render_value(lesson["intermediate"])}
        </details>

        <details>
            <summary>Advanced</summary>
            {render_value(lesson["advanced"])}
        </details>

        <details>
            <summary>Mathematical equations</summary>
            {equations}
        </details>

        <details>
            <summary>Mathematical derivations</summary>
            {render_value(lesson.get(
                "derivations",
                ["Detailed derivation pending."]
            ))}
        </details>

        <details>
            <summary>Worked examples</summary>
            {render_value(lesson.get(
                "worked_examples",
                ["Additional examples pending."]
            ))}
        </details>

        <details>
            <summary>Exercise</summary>
            {render_value(lesson["exercise"])}

            <details>
                <summary>Reveal solution</summary>
                {render_value(lesson["solution"])}
            </details>
        </details>

        <details>
            <summary>Physical assumptions and limitations</summary>
            {render_value(lesson["limitations"])}
        </details>

        <details>
            <summary>Scientific references</summary>
            <ul>{"".join(references)}</ul>

            <p class="muted">
                Reference locators require scientific review.
            </p>
        </details>

    </article>
    """


def render_topic(key, topic, lessons):

    links = topic.get(
        "textbook_lesson_associations", []
    )

    linked = []

    for association in links:

        lesson_id = association["lesson_id"]

        if lesson_id not in lessons:
            raise ValueError("Missing associated lesson.")

        linked.append(
            render_lesson(lessons[lesson_id])
        )

    general = topic["general_theory"]

    existing_theory = ""

    if general["status"] == "available":

        existing_theory = (
            "<h3>Existing scientific theory</h3>"
            + render_value(general["content"])
            + "<h3>Existing mathematical content</h3>"
            + render_value(topic["mathematical_content"])
            + "<h3>Existing scientific references</h3>"
            + render_value(
                topic.get("scientific_references", [])
            )
        )

    if not linked and not existing_theory:

        content = """
        <p class="muted">
            Scientific topic registered.
            Detailed educational material is pending.
        </p>
        """

    else:

        content = existing_theory + "".join(linked)

    return f"""
    <details class="topic">

        <summary>{escape(topic["topic_name"])}</summary>

        <p>{escape(topic["description"])}</p>

        {content}

        <details>
            <summary>Object-specific scientific knowledge</summary>
            {render_value(topic["object_specific_knowledge"])}
        </details>

    </details>
    """


def render_object(book):

    entity = book["entity"]

    object_id = entity["object_id"]

    knowledge = book["textbook_knowledge"]

    lessons = knowledge["lessons"]

    summary = knowledge["summary"]

    topics = book["topics"]

    topic_html = "".join(
        render_topic(key, topic, lessons)
        for key, topic in topics.items()
    )

    context = book["scientific_context"]

    return f"""
    <section class="object-page"
             id="object-{object_id}" hidden>

        <header>

            <div class="brand">
                SCIENTIFIC ENCYCLOPAEDIA
            </div>

            <h1>{escape(OBJECTS[object_id])}</h1>

            <p>{escape(entity["object_type"])}</p>

        </header>

        <div class="metrics">

            <article>
                <strong>{len(topics)}</strong>
                Scientific topics
            </article>

            <article>
                <strong>{len(lessons)}</strong>
                Associated textbook lessons
            </article>

            <article>
                <strong>{summary["associated_topics"]}</strong>
                Curriculum-linked topics
            </article>

        </div>

        <details>
            <summary>Recorded astronomical information</summary>
            {render_value(context.get("entity", {}))}
            {render_value(context.get("identifiers", []))}
        </details>

        <details>
            <summary>Recorded measurements</summary>
            {render_value(
                context.get("measurements")
                or ["No measurements supplied."]
            )}
        </details>

        <details>
            <summary>Scientific relationships</summary>
            {render_value(context.get("relationships", []))}
        </details>

        <h2>Scientific curriculum</h2>

        <p class="muted">
            Topic associations do not establish observed
            properties of this particular object.
        </p>

        <input
            class="search"
            type="search"
            placeholder="Search scientific topics..."
            oninput="filterTopics(this)"
        >

        {topic_html}

        <h2>AI tutor</h2>

        <article>
            The scientific tutor backend is available.
            Live browser interaction has not yet been connected.
        </article>

    </section>
    """


CSS = """
:root {
    color-scheme: dark;
    --bg: #080d19;
    --surface: #111a2b;
    --border: #293751;
    --text: #e8eefc;
    --accent: #82aaff;
    --muted: #a4b0c9;
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font: 16px/1.7 system-ui, sans-serif;
}

main {
    max-width: 1150px;
    margin: auto;
    padding: 28px 20px 70px;
}

h1 {
    font-size: clamp(32px, 5vw, 55px);
    line-height: 1.15;
}

h2, h3 {
    line-height: 1.4;
}

header {
    padding: 28px;
    border: 1px solid var(--border);
    border-radius: 18px;
    background: linear-gradient(
        135deg, #18223f, #101827
    );
}

.brand {
    color: var(--accent);
    letter-spacing: 3px;
    font-size: 13px;
}

nav, .metrics {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(170px, 1fr));
    gap: 12px;
    margin: 24px 0;
}

button, article, details, input {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    border-radius: 10px;
    padding: 16px;
    font: inherit;
}

button, summary {
    cursor: pointer;
}

button.active, button:hover {
    background: #25446e;
    border-color: var(--accent);
}

article, details {
    margin: 12px 0;
}

details details {
    background: #0c1424;
}

.metrics strong {
    display: block;
    font-size: 32px;
    color: var(--accent);
}

summary {
    font-weight: 600;
}

pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    color: #b6d2ff;
    background: #080f1c;
    padding: 15px;
    border-radius: 8px;
}

.search {
    width: 100%;
}

.notice {
    color: #e4be84;
    font-size: 13px;
}

.muted {
    color: var(--muted);
}

[hidden] {
    display: none !important;
}
"""


SCRIPT = """
function openObject(id, button) {

    document.querySelectorAll(".object-page")
        .forEach(page => {
            page.hidden = page.id !== "object-" + id;
        });

    document.querySelectorAll("nav button")
        .forEach(item => {
            item.classList.toggle(
                "active", item === button
            );
        });
}

function filterTopics(input) {

    const query = input.value.toLowerCase().trim();

    const page = input.closest(".object-page");

    page.querySelectorAll(".topic")
        .forEach(topic => {
            topic.hidden = !topic.textContent
                .toLowerCase().includes(query);
        });
}
"""


def build_encyclopaedia(destination):

    destination = Path(destination)

    destination.mkdir(
        parents=True,
        exist_ok=True
    )

    books = [
        load_book(object_id)
        for object_id in OBJECTS
    ]

    buttons = "".join(
        f'<button onclick="openObject({key},this)">'
        f'{escape(name)}</button>'
        for key, name in OBJECTS.items()
    )

    pages = "".join(
        render_object(book)
        for book in books
    )

    document = (
        '<!DOCTYPE html>'
        '<html lang="en"><head>'
        '<meta charset="utf-8">'
        '<meta name="viewport" '
        'content="width=device-width, initial-scale=1">'
        '<title>Cosmic Discovery</title>'
        '<style>' + CSS + '</style></head>'
        '<body><main>'
        '<header>'
        '<div class="brand">COSMIC DISCOVERY</div>'
        '<h1>Explore the universe</h1>'
        '<p>Scientific encyclopaedia · University prototype</p>'
        '</header>'
        '<nav>' + buttons + '</nav>'
        + pages
        + '</main><script>'
        + SCRIPT
        + 'document.querySelector("nav button").click();'
        + '</script></body></html>'
    )

    output = destination / "index.html"

    content = document.encode("utf-8")

    if output.exists():
        if output.read_bytes() != content:
            raise FileExistsError(output)
    else:
        output.write_bytes(content)

    print("Astronomical books loaded:", len(books))

    print(
        "Scientific topic entries:",
        sum(len(book["topics"]) for book in books)
    )

    print(
        "Distinct associated lessons:",
        len({
            key
            for book in books
            for key in book["textbook_knowledge"]["lessons"]
        })
    )

    print("HTML generation: PASS")
    print("Additional API expenses: $0")
    print("Interface:", output.resolve())

    return output


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    build_encyclopaedia(args.output)

    print("\nUNIVERSAL ENCYCLOPAEDIA V1 COMPLETED")
