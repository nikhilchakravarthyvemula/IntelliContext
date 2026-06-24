import type { Plugin } from "@opencode-ai/plugin";
import { tool } from "@opencode-ai/plugin";
import { z } from "zod";

import { createIntelliContextRetrieveTool, getDefaultProxyUrl } from "./retrieve.js";
import { installIntelliContextTransport } from "./transport.js";

export interface IntelliContextOpenCodePluginOptions {
  proxyUrl?: string;
  project?: string;
  backend?: string;
  debug?: boolean;
}

function normalizeProxyUrl(url: string): string {
  return url.replace(/\/+$/, "");
}

function resolveProxyUrl(options?: IntelliContextOpenCodePluginOptions): string {
  return normalizeProxyUrl(
    options?.proxyUrl ??
      process.env.INTELLICONTEXT_PROXY_URL ??
      process.env.INTELLICONTEXT_BASE_URL ??
      getDefaultProxyUrl(),
  );
}

export const IntelliContextPlugin: Plugin = async (input, options = {}) => {
  const pluginOptions = options as IntelliContextOpenCodePluginOptions;
  const proxyUrl = resolveProxyUrl(pluginOptions);
  const retrieveTool = createIntelliContextRetrieveTool({ proxyBaseUrl: proxyUrl });
  const uninstallTransport = installIntelliContextTransport({
    proxyUrl,
    debug: pluginOptions.debug,
  });

  return {
    dispose: async () => {
      uninstallTransport();
    },
    tool: {
      intellicontext_retrieve: tool({
        description: retrieveTool.description,
        args: {
          hash: z
            .string()
            .regex(/^[a-f0-9]{24}$/i, "Expected 24-character hex hash"),
          query: z.string().optional(),
        },
        async execute(args) {
          return retrieveTool.execute(args);
        },
      }),
    },
    "shell.env": async (_input, output) => {
      output.env.INTELLICONTEXT_ACTIVE = "1";
      output.env.INTELLICONTEXT_PROXY_URL = proxyUrl;
      output.env.INTELLICONTEXT_PROJECT =
        pluginOptions.project ??
        (input.project as { id?: string }).id ??
        input.directory;
      if (pluginOptions.backend) {
        output.env.INTELLICONTEXT_BACKEND = pluginOptions.backend;
      }
    },
  };
};

export default IntelliContextPlugin;
