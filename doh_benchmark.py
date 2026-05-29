import argparse
import os
import re
import subprocess
import time

# Pure base API endpoints without hardcoded target queries
PROVIDERS = {
    "Cloudflare": {
        "ip": "1.1.1.1",
        "base_url": "https://cloudflare-dns.com",
    },
    "Google": {
        "ip": "8.8.8.8",
        "base_url": "https://dns.google",
    },
}


def check_dependencies():
    """Check that required binaries are available before starting."""
    missing = []
    for binary in ("dig", "curl"):
        result = subprocess.run(
            ["which", binary], capture_output=True, text=True
        )
        if result.returncode != 0:
            missing.append(binary)
    if missing:
        print(f"Error: missing required tool(s): {', '.join(missing)}")
        print(
            "Install them and try again (e.g. 'sudo apt install dnsutils curl')."
        )
        raise SystemExit(1)


def get_udp_latency(ip, target_domain):
    """Return DNS-over-UDP query time via dig for a specific domain."""
    try:
        cmd = f"dig @{ip} {target_domain}"
        result = subprocess.check_output(cmd, shell=True, text=True)
        match = re.search(r"Query time: (\d+) msec", result)
        if match:
            return int(match.group(1))
        return None
    except Exception:
        return None


def get_doh_metrics(base_url, target_domain):
    """Return raw float metrics (tcp, tls, total) for a parameterized DoH request."""
    try:
        # Build the URL query string dynamically for the target domain
        full_url = f"{base_url}?name={target_domain}&type=A"

        cmd = [
            "curl",
            "-w",
            "%{time_connect}|%{time_appconnect}|%{time_total}",
            "-H",
            "accept: application/dns-json",
            full_url,
            "-s",
            "-o",
            "/dev/null",
            "--max-time",
            "10",
        ]
        output = subprocess.check_output(cmd, text=True).strip()

        tcp_raw, tls_raw, total_raw = output.split("|")
        return float(tcp_raw), float(tls_raw), float(total_raw)
    except Exception:
        return None, None, None


def calculate_averages(data_list):
    """Helper to safely calculate min, max, and avg from a list of numbers."""
    if not data_list:
        return "N/A", "N/A", "N/A"
    return (
        f"{min(data_list)} ms",
        f"{max(data_list)} ms",
        f"{int(sum(data_list) / len(data_list))} ms",
    )


def print_final_summary(history, target_domain):
    """Prints a clean aggregated statistical table of the test run."""
    print("\n" + "=" * 76)
    print(
        f"               FINAL BENCHMARK SUMMARY (Target: {target_domain})               "
    )
    print("=" * 76)
    print(
        f"{'Provider':<12} | {'Metric':<14} | {'Min Latency':<12} | {'Max Latency':<12} | {'Avg Latency':<12}"
    )
    print("-" * 76)

    for provider in PROVIDERS:
        p_data = history[provider]

        udp_min, udp_max, udp_avg = calculate_averages(p_data["udp"])
        tcp_min, tcp_max, tcp_avg = calculate_averages(p_data["tcp"])
        tls_min, tls_max, tls_avg = calculate_averages(p_data["tls"])
        tot_min, tot_max, tot_avg = calculate_averages(p_data["total"])

        print(
            f"{provider:<12} | {'Raw UDP':<14} | {udp_min:<12} | {udp_max:<12} | {udp_avg:<12}"
        )
        print(
            f"{'':<12} | {'DoH TCP Conn':<14} | {tcp_min:<12} | {tcp_max:<12} | {tcp_avg:<12}"
        )
        print(
            f"{'':<12} | {'DoH TLS Hand':<14} | {tls_min:<12} | {tls_max:<12} | {tls_avg:<12}"
        )
        print(
            f"{'':<12} | {'DoH Total':<14} | {tot_min:<12} | {tot_max:<12} | {tot_avg:<12}"
        )
        print("-" * 76)


def main():
    check_dependencies()

    parser = argparse.ArgumentParser(
        description="Universal DNS and DoH Parameterized Benchmark Tool."
    )
    parser.add_argument(
        "duration",
        type=int,
        help="Total duration for the script to run in seconds.",
    )
    parser.add_argument(
        "domain",
        type=str,
        help="The target domain name to query (e.g. apple.com, amazon.com).",
    )
    args = parser.parse_args()

    history = {
        p: {"udp": [], "tcp": [], "tls": [], "total": []} for p in PROVIDERS
    }

    start_time = time.time()
    end_time = start_time + args.duration
    interval = 10

    print(
        f"Starting DNS Benchmark for [{args.domain}]. Will run for {args.duration} seconds..."
    )
    time.sleep(1)

    try:
        while time.time() < end_time:
            current_results = []
            remaining_time = int(end_time - time.time())

            for name, info in PROVIDERS.items():
                udp_raw = get_udp_latency(info["ip"], args.domain)
                tcp_r, tls_r, total_r = get_doh_metrics(
                    info["base_url"], args.domain
                )

                udp_str = f"{udp_raw} ms" if udp_raw is not None else "Err"
                if tcp_r is not None and total_r is not None:
                    tcp_ms = int(tcp_r * 1000)
                    tls_ms = int((tls_r - tcp_r) * 1000) if tls_r > 0 else 0
                    tot_ms = int(total_r * 1000)

                    if udp_raw is not None:
                        history[name]["udp"].append(udp_raw)
                    history[name]["tcp"].append(tcp_ms)
                    if tls_r > 0:
                        history[name]["tls"].append(tls_ms)
                    history[name]["total"].append(tot_ms)

                    tcp_str = f"{tcp_ms} ms"
                    tls_str = f"{tls_ms} ms" if tls_r > 0 else "N/A"
                    tot_str = f"{tot_ms} ms"
                else:
                    tcp_str, tls_str, tot_str = "Err", "Err", "Err"

                current_results.append(
                    (name, udp_str, tcp_str, tls_str, tot_str)
                )

            print("\033[H\033[J", end="")
            print(
                f"Target Domain: {args.domain:<20} | Time remaining: {remaining_time}s"
            )
            print("-" * 70)
            print(
                f"{'Provider':<12} | {'Raw UDP':<10} | "
                f"{'DoH TCP Conn':<14} | {'DoH TLS Hand':<14} | {'DoH Total':<10}"
            )
            print("-" * 70)
            for row in current_results:
                print(
                    f"{row[0]:<12} | {row[1]:<10} | "
                    f"{row[2]:<14} | {row[3]:<14} | {row[4]:<10}"
                )

            print("\nPress Ctrl+C to exit and view current summary early.")

            time_left_in_loop = end_time - time.time()
            if time_left_in_loop <= 0:
                break
            time.sleep(min(interval, time_left_in_loop))

    except KeyboardInterrupt:
        print("\nBenchmark stopped early by user.")

    print_final_summary(history, args.domain)


if __name__ == "__main__":
    main()
