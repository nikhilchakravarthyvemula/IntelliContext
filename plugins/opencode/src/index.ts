export {
  DEFAULT_MODEL,
  DEFAULT_MODELS,
  buildOpencodeConfigContent,
  buildOpencodeConfigContentJson,
  createIntelliContextProvider,
} from "./provider.js";
export type {
  IntelliContextModelMapping,
  IntelliContextProvider,
  IntelliContextProviderOptions,
} from "./provider.js";
export {
  compressWithIntelliContext,
  createIntelliContextRetrieveTool,
  getDefaultProxyUrl,
  setDefaultProxyUrl,
} from "./retrieve.js";
export type { RetrieveToolConfig } from "./retrieve.js";
export { IntelliContextPlugin, default } from "./plugin.js";
export type { IntelliContextOpenCodePluginOptions } from "./plugin.js";

export { installIntelliContextTransport } from "./transport.js";
