"""Offline university learning demonstration."""

import argparse
import hashlib
import html
import json

from pathlib import Path

from .educational_generation import fingerprint


TOPIC = "black_hole_parameter_inference"


def escape(value):
    return html.escape(str(value), quote=True)


def save_file(path, content):

    if path.exists():

        if path.read_bytes() != content:
            raise FileExistsError(path)

        return

    with path.open("xb") as file:
        file.write(content)


def build_preview(book_path, destination):

    book_path = Path(book_path).resolve()
    destination = Path(destination).resolve()

    book = json.loads(
        book_path.read_text(encoding="utf-8")
    )

    bundles = book["topics"][TOPIC][
        "computational_learning_bundles"
    ]

    if len(bundles) != 1:
        raise ValueError("Expected one learning bundle.")

    bundle = bundles[0]

    draft = bundle["educational_draft"]
    chapter = draft["chapter"]

    assert fingerprint(draft) == bundle["draft_id"]

    assert bundle["scientifically_verified"] is False
    assert bundle["educational_content_approved"] is False

    destination.mkdir(parents=True, exist_ok=True)

    assets = destination / "assets"
    assets.mkdir(exist_ok=True)

    graph_html = []

    for graph in bundle["graphs"]:

        source = (
            book_path.parent / graph["path"]
        ).resolve()

        if not source.is_relative_to(book_path.parent):
            raise ValueError("Invalid asset path.")

        data = source.read_bytes()

        assert hashlib.sha256(data).hexdigest() == (
            graph["sha256"]
        )

        assert data.startswith(b"\x89PNG\r\n\x1a\n")

        target = assets / source.name
        save_file(target, data)

        graph_html.append(
            f"""
            <article>
                <h3>{escape(graph["title"])}</h3>
                <img loading="lazy"
                     src="assets/{escape(target.name)}"
                     alt="{escape(graph["title"])}">
                <p>{escape(graph["caption"])}</p>
            </article>
            """
        )

    print("Graph integrity verification: PASS")

    corrections = []

    for item in bundle["scientific_corrections"]:

        corrections.append(
            f"""
            <article class="correction">
                <h3>{escape(item["issue"])}</h3>
                <p>Original section:
                    {escape(item["section"])}</p>
                <p>{escape(item["correction"])}</p>
            </article>
            """
        )

    sections = []

    for item in chapter["sections"]:

        sections.append(
            f"""
            <details>
                <summary>
                    {escape(item["title"])}
                </summary>
                <p class="meta">
                    {escape(item["level"])}
                    · {escape(item["origin"])}
                </p>
                <pre>{escape(item["content_markdown"])}</pre>
                <p class="meta">
                    Evidence:
                    {escape(", ".join(item["evidence_ids"]))}
                </p>
            </details>
            """
        )

    examples = []

    for item in bundle["computational_examples"]:

        examples.append(
            f"""
            <article>
                <h3>{escape(item["title"])}</h3>
                <p>{escape(item["question"])}</p>
                <details>
                    <summary>Reveal calculated solution</summary>
                    <p>{escape(item["solution"])}</p>
                </details>
            </article>
            """
        )

    exercises = []

    for number, item in enumerate(
        chapter["exercises"], start=1
    ):

        exercises.append(
            f"""
            <article>
                <h3>Exercise {number}</h3>
                <pre>{escape(item["question"])}</pre>
                <details>
                    <summary>Reveal draft solution</summary>
                    <pre>{escape(item["solution"])}</pre>
                </details>
            </article>
            """
        )

    limitations = "".join(
        f"<li>{escape(item)}</li>"
        for item in bundle["physics_report"]["limitations"]
    )

    report = bundle["physics_report"]

    rg = report["gravitational_radius_m"] / 1000
    isco = report["isco_spin_0_9_rg"]
    uncertainty = (
        100 * report["corrected_normalization_uncertainty"]
    )

    css = """
    :root {
        color-scheme: dark;
        --background: #090e1b;
        --surface: #111a2b;
        --border: #26334b;
        --accent: #76aaff;
        --text: #e9efff;
        --muted: #9eacc6;
    }

    * { box-sizing: border-box; }

    body {
        margin: 0;
        background: var(--background);
        color: var(--text);
        font: 16px/1.65 system-ui, sans-serif;
    }

    main {
        max-width: 1100px;
        margin: auto;
        padding: 32px 22px 70px;
    }

    header {
        padding: 35px;
        border: 1px solid var(--border);
        border-radius: 20px;
        background: linear-gradient(
            135deg, #151b35, #101829
        );
    }

    h1 { font-size: clamp(32px, 5vw, 56px); }
    h1, h2, h3 { line-height: 1.3; }

    .brand {
        letter-spacing: 4px;
        font-size: 13px;
        color: var(--accent);
    }

    .rarity {
        color: #ff6868;
        letter-spacing: 2px;
        font-weight: bold;
    }

    .meta { color: var(--muted); font-size: 13px; }

    .grid {
        display: grid;
        grid-template-columns:
            repeat(auto-fit, minmax(180px, 1fr));
        gap: 14px;
        margin: 25px 0;
    }

    .metric {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 20px;
    }

    .metric strong {
        display: block;
        font-size: 32px;
        color: var(--accent);
    }

    nav {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin: 25px 0;
    }

    button {
        color: var(--text);
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 12px 17px;
        cursor: pointer;
        font: inherit;
    }

    button:hover, button.active {
        background: #25446e;
        border-color: var(--accent);
    }

    section[hidden] { display: none; }

    article, details {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        margin: 12px 0;
        padding: 18px;
    }

    summary {
        cursor: pointer;
        font-weight: 600;
    }

    pre {
        white-space: pre-wrap;
        overflow-wrap: anywhere;
        font: inherit;
    }

    img {
        width: 100%;
        height: auto;
        border-radius: 8px;
    }

    .correction {
        border-left: 3px solid #e8ad50;
    }

    .notice {
        color: #eac994;
        border: 1px solid #66522f;
        border-radius: 8px;
        padding: 15px;
        margin: 22px 0;
    }

    .quiz label {
        display: block;
        padding: 8px;
        cursor: pointer;
    }

    #score {
        font-size: 24px;
        color: var(--accent);
        font-weight: bold;
    }
    """

    script = """
    function showTab(id, button) {
        document.querySelectorAll("main > section")
            .forEach(section => {
                section.hidden = section.id !== id;
            });

        document.querySelectorAll("nav button")
            .forEach(item => {
                item.classList.toggle(
                    "active", item === button
                );
            });
    }

    function gradeQuiz() {
        let score = 0;
        let answered = 0;

        const answers = ["b", "c", "a"];

        answers.forEach((answer, index) => {
            const selected = document.querySelector(
                'input[name="q' + index + '"]:checked'
            );

            if (selected) {
                answered++;
                if (selected.value === answer) {
                    score++;
                }
            }
        });

        const output = document.getElementById("score");

        if (answered !== answers.length) {
            output.textContent =
                "Please answer all three questions.";
            return;
        }

        output.textContent =
            score + " / " + answers.length;

        document.getElementById("feedback").hidden = false;
    }
    """

    document = (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta charset="utf-8">'
        '<meta name="viewport" '
        'content="width=device-width, initial-scale=1">'
        '<title>Cosmic Discovery — Cygnus X-1</title>'
        '<style>' + css + '</style></head>'
        '<body><main>'
    )

    document += f"""
    <header>
        <div class="brand">COSMIC DISCOVERY</div>
        <p class="rarity">MYTHIC · BLACK HOLE</p>
        <h1>Cygnus X-1</h1>
        <p>Scientific Encyclopaedia & Physics Laboratory</p>
        <p class="meta">University demonstration · Offline</p>
    </header>

    <div class="grid">
        <div class="metric">
            <strong>{len(sections)}</strong>
            Scientific sections
        </div>
        <div class="metric">
            <strong>{len(examples)}</strong>
            Computational examples
        </div>
        <div class="metric">
            <strong>{len(exercises)}</strong>
            Exercises
        </div>
        <div class="metric">
            <strong>{len(graph_html)}</strong>
            Calculated graphs
        </div>
    </div>

    <div class="notice">
        Scientific review pending. This demonstration
        uses hypothetical calculations, not measured
        Cygnus X-1 parameters.
    </div>

    <nav>
        <button class="active"
            onclick="showTab('overview', this)">
            Overview
        </button>
        <button onclick="showTab('theory', this)">
            Scientific theory
        </button>
        <button onclick="showTab('laboratory', this)">
            Physics laboratory
        </button>
        <button onclick="showTab('examples', this)">
            Worked examples
        </button>
        <button onclick="showTab('exercises', this)">
            Exercises
        </button>
        <button onclick="showTab('quiz', this)">
            Knowledge challenge
        </button>
    </nav>

    <section id="overview">
        <h2>Explore black hole physics</h2>

        <p>
            Discover how thermal radiation, relativistic
            orbital dynamics and statistical uncertainty
            influence black hole spin inference.
        </p>

        <h2>Hypothetical computational experiment</h2>

        <div class="grid">
            <div class="metric">
                <strong>{rg:.3f} km</strong>
                Gravitational radius at 10 solar masses
            </div>
            <div class="metric">
                <strong>{isco:.3f}</strong>
                ISCO at spin 0.9, in gravitational radii
            </div>
            <div class="metric">
                <strong>{uncertainty:.2f}%</strong>
                First-order standard uncertainty
            </div>
        </div>

        <h2>Physical model limitations</h2>
        <ul>{limitations}</ul>
    </section>

    <section id="theory" hidden>
        <h2>Scientific corrections</h2>
        <p>Read these corrections before the original draft.</p>

        {"".join(corrections)}

        <h2>{escape(chapter["lesson_title"])}</h2>

        <div class="notice">
            Original educational draft preserved.
            Some statements require correction.
            Mathematical source notation is displayed as text.
        </div>

        {"".join(sections)}
    </section>

    <section id="laboratory" hidden>
        <h2>Computational physics laboratory</h2>
        <p>All graphs were calculated using Python.</p>
        {"".join(graph_html)}
    </section>

    <section id="examples" hidden>
        <h2>Computational worked examples</h2>
        {"".join(examples)}
    </section>

    <section id="exercises" hidden>
        <h2>Scientific exercises</h2>
        <p>Draft solutions require scientific review.</p>
        {"".join(exercises)}
    </section>

    <section id="quiz" hidden>
        <h2>Black hole knowledge challenge</h2>

        <article class="quiz">
            <h3>1. What is the Schwarzschild ISCO radius?</h3>
            <label>
                <input type="radio" name="q0" value="a">
                2 gravitational radii
            </label>
            <label>
                <input type="radio" name="q0" value="b">
                6 gravitational radii
            </label>
            <label>
                <input type="radio" name="q0" value="c">
                9 gravitational radii
            </label>
        </article>

        <article class="quiz">
            <h3>
                2. At fixed normalization and correction
                factors, how does inferred radius depend
                on the colour-correction factor f?
            </h3>
            <label>
                <input type="radio" name="q1" value="a">
                Proportional to 1/f
            </label>
            <label>
                <input type="radio" name="q1" value="b">
                Proportional to f
            </label>
            <label>
                <input type="radio" name="q1" value="c">
                Proportional to f squared
            </label>
        </article>

        <article class="quiz">
            <h3>
                3. How are independent first-order
                standard uncertainty contributions combined?
            </h3>
            <label>
                <input type="radio" name="q2" value="a">
                Root-sum-square
            </label>
            <label>
                <input type="radio" name="q2" value="b">
                Linear addition
            </label>
            <label>
                <input type="radio" name="q2" value="c">
                Multiplication
            </label>
        </article>

        <button onclick="gradeQuiz()">Submit answers</button>

        <p id="score" aria-live="polite"></p>

        <article id="feedback" hidden>
            <h3>Scientific explanations</h3>

            <p>
                1. The non-rotating black hole ISCO is 6 GM/c².
            </p>

            <p>
                2. Holding normalization and other
                correction factors fixed gives r proportional
                to f².
            </p>

            <p>
                3. Independent standard uncertainty
                contributions combine in quadrature.
            </p>
        </article>
    </section>
    """

    document += (
        "</main><script>" + script
        + "</script></body></html>"
    )

    output = destination / "index.html"

    save_file(
        output,
        document.encode("utf-8"),
    )

    assert output.exists()
    assert len(graph_html) == len(bundle["graphs"])

    print("\nLEARNING INTERFACE SUMMARY")

    print("Educational sections:", len(sections))
    print("Computational examples:", len(examples))
    print("Scientific exercises:", len(exercises))
    print("Scientific graphs:", len(graph_html))
    print("Scientific corrections:", len(corrections))
    print("Knowledge challenge questions: 3")
    print("Additional API requests: 0")

    print("\nINTERFACE FILE")
    print(output)

    return output


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--book", required=True)
    parser.add_argument("--output", required=True)

    arguments = parser.parse_args()

    build_preview(
        arguments.book,
        arguments.output,
    )

    print("\nUNIVERSITY LEARNING INTERFACE CREATED")
