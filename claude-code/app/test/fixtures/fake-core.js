'use strict';

// A Home Assistant Core for the integration suite: just enough for the prompt
// server's device lookup to run through the real relay. The live-context tool
// answers the way Home Assistant does — exposed devices by names, domain and
// areas, never by entity id — and matches a name by any of the device's names
// or by its exact entity id; `/api/states` carries the friendly names.
//
// It also serves the WebSocket API's `subscribe_entities`, which a confirmed
// write reads to see a device's state change before it acts on that device
// again. Every entity starts `on`; an intent changes the entity it names and the
// subscribers are told, the way Home Assistant's state_changed events do.

const http = require('node:http');
const { WebSocketServer } = require('ws');

// The home the stub model names devices in (fixtures/claude-stub.js).
const HOME = [
  { id: 'switch.heater', name: 'Heater', area: 'Office' },
  { id: 'light.living_room', name: 'Living Room Light', area: 'Living Room' },
  { id: 'person.me', name: 'Me' },
];

const norm = (s) => String(s).trim().toLowerCase();

function dump(entities) {
  return ['Live Context: An overview of the areas and the devices in this smart home:',
    ...entities.flatMap((e) => [
      `- names: ${e.name}`,
      `  domain: ${e.id.split('.')[0]}`,
      "  state: 'on'",
      ...(e.area ? [`  areas: ${e.area}`] : []),
    ])].join('\n');
}

function liveContext({ name, domain }) {
  const hits = HOME.filter((e) => (domain
    ? e.id.startsWith(`${domain}.`)
    : e.id === name || norm(e.name) === norm(name)));
  if (hits.length === 0) return { success: false, error: `No device or entity named ${name}` };
  return { success: true, result: dump(hits) };
}

// The state an intent leaves its target in.
const RESULT_STATE = { HassTurnOn: 'on', HassTurnOff: 'off', HassLightSet: 'on' };

function reply(res, status, body) {
  res.writeHead(status, { 'content-type': 'application/json' });
  res.end(JSON.stringify(body));
}

// The intent tools a confirmed write calls. The core carries the write out
// itself, so Home Assistant answers each action the way a real intent does.
const ACTIONABLE = new Set(['HassTurnOn', 'HassTurnOff', 'HassOpen', 'HassLightSet']);
// An entity Home Assistant refuses to act on: the intent runs and names it in
// `data.failed`, which is how a real intent response reports a target it could
// not act on.
const REFUSED = 'switch.refuses';

function intentAnswer(target) {
  const failed = target === REFUSED ? [{ type: 'entity', name: target }] : [];
  const text = JSON.stringify({
    response_type: 'action_done',
    speech: { plain: { speech: failed.length ? 'Sorry, could not do that' : 'Done' } },
    data: { targets: [], success: failed.length ? [] : [{ type: 'entity', name: target }], failed },
  });
  return { content: [{ type: 'text', text }], isError: false };
}

function answerMcp({ id, method, params }, setState) {
  if (method === 'tools/list') {
    return {
      jsonrpc: '2.0',
      id,
      result: {
        tools: [{ name: 'GetLiveContext', inputSchema: { type: 'object' } },
          ...[...ACTIONABLE].map((name) => ({ name, inputSchema: { type: 'object' } }))],
      },
    };
  }
  if (method === 'tools/call' && params && ACTIONABLE.has(params.name)) {
    const target = (params.arguments || {}).name;
    if (target !== REFUSED && RESULT_STATE[params.name]) setState(target, RESULT_STATE[params.name]);
    return { jsonrpc: '2.0', id, result: intentAnswer((params.arguments || {}).name) };
  }
  if (method === 'tools/call' && params && params.name === 'GetLiveContext') {
    const text = JSON.stringify(liveContext(params.arguments || {}));
    return { jsonrpc: '2.0', id, result: { content: [{ type: 'text', text }] } };
  }
  return { jsonrpc: '2.0', id, error: { code: -32601, message: `unknown method ${method}` } };
}

/** Start it on a port the system picks; resolves to {origin, calls, close}. */
function startFakeCore() {
  const states = new Map(HOME.map((e) => [e.id, 'on']));
  /** @type {Set<{ ws: import('ws').WebSocket, ids: Set<string>, id: number }>} */
  const subscribers = new Set();
  function setState(entityId, state) {
    if (!states.has(entityId) || states.get(entityId) === state) return;
    states.set(entityId, state);
    for (const sub of subscribers) {
      if (sub.ids.has(entityId)) {
        sub.ws.send(JSON.stringify({ id: sub.id, type: 'event', event: { c: { [entityId]: { '+': { s: state } } } } }));
      }
    }
  }
  // Every tools/call it answered, in order: what Home Assistant was really asked.
  const calls = [];
  const server = http.createServer((req, res) => {
    const chunks = [];
    req.on('data', (c) => chunks.push(c));
    req.on('end', () => {
      if (req.method === 'GET' && req.url === '/api/states') {
        reply(res, 200, HOME.map((e) => ({ entity_id: e.id, state: 'on', attributes: { friendly_name: e.name } })));
      } else if (req.method === 'POST' && req.url === '/api/mcp') {
        let rpc;
        try { rpc = JSON.parse(Buffer.concat(chunks).toString('utf8')); } catch { rpc = {}; }
        if (rpc.method === 'tools/call') calls.push(rpc.params);
        reply(res, 200, answerMcp(rpc, setState));
      } else {
        reply(res, 404, { message: 'not found' });
      }
    });
  });
  const sockets = new WebSocketServer({ server, path: '/api/websocket' });
  sockets.on('connection', (ws) => {
    ws.send(JSON.stringify({ type: 'auth_required' }));
    /** @type {{ ws: import('ws').WebSocket, ids: Set<string>, id: number } | null} */
    let sub = null;
    ws.on('close', () => { if (sub) subscribers.delete(sub); });
    ws.on('message', (data) => {
      let msg;
      try { msg = JSON.parse(data.toString('utf8')); } catch { return; }
      if (msg.type === 'auth') {
        ws.send(JSON.stringify({ type: msg.access_token ? 'auth_ok' : 'auth_invalid' }));
      } else if (msg.type === 'subscribe_entities') {
        const ids = new Set(msg.entity_ids || []);
        sub = { ws, ids, id: msg.id };
        subscribers.add(sub);
        ws.send(JSON.stringify({ id: msg.id, type: 'result', success: true, result: null }));
        const added = {};
        for (const id of ids) if (states.has(id)) added[id] = { s: states.get(id) };
        ws.send(JSON.stringify({ id: msg.id, type: 'event', event: { a: added } }));
      }
    });
  });
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => resolve({
      origin: `http://127.0.0.1:${server.address().port}`,
      calls,
      close: () => { for (const c of sockets.clients) c.terminate(); sockets.close(); server.closeAllConnections(); server.close(); },
    }));
  });
}

module.exports = { startFakeCore, HOME, REFUSED };
