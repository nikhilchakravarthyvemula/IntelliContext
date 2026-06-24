import { installIntelliContextTransport } from "../dist/index.js";

const proxyUrl = process.env.INTELLICONTEXT_OPENCODE_TRANSPORT_PROXY_URL;
if (!proxyUrl) {
  throw new Error("IntelliContext OpenCode transport shim loaded without INTELLICONTEXT_OPENCODE_TRANSPORT_PROXY_URL");
}

installIntelliContextTransport({ proxyUrl });
