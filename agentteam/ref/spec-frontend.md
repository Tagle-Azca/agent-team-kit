# Frontend checklist
Use what applies; follow the repo's design system and conventions first.
- States: loading, empty, error and success are all handled.
- Layout: works at narrow (375px) and wide widths; no horizontal scroll.
- Accessibility: semantic elements, labels on inputs, keyboard operable, visible focus, readable contrast.
- Rendering: stable list keys; no unnecessary effects; memoize only when a cost is shown; lazy-load heavy parts.
- Data: cancel or ignore stale requests; prevent double submit.
- Safety: never render unsanitized HTML; no secrets in client code.
- Assets: images sized and compressed; no large new dependency for a small need.
