"""Comprehensive scientific encyclopaedia preview."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from . import universal_encyclopaedia as original


CHAPTER = Path(
    "data/scientific_library/comprehensive_chapters/"
    "schwarzschild.html"
)

DESTINATION = Path(
    "results/university_demo/universal_deep_v1"
)


def make_graphs(destination):

    assets = destination / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    x = np.linspace(1.001, 15, 1500)

    clock = np.sqrt(1 - 1/x)

    redshift = 1/clock - 1

    assert np.all(np.isfinite(clock))
    assert np.all(np.isfinite(redshift))
    assert np.all(np.diff(clock) > 0)
    assert np.all(np.diff(redshift) < 0)

    assert math.isclose(
        math.sqrt(1 - 1/4),
        math.sqrt(3)/2
    )

    plt.style.use("dark_background")

    def plot(x, y, ylabel, title, filename,
             horizon=False, logarithmic=False):

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.plot(x, y, linewidth=2.2)

        ax.set_xlabel("Radius r / r_s")
        ax.set_ylabel(ylabel)
        ax.set_title(title)

        ax.grid(alpha=0.2)

        if logarithmic:
            ax.set_yscale("log")

        if horizon:
            ax.axvline(
                1,
                linestyle="--",
                label="Event horizon"
            )

            ax.legend()

        fig.tight_layout()

        fig.savefig(
            assets / filename,
            dpi=180
        )

        plt.close(fig)

    plot(
        x,
        clock,
        "Proper time / coordinate time",
        "Static-clock gravitational time dilation",
        "schwarzschild_clock.png"
    )

    plot(
        x,
        redshift,
        "Gravitational redshift z",
        "Stationary-emitter redshift",
        "schwarzschild_redshift.png",
        logarithmic=True
    )

    radial_x = np.linspace(0.35, 5, 1200)

    slope = (1 - 1/radial_x)/2

    assert np.all(
        slope[radial_x < 1] < 0
    )

    assert np.all(
        slope[radial_x > 1] > 0
    )

    plot(
        radial_x,
        slope,
        "(dr/dv) / c",
        "Outgoing radial null coordinate slope",
        "schwarzschild_light.png",
        horizon=True
    )

    print("Three scientific graphs generated: PASS")


def build():

    DESTINATION.mkdir(
        parents=True,
        exist_ok=True
    )

    make_graphs(DESTINATION)

    chapter = CHAPTER.read_text(
        encoding="utf-8"
    )

    # Extend only the Schwarzschild topic of
    # the black hole page in the new preview.

    original_render = original.render_topic

    def render_topic(key, topic, lessons):

        base = original_render(
            key,
            topic,
            lessons
        )

        if key == "schwarzschild_spacetime":

            return base.replace(
                "</details>",
                "</details>",
                1
            ).rsplit(
                "</details>",
                1
            )[0] + chapter + "</details>"

        return base

    original_object_render = original.render_object

    def render_object(book):

        if book["entity"]["object_id"] != 6:

            return original_object_render(book)

        original.render_topic = render_topic

        try:

            return original_object_render(book)

        finally:

            original.render_topic = original_render

    original.render_object = render_object

    original.CSS += """
    .deep-chapter {
        background: #101827;
        border: 1px solid #354969;
        padding: clamp(18px, 4vw, 42px);
        line-height: 1.85;
    }

    .deep-chapter h2 {
        font-size: 32px;
        color: #b6d2ff;
    }

    .deep-chapter h3 {
        margin-top: 40px;
        color: #b6d2ff;
        border-bottom: 1px solid #293751;
        padding-bottom: 10px;
    }

    .deep-chapter img {
        width: 100%;
        height: auto;
        border-radius: 12px;
        margin-top: 18px;
    }

    .deep-chapter table {
        width: 100%;
        border-collapse: collapse;
    }

    .deep-chapter td,
    .deep-chapter th {
        border: 1px solid #354969;
        padding: 12px;
        text-align: left;
    }

    .deep-chapter a {
        color: #82aaff;
    }

    mjx-container {
        overflow-x: auto;
        overflow-y: hidden;
        max-width: 100%;
    }
    """

    try:

        output = original.build_encyclopaedia(
            DESTINATION
        )

    finally:

        original.render_object = original_object_render

    document = output.read_text(
        encoding="utf-8"
    )

    assert document.count(
        'class="deep-chapter"'
    ) == 1

    # MathJax provides mathematical rendering.
    # This optional CDN dependency needs internet.

    mathjax = r"""
<script>
window.MathJax = {
    tex: {
        inlineMath: [['\\(', '\\)']],
        displayMath: [['\\[', '\\]']]
    }
};
</script>
<script defer
src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js">
</script>
"""

    document = document.replace(
        "</head>",
        mathjax + "</head>",
        1
    )

    final_output = DESTINATION / "index_deep.html"

    final_output.write_text(
        document,
        encoding="utf-8"
    )

    assert final_output.exists()

    print("\nCOMPREHENSIVE CHAPTER SUMMARY")

    print("Chapter: Schwarzschild spacetime")
    print("Main sections: 18")
    print("Worked numerical examples: 5")
    print("Exercises with solutions: 10")
    print("Scientific graphs: 3")
    print("Approximate chapter word count:",
          len(chapter.split()))
    print("Scientific review: PENDING")
    print("Additional API expenses: $0")
    print("Open:", final_output.resolve())

    print("\nCOMPREHENSIVE CHAPTER V1 COMPLETED")


if __name__ == "__main__":
    build()
