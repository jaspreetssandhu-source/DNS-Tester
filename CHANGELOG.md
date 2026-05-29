# Changelog

All notable changes to this project will be documented here.

## [1.0.0] - 2026-05-29

### Added
- Initial release
- Support for Cloudflare (`1.1.1.1`) and Google (`8.8.8.8`) DoH providers
- Raw DNS-over-UDP latency measurement via `dig`
- DoH latency breakdown: TCP connect, TLS handshake, and total round-trip via `curl`
- Parameterised target domain via CLI argument
- Configurable run duration via CLI argument
- Live terminal dashboard (refreshes every 10 seconds)
- Final statistical summary table (Min / Max / Avg per metric per provider)
- Graceful early exit via `Ctrl+C` with summary still printed
- Pre-flight dependency check for `dig` and `curl`
