# Buildbot master operations

- Live host: `build.rsyslog.com`, accessed with
  `ssh -p 11022 rger@172.19.0.20`.
- The repository checkout is `/var/lib/buildbot`; the active configuration is
  in `master/`, with `master/master.cfg` including
  `master/rsyslog_master_include.py`.
- Before work, refresh `master` as the `buildbot` user. Run Git and Buildbot
  commands as `buildbot`, for example `sudo -n -u buildbot git status`; do not
  run Git as root. If root-owned paths block Git, correct their ownership to
  `buildbot:buildbot` within `/var/lib/buildbot` only.
- Validate configuration changes with
  `sudo -n -u buildbot /var/lib/buildbot/venv/bin/buildbot checkconfig /var/lib/buildbot/master`.
- The master is a systemd foreground service with no `ExecReload`; a successful
  configuration change becomes active only after
  `sudo -n systemctl restart buildbot`. Verify `systemctl is-active buildbot`
  and inspect the service journal afterwards. The ordinary `buildbot reconfig`
  command does not work here because this service has no `twistd.pid` file.
- Treat cancellation of queued or running builds as a separate explicit
  operation. Do not push configuration changes without explicit approval.

## Public worker endpoint and cloud1/LXD forwarding

- `build.rsyslog.com` and `cloud1.adiscon.com` currently resolve to the same
  public address (`193.31.27.2`). `cloud1` is the LXD host in front of the
  `buildbotmaster` container; the container listens on `10.0.3.10:9989`.
- Workers such as `generic-s1` use `build.rsyslog.com:9989`, not the private
  diagnostic address `172.19.0.20`. The broad `172.16.0.0/12` route on that
  worker is provider-managed VPC-peering configuration and is not the normal
  route for this endpoint.
- On `cloud1`, the IPv4 NAT rules in `/etc/iptables/rules.v4` must provide a
  `PREROUTING` DNAT rule for TCP port `9989` to `10.0.3.10:9989`. Verify the
  live rule before making a change:

  ```bash
  sudo -n iptables -t nat -S
  sudo -n grep -nE '9989|10\.0\.3\.10' /etc/iptables/rules.v4
  ```

- If the saved file contains the expected rule but it is absent live, and a
  firewall reload is explicitly approved, restore the documented IPv4 rules:

  ```bash
  sudo -n iptables-restore < /etc/iptables/rules.v4
  sudo -n iptables -t nat -S
  ```

  Do not invent or replace individual firewall rules. Inspect the saved rules
  first, and handle IPv6 (`rules.v6`) separately only if its forwarding is
  relevant and approved.
- `netfilter-persistent` alone is not sufficient: it needs the
  `iptables-persistent` package, which installs the IPv4/IPv6 loader plugins
  under `/usr/share/netfilter-persistent/plugins.d/`. If that directory is
  empty, the service can report success while loading no rules at boot. Verify
  the package and plugins, then perform the approved repair:

  ```bash
  dpkg -l iptables-persistent netfilter-persistent
  sudo -n ls -la /usr/share/netfilter-persistent/plugins.d/
  sudo -n env DEBIAN_FRONTEND=noninteractive apt-get install -y iptables-persistent
  sudo -n systemctl restart netfilter-persistent.service
  ```
- A worker-side `nc -vz build.rsyslog.com 9989` result of `Connection refused`
  points to the public NAT/forwarding path, rather than a Kafka failure. After
  restoring reachability, start the affected worker explicitly because its
  service does not self-recover after a failed attach:

  ```bash
  sudo -n systemctl restart buildbot-worker.service
  sudo -n systemctl is-active buildbot-worker.service
  ```

- `cloud1` administration needs a currently valid privileged path. Do not
  assume that a legacy root SSH key is accepted or that `rger` has sudo/LXD
  access; confirm `sudo -n true` and only then inspect or change the host.
  Never commit private keys, their storage locations, passwords, or tokens.
- `cloudbuild1` is not a Buildbot worker or agent. It prepares Ubuntu source
  files for Launchpad: Debian files are generated daily by cron and manually
  for Florian's release work, then Launchpad uses those files to build the
  Ubuntu packages. Do not diagnose an absent `buildbot-worker` service there
  as a Buildbot outage.
