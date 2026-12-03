import readline from 'node:readline';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadCatalog, catalogStats, findModel } from '../core/catalog.js';
import { recommend, plan, compare } from '../core/recommend.js';
import { buildDecisionPacket } from '../core/decision.js';
import { detectTask } from '../core/tasks.js';
import { ModelPickError } from '../core/errors.js';
import { modelAvailability } from '../core/availability.js';
import { connectionFor } from '../core/connect.js';
import { secretStatus } from '../core/secrets.js';
import { runRecommended } from '../core/run-service.js';

const PROTOCOL_VERSION = '2025-06-18';
const PKG = JSON.parse(fs.readFileSync(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../package.json'), 'utf8'));
const SERVER_INFO = { name: 'modelpick', version: PKG.version };

const TOOLS = [
  {
    name: 'pick_model',
    description:
      'Choose the best model for ONE workflow node (coding, image, video, 3D, audio). Returns a ranked recommendation with cost per solved task, quality, latency, why, and the exact key/env setup. Call this before choosing a model or quoting a price. Example: {"query":"generate a 3D game asset","optimize":"balanced"}',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string', description: 'What the agent is trying to do, in natural language.' },
        task: { type: 'string', description: 'Optional task id (coding-agent, image-gen, 3d-gen, video-gen, tts...).' },
        optimize: { type: 'string', enum: ['balanced', 'quality', 'cost', 'speed', 'privacy'] },
        max_cost: { type: 'number', description: 'Budget in USD per solved task.' },
        min_quality: { type: 'number', description: 'Quality floor 0-100.' },
        open_weights: { type: 'boolean', description: 'Only open-weight / self-hostable models.' },
        available_only: { type: 'boolean', description: 'Only models whose provider key is present in the environment.' },
        context_tokens: { type: 'integer', description: 'Input tokens the task needs.' },
        exclude_providers: { type: 'array', items: { type: 'string' } },
        verdict: {
          type: 'object',
          description: 'Optional ranking from an external judge/decision model. Must contain every shortlisted slug once.',
          properties: {
            ranking: { type: 'array', items: { type: 'string' } },
            confidence: { type: 'number' },
            reason: { type: 'string' }
          },
          required: ['ranking']
        },
        top_k: { type: 'integer', minimum: 1, maximum: 5, default: 3 }
      },
      required: ['query']
    }
  },
  {
    name: 'get_decision_packet',
    description:
      'Build a portable packet that asks any judge/decision model (Claude, GPT, Gemini, a decision-tuned model, or a local model) to rank the shortlist. Then call pick_model with the returned verdict. Use when the user wants a second opinion or a decision-model override.',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string', description: 'What the agent is trying to do.' },
        task: { type: 'string', description: 'Optional task id.' },
        optimize: { type: 'string', enum: ['balanced', 'quality', 'cost', 'speed', 'privacy'] },
        max_cost: { type: 'number' },
        open_weights: { type: 'boolean' },
        top_k: { type: 'integer', minimum: 2, maximum: 5, default: 3 }
      },
      required: ['query']
    }
  },
  {
    name: 'plan_workflow',
    description:
      'Plan a multi-step creative or engineering workflow and pick the best model for every step (e.g. concept image -> 3D asset, or script -> keyframes -> video -> voice). Use when the user asks for a deliverable, not a single call.',
    inputSchema: {
      type: 'object',
      properties: {
        goal: { type: 'string', description: 'The deliverable, e.g. "30s product launch video".' },
        optimize: { type: 'string', enum: ['balanced', 'quality', 'cost', 'speed', 'privacy'] },
        max_cost: { type: 'number' }
      },
      required: ['goal']
    }
  },
  {
    name: 'compare_models',
    description: 'Compare two or more models on the same task using cost per solved task, not list price.',
    inputSchema: {
      type: 'object',
      properties: {
        models: { type: 'array', items: { type: 'string' }, minItems: 2 },
        task: { type: 'string' }
      },
      required: ['models', 'task']
    }
  },
  {
    name: 'run_model',
    description: 'Execute a TEXT model with the locally configured key and return the output, token usage, and actual cost. Never accepts a key. Other modalities are not wired yet.',
    inputSchema: {
      type: 'object',
      properties: {
        prompt: { type: 'string', description: 'The latest user request. Optional if messages is supplied.' },
        messages: {
          type: 'array',
          description: 'Compressed context from the main agent. Roles: user and assistant.',
          items: {
            type: 'object',
            properties: {
              role: { type: 'string', enum: ['user', 'assistant'] },
              content: { type: 'string' }
            },
            required: ['role', 'content']
          }
        },
        system: { type: 'string', description: 'System instruction for this node.' },
        context: { type: 'string', description: 'Additional compressed context (files, diff, logs). The main agent selects it; ModelPick does not read files.' },
        output: {
          type: 'object',
          description: 'Optional fixed output contract. JSON output is parsed and validated before returning.',
          properties: {
            format: { type: 'string', enum: ['text', 'json'] },
            schema: { type: 'object' }
          }
        },
        model: { type: 'string', description: 'Catalog slug. Omit to route automatically.' },
        task: { type: 'string', description: 'Task node id, e.g. coding-agent.' },
        provider: { type: 'string', description: 'Provider id to choose from when model is omitted.' },
        max_tokens: { type: 'integer', minimum: 1, maximum: 32768 }
      }
    }
  },
  {
    name: 'get_setup',
    description: 'Get the API key env var, key URL, docs, model id, and whether the key is configured locally. Never accepts or returns a key value.',
    inputSchema: {
      type: 'object',
      properties: { model: { type: 'string', description: 'Model slug, e.g. tripo-3.0 or nano-banana-2.1.' } },
      required: ['model']
    }
  },
  {
    name: 'list_models',
    description: 'List catalog models, optionally filtered by modality or task, with prices and quality.',
    inputSchema: {
      type: 'object',
      properties: {
        modality: { type: 'string', enum: ['text', 'image', 'video', '3d', 'audio'] },
        task: { type: 'string' },
        open_weights: { type: 'boolean' },
        available_only: { type: 'boolean', description: 'Only models whose provider key is present.' },
        limit: { type: 'integer', minimum: 1, maximum: 100, default: 40 }
      }
    }
  },
  {
    name: 'explain_task',
    description: 'Map a natural-language request to a ModelPick task node when you are unsure which task id to use.',
    inputSchema: {
      type: 'object',
      properties: { query: { type: 'string' } },
      required: ['query']
    }
  }
];

function textResult(payload) {
  return {
    content: [{ type: 'text', text: JSON.stringify(payload, null, 2) }],
    structuredContent: payload
  };
}

function toolError(message, hint) {
  return {
    content: [{ type: 'text', text: JSON.stringify({ error: 'TOOL_ERROR', message, hint }) }],
    isError: true
  };
}

/** Keep MCP responses small: agents pay for every token of tool output. */
function compactRecommendation(result) {
  return {
    schemaVersion: result.schemaVersion,
    task: result.task,
    decision: result.decision,
    catalog: { version: result.catalog.version, updatedAt: result.catalog.updatedAt, stale: result.catalog.stale },
    recommendation: result.recommendation
      ? {
          slug: result.recommendation.slug,
          name: result.recommendation.name,
          provider: result.recommendation.provider,
          quality: result.recommendation.quality,
          costPerTask: result.recommendation.costPerTask,
          expectedAttempts: result.recommendation.expectedAttempts,
          latencySec: result.recommendation.latencySec,
          score: result.recommendation.score,
          why: result.recommendation.why,
          tradeoffs: result.recommendation.tradeoffs,
          setup: result.recommendation.setup,
          priceConfidence: result.recommendation.priceConfidence,
          availability: result.recommendation.availability
        }
      : null,
    alternatives: (result.alternatives ?? []).map((alt) => ({
      slug: alt.slug,
      name: alt.name,
      quality: alt.quality,
      costPerTask: alt.costPerTask,
      score: alt.score,
      why: alt.why
    })),
    picks: result.picks
      ? {
          quality: result.picks.quality?.slug ?? null,
          value: result.picks.value?.slug ?? null,
          fastest: result.picks.fastest?.slug ?? null,
          cheapest: result.picks.cheapest?.slug ?? null,
          available: result.picks.available
            ? {
                slug: result.picks.available.slug,
                name: result.picks.available.name,
                costPerTask: result.picks.available.costPerTask,
                quality: result.picks.available.quality,
                setup: result.picks.available.setup
              }
            : null
        }
      : null,
    availability: result.availability ?? null,
    keyStatus: result.keyStatus ?? null,
    value: result.value ?? null,
    savings: result.savings ?? null,
    assumptions: result.assumptions,
    error: result.error ?? null,
    message: result.message ?? null
  };
}

export function createMcpServer({ input = process.stdin, output = process.stdout, catalog } = {}) {
  const cat = catalog ?? loadCatalog();
  const rl = readline.createInterface({ input, terminal: false });

  const send = (message) => {
    output.write(`${JSON.stringify(message)}\n`);
  };
  const reply = (id, result) => send({ jsonrpc: '2.0', id, result });
  const fail = (id, code, message, data) => send({ jsonrpc: '2.0', id, error: { code, message, data } });

  function requireString(args, key, { optional = false } = {}) {
    const value = args[key];
    if (value == null) {
      if (optional) return;
      throw new ModelPickError(`${key} is required.`, { code: 'ERR_INVALID_ARGUMENT', hint: `Pass a string ${key}.` });
    }
    if (typeof value !== 'string' || !value.trim()) {
      throw new ModelPickError(`${key} must be a non-empty string.`, { code: 'ERR_INVALID_ARGUMENT' });
    }
  }

  function requireNumber(args, key, { min = -Infinity, max = Infinity, integer = false } = {}) {
    const value = args[key];
    if (value == null) return;
    if (typeof value !== 'number' || !Number.isFinite(value)) {
      throw new ModelPickError(`${key} must be a finite number.`, { code: 'ERR_INVALID_ARGUMENT' });
    }
    if (integer && !Number.isInteger(value)) {
      throw new ModelPickError(`${key} must be an integer.`, { code: 'ERR_INVALID_ARGUMENT' });
    }
    if (value < min || value > max) {
      throw new ModelPickError(`${key} must be between ${min} and ${max}.`, { code: 'ERR_INVALID_ARGUMENT', details: { [key]: value } });
    }
  }

  function validateArgs(name, args) {
    if (!args || typeof args !== 'object' || Array.isArray(args)) {
      throw new ModelPickError('Tool arguments must be an object.', { code: 'ERR_INVALID_ARGUMENT' });
    }
    switch (name) {
      case 'pick_model':
        requireString(args, 'query');
        requireNumber(args, 'max_cost', { min: 0 });
        requireNumber(args, 'min_quality', { min: 0, max: 100 });
        requireNumber(args, 'context_tokens', { min: 0, integer: true });
        requireNumber(args, 'top_k', { min: 1, max: 5, integer: true });
        break;
      case 'get_decision_packet':
        requireString(args, 'query');
        requireNumber(args, 'max_cost', { min: 0 });
        requireNumber(args, 'top_k', { min: 2, max: 5, integer: true });
        break;
      case 'plan_workflow':
        requireString(args, 'goal');
        requireNumber(args, 'max_cost', { min: 0 });
        break;
      case 'compare_models':
        if (!Array.isArray(args.models) || args.models.length < 2 || args.models.some((item) => typeof item !== 'string')) {
          throw new ModelPickError('models must be an array of at least two model slugs.', { code: 'ERR_INVALID_ARGUMENT' });
        }
        requireString(args, 'task');
        break;
      case 'run_model':
        requireNumber(args, 'max_tokens', { min: 1, max: 32768, integer: true });
        break;
      default:
        break;
    }
  }

  async function callTool(name, args) {
    validateArgs(name, args ?? {});
    switch (name) {
      case 'pick_model': {
        const result = recommend(cat, {
          query: args.query,
          task: args.task,
          optimize: args.optimize,
          maxCost: args.max_cost,
          minQuality: args.min_quality,
          openWeights: args.open_weights,
          availableOnly: args.available_only,
          contextTokens: args.context_tokens,
          excludeProviders: args.exclude_providers,
          verdict: args.verdict,
          topK: args.top_k ?? 3
        });
        return textResult(compactRecommendation(result));
      }
      case 'get_decision_packet': {
        const result = recommend(cat, {
          query: args.query,
          task: args.task,
          optimize: args.optimize,
          maxCost: args.max_cost,
          openWeights: args.open_weights,
          topK: args.top_k ?? 3
        });
        if (result.error) return toolError(result.message, 'Relax the constraints, then try again.');
        const packet = buildDecisionPacket(result);
        return textResult({
          schemaVersion: packet.schemaVersion,
          kind: packet.kind,
          task: packet.task,
          constraints: packet.constraints,
          allowedSlugs: packet.allowedSlugs,
          candidates: packet.candidates,
          prompt: packet.prompt,
          outputSchema: packet.outputSchema,
          apply: 'Call pick_model with the judge JSON as the verdict argument.'
        });
      }
      case 'plan_workflow': {
        const result = plan(cat, args.goal, { optimize: args.optimize, maxCost: args.max_cost });
        return textResult({
          schemaVersion: result.schemaVersion,
          goal: result.goal,
          plan: result.plan,
          steps: result.steps.map((step) => ({
            id: step.id,
            task: step.task,
            brief: step.brief,
            optional: step.optional,
            pick: step.pick
              ? {
                  slug: step.pick.slug,
                  name: step.pick.name,
                  costPerTask: step.pick.costPerTask,
                  quality: step.pick.quality,
                  setup: step.pick.setup
                }
              : null,
            alternative: step.alternative?.slug ?? null
          })),
          estimate: result.estimate
        });
      }
      case 'compare_models': {
        const result = compare(cat, args.models, { task: args.task });
        return textResult(result);
      }
      case 'run_model': {
        if ((!args.prompt || !String(args.prompt).trim()) && (!Array.isArray(args.messages) || !args.messages.length)) {
          return toolError('A prompt or messages are required.');
        }
        try {
          const result = await runRecommended({
            catalog: cat,
            prompt: args.prompt ? String(args.prompt) : undefined,
            messages: args.messages,
            system: args.system,
            context: args.context,
            output: args.output,
            model: args.model,
            task: args.task,
            provider: args.provider,
            maxTokens: args.max_tokens
          });
          return textResult({
            ...result,
            setup: {
              configured: true,
              setupUi: 'modelpick keys --ui',
              note: 'The key stays local; it is only sent to the provider.'
            }
          });
        } catch (error) {
          if (error instanceof ModelPickError && error.code === 'ERR_MISSING_KEY') {
            return textResult({ error: error.code, message: error.message, hint: error.hint, ...error.details });
          }
          if (error instanceof ModelPickError && error.code === 'ERR_CONTEXT_TOO_LARGE') {
            return textResult({ error: error.code, message: error.message, hint: error.hint, ...error.details });
          }
          if (error instanceof ModelPickError) return toolError(error.message, error.hint);
          return toolError(error.message);
        }
      }
      case 'get_setup': {
        const model = findModel(cat, args.model);
        if (!model) return toolError(`Unknown model: ${args.model}`, 'Call list_models first.');
        const env = model.provider?.env ?? [];
        const configured = env.map((name) => secretStatus(name));
        return textResult({
          slug: model.slug,
          name: model.name,
          modality: model.modality,
          provider: model.provider,
          access: model.access,
          connection: connectionFor(model),
          pricing: model.pricing,
          docs: model.sources,
          configured: env.length === 0 || configured.some((entry) => entry.configured),
          keyStatus: configured,
          setupCommand: env.length ? `modelpick keys set ${env[0]}` : 'Local provider; no key required.',
          setupUi: 'modelpick keys --ui'
        });
      }
      case 'list_models': {
        let models = cat.models;
        if (args.modality) models = models.filter((model) => model.modality === args.modality);
        if (args.open_weights) models = models.filter((model) => model.openWeights);
        if (args.available_only) models = models.filter((model) => modelAvailability(model).ready);
        if (args.task) {
          const task = cat.taskById.get(args.task);
          if (!task) return toolError(`Unknown task: ${args.task}`);
          models = models.filter(
            (model) =>
              model.modality === task.modality &&
              (task.requires ?? []).every((cap) => Boolean(model.capabilities?.[cap]))
          );
          models = models.sort((a, b) => (b.quality[task.qualityMix ? Object.keys(task.qualityMix)[0] : 'overall'] ?? 0) - (a.quality[task.qualityMix ? Object.keys(task.qualityMix)[0] : 'overall'] ?? 0));
        }
        return textResult({
          count: models.length,
          models: models.slice(0, args.limit ?? 40).map((model) => ({
            slug: model.slug,
            name: model.name,
            provider: model.provider.name,
            modality: model.modality,
            quality: model.quality.overall,
            pricing: model.pricing,
            openWeights: model.openWeights
          }))
        });
      }
      case 'explain_task': {
        const detection = detectTask(args.query, cat.tasks);
        return textResult({
          task: detection.task ? { id: detection.task.id, label: detection.task.label, modality: detection.task.modality } : null,
          confidence: detection.confidence,
          candidates: detection.candidates
        });
      }
      default:
        return null;
    }
  }

  async function handle(message) {
    if (!message || message.jsonrpc !== '2.0') return;
    const { id, method, params } = message;
    if (method === 'initialize') {
      reply(id, {
        protocolVersion: PROTOCOL_VERSION,
        capabilities: { tools: { listChanged: false } },
        serverInfo: SERVER_INFO,
        instructions:
          'ModelPick is a task-level model router. Before choosing a model, quoting a price, or starting a generation step, call pick_model. Use plan_workflow for multi-step deliverables. Never invent prices; cite costPerTask from the tool.'
      });
      return;
    }
    if (method === 'notifications/initialized' || method === 'initialized') return;
    if (method === 'ping') {
      reply(id, {});
      return;
    }
    if (method === 'tools/list') {
      reply(id, { tools: TOOLS });
      return;
    }
    if (method === 'tools/call') {
      const name = params?.name;
      const args = params?.arguments ?? {};
      try {
        const result = await callTool(name, args);
        if (!result) {
          fail(id, -32602, `Unknown tool: ${name}`);
          return;
        }
        reply(id, result);
      } catch (error) {
        if (error instanceof ModelPickError) {
          reply(id, toolError(error.message, error.hint));
        } else {
          reply(id, toolError(error.message ?? 'Unexpected tool error'));
        }
      }
      return;
    }
    if (method === 'resources/list') {
      reply(id, { resources: [] });
      return;
    }
    fail(id, -32601, `Method not found: ${method}`);
  }

  rl.on('line', (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    let message;
    try {
      message = JSON.parse(trimmed);
    } catch {
      fail(null, -32700, 'Parse error');
      return;
    }
    handle(message).catch((error) => {
      process.stderr.write(`[modelpick] handler error: ${error.stack ?? error.message}\n`);
    });
  });

  return { rl, stats: catalogStats(cat) };
}

export function startMcpServer(options = {}) {
  const server = createMcpServer(options);
  process.stderr.write('[modelpick] MCP server ready on stdio\n');
  return server;
}
