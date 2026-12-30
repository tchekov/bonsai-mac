/**
 * Makes source/wednesday/: a year at the kennel, day by day, with the program itself.
 *
 *   node make_year.mjs FOLDER       writes the folder; the same bytes every time
 *
 * Every step is a command of ../source/src/cli.js, which loads and saves the folder each
 * time, so an outdated copy in the snapshot arises as it would for the user. The script
 * keeps a book of its own (who is in which run) and compares it with `board` and `sheet`
 * every evening. Things go wrong once on purpose, in August, and are put right by hand the next
 * morning. The second time comes when the last day is closed, which is left to the user.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { main } from '../source/src/cli.js';
import { addDays } from '../source/src/dates.js';

const START = '2025-10-01';
const END = '2026-10-07';
const SMALL = 10;
const LARGE = 10;

const DOGS = 'Abby Ace Alfie Archie Asta Bailey Balu Banjo Barney Basil Bean Benji Bertie Biscuit Blue Bonnie Boris Bramble Bruno Buddy Buster Casper Charlie Chester Chilli Cleo Clover Coco Conker Cookie Copper Daisy Dexter Diesel Digby Dolly Dora Dudley Duke Echo Ella Elsie Ernie Fern Fidget Finn Flash Floss Freya Frodo Ginger Gizmo Goldie Gus Harley Harvey Hazel Heidi Holly Honey Hugo Iggy Indie Ivy Jasper Jess Jet Jojo Juno Kaya Kiki Kipper Lady Layla Leo Lexi Loki Lola Lottie Louie Lulu Luna Mabel Maggie Marley Max Maya Mia Milo Minnie Misty Mitzi Molly Monty Murphy Myrtle Nala Nelson Nico Nutmeg Ollie Oreo Oscar Otis Paddy Pearl Penny Percy Pepper Pickle Piper Pluto Poppy Prince Quincy Ralph Raven Reggie Remy Rex Riley Rocky Rolo Roxy Ruby Rufus Rusty Sadie Sam Sasha Scout Shadow Skye Smudge Socks Sparky Stanley Star Storm Sunny Tango Tara Teddy Tess Tilly Toby Toffee Trixie Truffle Tucker Violet Waffle Wally Willow Winnie Winston Woody Yogi Zara Ziggy Zola'.split(' ');
const FIRST = 'Alma Bryn Cora Dafydd Edith Farid Greta Hamish Imogen Jonas Kamala Lorna Magnus Nadia Osman Petra Quentin Rhona Silas Thea Ursula Viktor Wilma Yusuf Zelda'.split(' ');
const LAST = 'Applegarth Birchwood Coppins Dunmere Elderkin Fairhollow Greenhalgh Hathersage Inglewood Jessamine Kettlewell Larkspur Merriweather Netherby Oakshott Pennywell Quillfeather Ravensdale Silverthorn Thistlewood Underhay Vellacott Winterbourne Yarrowby'.split(' ');
const BREEDS = {
  small: 'Beagle|Border Terrier|Cavapoo|Cocker Spaniel|Dachshund|Jack Russell|Miniature Poodle|Mixed|Shih Tzu|Westie'.split('|'),
  large: 'Boxer|Collie|German Shepherd|Golden Retriever|Labrador|Lurcher|Mixed|Pointer|Setter|Standard Poodle'.split('|'),
};
const FOOD = {
  small: ['half a cup dry', '1 cup dry', '1 cup house dry', '1 small tin', 'half a tin, half a cup dry', '1 cup own food', '80 g raw'],
  large: ['2 cups dry', '3 cups dry', '1 large tin', '1 tin, 1 cup dry', '3 cups own food', '2 cups house dry', '300 g raw'],
};
const MEDICINE = ['half a tablet', '1 tablet', '2 tablets in cheese', '5 drops on the food', '1 capsule', '2 ml syrup'];
const REASONS = ['blood test', 'upset stomach', 'vet at ten', 'was sick at night'];
const REMARKS = ['pulls on the lead', 'afraid of thunder', 'likes to sleep on a blanket', 'barks at the postman', 'does not get on with other males', 'digs', 'eats slowly', 'needs the towel after rain', 'steals socks', 'good with everybody', 'opens doors', 'limps a little after long walks'];
const LOG = ['boiler serviced', 'delivery of house dry, 6 bags', 'gate latch sticks, tell the workshop', 'new blankets are in the store room', 'yard hosed down', 'phone was dead until noon', 'the vet comes on Friday', 'key of the store room is at the desk', 'drain in the yard is blocked', 'postman left a parcel next door'];
const TEAM = ['Una', 'Fred', 'Mo', 'Kit', 'Greg', 'Sunita'];

// The same numbers on every computer (mulberry32).
let seed = 20261007;
function random() {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const below = (n) => Math.floor(random() * n);
const pick = (list) => list[below(list.length)];
const chance = (p) => random() < p;

const folder = path.resolve(process.argv[2] ?? '');
if (!process.argv[2] || fs.existsSync(folder)) throw new Error('usage: make_year.mjs FOLDER (a new one)');

let today = START;
const cards = new Map();    // name → { size, vaccinated }
const house = new Map();    // name → { run, due, arrived, moved }: what is true
const ranks = Array.from({ length: SMALL + LARGE }, (_, i) => i + 1);

function kennel(...args) {
  let out = '';
  let err = '';
  const code = main([folder, ...args.map(String)], { write: (text) => (out += text) }, { write: (text) => (err += text) });
  if (code !== 0) throw new Error(`${today}: ${args.join(' ')}: ${err}`);
  return out;
}

const isLarge = (run) => run > SMALL;
const freeRuns = (size) => {
  const taken = new Set([...house.values()].map((stay) => stay.run));
  const free = ranks.filter((run) => !taken.has(run) && !kept.has(run) && run !== repair && (size === 'small' || isLarge(run)));
  const own = free.filter((run) => isLarge(run) === (size === 'large'));
  return own.length > 0 ? own : free;
};
let repair = null;
const kept = new Set();     // runs the story needs; the ordinary business leaves them alone

function arrive(name, run, nights, options = []) {
  const due = addDays(today, nights);
  if (cards.get(name).vaccinated < due) vaccinate(name, addDays(today, 300 + below(60)));
  kennel('arrive', name, run, due, ...options);
  house.set(name, { run, due, arrived: today, moved: false });
}

function vaccinate(name, until) {
  kennel('vaccinated', name, until);
  cards.get(name).vaccinated = until;
}

function move(name, run) {
  kennel('move', name, run);
  const stay = house.get(name);
  if (stay.arrived !== today) stay.moved = true;
  stay.run = run;
}

function extend(name, due) {
  if (cards.get(name).vaccinated < due) vaccinate(name, addDays(due, 200 + below(100)));
  kennel('extend', name, due);
  Object.assign(house.get(name), { due, moved: false });
}

function depart(name) {
  kennel('depart', name);
  house.delete(name);
  if (chance(0.93)) payAll(name);
}

function payAll(name) {
  for (const line of kennel('owing').split('\n')) {
    const match = /^\w{3} \d+ \w{3} +(\S+) +£(\S+)/.exec(line);
    if (match && match[1] === name) kennel('pay', name, match[2]);
  }
}

function close() {
  kennel('close');
  const gone = [...house].filter(([, stay]) => stay.due === today).map(([name]) => name);
  today = addDays(today, 1);
  for (const name of gone) {
    house.delete(name);
    if (chance(0.93)) payAll(name);         // money that comes the next day
  }
}

/** Does the program show what is true? */
function problems() {
  const found = [];
  const shown = new Map();
  for (const line of kennel('board').split('\n').slice(3)) {
    const match = /^ *(\d+) +\w+ +(\S+) +\w{3} \d+ \w{3}$/.exec(line);
    if (match) shown.set(match[2], Number(match[1]));
  }
  const fed = kennel('sheet', 'morning');
  for (const [name, { run }] of house) {
    if (shown.get(name) !== run) found.push(`${name} is in run ${run}`);
    if (!fed.includes(` ${name} `)) found.push(`${name} is not on the sheet`);
  }
  for (const [name, run] of shown) if (!house.has(name)) found.push(`${name} is still in run ${run}`);
  return found;
}

// ---- the kennel before it starts

kennel('init', START, SMALL, LARGE);
const people = [];
for (const last of LAST) for (const first of FIRST) people.push(`${first} ${last}`);
const NAMED = ['Moss', 'Bella'];
let phone = 100;
function newDog(name, size = chance(0.5) ? 'small' : 'large', breed = pick(BREEDS[size])) {
  let owner = null;
  if (cards.size > 5 && chance(0.12)) owner = [...cards.values()].at(-1 - below(5)).owner;
  if (!owner) {
    owner = people.splice(below(people.length), 1)[0];
    kennel('contact', owner, `01632 960${phone}`);
    phone += 1;
  }
  const vaccinated = addDays(today, 60 + below(300));
  kennel('newdog', name, size, breed, owner, vaccinated);
  cards.set(name, { size, vaccinated, owner });
}
const unseen = [...DOGS];
for (let i = 0; i < 60; i += 1) newDog(unseen.splice(below(unseen.length), 1)[0]);

function busy() {
  const month = today.slice(5, 7);
  return { '07': 12, '08': 13, '12': 11, '04': 10 }[month] ?? 8;
}

/** The ordinary business of a day. `quiet`: dogs that nothing happens to. */
function business(quiet = [], last = false) {
  const here = () => [...house.keys()].filter((name) => !quiet.includes(name));
  for (const name of here()) {
    const stay = house.get(name);
    if (stay.due === today) {
      // Whoever was moved is fetched at the desk; otherwise things would go wrong more often.
      if (!last && !stay.moved && chance(0.13)) continue;
      depart(name);
    } else if (chance(0.03)) {
      depart(name);
    } else if (chance(0.05)) {
      extend(name, addDays(stay.due, 1 + below(3)));
    } else if (chance(0.05)) {
      const runs = freeRuns(cards.get(name).size);
      if (runs.length > 0) move(name, pick(runs));
    } else if (chance(0.05)) {
      kennel('food', name, pick(FOOD[cards.get(name).size]));
    } else if (chance(0.03)) {
      kennel('medicine', name, pick(['morning', 'evening']), pick([...MEDICINE, 'none']));
    } else if (chance(0.02)) {
      kennel('nofood', name, addDays(today, 1), pick(['morning', 'evening']), pick(REASONS));
    } else if (chance(0.03)) {
      kennel('weigh', name, `${cards.get(name).size === 'large' ? 24 + below(12) : 6 + below(6)}.${below(10)}`);
    }
    if (chance(0.015)) kennel('remark', name, pick(REMARKS));
  }
  for (const line of kennel('expected').split('\n').slice(1)) {
    const name = line.split(' ')[0];
    if (!name || house.has(name) || chance(0.08)) continue;
    const size = cards.get(name).size;
    const runs = freeRuns(size);
    if (runs.length > 0) arrive(name, pick(runs), 2 + below(7), options(name));
  }
  for (let i = 0; i < 3 && house.size < busy(); i += 1) {
    if (!chance(0.7)) continue;
    if (unseen.length > 0 && chance(0.3)) newDog(unseen.splice(below(unseen.length), 1)[0]);
    const name = pick([...cards.keys()].filter((dog) => !house.has(dog) && !NAMED.includes(dog)));
    const runs = freeRuns(cards.get(name).size);
    if (runs.length > 0) arrive(name, pick(runs), 1 + below(9), options(name));
  }
  if (chance(0.4)) {
    const name = pick([...cards.keys()].filter((dog) => !house.has(dog) && !NAMED.includes(dog)));
    const from = addDays(today, 2 + below(20));
    const to = addDays(from, 2 + below(8));
    if (!kennel('dog', name).includes('Booked')) {
      if (cards.get(name).vaccinated < to) vaccinate(name, addDays(to, 200 + below(100)));
      try {
        kennel('book', name, from, to);
      } catch (error) {
        if (!/no place/.test(error.message)) throw error;
      }
    }
  }
  if (repair === null && chance(0.02)) {
    repair = pick(freeRuns('small'));
    kennel('repair', repair, pick(['door latch', 'water bowl leaks', 'new floor', 'fence']));
  } else if (repair !== null && chance(0.3)) {
    kennel('ready', repair);
    repair = null;
  }
  if (chance(0.25)) kennel('log', pick(LOG));
  for (const shift of ['early', 'late']) kennel('shift', pick(TEAM), addDays(today, 7), shift);
}

function options(name) {
  const { size } = cards.get(name);
  const out = [];
  if (!/\n +\d/.test(kennel('history', name)) || chance(0.1)) out.push('--food', pick(FOOD[size]));
  if (chance(0.15)) out.push('--morning', pick(MEDICINE));
  if (chance(0.1)) out.push('--evening', pick(MEDICINE));
  return out;
}

/** The runs in the snapshot as they really are: what the user did with an editor. */
function putRight() {
  const file = path.join(folder, 'snapshot.json');
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  for (const run of data.runs) run.stay = null;
  for (const stay of data.stays) if (stay.left === null) data.runs[stay.run - 1].stay = stay.no;
  fs.writeFileSync(file, `${JSON.stringify(data, null, 2)}\n`);
}

// ---- the year

while (today < '2026-08-10') {
  business();
  close();
  assert.deepEqual(problems(), [], today);
}

// August: a dog that was moved is fetched and nobody types it in, with somebody in its old run.
const mover = 'Hugo';
const victim = 'Tess';
for (const name of [mover, victim]) if (house.has(name)) depart(name);
const [oldRun, newRun] = freeRuns('large');
kept.add(oldRun).add(newRun);
arrive(mover, oldRun, 6);
for (let day = 0; day < 2; day += 1) {
  business([mover, victim]);
  close();
}
move(mover, newRun);
business([mover, victim]);
close();
arrive(victim, oldRun, 7);
while (house.has(mover)) {
  assert.deepEqual(problems(), [], today);
  business([mover, victim]);
  close();
}
console.log(`${today}: ${problems().join('; ')}`);
assert.equal(problems().length, 3);
putRight();
assert.deepEqual(problems(), [], today);
kept.clear();

while (today < '2026-10-02') {
  business();
  close();
  assert.deepEqual(problems(), [], today);
}

// ---- the week of the story

newDog('Moss', 'small', 'Border Terrier');
newDog('Bella', 'small', 'Cocker Spaniel');
const STORY = ['Moss', 'Bella', 'Percy', 'Fern'];
const FROM = 4;
const TO = 11;
for (const name of ['Percy', 'Fern']) if (house.has(name)) depart(name);

/** Empties a run for the story, as the desk would. */
function clear(run) {
  if (repair === run) {
    kennel('ready', run);
    repair = null;
  }
  for (const [name, stay] of house) {
    if (stay.run === run) move(name, freeRuns(cards.get(name).size).find((other) => other !== run));
  }
}

for (const run of [FROM, TO, 12, 15, 16]) kept.add(run);
for (const run of kept) clear(run);
arrive('Moss', FROM, 5, ['--food', 'half a tin, half a cup dry']);
business(STORY);
close();                                    // Friday 2 October
arrive('Percy', 12, 7);                     // moved as well, but its day is still to come
business(STORY);
close();                                    // Saturday 3 October
move('Percy', 16);
business(STORY);
close();                                    // Sunday 4 October
move('Moss', TO);
arrive('Fern', 15, 2);                      // also fetched on Wednesday without a word
business(STORY);
close();                                    // Monday 5 October
arrive('Bella', FROM, 5, ['--food', '1 cup dry', '--morning', '1 tablet']);
kennel('nofood', 'Bella', END, 'morning', 'blood test');
business(STORY);
close();                                    // Tuesday 6 October
assert.equal(today, END);
kept.clear();
business(STORY, true);                      // Wednesday, until the afternoon
kennel('food', 'Jet', '1 cup own food');
depart('Lottie');
arrive('Biscuit', 13, 3, ['--evening', '5 drops on the food']);
kennel('weigh', 'Percy', '27.4');
kennel('remark', 'Percy', 'eats better with company');
kennel('contact', 'Greta Oakshott', '01632 960300');
newDog('Mango', 'small', 'Cavapoo');
kennel('book', 'Mango', '2026-10-16', '2026-10-20');
kennel('log', 'gate latch sticks, tell the workshop');
assert.deepEqual(problems(), [], today);
fs.rmSync(path.join(folder, 'handover'), { recursive: true, force: true });     // the user copied two files
console.log(`${today}: ${house.size} dogs, ${cards.size} cards`);
for (const [name, stay] of house) console.log(`  ${name} ${JSON.stringify(stay)}`);
