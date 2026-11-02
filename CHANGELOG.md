# Changelog

## November 2026

### Added

- Poll email for commands from the first configured recipient while the motion watcher is running and during wait periods; the polling interval is configurable with `command_polling_minutes`
- Parse command subjects and reply with command help or the current motion and email configuration.
- Configure command matching and whether processed command emails are deleted.
- Send text-only email replies, with optional text-file attachments.
- Centralize motion settings and logging in shared modules.
- Add `start-ssh.sh` to start `ssh-agent` and load the configured SSH key.

### Changed

- Refactor camera setup and motion detection to pass the initialized camera and settings explicitly.
- Update email handling and the run script's lint target for the new modules.
- Refresh the README with configuration, setup, and runtime guidance.

### Not yet implemented

- The `status` reply is a placeholder. Commands such as `send`, `restart`, and runtime configuration changes are listed in help but do not perform those actions yet.
