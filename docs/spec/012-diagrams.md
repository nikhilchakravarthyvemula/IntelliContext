# 012. Diagrams

**Status:** done

## Component Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        IntelliContext                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌─────────────┐  │
│  │  Proxy   │   │   SDK    │   │   Wrap   │   │     MCP     │  │
│  │ Server   │   │ (Python) │   │   CLI    │   │   Server    │  │
│  └────┬─────┘   └────┬─────┘   └────┬─────┘   └──────┬──────┘  │
│       │              │              │                 │          │
│  ┌────┴──────────────┴──────────────┴─────────────────┴──────┐  │
│  │                    Compression Layer                      │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────────────┐   │  │
│  │  │ Semantic   │  │  Summary   │  │  Token Budget      │   │  │
│  │  │ Cache      │  │  Compress  │  │  Manager           │   │  │
│  │  └────────────┘  └────────────┘  └────────────────────┘   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Learn System                            │  │
│  │  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────────────┐   │  │
│  │  │Claude  │  │ Codex  │  │ Gemini │  │   ...more     │   │  │
│  │  │Plugin  │  │ Plugin │  │ Plugin │  │   plugins     │   │  │
│  │  └────────┘  └────────┘  └────────┘  └────────────────┘   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Dashboard   │  │  CCR         │  │   TOIN               │  │
│  │  (Next.js)   │  │  (Claude     │  │   (Tenant-specific   │  │
│  │              │  │   Code Relay)│  │    ONNX)            │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Request Flow Sequence Diagram

```
Client      IntelliContext     Compression     CCR         Provider
             Proxy         Layer        Cache         API
  │             │             │            │            │
  │──POST /v1/msg──▶│            │            │            │
  │             │             │            │            │
  │             │──Count tokens──▶│            │            │
  │             │             │            │            │
  │             │────Cache check────▶│            │            │
  │             │             │◀───hit──────│            │
  │             │             │◀───CCR retrieval───────│
  │             │             │            │            │
  │             │───Summary compression───▶│            │
  │             │             │◀──budget enforcement─────│
  │             │             │            │            │
  │             │─────Forward compressed─────▶│            │
  │             │             │            │◀──Response──│
  │             │◀──────────────────────────────────────│
  │◀──Response──│             │            │            │
```

---

## CCR Cache Flow

```
Request     IntelliContext       CCR         Storage
  │           Proxy      Cache
  │             │           │
  │──compress──▶│           │
  │             │──hash────▶│
  │             │           │──store──▶│
  │             │◀──stored──│           │
  │             │──CCR hash            │
  │◀──Response──│           │
  │             │           │
```

---

## Learn System Flow

```
Session     IntelliContext      Learn        Plugin
  Data        Proxy       System      Registry
  │             │           │           │
  │──session──▶│           │           │
  │             │──analyze──▶│           │
  │             │           │──load────▶│
  │             │           │◀─Result───│
  │             │◀──Feedback──│           │
  │             │──Improve compression   │
  │◀───────────│           │           │
```

---

## Data Flow

```
┌──────────────┐
│   User's     │
│   AI Agent   │
└──────┬───────┘
       │ HTTP
       ▼
┌──────────────┐     ┌─────────────────────────────────────┐
│  IntelliContext    │────▶│         Compression Layer            │
│   Proxy     │     │                                     │
└──────┬───────┘     │  ┌─────────┐   ┌──────────────┐   │
       │             │  │ Semantic│   │    Summary    │   │
       │             │  │  Cache  │   │  Compression  │   │
       │             │  └────┬───┘   └──────┬───────┘   │
       │             │       │             │            │
       │             │  ┌────┴─────────────┴──────┐     │
       │             │  │    Token Budget         │     │
       │             │  │      Manager            │     │
       │             │  └────────────┬───────────┘     │
       │             └───────────────┼─────────────────┘
       │                             │
       │                             │ Compressed request
       ▼                             ▼
┌──────────────┐            ┌──────────────┐
│  Dashboard   │            │   Provider   │
│  (optional)  │            │     API     │
└──────────────┘            └──────────────┘
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0-draft | 2026-04-16 | Initial diagrams document |
