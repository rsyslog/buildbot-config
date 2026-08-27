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
