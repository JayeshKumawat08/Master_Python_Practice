import re
import pandas as pd
import matplotlib.pyplot as plt

path = ''

with open(path,'r',encoding = 'utf-8',errors='ignore') as file:
    lines = file.readlines()

print(f"Total log lines loaded: {len(lines)}\n")
print("First 10 Raw Record:")
for line in lines[:10]:
    print(line.strip())

log_pattern=re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<resource>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<size>\S+) "(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)"'
)

parsed_records=[]
for line in lines:
    match = log_pattern.match(line.strip())
    if match:
        parsed_records.append(match.groupdict())

#1
df = pd.DataFrame(parsed_records)
df['status'] = df['status'].astype(int)
df['size'] = pd.to_numeric(df['size'],errors='coerce').fillna(0).astype(int)
df['timestamp'] = pd.to_datetime(df['timestamp'], format='%d/%b/%Y:%H:%M:%S %z')

print(f"\n\t\t Structured DataFrame ({len(df)} rows parsed)")
display(df.head())

#2
print("\n\t\t Unique IP Address")
print(f"Total unique IPs: {df['ip'].nunique()}")
print("Top 5 Most Active IPs:")
print(df['ip'].value_counts().head(5))

#3
print("\n\t\t\t Top 10 Most Accessed Webpages")
print(df['resource'].value_counts().head(10))

#4
plt.figure(figsize=(8, 4))
df['status'].value_counts().sort_index().plot(kind='bar', color='steelblue', edgecolor='black')
plt.title('HTTP Status Code Distribution')
plt.xlabel('HTTP Status Code')
plt.ylabel('Number of Requests')
plt.xticks(rotation=0)
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.show()

#5
auth_failures = df[df['status'] == 401]
print("\n\t\t IP Addresses with Failed Authentication (401)")
print(auth_failures['ip'].value_counts().head(10))

#6
BRUTE_FORCE_THRESHOLD = 10
failed_counts = auth_failures['ip'].value_counts()
brute_force_ips = failed_counts[failed_counts > BRUTE_FORCE_THRESHOLD]
print(f"\n\t\t Potential Brute-Force IPs (> {BRUTE_FORCE_THRESHOLD} failures) ---")
print(brute_force_ips)

#7
traffic_per_minute = df.set_index('timestamp').resample('1min').size()

plt.figure(figsize=(10, 4))
traffic_per_minute.plot(color='crimson')
plt.title('Server Traffic Over Time (Requests per Minute)')
plt.xlabel('Time')
plt.ylabel('Requests / Minute')
plt.grid(True, linestyle='--', alpha=0.6)
plt.show()

print("\n--- Task 9: Top 5 Peak Traffic Minutes ---")
print(traffic_per_minute.sort_values(ascending=False).head(5))

#8
print("\n\t\t Task 10: AUTOMATED SECURITY ALERTS \n")

# 1. Brute-force alerts
for ip, count in brute_force_ips.items():
    print(f"[HIGH ALERT] Potential Brute-Force Attack from IP {ip} ({count} failed 401 logins).")

# 2. Traffic spike alerts (flags minutes exceeding 3x the average traffic rate)
avg_rpm = traffic_per_minute.mean()
spike_threshold = max(100, avg_rpm * 3)
spikes = traffic_per_minute[traffic_per_minute > spike_threshold]
for time_bucket, count in spikes.items():
    print(f"[CRITICAL ALERT] Traffic Spike at {time_bucket} ({count} requests/min vs avg {avg_rpm:.1f}).")

# 3. Resource probing / scanning alerts (404 Not Found or suspicious paths)
not_found_ips = df[df['status'] == 404]['ip'].value_counts()
for ip, count in not_found_ips[not_found_ips > 10].items():
    print(f"[WARNING] Possible Resource Probing from IP {ip} ({count} '404 Not Found' errors).")

# 4. Forbidden access alerts (403 Forbidden)
forbidden_ips = df[df['status'] == 403]['ip'].value_counts()
for ip, count in forbidden_ips[forbidden_ips > 5].items():
    print(f"[WARNING] Unauthorized Access Attempts from IP {ip} ({count} '403 Forbidden' errors).")

# 5. Server error alerts (500 / 503)
server_errors = df[df['status'].isin([500, 503])]
if len(server_errors) > 0:
    print(f"[INFO] Server Errors Detected: {len(server_errors)} total 500/503 responses logged.")
