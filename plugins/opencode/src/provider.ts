export interface IntelliContextModelMapping {
  name: string;
  limit: {
    context: number;
    output: number;
  };
}

export interface IntelliContextProviderOptions {
  proxyBaseUrl?: string;
  proxyPort?: number;
  defaultModel?: string;
  models?: Record<string, IntelliContextModelMapping>;
}

export const DEFAULT_MODELS: Record<string, IntelliContextModelMapping> = {
  "claude-sonnet-4-6": {
    name: "Claude Sonnet 4.6",
    limit: { context: 200000, output: 16384 },
  },
  "claude-opus-4-6": {
    name: "Claude Opus 4.6",
    limit: { context: 200000, output: 16384 },
  },
  "claude-haiku-4-5-20251001": {
    name: "Claude Haiku 4.5",
    limit: { context: 200000, output: 8192 },
  },
  "gpt-4o": {
    name: "GPT-4o",
    limit: { context: 128000, output: 16384 },
  },
  "gpt-4.1": {
    name: "GPT-4.1",
    limit: { context: 1048576, output: 32768 },
  },
};

export const DEFAULT_MODEL = "claude-sonnet-4-6";

function resolveBaseUrl(options: IntelliContextProviderOptions): string {
  if (options.proxyBaseUrl) return options.proxyBaseUrl.replace(/\/+$/, "");
  const port = options.proxyPort ?? 8787;
  return `http://127.0.0.1:${port}`;
}

export interface IntelliContextProvider {
  npm: string;
  name: string;
  options: {
    baseURL: string;
    apiKey?: string;
  };
  models: Record<string, IntelliContextModelMapping>;
}

export function createIntelliContextProvider(
  options: IntelliContextProviderOptions = {},
): IntelliContextProvider {
  const baseUrl = resolveBaseUrl(options);
  const models = options.models ?? DEFAULT_MODELS;

  return {
    npm: "@ai-sdk/openai-compatible",
    name: "IntelliContext Proxy",
    options: { baseURL: `${baseUrl}/v1` },
    models: Object.fromEntries(
      Object.entries(models).map(([id, mapping]) => [
        `intellicontext/${id}`,
        mapping,
      ]),
    ),
  };
}

export function buildOpencodeConfigContent(
  options: IntelliContextProviderOptions = {},
): Record<string, unknown> {
  const defaultModel = options.defaultModel ?? DEFAULT_MODEL;
  const provider = createIntelliContextProvider(options);

  return {
    provider: { intellicontext: provider },
    model: `intellicontext/${defaultModel}`,
  };
}

export function buildOpencodeConfigContentJson(
  options: IntelliContextProviderOptions = {},
): string {
  return JSON.stringify(buildOpencodeConfigContent(options));
}
