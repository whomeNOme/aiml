from base64 import b64encode
from contextlib import redirect_stdout
from html import escape
from io import StringIO
from pathlib import Path
import os
import re

import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import nbformat as nb

HOME = Path(__file__).resolve().parent
SITE = HOME / 'site'
LABS = [
    ('Gradient descent', 'Follow a slope, compare step sizes, and tell a minimum from a flat spot.'),
    ('Multiple linear regression', 'Learn three slopes and an intercept, then check your fit against sklearn.'),
    ('Polynomial regression', 'Fit curves using powers of x; use error on unseen rows to compare degrees.'),
    ('Logistic regression', 'Turn a linear score into a probability and measure classification quality.'),
    ('Simple Naïve Bayes', 'Count categorical evidence and rank possible classes by hand.'),
    ('Gaussian Naïve Bayes', 'Turn numerical measurements into evidence using class means and variances.'),
    ('Multinomial Naïve Bayes', 'Use word counts, a training vocabulary, and Laplace smoothing.'),
    ('Glass classification with KNN', 'Scale measurements, vote among neighbors, and investigate real mistakes.'),
]
GROUPS = [(1, 4, '01 / Learn by updating weights'), (5, 7, '02 / Learn from class evidence'), (8, 8, '03 / Learn by comparing neighbors')]


def page(title, description, body, current=0):
    home_current = ' aria-current="page"' if not current else ''
    links = ''.join(
        f'<a href="lab-{i}.html" aria-label="Lab {i}: {name}"'
        + (' aria-current="page"' if i == current else '') + f'>{i:02d}</a>'
        for i, (name, _) in enumerate(LABS, 1)
    )
    label = f'{title} · ML Lab Prep' if current else 'ML Lab Prep · 8 worked labs'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(description)}"><meta name="theme-color" content="#f7f8f3">
<title>{label}</title><link rel="icon" href="data:,">
<link rel="stylesheet" href="study.css"><link rel="stylesheet" href="math/katex.min.css">
<script defer src="math/katex.min.js"></script><script defer src="math/auto-render.min.js"></script>
<script defer src="study.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="frame topbar">
<a class="brand" href="index.html"{home_current}><span aria-hidden="true">ML</span> Lab Prep</a>
<nav class="lab-nav" aria-label="All eight labs">{links}</nav></div></header>
<main id="main" class="frame">{body}</main>
<footer class="frame footer">ML Lab Prep <span>Read it. Run it. Explain it.</span></footer>
</body></html>'''


def index():
    sections = []
    for start, end, label in GROUPS:
        cards = ''.join(
            f'<a class="lab-card" href="lab-{i}.html"><span class="chip">Lab {i:02d}</span>'
            f'<h3>{LABS[i-1][0]}</h3><p>{LABS[i-1][1]}</p><span class="open">Open lesson →</span></a>'
            for i in range(start, end + 1)
        )
        sections.append(f'<section class="track"><h2>{label}</h2><div class="card-grid">{cards}</div></section>')
    body = '''<section class="hero home-hero"><div>
<p class="eyebrow">8 PDF questions · one study path</p>
<h1>Machine learning lab prep</h1>
<p class="lede">Start from the idea. Run one cell at a time. Then try a different input without looking at the answer.</p>
<div class="actions"><a class="primary" href="lab-1.html">Start Lab 01 →</a><a href="#study-path">Browse all labs</a></div>
</div><aside class="first-check" aria-label="Start here">
<h2>Before the first lab</h2>
<p><strong>One row</strong> is one example. An <strong>input</strong> is what you know; a <strong>target</strong> is the answer you’re trying to predict.</p>
<details><summary>Self-check: predict a glass type from calcium and iron. What is the target?</summary><p>The glass type. Calcium and iron measurements are inputs.</p></details>
<p>Numbers as answers: regression. Labels as answers: classification.</p>
</aside></section>
<section class="study-plan" id="study-path"><div><p class="eyebrow">Where to spend your time</p>
<h2>Study in this order</h2>
<p>Write one update by hand in Lab 1; it powers Labs 2–4. Then calculate one class score in Lab 5; Labs 6–7 change how you measure the evidence. Leave time for Lab 8’s scaling, metrics, and confusion matrix.</p>
<p><strong>Exam practice:</strong> look away from the code and recreate the core loop. Then open the viva answers and say what would change if the teacher replaced the dataset or one parameter.</p></div>
<figure><a href="study-map.png"><img src="study-map.png" alt="The same labeled rows lead to three branches: gradient updates in Labs 1–4, Bayes evidence in Labs 5–7, and distances in Lab 8."></a></figure></section>
''' + '\n'.join(sections) + '''
<details class="setup" id="run"><summary>Run the code on your laptop</summary>
<p>Use Python 3. Install the packages once:</p>
<pre><code>python -m pip install numpy pandas matplotlib scikit-learn jupyter</code></pre>
<p>Download a notebook and open it with <code>jupyter notebook</code>, or download its Python file and run <code>python lab-1.py</code> (replace the number). For Lab 8, keep <code>glass.data</code> beside the notebook or script. The HTML already contains the real outputs, so you can study from your phone without installing anything.</p></details>
<details class="setup" id="python"><summary>Unfamiliar Python syntax? Open this quick reference</summary>
<ul>
<li><code>[f(x) for x in values]</code> builds a list by looping and appending. <code>{k: f(k) for k in keys}</code> does the same for dictionary keys and values.</li>
<li><code>enumerate(values)</code> gives index–value pairs; <code>zip(xs, ys)</code> pairs corresponding entries. <code>a, b = pair</code> unpacks two entries. <code>_, x = pair</code> ignores the first by convention.</li>
<li><code>x[:m]</code> takes the first <code>m</code> entries. <code>A[:, :k]</code> takes all rows and the first <code>k</code> columns. <code>A.T</code> swaps rows and columns; <code>A @ w</code> takes a weighted sum of each row.</li>
<li><code>array > 0</code> tests each item. Indexing with that Boolean array keeps only the true positions. Use <code>&amp;</code> for elementwise “and” and <code>~</code> for “not”.</li>
<li><code>Counter(words)</code> maps each word to its count and returns 0 for an absent word. <code>dict.get(key, 0)</code> supplies a default for a missing key in a regular dictionary. <code>*items</code> spreads the entries into separate arguments or list entries.</li>
<li><code>f"{value:.3f}"</code> prints three decimal places. <code>f"{value:8.3f}"</code> adds a minimum column width of eight characters.</li>
</ul></details>'''
    (SITE / 'index.html').write_text(page('ML Lab Prep', 'Eight worked machine learning labs with math, Python cells, real outputs, figures and viva drills.', body), encoding='utf-8')


def wrap_table(prose):
    return re.sub(r'(<table\b.*?</table>)', r'<div class="table-scroll" tabindex="0">\1</div>', prose, flags=re.S)


def figure_description(fig):
    labels = []
    for ax in fig.axes:
        label = ax.get_title() or ' vs '.join(filter(None, (ax.get_ylabel(), ax.get_xlabel())))
        if label and label not in labels:
            labels.append(label)
    if len(labels) > 5:
        labels = labels[:4] + ['and other panels']
    return '; '.join(labels) or 'Plot generated by this code cell'


def lesson(i, title, description, originals):
    src = HOME / 'lessons' / f'{i}.txt'
    parts = re.split(r'^@@code\s*\n(.*?)^@@end[ \t]*$', src.read_text(encoding='utf-8'), flags=re.M | re.S)
    context = {'__name__': '__main__', '__file__': str(SITE / f'lab-{i}.py')}
    content = []
    notebook = nb.v4.new_notebook(metadata={'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}})
    notebook.cells.append(nb.v4.new_markdown_cell(f'# Lab {i} · {title}\n\n{description}'))
    if i == 8:
        notebook.cells.append(nb.v4.new_markdown_cell('Keep `glass.data` beside this notebook before running the cells.'))
    scripts = []
    outline = []
    graphs = 0

    def heading(match):
        level, title = match.groups()
        anchor = f'section-{len(outline) + 1}'
        text = re.sub(r'<[^>]+>', '', title)
        outline.append(f'<a href="#{anchor}">{text}</a>')
        return f'<h{level} id="{anchor}">{title}</h{level}>'

    for position, part in enumerate(parts):
        part = part.strip()
        if not position % 2:
            if part:
                marked = re.sub(r'<h([23])>(.*?)</h\1>', heading, part)
                content.append(wrap_table(marked))
                markdown = part.replace(r'\(', '$').replace(r'\)', '$').replace(r'\[', '$$').replace(r'\]', '$$')
                notebook.cells.append(nb.v4.new_markdown_cell(markdown))
            continue
        scripts.append(part)
        cell_id = len(scripts)
        capture = StringIO()
        images = []
        outputs = []

        def save_figures(*args, **kwargs):
            for num in plt.get_fignums():
                fig = plt.figure(num)
                filename = f'figures/lab-{i}-{cell_id}-{len(images)+1}.png'
                path = SITE / filename
                path.parent.mkdir(exist_ok=True)
                fig.savefig(path, dpi=135, facecolor='white')
                images.append((filename, figure_description(fig)))
                plt.close(fig)

        plt.show = save_figures
        with redirect_stdout(capture):
            exec(compile(part, f'{src.name}:cell-{cell_id}', 'exec'), context)
        save_figures()
        plt.show = originals
        button = f'<button type="button" class="copy" data-code="code-{cell_id}">Copy code</button>'
        content.append(f'<section class="cell" aria-label="Python cell {cell_id}"><div class="cell-top"><span>Python <span aria-hidden="true">·</span> [{cell_id}]</span>{button}</div>'
                       f'<pre class="code" tabindex="0"><code id="code-{cell_id}">{escape(part)}</code></pre>')
        text = capture.getvalue()
        if text.strip():
            content.append(f'<div class="out-label">Output</div><pre class="output" tabindex="0">{escape(text.rstrip())}</pre>')
            outputs.append(nb.v4.new_output('stream', name='stdout', text=text))
        for filename, alt in images:
            content.append(f'<figure class="result-plot"><a href="{filename}" aria-label="Open full-size plot: {escape(alt)}"><img src="{filename}" alt="{escape(alt)}"></a></figure>')
            png = b64encode((SITE / filename).read_bytes()).decode('ascii')
            outputs.append(nb.v4.new_output('display_data', data={'image/png': png, 'text/plain': alt}))
        graphs += len(images)
        content.append('</section>')
        notebook.cells.append(nb.v4.new_code_cell(part, execution_count=cell_id, outputs=outputs))

    downloads = [f'<a href="lab-{i}.ipynb" download>Notebook (.ipynb)</a>', f'<a href="lab-{i}.py" download>Python (.py)</a>']
    if i == 8:
        downloads.extend(['<a href="glass.data" download>Glass dataset</a>', '<a href="glass-report.pdf" download>PDF report</a>'])
    if i > 1:
        previous = f'<a href="lab-{i-1}.html">← Lab {i-1}: {LABS[i-2][0]}</a>'
    else:
        previous = '<a href="index.html">← All labs</a>'
    if i < len(LABS):
        following = f'<a href="lab-{i+1}.html">Lab {i+1}: {LABS[i][0]} →</a>'
    else:
        following = '<a href="index.html">Back to study plan →</a>'
    body = f'''<header class="hero lesson-hero"><p class="eyebrow">Lab {i:02d} / 08</p><h1>{title}</h1><p class="lede">{description}</p>
<div class="actions downloads">{' '.join(downloads)}<a href="index.html#run">How to run</a><a href="index.html#python">Python syntax</a></div></header>
<div class="lesson-grid"><details class="contents" open><summary>On this page</summary><nav aria-label="Lesson outline">{''.join(outline)}</nav></details>
<article class="lesson">{''.join(content)}</article></div><nav class="pager" aria-label="Previous and next lessons">{previous}{following}</nav>'''
    nb.validate(notebook)
    nb.write(notebook, SITE / f'lab-{i}.ipynb')
    if i == 8:
        scripts[0] = '# Put the downloaded glass.data beside this script.\n' + scripts[0]
    (SITE / f'lab-{i}.py').write_text('\n\n# Next cell\n\n'.join(scripts) + '\n', encoding='utf-8')
    (SITE / f'lab-{i}.html').write_text(page(title, description, body, i), encoding='utf-8')
    print(f'Lab {i}: executed {len(scripts)} cells, captured {graphs} plots')


def main():
    os.chdir(SITE)
    index()
    original_show = plt.show
    for i, (title, description) in enumerate(LABS, 1):
        lesson(i, title, description, original_show)


if __name__ == '__main__':
    main()
