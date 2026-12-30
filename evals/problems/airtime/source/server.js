// Airtime, the programme planner: HTTP in front of lib/.

import { createServer } from 'node:http';
import { parseDate } from './lib/dates.js';
import { Refusal, dayEntries, find, items, remove, save } from './lib/plan.js';
import { Store } from './lib/store.js';

const store = new Store(process.env.DATA || 'data');

async function readBody(request) {
  const parts = [];
  for await (const part of request) parts.push(part);
  return Buffer.concat(parts).toString('utf8');
}

function parseJson(text) {
  try {
    return JSON.parse(text);
  } catch {
    throw new Refusal(400, 'the request is not valid JSON');
  }
}

/** A request under /api: [status, answer]. */
function api(method, [kind, key, ...rest], body) {
  const { plan } = store;
  if (rest.length === 0 && kind === 'day' && key !== undefined && method === 'GET') {
    const date = parseDate(key);
    if (date === null) throw new Refusal(400, `there is no date ${key}`);
    return [200, dayEntries(plan, date)];
  }
  if (rest.length === 0 && Object.hasOwn(plan, kind)) {
    if (key === undefined && method === 'GET') return [200, items(plan, kind)];
    if (key !== undefined && method === 'GET') return [200, find(plan, kind, key)];
    if (key !== undefined && method === 'PUT') {
      const item = save(plan, kind, key, parseJson(body));
      store.save();
      return [200, item];
    }
    if (key !== undefined && method === 'DELETE') {
      remove(plan, kind, key);
      store.save();
      return [204];
    }
  }
  throw new Refusal(404, 'there is nothing here');
}

createServer(async (request, response) => {
  let [status, answer] = [500, { error: 'something went wrong' }];
  try {
    const body = await readBody(request);
    const path = new URL(request.url, 'http://localhost').pathname.slice(1).split('/').map((part) => {
      try {
        return decodeURIComponent(part);
      } catch {
        throw new Refusal(400, 'the path is not valid');
      }
    });
    if (path[0] !== 'api') throw new Refusal(404, 'there is nothing here');
    [status, answer] = api(request.method, path.slice(1), body);
  } catch (error) {
    if (error instanceof Refusal) [status, answer] = [error.status, { error: error.message }];
    else console.error(error);
  }
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  response.end(answer === undefined ? undefined : JSON.stringify(answer));
}).listen(Number(process.env.PORT || 8080), '127.0.0.1');
