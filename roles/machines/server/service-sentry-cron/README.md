# Sentry check-ins for systemd timers

Opt a system service into monitoring by linking the shared drop-in.

```sh
mkdir -p /etc/systemd/system/example.service.d
ln -s ../sentry-cron.conf /etc/systemd/system/example.service.d/90-sentry-cron.conf
systemctl daemon-reload
```

In Ansible, import this role's `attach` tasks with
`sentry_cron_service: example` after installing the service and timer.

The helper reads the loaded timer through systemd, including its drop-ins.
It supports one calendar expression with a wildcard year, seconds set to zero,
and simple numeric fields or lists, optionally with a single weekday.
The service name supplies the monitor slug and the timer supplies the schedule,
timezone and check-in margin.
Oneshots use the service's start timeout for Sentry's maximum runtime.
Other services use the runtime limit.
Units without a finite limit get 30 minutes.

Each start sends the complete monitor configuration to Sentry,
which creates or updates the monitor.
The finish check-in uses systemd's service result and the same invocation ID.
Manual starts also send check-ins.

Use `SENTRY_CRON_SLUG`, `SENTRY_CRON_DSN`
or `SENTRY_CRON_ENVIRONMENT` to target an existing monitor,
another project or a different environment.
Set `SENTRY_CRON_MIN_MARGIN`
or `SENTRY_CRON_MAX_RUNTIME` in minutes to tune an individual monitor.
