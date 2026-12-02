/* Reading tools are progressive enhancements; document links work without JavaScript. */
(function () {
  'use strict';
  document.querySelectorAll('[data-doc-content]').forEach(function (content) {
    var headings = Array.from(content.querySelectorAll('h2, h3')).filter(function (h) {
      return !h.closest('.jsx, .mermaid, svg, [data-no-toc]');
    });
    var toc = document.createElement('details');
    toc.className = 'page-contents';
    toc.open = true;
    var summary = document.createElement('summary');
    summary.textContent = 'On this page';
    toc.appendChild(summary);
    var nav = document.createElement('nav');
    nav.setAttribute('aria-label', 'On this page');
    var list = document.createElement('ul');
    headings.forEach(function (heading, index) {
      var label = heading.cloneNode(true);
      label.querySelectorAll('.version-anchor').forEach(function (n) { n.remove(); });
      var title = label.textContent.trim();
      if (!heading.id) {
        var base = title.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '') || 'section';
        var id = base, suffix = 2;
        while (document.getElementById(id)) id = base + '-' + suffix++;
        heading.id = id;
      }
      var link = document.createElement('a');
      link.href = '#' + encodeURIComponent(heading.id);
      link.className = 'heading-link';
      link.textContent = '#';
      link.setAttribute('aria-label', 'Link to ' + title);
      heading.appendChild(link);
      var item = document.createElement('li');
      item.className = heading.tagName === 'H3' ? 'toc-subsection' : '';
      var entry = document.createElement('a');
      entry.href = link.href;
      entry.textContent = title;
      item.appendChild(entry);
      list.appendChild(item);
    });
    nav.appendChild(list);
    toc.appendChild(nav);
    if (headings.length > 1) {
      var first = content.firstElementChild;
      // Keep the page title ahead of its table of contents.
      if (first && first.tagName === 'H1') first.after(toc);
      else if (content.hasAttribute('data-walkthrough')) {
        var holder = document.createElement('div');
        holder.className = 'narrow';
        holder.appendChild(toc);
        content.querySelector('.page-hero').after(holder);
      } else content.prepend(toc);
    }
  });
  document.querySelectorAll('.doc pre, [data-walkthrough] pre').forEach(function (pre) {
    var code = pre.querySelector('code');
    if (!code || code.classList.contains('language-mermaid')) return;
    var block = document.createElement('div');
    block.className = 'code-tools';
    pre.before(block);
    block.appendChild(pre);
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy-code';
    button.textContent = 'Copy';
    button.setAttribute('aria-label', 'Copy code to clipboard');
    button.setAttribute('aria-live', 'polite');
    block.prepend(button);
    button.addEventListener('click', async function () {
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = 'Copied!';
      } catch (_) {
        button.textContent = 'Select code';
        var range = document.createRange();
        range.selectNodeContents(code);
        var selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
      }
      setTimeout(function () { button.textContent = 'Copy'; }, 2500);
    });
  });

  var form = document.querySelector('[data-search]');
  if (!form) return;
  var input = form.querySelector('input');
  var status = document.querySelector('[data-search-status]');
  var results = document.querySelector('[data-search-results]');
  var indexPromise;
  var sequence = 0;
  async function search() {
    var current = ++sequence;
    var query = input.value.trim();
    var url = new URL(location.href);
    if (query) url.searchParams.set('q', query); else url.searchParams.delete('q');
    history.replaceState(null, '', url);
    results.replaceChildren();
    if (!query) { status.textContent = 'Search by topic, API name, or a question.'; return; }
    status.textContent = 'Searching…';
    try {
      if (!indexPromise) indexPromise = fetch(form.dataset.index).then(function (r) {
        if (!r.ok) throw new Error('Index unavailable');
        return r.json();
      });
      var documents = await indexPromise;
      if (current !== sequence) return;
      var terms = query.toLocaleLowerCase().match(/[\p{L}\p{N}_-]+/gu) || [];
      var matches = documents.map(function (doc) {
        var title = doc.title.toLocaleLowerCase(), description = doc.description.toLocaleLowerCase();
        var body = doc.text.toLocaleLowerCase();
        if (!terms.length || !terms.every(function (t) { return (title + ' ' + description + ' ' + body).includes(t); })) return null;
        var score = terms.reduce(function (sum, t) { return sum + (title.includes(t) ? 10 : 0) + (description.includes(t) ? 4 : 0); }, 0);
        return { doc: doc, score: score };
      }).filter(Boolean).sort(function (a, b) { return b.score - a.score || a.doc.title.localeCompare(b.doc.title); });
      status.textContent = matches.length ? matches.length + (matches.length === 1 ? ' result' : ' results') + (matches.length > 30 ? ' · showing the first 30' : '') : 'No results. Try a shorter term, such as workflow or tenant.';
      matches.slice(0, 30).forEach(function (match) {
        var doc = match.doc;
        var item = document.createElement('li');
        var heading = document.createElement('h2');
        var link = document.createElement('a');
        link.href = doc.url;
        link.textContent = doc.title;
        heading.appendChild(link);
        var snippet = document.createElement('p');
        var pos = doc.text.toLocaleLowerCase().indexOf(terms[0]);
        var start = Math.max(0, pos - 60);
        snippet.textContent = doc.description || (start ? '…' : '') + doc.text.slice(start, start + 220) + '…';
        item.append(heading, snippet);
        results.appendChild(item);
      });
    } catch (_) {
      if (current !== sequence) return;
      indexPromise = null;
      status.textContent = 'Search could not load. Please retry, or browse Topics and Developer guides.';
    }
  }
  form.addEventListener('submit', function (event) { event.preventDefault(); search(); });
  var timer;
  input.addEventListener('input', function () { clearTimeout(timer); ++sequence; timer = setTimeout(search, 180); });
  input.value = new URLSearchParams(location.search).get('q') || '';
  search();
})();
