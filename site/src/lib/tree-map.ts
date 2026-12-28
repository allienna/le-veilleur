import { ROOT, isProduct, productOf, products, questions } from './gcp-data-tree';

// The decision tree as the map of a night tram: the depot asks the first question, each fork asks one
// more, each stop is a product. A step is known by its address, the same as in the page's links:
// « stock/oltp ». The tree says which steps there are, the tables below where they stand: the build
// fails when the two disagree.

export type Point = readonly [x: number, y: number];

export interface Step {
  address: string;
  /** Address of the question that leads here; none for the depot. */
  parent?: string;
  /** A question's key, or `L_` + a product's. */
  id: string;
  /** Its name on the map. */
  label: string;
  x: number;
  y: number;
}

export const WIDTH = 880;
export const HEIGHT = 616;
const rowY = (row: number) => 42 + row * 32;
const DEPOT: Point = [60, rowY(8)];

/** Where the track of a question leaves the one before, where it reaches its own row, and its fork. */
const FORKS: Record<string, [leave: number, reach: number, row: number, fork: number]> = {
  ml: [60, 150, 0, 200],
  'ml/vec': [200, 232, 1, 260],
  'stock/oltp/rel/pg': [360, 392, 2, 420],
  'stock/oltp/rel': [300, 332, 3, 360],
  'stock/oltp': [200, 264, 4, 300],
  'stock/oltp/nosql': [300, 320, 4, 340],
  'stock/olap': [214, 246, 5, 270],
  stock: [60, 150, 6, 200],
  'ing/stream': [200, 232, 7, 260],
  ing: [60, 150, 8, 200],
  'ing/batch/files': [300, 332, 9, 360],
  'ing/batch': [200, 264, 10, 300],
  proc: [60, 150, 11, 200],
  'proc/newpipe': [214, 246, 12, 270],
  'proc/elt': [200, 264, 13, 300],
  orch: [60, 150, 14, 200],
  ana: [60, 150, 15.4, 200],
  gov: [60, 150, 16.8, 200],
};

/** How far each product stands on the track of its question. */
const STOPS: Record<string, number> = {
  'ml/bqml': 370,
  'ml/vertex': 510,
  'ml/vec/agentsearch': 368,
  'ml/vec/bqvec': 502,
  'ml/vec/alloy': 640,
  'ml/vec/vvs': 800,
  'stock/oltp/rel/pg/alloy': 640,
  'stock/oltp/rel/pg/sql': 800,
  'stock/oltp/rel/spanner': 480,
  'stock/oltp/nosql/fs': 430,
  'stock/oltp/nosql/bt': 570,
  'stock/olap/bq': 370,
  'stock/olap/lake': 510,
  'stock/gcs': 440,
  'stock/mem': 585,
  'ing/stream/kafka': 400,
  'ing/stream/pubsub': 540,
  'ing/ds': 400,
  'ing/batch/files/sts': 480,
  'ing/batch/files/ta': 635,
  'ing/batch/dts': 430,
  'ing/batch/dms': 570,
  'ing/batch/fusion': 720,
  'proc/fusion': 720,
  'proc/spark': 480,
  'proc/newpipe/dataflow': 370,
  'proc/newpipe/spark': 480,
  'proc/elt/dataform': 480,
  'proc/elt/cq': 675,
  'orch/composer': 280,
  'orch/workflows': 385,
  'orch/dataform': 480,
  'orch/sched': 620,
  'ana/bqstudio': 300,
  'ana/lstudio': 430,
  'ana/looker': 550,
  'ana/ca': 700,
  'gov/kc': 310,
  'gov/sdp': 475,
  'gov/share': 650,
  'gov/fgac': 780,
};

/** The seven lines, the forks after them, and the products whose full name is too long for the map. */
const NAMES: Record<string, string> = {
  stock: 'Stocker',
  ing: 'Ingérer',
  proc: 'Transformer',
  orch: 'Orchestrer',
  ana: 'Analyser',
  gov: 'Gouverner',
  ml: 'IA et ML',
  olap: 'Analytique',
  oltp: 'Application',
  rel: 'Relationnel',
  pg: 'Une seule instance',
  nosql: 'NoSQL',
  stream: 'Flux',
  batch: 'Par lots',
  files: 'Fichiers',
  elt: 'SQL dans BigQuery',
  newpipe: 'Nouveau pipeline',
  vec: 'Par le sens',
  L_lake: 'Lakehouse',
  L_alloy: 'AlloyDB',
  L_kafka: 'Managed Kafka',
  L_spark: 'Managed Spark',
  L_composer: 'Managed Airflow',
  L_dts: 'Data Transfer',
  L_sts: 'Storage Transfer',
  L_dms: 'Database Migration',
  L_fusion: 'Data Fusion',
  L_cq: 'Continuous queries',
  L_fgac: 'Sécurité fine',
  L_bqml: 'BigQuery ML',
  L_bqvec: 'Vecteurs BigQuery',
  L_vvs: 'Vector search',
};

export const keyOf = (next: string) => (isProduct(next) ? next.slice(2) : next);

function stand(address: string, parent: string, id: string): Point {
  const [table, line] = isProduct(id) ? [STOPS, FORKS[parent]] : [FORKS, FORKS[address]];
  if (!(address in table) || !line) throw new Error(`tree-map: « ${address} » has no place on the map`);
  return [isProduct(id) ? STOPS[address] : line[3], rowY(line[2])];
}

function layout(): Step[] {
  const all: Step[] = [{ address: '', id: ROOT, label: '', x: DEPOT[0], y: DEPOT[1] }];
  const follow = (question: string, parent: string) => {
    for (const [, id] of questions[question].o) {
      const address = [parent, keyOf(id)].filter(Boolean).join('/');
      const [x, y] = stand(address, parent, id);
      const label = NAMES[id] ?? (isProduct(id) ? productOf(id).name.replace(/ \(.*/, '') : '');
      all.push({ address, parent, id, label, x, y });
      if (!isProduct(id)) follow(id, address);
    }
  };
  follow(ROOT, '');
  return all;
}

export const steps = layout();
export const stepAt = new Map(steps.map((step) => [step.address, step]));

for (const address of [...Object.keys(FORKS), ...Object.keys(STOPS)]) {
  if (!stepAt.has(address)) throw new Error(`tree-map: « ${address} » is on the map but not in the tree`);
}

const arrivals = steps.filter(({ id }) => isProduct(id));
/** The stops, one per product: two lines that lead to the same one meet there, on neighbouring rows. */
export const stops: Step[][] = [...new Set(arrivals.map(({ id }) => id))].map((product) =>
  arrivals.filter(({ id }) => id === product).sort((a, b) => a.y - b.y)
);
for (const [upper, lower, more] of stops) {
  if (more || (lower && (lower.x !== upper.x || lower.y - upper.y !== rowY(1) - rowY(0)))) {
    throw new Error(`tree-map: the lines do not meet at « ${upper.label} »`);
  }
}

/** The way from the depot to a step. The way to a question is the beginning of the way to its answers. */
export function route(address: string): Point[] {
  const keys = address.split('/').filter(Boolean);
  const points: Point[] = [DEPOT];
  keys.forEach((_, index) => {
    const here = keys.slice(0, index + 1).join('/');
    const { x, y } = stepAt.get(here)!;
    if (here in FORKS) points.push([FORKS[here][0], points.at(-1)![1]], [FORKS[here][1], y]);
    points.push([x, y]);
  });
  return points;
}

/** The track of each question, from the one before to its last stop. */
export const tracks = Object.entries(FORKS).map(([address, [leave, reach, , fork]]) => {
  const { y, parent } = stepAt.get(address)!;
  const last = Math.max(fork, ...steps.filter((step) => step.parent === address && isProduct(step.id)).map(({ x }) => x));
  const points: Point[] = [[leave, stepAt.get(parent!)!.y], [reach, y], [last, y]];
  return { address, points };
});

export const pathOf = (points: Point[]) => `M${points.map((point) => point.join(' ')).join('L')}`;

export const lengthOf = (points: Point[]) =>
  points.slice(1).reduce((sum, [x, y], i) => sum + Math.hypot(x - points[i][0], y - points[i][1]), 0);

/** Where one stands after this distance on the way. */
export function pointAt(points: Point[], distance: number): Point {
  for (let i = 1; i < points.length; i++) {
    const [[ax, ay], [bx, by]] = [points[i - 1], points[i]];
    const length = Math.hypot(bx - ax, by - ay);
    if (distance < length) return [ax + ((bx - ax) * distance) / length, ay + ((by - ay) * distance) / length];
    distance -= length;
  }
  return points.at(-1)!;
}

/** Whether `address` is `ancestor` or comes after it. */
export const isWithin = (address: string, ancestor: string) =>
  !ancestor || address === ancestor || address.startsWith(`${ancestor}/`);

/** The address of a product. Several branches may lead to it: the one closest to `from` wins. */
export function addressOf(product: string, from: string): string | undefined {
  const here = from.split('/');
  const shared = (address: string) => {
    const keys = address.split('/');
    const parting = keys.findIndex((key, index) => key !== here[index]);
    return parting < 0 ? keys.length : parting;
  };
  return steps
    .filter(({ id }) => id === `L_${product}`)
    .map(({ address }) => address)
    .sort((a, b) => shared(b) - shared(a))[0];
}

export interface Choice {
  /** The question where two products part, and the answer that leads to each. */
  question: string;
  here: string;
  there: string;
  /** Where the other product stands. */
  to: string;
  key: string;
}

/**
 * The products a reader may hesitate with at this address: those its « Sinon » names, and those whose
 * « Sinon » names it. Only when a question of the tree tells them apart: from two different needs, they
 * are not rivals.
 */
export function rivals(address: string): Choice[] {
  const own = keyOf(stepAt.get(address)!.id);
  const named = (products[own].alt ?? []).map(([, key]) => key);
  const naming = Object.keys(products).filter((key) => products[key].alt?.some(([, other]) => other === own));
  return [...new Set([...named, ...naming])].flatMap((key) => {
    const to = addressOf(key, address)!;
    const [mine, theirs] = [address.split('/'), to.split('/')];
    const parting = mine.findIndex((step, index) => step !== theirs[index]);
    if (parting < 1) return [];
    const question = questions[stepAt.get(mine.slice(0, parting).join('/'))!.id];
    const answer = (step: string) => question.o.find(([, next]) => keyOf(next) === step)![0];
    return [{ question: question.q, here: answer(mine[parting]), there: answer(theirs[parting]), to, key }];
  });
}

const tokens = (text: string) =>
  text
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .split(/[^a-z0-9]+/)
    .filter(Boolean);

/** What a search reads for each product: its card, and the answers that lead to it. */
const searchable = arrivals.map((step) => {
  const { name, what, bestFor, example, aka = '' } = productOf(step.id);
  const keys = step.address.split('/');
  const answers = keys.map((key, index) => {
    const question = questions[stepAt.get(keys.slice(0, index).join('/'))!.id];
    return question.o.find(([, next]) => keyOf(next) === key)![0];
  });
  return { step, read: tokens([name, what, bestFor, example, aka, ...answers].join(' ')) };
});

const EMPTY_WORDS = new Set('au aux avec d dans de des du en et l la le les mes mon ou par pour sur un une'.split(' '));

/**
 * The products for these words, each the beginning of one of theirs, and its plural aside. When none
 * holds them all, those that hold the most, and at least half: `close` says so.
 */
export function search(words: string): { found: Step[]; close: boolean } {
  const wanted = tokens(words).filter((word) => !EMPTY_WORDS.has(word)).map((word) => word.replace(/(?<=.{3})[sx]$/, ''));
  if (!wanted.length) return { found: [], close: false };
  const scored = searchable.map(({ step, read }) => ({
    step,
    score: wanted.filter((word) => read.some((token) => token.startsWith(word))).length,
  }));
  const best = Math.max(...scored.map(({ score }) => score));
  if (best < wanted.length / 2) return { found: [], close: false };
  return { found: scored.filter(({ score }) => score === best).map(({ step }) => step), close: best < wanted.length };
}
