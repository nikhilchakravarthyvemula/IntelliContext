export { default } from "./plugin/index.js";
export { IntelliContextContextEngine } from "./engine.js";
export { ProxyManager, normalizeAndValidateProxyUrl, isLocalProxyUrl, defaultLogger, probeIntelliContextProxy } from "./proxy-manager.js";
export { agentToOpenAI, normalizeAgentMessages, openAIToAgent } from "./convert.js";
export { createIntelliContextRetrieveTool } from "./tools/intellicontext-retrieve.js";
export {
  DEFAULT_GATEWAY_PROVIDER_IDS,
  applyGatewayProviderBaseUrls,
  applyGatewayProviderBaseUrlsInPlace,
  resolveGatewayProviderIds,
} from "./gateway-config.js";
