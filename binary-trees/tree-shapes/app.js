/* ==========================================================================
   Binary Tree Shapes

   Enumerates every structurally distinct binary tree on n nodes and draws it.
   Trees are shapes only — no keys — so two trees are "the same" exactly when
   their structure matches.

   Layout is read out of styles.css at render time (see geometry()), so the
   drawings are tunable from the stylesheet rather than from here.
   ========================================================================== */

const MAX_N = 12;
const PAGE_SIZE = 60;

/* --------------------------------------------------------------------------
   Enumeration

   A tree on n nodes is: a root, a left subtree on i nodes, and a right subtree
   on n-1-i nodes, for some 0 <= i < n. Enumerate every i, and every pairing of
   a left shape with a right shape. Memoised because the same subtree sizes are
   requested over and over, and because subtrees are immutable here we can share
   the objects freely instead of copying them.
   -------------------------------------------------------------------------- */

const treeMemo = new Map();

function allTrees(n) {
  if (treeMemo.has(n)) return treeMemo.get(n);

  let out;
  if (n === 0) {
    out = [null]; // exactly one shape: the empty tree
  } else {
    out = [];
    for (let i = 0; i < n; i++) {
      const lefts = allTrees(i);
      const rights = allTrees(n - 1 - i);
      for (const left of lefts) {
        for (const right of rights) out.push({ left, right });
      }
    }
  }

  treeMemo.set(n, out);
  return out;
}

/* Same enumeration, kept split by left-subtree size so the recurrence is
   visible in the output rather than just asserted in the caption. */
const groupMemo = new Map();

function treesByLeftSize(n) {
  if (groupMemo.has(n)) return groupMemo.get(n);

  let groups;
  if (n === 0) {
    groups = [{ leftSize: null, rightSize: null, trees: [null] }];
  } else {
    groups = [];
    for (let i = 0; i < n; i++) {
      const trees = [];
      for (const left of allTrees(i)) {
        for (const right of allTrees(n - 1 - i)) trees.push({ left, right });
      }
      groups.push({ leftSize: i, rightSize: n - 1 - i, trees });
    }
  }

  groupMemo.set(n, groups);
  return groups;
}

/* Catalan numbers by their own recurrence, in exact integer arithmetic. */
const catalanCache = [1];

function catalan(n) {
  for (let m = catalanCache.length; m <= n; m++) {
    let sum = 0;
    for (let i = 0; i < m; i++) sum += catalanCache[i] * catalanCache[m - 1 - i];
    catalanCache[m] = sum;
  }
  return catalanCache[n];
}

/* --------------------------------------------------------------------------
   Layout

   Classic binary-tree drawing: x is the node's position in an in-order walk,
   y is its depth. In-order x is what makes left and right children actually
   look left and right, so a left spine and a right spine come out as mirror
   images instead of collapsing onto each other.
   -------------------------------------------------------------------------- */

function layout(root) {
  const nodes = [];
  const edges = [];
  let column = 0;
  let maxDepth = 0;

  function walk(tree, depth) {
    if (tree === null) return null;

    const left = walk(tree.left, depth + 1);
    const node = { x: column++, y: depth, isRoot: depth === 0 };
    nodes.push(node);
    if (depth > maxDepth) maxDepth = depth;
    const right = walk(tree.right, depth + 1);

    if (left) edges.push([node, left]);
    if (right) edges.push([node, right]);
    return node;
  }

  walk(root, 0);
  return { nodes, edges, columns: column, depth: maxDepth + 1 };
}

/* Pull the drawing geometry out of the stylesheet so CSS stays the single
   place where sizes are decided. */
function geometry() {
  const style = getComputedStyle(document.documentElement);
  const num = (name, fallback) => {
    const value = parseFloat(style.getPropertyValue(name));
    return Number.isFinite(value) ? value : fallback;
  };
  return {
    gap: num('--node-gap', 26),
    level: num('--level-height', 32),
    radius: num('--node-radius', 5),
  };
}

const SVG_NS = 'http://www.w3.org/2000/svg';

function renderTree(root, geo) {
  if (root === null) {
    const empty = document.createElement('div');
    empty.className = 'empty-tree';
    empty.textContent = '∅';
    empty.title = 'the empty tree';
    return empty;
  }

  const { nodes, edges, columns, depth } = layout(root);
  const width = columns * geo.gap;
  const height = depth * geo.level;
  const margin = geo.radius + 2; // keep edge circles off the boundary

  const cx = node => (node.x + 0.5) * geo.gap;
  const cy = node => (node.y + 0.5) * geo.level;

  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute(
    'viewBox',
    `${-margin} ${-margin} ${width + margin * 2} ${height + margin * 2}`
  );
  svg.setAttribute('width', width + margin * 2);
  svg.setAttribute('height', height + margin * 2);
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', `binary tree with ${nodes.length} nodes`);

  for (const [from, to] of edges) {
    const line = document.createElementNS(SVG_NS, 'line');
    line.setAttribute('x1', cx(from));
    line.setAttribute('y1', cy(from));
    line.setAttribute('x2', cx(to));
    line.setAttribute('y2', cy(to));
    line.setAttribute('class', 'edge');
    svg.appendChild(line);
  }

  for (const node of nodes) {
    const circle = document.createElementNS(SVG_NS, 'circle');
    circle.setAttribute('cx', cx(node));
    circle.setAttribute('cy', cy(node));
    circle.setAttribute('r', geo.radius);
    circle.setAttribute('class', node.isRoot ? 'node node--root' : 'node');
    svg.appendChild(circle);
  }

  return svg;
}

/* --------------------------------------------------------------------------
   View
   -------------------------------------------------------------------------- */

const els = {
  number: document.getElementById('n-number'),
  range: document.getElementById('n-range'),
  group: document.getElementById('group-toggle'),
  calc: document.getElementById('calc-toggle'),
  summary: document.getElementById('summary'),
  output: document.getElementById('output'),
  pager: document.getElementById('pager'),
  explain: document.getElementById('explain'),
};

const state = { n: 4, grouped: false, showCalc: false, page: 0 };

function clampN(value) {
  const n = Number.parseInt(value, 10);
  if (!Number.isFinite(n)) return state.n;
  return Math.min(MAX_N, Math.max(0, n));
}

function renderSummary(n, total) {
  els.summary.replaceChildren();

  const count = document.createElement('p');
  count.className = 'count-line';
  count.innerHTML =
    `<span class="catalan">C(${n}) = ${total.toLocaleString()}</span> ` +
    `distinct ${total === 1 ? 'shape' : 'shapes'} on ${n} ${n === 1 ? 'node' : 'nodes'}`;
  els.summary.appendChild(count);

  // The decomposition is the thing students should arrive at themselves, so it
  // stays behind the toggle. The bare total above is fine to give away.
  if (state.showCalc && n > 0) {
    const terms = [];
    const values = [];
    for (let i = 0; i < n; i++) {
      terms.push(`C(${i})&middot;C(${n - 1 - i})`);
      values.push(catalan(i) * catalan(n - 1 - i));
    }
    const line = document.createElement('p');
    line.className = 'recurrence';
    line.innerHTML =
      `C(${n}) = ${terms.join(' + ')} = ` +
      `<span class="term">${values.join(' + ')}</span> = ${total.toLocaleString()}`;
    els.summary.appendChild(line);
  }

  if (total > PAGE_SIZE) {
    const notice = document.createElement('p');
    notice.className = 'notice';
    notice.textContent = `Showing ${PAGE_SIZE} at a time — ${Math.ceil(
      total / PAGE_SIZE
    )} pages.`;
    els.summary.appendChild(notice);
  }
}

function renderOutput(n, start, end) {
  const geo = geometry();
  const groups = treesByLeftSize(n);
  const fragment = document.createDocumentFragment();

  let grid = null;
  let cursor = 0; // index of the first tree in `group`

  for (const group of groups) {
    const groupStart = cursor;
    const groupEnd = cursor + group.trees.length;
    cursor = groupEnd;

    // skip groups that fall entirely outside the requested window
    if (groupEnd <= start || groupStart >= end) continue;

    if (state.grouped) {
      fragment.appendChild(groupHeader(group));
      grid = null; // each group opens a fresh grid
    }
    if (!grid) {
      grid = document.createElement('div');
      grid.className = 'grid';
      fragment.appendChild(grid);
    }

    const from = Math.max(start, groupStart) - groupStart;
    const to = Math.min(end, groupEnd) - groupStart;
    for (let i = from; i < to; i++) {
      const card = document.createElement('div');
      card.className = 'tree-card';
      card.appendChild(renderTree(group.trees[i], geo));
      grid.appendChild(card);
    }
  }

  els.output.replaceChildren(fragment);
}

function groupHeader(group) {
  const header = document.createElement('div');
  header.className = 'group-header';

  if (group.leftSize === null) {
    header.innerHTML = `<span class="split">the empty tree</span>`;
    return header;
  }

  const split = `<span class="split">left ${group.leftSize} &middot; right ${group.rightSize}</span>`;

  // With calculations off, a group still reports how many shapes it holds —
  // that is an observation, not the product rule. Reading C(i)·C(n-1-i) off
  // those counts is the step being left to the student.
  if (!state.showCalc) {
    const size = group.trees.length;
    header.innerHTML = `${split}<span class="tally">${size} ${
      size === 1 ? 'shape' : 'shapes'
    }</span>`;
    return header;
  }

  const l = catalan(group.leftSize);
  const r = catalan(group.rightSize);
  header.innerHTML =
    `${split}<span class="tally">C(${group.leftSize})&middot;C(${group.rightSize}) = ` +
    `${l}&middot;${r} = ${l * r}</span>`;
  return header;
}

function renderPager(total) {
  els.pager.replaceChildren();
  const pages = Math.ceil(total / PAGE_SIZE);
  if (pages <= 1) return;

  const button = (label, targetPage, disabled) => {
    const b = document.createElement('button');
    b.textContent = label;
    b.disabled = disabled;
    b.addEventListener('click', () => {
      state.page = targetPage;
      render();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
    return b;
  };

  const position = document.createElement('span');
  position.className = 'position';
  position.textContent = `page ${state.page + 1} of ${pages}`;

  els.pager.append(
    button('← prev', state.page - 1, state.page === 0),
    position,
    button('next →', state.page + 1, state.page >= pages - 1)
  );
}

/* Keep the current view in the URL so a particular example is linkable. */
function readURL() {
  const params = new URLSearchParams(window.location.search);
  if (params.has('n')) state.n = clampN(params.get('n'));
  state.grouped = params.get('group') === '1';
  state.showCalc = params.get('calc') === '1';
  const page = Number.parseInt(params.get('page'), 10);
  if (Number.isFinite(page) && page > 0) state.page = page - 1;
}

function writeURL() {
  const params = new URLSearchParams();
  params.set('n', String(state.n));
  if (state.grouped) params.set('group', '1');
  if (state.showCalc) params.set('calc', '1');
  if (state.page > 0) params.set('page', String(state.page + 1));
  window.history.replaceState(null, '', `?${params}`);
}

function render() {
  const n = state.n;
  const total = catalan(n);

  const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  if (state.page >= pages) state.page = pages - 1;

  const start = state.page * PAGE_SIZE;
  const end = Math.min(total, start + PAGE_SIZE);

  renderSummary(n, total);
  renderOutput(n, start, end);
  renderPager(total);
  els.explain.hidden = !state.showCalc;
  writeURL();
}

/* ---- wiring -------------------------------------------------------------- */

function setN(value) {
  const n = clampN(value);
  if (n === state.n) return;
  state.n = n;
  state.page = 0;
  els.number.value = String(n);
  els.range.value = String(n);
  render();
}

els.number.addEventListener('input', e => setN(e.target.value));
els.number.addEventListener('blur', () => {
  els.number.value = String(state.n);
});
els.range.addEventListener('input', e => setN(e.target.value));

els.group.addEventListener('change', e => {
  state.grouped = e.target.checked;
  state.page = 0;
  render();
});

els.calc.addEventListener('change', e => {
  state.showCalc = e.target.checked;
  render();
});

/* Geometry comes from CSS, so a theme flip can change it — redraw on change. */
if (window.matchMedia) {
  window
    .matchMedia('(prefers-color-scheme: dark)')
    .addEventListener('change', () => render());
}

readURL();
els.number.value = String(state.n);
els.range.value = String(state.n);
els.group.checked = state.grouped;
els.calc.checked = state.showCalc;
render();
