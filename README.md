# 🔍 DNS-over-HTTPS (DoH) Benchmark Tool

A lightweight, command-line benchmarking tool that measures and compares the latency of **raw DNS-over-UDP** versus **DNS-over-HTTPS (DoH)** across multiple public DNS providers.

Currently supported providers:
- **Cloudflare** (`1.1.1.1` / `cloudflare-dns.com`)
- **Google** (`8.8.8.8` / `dns.google`)

---

## 📊 What It Measures

For each provider, per polling interval (every 10 seconds):

| Metric | Description |
|---|---|
| **Raw UDP** | Traditional DNS query time via `dig` |
| **DoH TCP Connect** | TCP connection time to the DoH endpoint |
| **DoH TLS Handshake** | Time to complete TLS negotiation (above TCP) |
| **DoH Total** | Full end-to-end DoH query round-trip time |

At the end of the run (or on `Ctrl+C`), a **final summary table** shows Min / Max / Avg for all metrics across all sampled intervals.

---

## ⚙️ Requirements

### System Dependencies

The script requires `dig` and `curl` to be available on your `PATH`.

**Ubuntu / Debian:**
```bash
sudo apt install dnsutils curl
```

**macOS (with Homebrew):**
```bash
brew install bind curl
```

**RHEL / Fedora / CentOS:**
```bash
sudo dnf install bind-utils curl
```

### Python

- Python **3.7+** required
- No third-party Python packages needed — uses the standard library only

---

## 🚀 Usage

```bash
python doh_benchmark.py <duration_seconds> <target_domain>
```

### Arguments

| Argument | Type | Description |
|---|---|---|
| `duration` | `int` | How long to run the benchmark (in seconds) |
| `domain` | `str` | The domain name to query (e.g. `google.com`) |

### Examples

```bash
# Run for 60 seconds, querying apple.com
python doh_benchmark.py 60 apple.com

# Run for 5 minutes against amazon.com
python doh_benchmark.py 300 amazon.com

# Quick 30-second test against github.com
python doh_benchmark.py 30 github.com
```

---

## 📋 Sample Output

**Live view (refreshes every 10s):**
```
Target Domain: apple.com            | Time remaining: 42s
----------------------------------------------------------------------
Provider     | Raw UDP    | DoH TCP Conn   | DoH TLS Hand   | DoH Total
----------------------------------------------------------------------
Cloudflare   | 12 ms      | 15 ms          | 28 ms          | 95 ms
Google       | 18 ms      | 22 ms          | 41 ms          | 110 ms
```

**Final summary:**
```
============================================================================
               FINAL BENCHMARK SUMMARY (Target: apple.com)
============================================================================
Provider     | Metric         | Min Latency  | Max Latency  | Avg Latency
----------------------------------------------------------------------------
Cloudflare   | Raw UDP        | 10 ms        | 18 ms        | 13 ms
             | DoH TCP Conn   | 12 ms        | 20 ms        | 15 ms
             | DoH TLS Hand   | 25 ms        | 35 ms        | 29 ms
             | DoH Total      | 88 ms        | 112 ms       | 97 ms
----------------------------------------------------------------------------
Google       | Raw UDP        | 15 ms        | 25 ms        | 19 ms
             | DoH TCP Conn   | 18 ms        | 30 ms        | 23 ms
             | DoH TLS Hand   | 35 ms        | 55 ms        | 43 ms
             | DoH Total      | 100 ms       | 145 ms       | 118 ms
----------------------------------------------------------------------------
```

---

## 🛠️ How It Works

1. **Dependency check** — verifies `dig` and `curl` are installed before starting
2. **Polling loop** — every 10 seconds, for each configured provider:
   - Runs `dig @<ip> <domain>` and parses the query time
   - Runs `curl -w "%{time_connect}|%{time_appconnect}|%{time_total}"` against the DoH JSON API endpoint (`/dns-query?name=<domain>&type=A`)
   - Stores raw results in history arrays
3. **Live display** — clears and redraws the terminal table on each iteration
4. **Final summary** — computes min/max/avg across all stored samples

### DoH API Used

Both providers expose a JSON-based DoH endpoint compatible with [RFC 8484](https://datatracker.ietf.org/doc/html/rfc8484) and Google's DNS-over-HTTPS JSON API:

```
GET https://cloudflare-dns.com?name=example.com&type=A
Accept: application/dns-json

GET https://dns.google?name=example.com&type=A
Accept: application/dns-json
```

---

## ➕ Adding New Providers

Edit the `PROVIDERS` dictionary at the top of `doh_benchmark.py`:

```python
PROVIDERS = {
    "Cloudflare": {
        "ip": "1.1.1.1",
        "base_url": "https://cloudflare-dns.com",
    },
    "Google": {
        "ip": "8.8.8.8",
        "base_url": "https://dns.google",
    },
    # Add your own:
    "Quad9": {
        "ip": "9.9.9.9",
        "base_url": "https://dns.quad9.net/dns-query",
    },
}
```

> ⚠️ Ensure the provider supports the `application/dns-json` content type and accepts `?name=<domain>&type=A` query parameters.

---

## 🔒 Privacy Note

This tool sends DNS queries directly to third-party public resolvers (Cloudflare, Google). Be mindful of the domains you test if operating in a sensitive environment.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you'd like to change.
# DNS-Tester
