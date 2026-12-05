# M5-AI Builder development rules
- Every new application using external hardware must use the shared m5lib_hardware profile API and declare its dependency in the app .deps.json. Do not duplicate module pin, UART baud, I2C address or PaHub channel settings in apps.
- Reuse shared sensor drivers; keep device-specific bus construction in adapters. Extend profiles centrally and preserve backwards compatibility. Cardputer and Core2 hardware defaults differ; validate on each target before claiming compatibility.
- Do not drive conflicting Grove protocols simultaneously. Disconnect power before changing wiring or pin assignments.
- Keep existing signed publication, version monotonicity and production approval. Never push changes while an AutoPublish request awaits approval.
- Test saved profile changes without republishing apps. Report physical validation separately from compilation and publication.
- If a new module needs a profile not yet supported, extend the shared profile schema and launcher together before releasing its app.

- Future applications storing user data must use the shared m5lib_storage API once available; support internal flash and microSD without hardcoded application storage paths. Never format media automatically.

- UI standard: acknowledge activated controls with green #168447 and white text for 200 ms before dispatch; cursor focus is distinct from activation. Apply to new and revised interfaces on both devices; validate physically.
